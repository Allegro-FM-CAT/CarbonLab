"""Focused live acceptance using the existing Phase 6 driver, not a new agent or score round.

Default: readiness checks only, with no model call or simulation. --run-live runs R1/I2/I3
once each (I3 also has its existing setup). Manual UI approval/rejection remains separate.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from integration.evaluate_phase6 import TASKS, prepare_memory, run_one
from src.agent.llm import DEFAULT_MODELS, load_env
from src.literature.search import PaperIndex
from src.tools.runtime import runtime_dir
from src.worker.runner import DockerRunner, docker_executable

CASE_IDS = ("R1", "I2", "I3")


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def application_source():
    paths = ["src", "potentials", "docker", "requirements.txt", "requirements-physics.txt",
             "integration/evaluate_phase6.py", "integration/evaluation"]
    files = subprocess.run(["git", "ls-files", "--", *paths], cwd=ROOT, check=True,
                           capture_output=True, text=True).stdout.splitlines()
    return {
        "checkout_commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
                                          capture_output=True, text=True).stdout.strip(),
        "application_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files},
        "tracked_application_edits": bool(subprocess.run(
            ["git", "diff", "HEAD", "--", *paths], cwd=ROOT, check=True, capture_output=True).stdout),
        "acceptance_runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }


def worker_image(image):
    return DockerRunner(image=image).resolve_image(docker_executable())


def preflight(corpus, image):
    load_env()
    provider = (os.environ.get("LLM_PROVIDER") or "nim").strip().lower()
    providers = {"nim": ("NVIDIA_API_KEY", "langchain_nvidia_ai_endpoints"),
                 "gemini": ("GEMINI_API_KEY", "langchain_google_genai"),
                 "ollama": (None, "langchain_ollama")}
    key, package = providers.get(provider, (None, None))
    key_ready = bool(package) and (key is None or bool(os.environ.get(key, "").strip()))
    dependency_ready = bool(package) and importlib.util.find_spec(package) is not None
    result = {"provider": provider, "requested_model": os.environ.get("LLM_MODEL") or DEFAULT_MODELS.get(provider),
              "provider_key_configured": key_ready, "provider_package_available": dependency_ready,
              "session_token_budget": os.environ.get("LLM_SESSION_TOKEN_BUDGET", "40000"),
              "corpus_ready": False, "worker_ready": False, "issues": []}
    try:
        result["passages"] = len(PaperIndex.load(corpus))
        result["corpus_sha256"] = hashlib.sha256(corpus.read_bytes()).hexdigest()
        result["corpus_ready"] = result["passages"] > 0
    except (ValueError, OSError, TypeError, KeyError) as error:
        result["issues"].append(f"Corpus unavailable: {type(error).__name__}")
    try:
        result["worker_image_id"] = worker_image(image)
        result["worker_ready"] = True
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        result["issues"].append(f"Docker/image unavailable: {type(error).__name__}")
    if not key_ready:
        result["issues"].append("Provider is unsupported or its key is not configured; no key value is recorded.")
    if not dependency_ready:
        result["issues"].append("Install the selected provider package in this environment.")
    result["ready_for_live"] = all((key_ready, dependency_ready, result["corpus_ready"], result["worker_ready"]))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--image", default="carbonlab-worker:md1")
    parser.add_argument("--run-live", action="store_true", help="Make real provider calls and approved worker jobs")
    parser.add_argument("--tasks", nargs="+", choices=CASE_IDS, default=list(CASE_IDS))
    parser.add_argument("--output", type=Path, help="New directory; existing evidence is never overwritten")
    args = parser.parse_args(argv)
    load_env()
    folder = args.output or runtime_dir() / "live-acceptance" / datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%fZ")
    folder.mkdir(parents=True, exist_ok=False)
    readiness = preflight(args.corpus, args.image)
    record = {"created_utc": datetime.now(timezone.utc).isoformat(), "source": application_source(),
              "purpose": "Focused acceptance, separate from the historical v4 scored evaluation",
              "preflight": readiness, "status": "preflight_only", "live_cases_started": 0,
              "approval_policy": "Existing harness auto-approval; R1 stops/rejects at its plan. Manual I4 is separate.",
              "cases": {k: {"status": "not_run"} for k in dict.fromkeys(args.tasks)},
              "manual_UI_approve_reject": "pending", "report_claim_review": "pending", "ready_to_record": False}
    output = folder / "acceptance.json"
    write_json(output, record)
    print(json.dumps({"ready_for_live": readiness["ready_for_live"], "issues": readiness["issues"],
                      "acceptance": str(output)}), flush=True)
    if not args.run_live:
        return 0 if readiness["ready_for_live"] else 2
    if not readiness["ready_for_live"]:
        record["status"] = "not_run_preflight_incomplete"
        write_json(output, record)
        return 2
    index = PaperIndex.load(args.corpus)
    tasks = {t["id"]: t for t in json.loads(TASKS.read_text())["tasks"]}
    os.environ["CARBONLAB_EVAL_IMAGE"] = readiness["worker_image_id"]
    for task_id in record["cases"]:
        task = tasks[task_id]
        record["status"] = "live_in_progress"
        record["cases"][task_id] = {"status": "running"}
        record["live_cases_started"] += 1
        write_json(output, record)
        try:
            seed = prepare_memory(task, index, folder / "seeds" / task_id)
            row = run_one(task, "full_agent", 0, index, folder / task_id, seed)
            if row["decision_mode"] != "live":
                raise ValueError("Live acceptance cannot use scripted model decisions")
            feature = (row["secondary"].get("plan_cites_later_round_evidence") if task_id == "R1" else
                       row["secondary"].get("correction_executed") if task_id == "I2" else
                       row["checks"].get("reused_checked_structure"))
            record["cases"][task_id] = {"status": "live_completed", "functional_passed": row["success"],
                                          "feature_demonstrated": feature, "result": row}
        except Exception as error:
            # Detailed traces are already retained by the shared driver. Do not print provider errors/keys.
            record["cases"][task_id] = {"status": "stopped_error", "error_type": type(error).__name__}
            record["status"] = "stopped_error"
            write_json(output, record)
            return 1
        write_json(output, record)
        print(json.dumps({"task": task_id, "functional_passed": row["success"], "feature_demonstrated": feature,
                          "outcome": row["outcome"], "tokens": row["tokens"]}), flush=True)
    record["status"] = "live_cases_finished_manual_and_report_review_pending"
    write_json(output, record)
    return 0 if all(c["functional_passed"] is True and c["feature_demonstrated"] is True
                    for c in record["cases"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
