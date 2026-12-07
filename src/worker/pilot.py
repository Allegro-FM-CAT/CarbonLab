"""Run the user-authorized Phase 2 pilot through the actual restricted worker.

Run: python -m src.worker.pilot
The user requested this one-job pilot in Codex. This is not the Streamlit HITL demo.
InMemoryStore is only the controller test stand-in; actual result files persist in runtime/.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
from uuid import uuid4

from src.contracts.schemas import PlanRevision, SimulationSpec
from src.memory.store import InMemoryStore
from src.worker.job_tools import PhysicsJobTools


def main() -> int:
    tag = uuid4().hex[:8]
    spec = SimulationSpec(spec_id=f"pilot-{tag}", plan_id=f"pilot-plan-{tag}", calc_type="relax",
                          potential_id="tersoff_c", cell_shape="primitive", supercell=(4, 4), seed=42,
                          relax={"max_iterations": 500, "force_tolerance_eV_per_A": 0.01,
                                 "relax_cell": True, "minimizer": "cg"})
    plan = PlanRevision(study_id=f"pilot-study-{tag}", plan_id=spec.plan_id,
                        question="Run the explicitly user-requested first pristine relaxation in the restricted worker",
                        specs=[spec], estimated_jobs=1, estimated_minutes=5, status="approved",
                        settings_provenance={"potential_id": "default", "relax": "default"})
    store = InMemoryStore()
    store.save_plan(plan)
    print(json.dumps({"authorization": "User explicitly requested Phase 2 setup and this pilot in Codex",
                      "plan": plan.model_dump(mode="json")}, indent=2), flush=True)
    tools = PhysicsJobTools(store)
    job = tools.submit_job(spec)
    observation = tools.validate_result(job.run_id)
    summary = {"created_at": datetime.now(timezone.utc).isoformat(),
               "approval_source": "Explicit user request in Codex, not a Streamlit approval demonstration",
               "controller_store": "InMemoryStore stand-in; scientific outputs are real persisted files",
               "plan": plan.model_dump(mode="json"), "job": job.model_dump(mode="json"),
               "validation": observation.model_dump(mode="json"), "passed": observation.passed,
               "artifacts": [a.model_dump(mode="json") for a in store.list_artifacts(job.run_id)]}
    if job.result_dir and Path(job.result_dir).is_dir():
        (Path(job.result_dir) / "pilot_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0 if job.status == "succeeded" and observation.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
