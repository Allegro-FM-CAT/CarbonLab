"""Run the whole agent loop on FAKE tools with the REAL LLM from .env (auto-approve policy).

    python scripts/run_fake_loop.py ["question"]

The LLM's decisions (search again or not, which allowed correction) are real; every tool
result is FAKE example data from src/tools/fakes.py. To keep fake data out of the real
memory, this writes to a separate database, runtime/fake/carbonlab_FAKE.db, and a trace file
named runtime/traces/FAKE-<session>.jsonl. Never use these outputs in the demo, eval or report.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.agent.decider import LLMDecider  # noqa: E402
from src.agent.llm import LLMSession, load_env  # noqa: E402
from src.agent.runner import AUTO_APPROVE, StudyRun  # noqa: E402
from src.memory.sqlite_store import SQLiteStore  # noqa: E402
from src.tools.fakes import FakeToolbox  # noqa: E402

DEFAULT_Q = "What is the 0 K Young's modulus of pristine graphene along the armchair direction?"


def main() -> int:
    load_env()
    question = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_Q
    llm = LLMSession()
    with SQLiteStore(ROOT / "runtime" / "fake" / "carbonlab_FAKE.db") as store:
        run = StudyRun(question, store=store, tools=FakeToolbox(fail_times=1), decider=LLMDecider(llm),
                       tokens=llm.tokens.as_dict, trace_dir=ROOT / "runtime" / "traces")
        final = run.run_with_policy(AUTO_APPROVE)

    print(f"model: {llm.model_name}   [FAKE TOOLS]")
    for rec in run.tracer.read():
        d = rec["data"]
        brief = {k: d[k] for k in ("tool", "decision", "query", "reason", "correction", "passed", "outcome",
                                   "plan_id", "approved", "reviewer", "costly_reason", "changed_settings", "error")
                 if k in d}
        print(f"  {rec['step']:<20} {json.dumps(brief)[:180]}")
    print(f"outcome: {final['outcome']}   corrections: {final.get('corrections', [])}")
    print(f"tokens: {json.dumps(llm.tokens.as_dict())}")
    print(f"trace: {run.tracer.path.relative_to(ROOT)}")
    return 0 if final["outcome"] in ("passed", "passed_after_correction") else 1


if __name__ == "__main__":
    raise SystemExit(main())
