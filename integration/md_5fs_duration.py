"""Corrected user request: 5 fs TOTAL duration at 0.25 fs, using the normal MD tool.

Five thermostat-startup steps plus fifteen NVE steps = twenty steps = 5 fs.
No production limits are overridden. CLI approval is the user's explicit request.
"""

import json
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from src.contracts.schemas import Job, PlanRevision, SimulationSpec
from src.memory.store import InMemoryStore
from src.worker.job_tools import PhysicsJobTools


def main():
    repo = Path(__file__).resolve().parents[1]
    jobs = PhysicsJobTools(InMemoryStore())
    root = jobs.runner.runtime_root
    prior = json.loads((root / "md-studies/b39cd953/summary.json").read_text())["records"][0]
    source_id = prior["job"]["run_id"]
    jobs.store.save_plan(PlanRevision.model_validate(prior["plan"]))
    jobs.store.save_job(Job.model_validate(prior["job"]))
    if not jobs.validate_result(source_id).passed:
        raise ValueError("Saved relaxation no longer passes validation")
    tag = uuid4().hex[:8]
    spec = SimulationSpec(spec_id="md-five-fs-total", plan_id="md-five-fs-"+tag, calc_type="md",
                          potential_id="tersoff_c", cell_shape="rectangular", supercell=(3, 3), seed=42,
                          input_structure_run_id=source_id,
                          md={"timestep_fs": .25, "temperature_K": 300., "thermostat_steps": 5, "nve_steps": 15})
    plan = PlanRevision(study_id="duration-five-fs-"+tag, plan_id=spec.plan_id,
                        question="User clarified: simulate 5 fs total, not a 5 fs timestep",
                        specs=[spec], estimated_jobs=1, estimated_minutes=5, status="approved")
    jobs.store.save_plan(plan)
    job = jobs.submit_job(spec)
    observation = jobs.validate_result(job.run_id)
    artifacts = jobs.analyze_result([job.run_id]) if observation.passed else []
    directory = root / "runs" / job.run_id
    summary = dict(interpretation="5 fs total trajectory at 0.25 fs timestep", total_steps=20,
                   total_duration_fs=5., thermostat_duration_fs=1.25, nve_duration_fs=3.75,
                   approval="Explicit corrected user request; CLI stand-in store, no live model",
                   plan=plan.model_dump(mode="json"), job=job.model_dump(mode="json"),
                   validation=observation.model_dump(mode="json"), passed=observation.passed,
                   artifacts=[a.model_dump(mode="json") for a in artifacts])
    if job.status == "succeeded":
        with np.load(directory / "md.npz", allow_pickle=False) as data:
            assert len(data["step"]) == 21 and np.isclose(data["time_ps"][-1]*1000,5.,atol=1e-10)
            summary["recorded_final_time_fs"] = float(data["time_ps"][-1]*1000)
            summary["history"] = {k:data[k].tolist() for k in ["step","time_ps","temperature_K","potential_energy_eV","kinetic_energy_eV","total_energy_eV"]}
    (directory / "duration_5fs_summary.json").write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({"run_id":job.run_id,"passed":observation.passed,"total_duration_fs":summary.get("recorded_final_time_fs"),
                      "peak_fraction_thermal":observation.values.get("nve_peak_fraction_thermal"),
                      "failed_checks":[c.model_dump(mode="json") for c in observation.checks if not c.passed]}))
    print("DURATION_RESULT="+str(directory/"duration_5fs_summary.json"))
    return 0 if observation.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
