"""User-authorized real short-MD pilot/refinement. InMemoryStore is a CLI stand-in.

All numerical jobs run in the restricted container. This is not live LLM evaluation.
Run: python -m src.worker.md_study
"""

import json
from pathlib import Path
from uuid import uuid4

import numpy as np

from src.contracts.schemas import PlanRevision, SimulationSpec
from src.memory.store import InMemoryStore
from src.science.potential import load_carbon_potential
from src.worker.job_tools import PhysicsJobTools


def main():
    tag = uuid4().hex[:8]
    store = InMemoryStore()
    jobs = PhysicsJobTools(store)
    root = jobs.runner.runtime_root
    folder = root / "md-studies" / tag
    folder.mkdir(parents=True)
    study_id = "md-study-" + tag
    records = []

    def run(spec, label):
        store.save_plan(PlanRevision(study_id=study_id, plan_id=spec.plan_id,
                        question="User-authorized short MD/NVE development and timestep checks",
                        specs=[spec], status="approved", estimated_jobs=1, estimated_minutes=5))
        job = jobs.submit_job(spec)
        obs = jobs.validate_result(job.run_id)
        artifacts = jobs.analyze_result([job.run_id]) if obs.passed and spec.calc_type.value == "md" else []
        record = {"label": label, "plan": store.get_plan(spec.plan_id).model_dump(mode="json"),
                  "job": job.model_dump(mode="json"), "validation": obs.model_dump(mode="json"),
                  "passed": obs.passed, "analysis_artifacts": [a.model_dump(mode="json") for a in artifacts]}
        records.append(record)
        (folder / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
        print(json.dumps({"label": label, "run_id": job.run_id, "executed": job.status,
                          "passed": obs.passed, "peak_fraction_thermal": obs.values.get("nve_peak_fraction_thermal"),
                          "failed": [c.model_dump(mode="json") for c in obs.checks if not c.passed]}), flush=True)
        if job.status == "failed":
            raise RuntimeError(f"Worker execution failed: {job.error}")
        return job, obs

    source_spec = SimulationSpec(spec_id="md-source", plan_id=f"{study_id}-source", calc_type="relax",
                                potential_id="tersoff_c", cell_shape="rectangular", supercell=(3, 3), seed=42,
                                relax={"max_iterations": 500, "force_tolerance_eV_per_A": .001, "relax_cell": True})
    source, observation = run(source_spec, "checked pristine source")
    if not observation.passed:
        raise RuntimeError("MD source did not pass relaxation")
    for label, timestep, thermostat, nve in [("nominal", .25, 100, 300),
                                            ("coarser matched duration", .5, 50, 150),
                                            ("finer matched duration", .125, 200, 600),
                                            ("large timestep stress probe", 2., 0, 50)]:
        spec = SimulationSpec(spec_id=label.replace(" ", "-"), plan_id=f"{study_id}-{timestep:g}", calc_type="md",
                              potential_id="tersoff_c", cell_shape="rectangular", supercell=(3, 3), seed=42,
                              input_structure_run_id=source.run_id,
                              md={"timestep_fs": timestep, "temperature_K": 300., "thermostat_steps": thermostat, "nve_steps": nve})
        run(spec, label)
    # Independent native ASE single-point checks on saved dynamic configurations.
    native = []
    from ase import Atoms
    potential = load_carbon_potential()
    for record in records[1:]:
        rid = record["job"]["run_id"]
        with np.load(root / "runs" / rid / "md.npz", allow_pickle=False) as data:
            start = record["plan"]["specs"][0]["md"]["thermostat_steps"]
            for step in [0, start, int(data["step"][-1])]:
                index = int(np.flatnonzero(data["trajectory_step"] == step)[0])
                atoms = Atoms(numbers=data["atomic_numbers"], positions=data["positions_A"][index],
                              cell=data["cell_A"][index], pbc=[True, True, False])
                atoms.calc = potential.ase_calculator()
                native.append(dict(run_id=rid, step=step, energy_difference_eV=float(
                    atoms.get_potential_energy() - data["potential_energy_eV"][step]),
                    max_force_component_difference_eV_per_A=float(np.max(np.abs(
                        atoms.get_forces() - data["forces_eV_per_A"][index])))))
    if any(abs(r["energy_difference_eV"]) > 1e-6 or r["max_force_component_difference_eV_per_A"] > 1e-5 for r in native):
        raise RuntimeError("Dynamic single-point cross-backend check failed")
    summary = dict(scope=__doc__, source_run_id=source.run_id, records=records, independent_native_checks=native,
                   real_LLM=False, approval="Explicit user request; bounded development CLI, not manual Streamlit HITL")
    (folder / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("MD_SUMMARY=" + str(folder / "summary.json"))
    # The stress probe is diagnostic; its pass/fail is reported, never preordained.
    return 0 if all(r["passed"] for r in records[:4]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
