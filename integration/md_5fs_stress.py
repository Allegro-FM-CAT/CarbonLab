"""Retained reproduction of the earlier 5 fs timestep misinterpretation, outside the normal API.

Never changes the production schemas, creates an approved agent Job, or supplies a
reusable result. Runs fixed trusted LAMMPS input in the existing restricted container.
Matches the nominal pilot's physical startup/NVE durations, source and velocity seed.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from pydantic import ValidationError

from src.contracts.schemas import Job, MDSettings, PlanRevision, SimulationSpec
from src.memory.store import InMemoryStore
from src.science.md import read_thermo_history, write_md_data
from src.science.md_metrics import MAX_NVE_THERMAL_ENERGY_FRACTION, nve_metrics
from src.science.potential import load_carbon_potential
from src.science.reuse import load_reuse, prepare_reuse
from src.security.paths import run_directory
from src.worker.job_tools import PhysicsJobTools
from src.worker.runner import DockerRunner, docker_executable


def main():
    runner = DockerRunner()
    root = runner.runtime_root
    repo = Path(__file__).resolve().parents[1]
    evidence = json.loads((repo / "evals/worker/md_results.json").read_text())
    source = evidence["final_records"][0]
    source_id = source["job"]["run_id"]
    source_dir = run_directory(root, source_id)
    for name, expected in source["file_hashes"].items():
        if hashlib.sha256((source_dir / name).read_bytes()).hexdigest() != expected:
            raise ValueError("Recorded source data changed")
    pilot = json.loads((root / "md-studies/b39cd953/summary.json").read_text())
    store = InMemoryStore()
    store.save_plan(PlanRevision.model_validate(pilot["records"][0]["plan"]))
    store.save_job(Job.model_validate(source["job"]))
    tools = PhysicsJobTools(store, runner)
    if not tools.validate_result(source_id).passed:
        raise ValueError("Source no longer passes its ordinary relaxation checks")
    try:
        MDSettings(timestep_fs=5, temperature_K=300, thermostat_steps=5, nve_steps=15)
    except ValidationError as error:
        refusal = error.errors(include_input=False, include_url=False)
    else:
        raise AssertionError("The normal 2 fs API guard unexpectedly allowed 5 fs")
    # This valid object is used ONLY for source compatibility/staging. It is not the
    # executed dynamics request. The actual 5 fs settings are recorded separately.
    source_check = SimulationSpec(spec_id="source-compatibility-only", plan_id="not-an-agent-plan", calc_type="md",
                                  potential_id="tersoff_c", cell_shape="rectangular", supercell=(3, 3), seed=42,
                                  input_structure_run_id=source_id,
                                  md={"timestep_fs": .25, "temperature_K": 300, "thermostat_steps": 5, "nve_steps": 15})
    bundle = prepare_reuse(source_check, store, root)
    run_id = "run-" + uuid4().hex[:16]
    with runner._single_job():
        directory = run_directory(root, run_id)
        directory.mkdir(parents=True, mode=0o700)
        bundle.write(directory)
        atoms, _ = load_reuse(source_check, directory)
        write_md_data(atoms, directory / "atoms.data")
        potential = load_carbon_potential()
        shutil.copy2(potential.path, directory / "BNC.tersoff")
        request = dict(development_only=True, normal_agent_allowed=False, source_run_id=source_id,
                       timestep_fs=5., timestep_ps=.005, temperature_target_K=300., velocity_seed=43,
                       thermostat_steps=5, nve_steps=15, thermostat_damping_ps=.025,
                       startup_duration_ps=.025, nve_duration_ps=.075, potential_sha256=potential.sha256,
                       authorization="Earlier assistant interpretation; user later clarified they meant 5 fs total duration")
        (directory / "stress_request.json").write_text(json.dumps(request, indent=2) + "\n")
        # Same fixed MD template as src/science/md.py, with only these retained
        # development constants. No input text from the model/papers is executable.
        (directory / "in.lammps").write_text('''units metal
atom_style atomic
boundary p p f
read_data atoms.data
pair_style tersoff
pair_coeff * * BNC.tersoff C
neighbor 0.3 bin
neigh_modify every 1 delay 0 check yes
timestep 0.005
velocity all create 300 43 mom yes rot no dist gaussian
thermo_style custom step temp pe ke etotal pxx pyy pxy
thermo_modify flush yes format float %.17g
thermo 1
dump trajectory all custom 1 md.dump id type x y z vx vy vz fx fy fz
dump_modify trajectory sort id format float %.17g
run 0
print "$(step:%.0f) $(time:%.17g) $(temp:%.17g) $(pe:%.17g) $(ke:%.17g) $(etotal:%.17g) $(pxx:%.17g) $(pyy:%.17g) $(pxy:%.17g)" file md_initial.thermo screen no
variable elapsed equal time
variable temperature equal temp
variable potential equal pe
variable kinetic equal ke
variable total equal etotal
variable pxx equal pxx
variable pyy equal pyy
variable pxy equal pxy
fix record all ave/time 1 1 1 v_elapsed v_temperature v_potential v_kinetic v_total v_pxx v_pyy v_pxy file md.thermo format " %.17g"
fix startup all nvt temp 300 300 0.025
run 5
unfix startup
fix production all nve
run 15
unfix production
unfix record
''')
        docker = docker_executable()
        image_id = runner.resolve_image(docker)
        command = runner.command(docker, image_id, run_id, directory)
        command[-1:-1] = ["--entrypoint", "python"]
        launcher = ("import os; from pathlib import Path; from src.worker.entrypoint import isolation_evidence; "
                    "e=isolation_evidence(); assert e.is_restricted(), 'isolation failed'; "
                    "Path('/job/isolation.json').write_text(e.model_dump_json(indent=2)); "
                    "os.chdir('/job'); os.execvp('lmp',['lmp','-in','in.lammps','-log','log.lammps','-screen','screen.txt'])")
        command += ["-c", launcher]
        started = time.perf_counter()
        execution = dict(image_id=image_id, command=command, wall_limit_seconds=300)
        try:
            process = subprocess.run(command, capture_output=True, text=True, timeout=300)
            execution.update(exit_code=process.returncode, timed_out=False)
            (directory / "stdout.log").write_text(process.stdout)
            (directory / "stderr.log").write_text(process.stderr)
        except subprocess.TimeoutExpired:
            subprocess.run([docker, "rm", "--force", "carbonlab-" + run_id], capture_output=True, timeout=15)
            execution.update(exit_code=None, timed_out=True)
        execution["wall_seconds"] = time.perf_counter() - started
        (directory / "execution.json").write_text(json.dumps(execution, indent=2) + "\n")
    assessment = dict(run_id=run_id, date_utc=datetime.now(timezone.utc).isoformat(), request=request,
                      normal_api_refusal=refusal, execution=execution, production_limit_changed=False,
                      registered_as_agent_job=False, baseline_run_id="run-fbfa9be196834d2f")
    if execution["exit_code"] == 0:
        thermo = read_thermo_history(directory, 20)
        if not np.allclose(thermo[:, 1], np.arange(21)*.005, atol=1e-12, rtol=0):
            raise ValueError("5 fs stress-test time conversion is inconsistent")
        metrics = nve_metrics(thermo[:, 1], thermo[:, 5], 5, len(atoms), 300)
        assessment.update(metrics=metrics, completed=True,
                          conservation_passed=metrics["nve_peak_fraction_thermal"] <= MAX_NVE_THERMAL_ENERGY_FRACTION,
                          guard=MAX_NVE_THERMAL_ENERGY_FRACTION,
                          history={k:thermo[:, i].tolist() for k,i in [('step',0),('time_ps',1),('temperature_K',2),('potential_energy_eV',3),('kinetic_energy_eV',4),('total_energy_eV',5)]})
        np.savez_compressed(directory / "stress_thermo.npz", thermo=thermo)
    else:
        assessment.update(completed=False, conservation_passed=False, metrics=None,
                          reason="LAMMPS did not complete; do not interpret as a validated NVE trajectory")
    (directory / "stress_assessment.json").write_text(json.dumps(assessment, indent=2) + "\n")
    print(json.dumps({k:assessment[k] for k in ['run_id','completed','conservation_passed','metrics']}))
    print("STRESS_RESULT=" + str(directory / "stress_assessment.json"))


if __name__ == "__main__":
    main()
