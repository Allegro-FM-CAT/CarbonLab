"""Phase 6 live evaluation driver for Tian's existing StudyRun graph.

Extends Tian's evals/run_eval.py (8b00db7): real job tools, closed/reopened SQLite,
matched starting memory, independent science references and incremental recording.
No alternate agent controller is implemented. Defaults to live provider calls.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from integration.evaluation.criteria import RunView, decide, run_check, spec_for_run
from src.agent.decider import LLMDecider, one_pass_decider
from src.agent.graph import FULL_AGENT, ONE_PASS_BASELINE
from src.agent.llm import LLMSession, load_env
from src.agent.runner import AUTO_APPROVE, StudyRun
from src.literature.search import PaperIndex
from src.memory.sqlite_store import SQLiteStore
from src.tools.runtime import runtime_dir
from src.tools.toolbox import Toolbox
from src.worker.job_tools import PhysicsJobTools
from src.worker.runner import DockerRunner, docker_executable

TASKS = Path(__file__).parent / "evaluation/tasks.json"
SYSTEMS = {"full_agent": (FULL_AGENT, LLMDecider), "one_pass_baseline": (ONE_PASS_BASELINE, one_pass_decider)}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def toolbox(index, store):
    image = os.environ.get("CARBONLAB_EVAL_IMAGE")
    jobs = PhysicsJobTools(store, DockerRunner(image=image)) if image else PhysicsJobTools(store)
    return Toolbox(search=index, jobs=jobs)


def accepted_measurements(view):
    accepted = []
    for observation in view.steps("check"):
        if observation["passed"]:
            values = dict(observation["values"])
            for event in view.steps("analysis"):
                values.update(event.get("facts", {}).get(observation["run_id"], {}).get("values", {}))
            accepted.append({"run_id": observation["run_id"], "spec": spec_for_run(view, observation["run_id"]),
                             "values": values})
    return accepted


def prepare_memory(task, index, directory, llm_factory=LLMSession):
    """Create one common seed per task/repeat, then close it before either system reads it."""
    directory.mkdir(parents=True, exist_ok=False)
    database = directory / "seed.db"
    store = SQLiteStore(database)
    sessions = []
    error = None
    try:
        for prompt in task.get("setup", []):
            llm = llm_factory()
            run = StudyRun(prompt, store=store, tools=toolbox(index, store), decider=LLMDecider(llm),
                           tokens=llm.tokens.as_dict, trace_dir=directory / "traces")
            started = time.perf_counter()
            run.run_with_policy(AUTO_APPROVE)
            sessions.append({"outcome": run.result.get("outcome"), "tokens": llm.tokens.as_dict(),
                             "latency_s": time.perf_counter() - started, "trace": str(run.tracer.path),
                             "model": llm.model_name})
            if run.result.get("outcome") not in {"passed", "passed_after_correction"}:
                raise RuntimeError("Memory setup did not produce checked results")
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
    finally:
        store.close()
    return {"database": str(database), "sha256": digest(database), "sessions": sessions, "error": error}


def run_one(task, system, rep, index, directory, seed, llm_factory=LLMSession):
    config, decider_factory = SYSTEMS[system]
    directory.mkdir(parents=True, exist_ok=False)
    db = directory / "carbonlab.db"
    shutil.copy2(seed["database"], db)
    starting_hash = digest(db)
    if starting_hash != seed["sha256"]:
        raise ValueError("Starting memory differs from the matched seed")
    store = SQLiteStore(db)  # A genuinely new connection, including after completed setup.
    llm = llm_factory()
    run = StudyRun(task["prompt"], store=store, tools=toolbox(index, store), decider=decider_factory(llm),
                   tokens=llm.tokens.as_dict, trace_dir=directory / "traces", config=config)
    approval = None
    error = seed["error"]
    started = time.perf_counter()
    try:
        if not error:
            if task["stage"] == "plan":
                run.start()
                approval = run.pending_approval
                if approval:
                    run.resume({"approved": False, "reviewer": "Phase 6 plan-stage stop",
                                "plan_id": approval["plan"]["plan_id"]})
            else:
                run.run_with_policy(AUTO_APPROVE)
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
    finally:
        latency = time.perf_counter() - started
        store.close()
    trace = run.tracer.read()
    view = RunView(trace=trace, final=run.result, approval_request=approval)
    checks = {c: run_check(c, view) for c in task["checks"]}
    secondary = {c: run_check(c, view) for c in task.get("secondary", [])}
    if seed["error"]:
        success = None  # Unavailable common setup is not a pass for either system.
    else:
        success = False if error else decide(checks)
    jobs = [d for d in view.steps("tool_call") if d.get("tool") == "submit_job"]
    accepted = accepted_measurements(view)
    compute = 0.
    images = set()
    for job in jobs:
        path = runtime_dir() / "runs" / job["run_id"] / "execution.json"
        if path.exists():
            execution = json.loads(path.read_text())
            compute += execution.get("wall_seconds", 0.)
            images.add(execution["image_id"])
    row = dict(task=task["id"], system=system, repeat=rep, model=llm.model_name,
               decision_mode="scripted" if "script" in llm.model_name.lower() or "stub" in llm.model_name.lower() else "live",
               success=success, checks=checks, secondary=secondary, error=error,
               outcome=view.outcome, tokens=llm.tokens.as_dict(), latency_s=latency,
               compute_s=compute, jobs=len(jobs), image_ids=sorted(images),
               starting_memory_sha256=starting_hash, store_reopened=True,
               accepted_values=accepted,
               trace=str(run.tracer.path), run_ids=run.result.get("run_ids", []),
               setup_sessions=seed["sessions"], setup_error=seed["error"])
    (directory / "result.json").write_text(json.dumps(row, indent=2) + "\n")
    return row


def summary(rows):
    table = []
    for key in sorted({(r["task"], r["system"]) for r in rows}):
        group = [r for r in rows if (r["task"], r["system"]) == key]
        table.append(dict(task=key[0], system=key[1], n=len(group),
                          passed=sum(r["success"] is True for r in group),
                          failed=sum(r["success"] is False for r in group),
                          pending=sum(r["success"] is None for r in group),
                          tokens_mean=statistics.mean(r["tokens"]["total_tokens"] for r in group),
                          tokens_sd=statistics.pstdev(r["tokens"]["total_tokens"] for r in group),
                          latency_mean_s=statistics.mean(r["latency_s"] for r in group),
                          latency_sd_s=statistics.pstdev(r["latency_s"] for r in group),
                          compute_mean_s=statistics.mean(r["compute_s"] for r in group)))
    return table


def numerical_spread(rows):
    groups = {}
    for row in rows:
        for item in row.get("accepted_values", []):
            spec = item["spec"] or {}
            conditions = {k: spec.get(k) for k in ["calc_type", "defect", "divacancy_variant", "cell_shape", "supercell", "strain", "relax"]}
            for metric in ["formation_energy_eV", "Y_2D_N_per_m", "Y_3D_TPa"]:
                if metric in item["values"]:
                    key = json.dumps([row["task"], row["system"], conditions, metric], sort_keys=True)
                    groups.setdefault(key, []).append(item["values"][metric])
    return [{"conditions": json.loads(key), "n": len(values), "mean": statistics.mean(values),
             "sd": statistics.pstdev(values), "min": min(values), "max": max(values)} for key, values in groups.items()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--pilot", action="store_true", help="Two full-agent rehearsals, I1/I2; kept separate from scoring")
    parser.add_argument("--tasks", default="")
    parser.add_argument("--systems", default="full_agent,one_pass_baseline")
    args = parser.parse_args()
    load_env()
    # Fail before creating trial records if Tian's provider is not configured.
    readiness = LLMSession()
    # The approved MD addition is separate from the candidate core-evaluation protocol.
    image_id = DockerRunner(image="carbonlab-worker:phase5").resolve_image(docker_executable())
    os.environ["CARBONLAB_EVAL_IMAGE"] = image_id
    spec = json.loads(TASKS.read_text())
    index = PaperIndex.load(args.corpus)
    if not len(index):
        raise ValueError("A nonempty local paper index is required")
    wanted = {t.strip() for t in args.tasks.split(",") if t.strip()}
    known = {t["id"] for t in spec["tasks"]}
    if wanted - known:
        raise ValueError(f"Unknown task IDs: {sorted(wanted-known)}")
    systems = [s.strip() for s in args.systems.split(",")]
    if set(systems) - set(SYSTEMS):
        raise ValueError("Unknown evaluation system")
    if args.pilot:
        wanted, systems = {"I1", "I2"}, ["full_agent"]
    tasks = [t for t in spec["tasks"] if not wanted or t["id"] in wanted]
    folder = runtime_dir() / "phase6-evaluation" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    meta = dict(date_utc=datetime.now(timezone.utc).isoformat(), purpose="pilot" if args.pilot else "scored",
                model=readiness.model_name, task_version=spec["version"], tasks_sha256=digest(TASKS),
                worker_image_id=image_id,
                references_sha256=digest(TASKS.with_name("references.json")), corpus_sha256=digest(args.corpus),
                approval_policy="Auto-approve disclosed study plans; plan-stage tasks stop/reject before jobs. Manual I4 is separate.",
                seed_policy="One full-agent setup per task/repeat, SQLite closed, identical DB copied for both systems; setup usage reported separately.")
    rows = []
    for task in tasks:
        repeats = 1 if args.pilot else 1 + spec.get("additional_full_agent_repeats", {}).get(task["id"], 0)
        for rep in range(repeats):
            seed = prepare_memory(task, index, folder / "seeds" / f"{task['id']}-{rep}")
            for system in systems:
                if rep and system != "full_agent":
                    continue
                row = run_one(task, system, rep, index, folder / f"{task['id']}-{system}-{rep}", seed)
                rows.append(row)
                (folder / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
                (folder / "summary.json").write_text(json.dumps({"meta": meta, "table": summary(rows),
                    "numerical_spread": numerical_spread(rows)}, indent=2) + "\n")
                print(json.dumps({k: row[k] for k in ["task", "system", "repeat", "success", "outcome", "tokens", "error"]}), flush=True)
    print("EVALUATION=" + str(folder))


if __name__ == "__main__":
    main()
