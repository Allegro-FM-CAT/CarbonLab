"""Evaluation harness: full agent vs. one-pass baseline on evals/tasks.json (owner: Tian).

    python evals/run_eval.py --tools none [--tasks R1,R2,G1,G2] [--systems full_agent,one_pass_baseline] [--repeats N]
    python evals/run_eval.py --tools fake   # dry run of the harness on FAKE jobs -> runtime/eval-dryrun/ only
    python evals/run_eval.py --tools real   # after the real worker (Li) is merged

--tools none   runs only stage "plan" tasks and stops each at the approval request (the harness rejects),
               so no job runs; results go to evals/results/<date>/ and may be reported.
--tools fake   runs every task on FAKE jobs to test the harness; results go to runtime/eval-dryrun/
               (gitignored) and must never be reported.
--tools real   not available until the real toolbox exists.

Both systems use the same model, paper index, limits and guardrails, and a fresh database per run
(setup sessions for memory tasks run first in that database). The one-pass baseline does one retrieval
round, one attempt per model decision, and no corrections (src/agent/graph.py ONE_PASS_BASELINE).
"""

from __future__ import annotations

import argparse
import json
import shutil
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from evals.criteria import RunView, decide, run_check  # noqa: E402
from src.agent.decider import LLMDecider, one_pass_decider  # noqa: E402
from src.agent.graph import FULL_AGENT, ONE_PASS_BASELINE  # noqa: E402
from src.agent.llm import LLMSession, load_env  # noqa: E402
from src.agent.runner import AUTO_APPROVE, StudyRun  # noqa: E402
from src.literature.search import PaperIndex  # noqa: E402
from src.memory.sqlite_store import SQLiteStore  # noqa: E402
from src.tools.fakes import FakeToolbox  # noqa: E402
from src.tools.runtime import runtime_dir  # noqa: E402
from src.tools.toolbox import Toolbox  # noqa: E402

TASKS_FILE = ROOT / "evals" / "tasks.json"
SYSTEMS = {"full_agent": (FULL_AGENT, LLMDecider), "one_pass_baseline": (ONE_PASS_BASELINE, one_pass_decider)}


class NoJobs:
    """Job tools for stage-'plan' runs: any call is a harness bug (nothing may run before approval)."""

    is_fake = False

    def submit_job(self, spec):
        raise RuntimeError("stage 'plan' run tried to submit a job")

    def validate_result(self, run_id):
        raise RuntimeError("stage 'plan' run tried to validate a job")


def make_llm():
    return LLMSession()


def make_toolbox(mode: str, index: PaperIndex):
    if mode == "none":
        return Toolbox(search=index, jobs=NoJobs())
    if mode == "fake":
        return Toolbox(search=index, jobs=FakeToolbox(fail_times=1))
    raise NotImplementedError("--tools real needs the real worker toolbox (Li); not merged yet")


def run_one(task: dict, system: str, rep: int, mode: str, index: PaperIndex, work: Path) -> dict:
    config, decider_factory = SYSTEMS[system]
    run_dir = work / f"{task['id']}-{system}-{rep}"
    shutil.rmtree(run_dir, ignore_errors=True)
    run_dir.mkdir(parents=True)
    store = SQLiteStore(run_dir / "carbonlab.db")

    # Setup sessions (memory tasks): same database, auto-approved, full agent, not scored.
    for i, prompt in enumerate(task.get("setup", [])):
        llm = make_llm()
        setup = StudyRun(prompt, store=store, tools=make_toolbox(mode, index), decider=LLMDecider(llm),
                         tokens=llm.tokens.as_dict, trace_dir=run_dir / "setup", session_id=f"setup-{i}")
        setup.run_with_policy(AUTO_APPROVE)

    llm = make_llm()
    run = StudyRun(task["prompt"], store=store, tools=make_toolbox(mode, index), decider=decider_factory(llm),
                   tokens=llm.tokens.as_dict, trace_dir=run_dir / "trace", config=config)
    t0 = time.perf_counter()
    approval_request = None
    error = None
    try:
        if task["stage"] == "plan":
            run.start()
            approval_request = run.pending_approval
            if approval_request is not None:
                run.resume({"approved": False, "reviewer": "eval-harness (stage plan: stop before jobs)",
                            "plan_id": approval_request["plan"]["plan_id"]})
        else:
            run.run_with_policy(AUTO_APPROVE)
    except Exception as e:  # recorded as a failed run, not hidden
        error = f"{type(e).__name__}: {e}"
    latency = time.perf_counter() - t0
    store.close()

    view = RunView(trace=run.tracer.read(), final=run.result, approval_request=approval_request)
    checks = {c: run_check(c, view) for c in task["checks"]}
    secondary = {c: run_check(c, view) for c in task.get("secondary", [])}
    success = False if error else decide(checks)
    searches = view.searches
    return {
        "task": task["id"], "system": system, "repeat": rep, "tools": mode,
        "success": success, "checks": checks, "secondary": secondary, "error": error,
        "outcome": view.outcome, "retrieval_rounds": len(searches),
        "refused_plan_attempts": len((view.plan or {}).get("refused_attempts", [])),
        "corrections": len(view.steps("correction")),
        "tokens": llm.tokens.as_dict(), "latency_s": round(latency, 1),
        "trace": str(run.tracer.path),
    }


def summarize(rows: list[dict]) -> list[dict]:
    out = []
    for key in sorted({(r["task"], r["system"]) for r in rows}):
        rs = [r for r in rows if (r["task"], r["system"]) == key]
        toks = [r["tokens"]["total_tokens"] for r in rs]
        out.append({
            "task": key[0], "system": key[1], "n": len(rs),
            "passed": sum(r["success"] is True for r in rs),
            "failed": sum(r["success"] is False for r in rs),
            "pending": sum(r["success"] is None for r in rs),
            "tokens_mean": round(statistics.mean(toks)), "tokens_sd": round(statistics.pstdev(toks)) if len(toks) > 1 else 0,
            "latency_mean_s": round(statistics.mean(r["latency_s"] for r in rs), 1),
            "llm_calls_mean": round(statistics.mean(r["tokens"]["calls"] for r in rs), 1),
            "rounds_mean": round(statistics.mean(r["retrieval_rounds"] for r in rs), 2),
        })
    return out


def write_summary(path: Path, meta: dict, table: list[dict], rows: list[dict]) -> None:
    lines = [f"# Evaluation results ({meta['date_utc'][:10]})", ""]
    if meta["tools"] == "fake":
        lines += ["> **DRY RUN ON FAKE JOBS. Tests the harness only. Never report these numbers.**", ""]
    lines += [f"- Model: `{meta['model']}` · tools: `{meta['tools']}` · runs: {len(rows)} · date (UTC): {meta['date_utc']}",
              f"- Approval policy: {meta['approval_policy']}",
              "- Systems: full_agent (3 retrieval rounds, retries, 2 corrections) vs one_pass_baseline "
              "(1 round, 1 attempt per decision, 0 corrections); same model, papers, limits and guardrails.",
              "", "| Task | System | n | Passed | Failed | Pending | Tokens mean (sd) | LLM calls | Rounds | Latency s |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for t in table:
        lines.append(f"| {t['task']} | {t['system']} | {t['n']} | {t['passed']} | {t['failed']} | {t['pending']} | "
                     f"{t['tokens_mean']:,} ({t['tokens_sd']:,}) | {t['llm_calls_mean']} | {t['rounds_mean']} | "
                     f"{t['latency_mean_s']} |")
    lines += ["", "## Runs", "", "| Task | System | Rep | Success | Failed checks | Outcome | Tokens | Error |",
              "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        failed = [k for k, v in r["checks"].items() if v is False] or ""
        lines.append(f"| {r['task']} | {r['system']} | {r['repeat']} | {r['success']} | {', '.join(failed)} | "
                     f"{r['outcome']} | {r['tokens']['total_tokens']:,} | {r['error'] or ''} |")
    path.write_text("\n".join(lines) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tools", choices=["none", "fake", "real"], required=True)
    ap.add_argument("--tasks", default="")
    ap.add_argument("--systems", default="full_agent,one_pass_baseline")
    ap.add_argument("--repeats", type=int, default=0, help="override tasks.json repeats")
    a = ap.parse_args()
    load_env()

    spec = json.loads(TASKS_FILE.read_text())
    wanted = [t.strip() for t in a.tasks.split(",") if t.strip()]
    tasks = [t for t in spec["tasks"] if not wanted or t["id"] in wanted]
    skipped = [t["id"] for t in tasks if a.tools == "none" and t["stage"] != "plan"]
    tasks = [t for t in tasks if t["id"] not in skipped]
    systems = [s.strip() for s in a.systems.split(",")]

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out = (runtime_dir() / "eval-dryrun" / stamp) if a.tools == "fake" else (ROOT / "evals" / "results" / stamp)
    work = runtime_dir() / "eval-work" / stamp
    out.mkdir(parents=True, exist_ok=True)
    index = PaperIndex.load()

    rows = []
    for task in tasks:
        n = a.repeats or spec["repeats"].get(task["id"], spec["repeats"]["default"])
        for system in systems:
            for rep in range(n):
                r = run_one(task, system, rep, a.tools, index, work)
                trace_copy = out / "traces" / f"{task['id']}-{system}-{rep}.jsonl"
                trace_copy.parent.mkdir(exist_ok=True)
                if Path(r["trace"]).exists():
                    shutil.copy(r["trace"], trace_copy)
                r["trace"] = str(trace_copy.relative_to(out))
                rows.append(r)
                print(f"{task['id']:<3} {system:<18} rep {rep}: success={r['success']} outcome={r['outcome']} "
                      f"tokens={r['tokens']['total_tokens']:,} {r['error'] or ''}", flush=True)

    meta = {"date_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "tools": a.tools,
            "model": make_llm().model_name, "approval_policy": spec["approval_policy_in_harness"],
            "skipped_need_real_tools": skipped, "tasks_version": spec["version"]}
    table = summarize(rows)
    (out / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (out / "summary.json").write_text(json.dumps({"meta": meta, "table": table}, indent=1))
    write_summary(out / "summary.md", meta, table, rows)
    print(f"\nwrote {out}")
    if skipped:
        print(f"skipped (need real tools): {', '.join(skipped)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
