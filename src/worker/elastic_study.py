"""User-requested eight-series elasticity pilot, not an agent/UI feature demonstration."""

from datetime import datetime, timezone
import json
from uuid import uuid4

from src.contracts.schemas import PlanRevision, SimulationSpec
from src.memory.store import InMemoryStore
from src.worker.job_tools import PhysicsJobTools


def main() -> int:
    tag = uuid4().hex[:8]
    plan_id = "elastic-plan-" + tag
    specs = []
    for defect, variant in [("none", None), ("single_vacancy", None), ("divacancy", 0), ("divacancy", 1)]:
        for direction in ["zigzag", "armchair"]:
            # Recorded pilot compression instability: use the measured pre-buckling
            # window for DV1/armchair. No automatic retry or acceptance-rule change.
            sensitive = defect == "divacancy" and variant == 1 and direction == "armchair"
            specs.append(SimulationSpec(spec_id=f"elastic-{defect}-{variant}-{direction}-{tag}", plan_id=plan_id,
                calc_type="strain_energy", potential_id="tersoff_c", defect=defect, divacancy_variant=variant,
                cell_shape="rectangular", supercell=(3,3), seed=42,
                relax={"max_iterations":500, "force_tolerance_eV_per_A":0.0001 if sensitive else 0.001, "relax_cell":True,"minimizer":"cg"},
                strain={"direction":direction,"points":7,"max_strain_fraction":0.0025 if sensitive else 0.01}))
    plan = PlanRevision(study_id="elastic-study-"+tag,plan_id=plan_id,
        question="Li's requested Phase 4 small-strain Young's moduli: pristine/SV/two DV candidates, both parent axes",
        specs=specs,estimated_jobs=len(specs),estimated_minutes=40,status="approved",
        settings_provenance={"potential_id":"default","relax":"default","strain":"default"})
    store=InMemoryStore(); store.save_plan(plan); tools=PhysicsJobTools(store)
    target=tools.runner.runtime_root/'elastic-studies'/plan.study_id; target.mkdir(parents=True,exist_ok=False)
    summary={"created_at":datetime.now(timezone.utc).isoformat(),
        "authorization":"Li explicitly requested Phase 4 development in Codex; operator-invoked numerical pilot, not UI approval",
        "controller_store":"InMemoryStore stand-in; numerical outputs are real persisted files",
        "plan":plan.model_dump(mode="json"),"jobs":[],"validations":[],"analysis_artifacts":[]}
    def save(): (target/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({"plan":summary['plan'],"output":str(target)},indent=2),flush=True); save()
    for spec in specs:
        job=tools.submit_job(spec); observation=tools.validate_result(job.run_id)
        summary['jobs'].append(job.model_dump(mode="json")); summary['validations'].append(observation.model_dump(mode="json"))
        print(json.dumps({"spec":spec.spec_id,"run_id":job.run_id,"status":job.status,"error":job.error,
            "passed":observation.passed,"values":observation.values,
            "failed_checks":[c.model_dump(mode="json") for c in observation.checks if not c.passed]}),flush=True); save()
    summary['passed']=all(j['status']=='succeeded' for j in summary['jobs']) and all(v.passed for v in store.validations.values())
    if summary['passed']:
        summary['analysis_artifacts']=[a.model_dump(mode="json") for a in tools.analyze_result([j['run_id'] for j in summary['jobs']])]
    save(); print(json.dumps({"passed":summary['passed'],"summary":str(target/'summary.json')}),flush=True)
    return 0 if summary['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
