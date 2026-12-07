"""Six real, bounded Phase 3 jobs explicitly requested by Li; not the UI/agent demo."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from uuid import uuid4

from src.contracts.schemas import PlanRevision, SimulationSpec
from src.memory.store import InMemoryStore
from src.worker.job_tools import PhysicsJobTools


def main() -> int:
    tag = uuid4().hex[:8]
    plan_id = f"defects-plan-{tag}"
    cases = [("pristine4", "none", None, (4, 4)), ("sv4", "single_vacancy", None, (4, 4)),
             ("dv0", "divacancy", 0, (4, 4)), ("dv1", "divacancy", 1, (4, 4)),
             ("pristine6", "none", None, (6, 6)), ("sv6", "single_vacancy", None, (6, 6))]
    specs = [SimulationSpec(spec_id=f"{name}-{tag}", plan_id=plan_id, calc_type="relax",
                            potential_id="tersoff_c", defect=defect, divacancy_variant=variant,
                            cell_shape="primitive", supercell=size, seed=42,
                            relax={"max_iterations": 500, "force_tolerance_eV_per_A": 0.01,
                                   "relax_cell": False, "minimizer": "cg"})
             for name, defect, variant, size in cases]
    plan = PlanRevision(study_id=f"defects-study-{tag}", plan_id=plan_id,
                        question="User-requested Phase 3 vacancy candidates, formation energies and selected 6x6 SV size check",
                        specs=specs, estimated_jobs=len(specs), estimated_minutes=30, status="approved",
                        settings_provenance={"potential_id": "default", "relax": "default"})
    store = InMemoryStore()
    store.save_plan(plan)
    tools = PhysicsJobTools(store)
    target = tools.runner.runtime_root / "defect-studies" / plan.study_id
    target.mkdir(parents=True, exist_ok=False)
    summary = {"created_at": datetime.now(timezone.utc).isoformat(),
               "authorization": "Li explicitly requested Phase 3 in Codex; fixed six-job numerical pilot, not UI approval",
               "controller_store": "InMemoryStore stand-in; real worker files persist on disk",
               "plan": plan.model_dump(mode="json"), "jobs": [], "validations": [], "analysis_artifacts": []}
    print(json.dumps({"plan": summary["plan"], "output": str(target)}, indent=2), flush=True)

    def save():
        (target / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    save()
    for spec in specs:
        job = tools.submit_job(spec)
        observation = tools.validate_result(job.run_id)
        summary["jobs"].append(job.model_dump(mode="json"))
        summary["validations"].append(observation.model_dump(mode="json"))
        print(json.dumps({"spec": spec.spec_id, "run_id": job.run_id, "status": job.status,
                          "passed": observation.passed, "values": observation.values,
                          "failed_checks": [c.model_dump(mode="json") for c in observation.checks if not c.passed]}), flush=True)
        save()
    summary["passed"] = all(j["status"] == "succeeded" for j in summary["jobs"]) and all(v.passed for v in store.validations.values())
    if summary["passed"]:
        artifacts = tools.analyze_result([j["run_id"] for j in summary["jobs"]])
        summary["analysis_artifacts"] = [a.model_dump(mode="json") for a in artifacts]
    save()
    print(json.dumps({"passed": summary["passed"], "summary": str(target / "summary.json")}), flush=True)
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
