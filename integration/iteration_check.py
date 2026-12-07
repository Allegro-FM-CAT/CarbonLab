"""Real worker/SQLite/agent correction check with a SCRIPTED model; no provider calls.

Run from a prepared combined copy with --runtime set to the mounted original runtime.
The explicit test policy approves the initial small plan and any displayed revisions.
All failed jobs and their measured checks remain in SQLite and their run folders.
"""

import argparse
import json
import os
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from integration.phase5_check import ScriptedModel


class IterationModel(ScriptedModel):
    def invoke(self, messages):
        if any(t["name"] == "choose_correction" for t in self.tools):
            from langchain_core.messages import AIMessage
            tool = next(t for t in self.tools if t["name"] == "choose_correction")
            allowed = tool["parameters"]["properties"]["correction"]["enum"]
            if "increase_iterations" not in allowed:
                raise AssertionError(f"Measured retry not available: {allowed}")
            self.calls += 1
            return AIMessage(content="", tool_calls=[{
                "name": "choose_correction", "id": f"script-{self.calls}",
                "args": {"correction": "increase_iterations",
                         "reason": "Scripted check increases a small, exhausted relaxation budget within the hard limit."},
            }], usage_metadata={"input_tokens": 0, "output_tokens": 0, "total_tokens": 0})
        return super().invoke(messages)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--initial-iterations", type=int, default=40)
    parser.add_argument("--expected-outcome", choices=["passed_after_correction", "correction_cap"],
                        default="passed_after_correction")
    args = parser.parse_args()
    runtime = args.runtime.resolve()
    os.environ["CARBONLAB_RUNTIME_DIR"] = str(runtime)

    from src.agent.decider import LLMDecider
    from src.agent.llm import LLMSession
    from src.agent.runner import StudyRun
    from src.literature.search import PaperIndex
    from src.memory.sqlite_store import SQLiteStore
    from src.tools.toolbox import Toolbox
    from src.worker.job_tools import PhysicsJobTools
    from src.worker.runner import DockerRunner

    folder = runtime / "iteration-check" / uuid4().hex[:8]
    folder.mkdir(parents=True)
    store = SQLiteStore(folder / "carbonlab.db")
    jobs = PhysicsJobTools(store, DockerRunner(runtime))
    calc = dict(purpose="bounded iteration correction check", calc_type="relax", cell_shape="rectangular",
                supercell_nx=3, supercell_ny=3, max_iterations=args.initial_iterations,
                force_tolerance_eV_per_A=.001, relax_cell=True, minimizer="cg")
    llm = LLMSession(IterationModel([calc], "Check a bounded relaxation retry with actual numerical observations."))
    run = StudyRun("Relax a pristine graphene sheet; exercise the bounded correction policy.",
                   store=store, tools=Toolbox(PaperIndex([]), jobs), decider=LLMDecider(llm),
                   tokens=llm.tokens.as_dict, trace_dir=folder / "traces")
    run.start()
    assert not run.result.get("run_ids"), "A job ran before approval"
    assert run.pending_approval, f"Expected approval, got {run.result.get('outcome')}; see {run.tracer.path}"
    approvals = []
    while run.pending_approval:
        request = run.pending_approval
        approvals.append(request)
        run.resume({"approved": True, "reviewer": "SCRIPTED bounded integration test",
                    "plan_id": request["plan"]["plan_id"]})
    records = []
    for rid in run.result.get("run_ids", []):
        job = store.get_job(rid)
        plan = store.get_plan(job.plan_id)
        spec = next(s for s in plan.specs if s.spec_id == job.spec_id)
        observation = store.get_validation(rid)
        records.append(dict(job=job.model_dump(mode="json"), spec=spec.model_dump(mode="json"),
                            validation=observation.model_dump(mode="json")))
    summary = dict(disclosure="Real restricted Docker jobs and SQLite; SCRIPTED model/approval, no live LLM evaluation.",
                   approvals=approvals, result=run.result, trace=str(run.tracer.path), runs=records)
    path = folder / "summary.json"
    path.write_text(json.dumps(summary, indent=2, default=str) + "\n")
    store.close()
    assert run.result["outcome"] == args.expected_outcome, f"Check failed; retained at {path}"
    assert run.result["corrections"] and set(run.result["corrections"]) == {"increase_iterations"}
    assert all(r["spec"]["relax"]["max_iterations"] <= 500 for r in records)
    assert any(any(not c["passed"] for c in r["validation"]["checks"]) for r in records[:-1])
    print(json.dumps({"outcome": run.result["outcome"], "run_ids": [r["job"]["run_id"] for r in records],
                      "budgets": [r["spec"]["relax"]["max_iterations"] for r in records], "summary": str(path)}))


if __name__ == "__main__":
    main()
