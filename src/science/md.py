"""Bounded, fixed-cell LAMMPS NVT startup followed by unthermostatted NVE."""

from pathlib import Path
import json
import shutil
import subprocess

from ase.calculators.lammps import Prism
from ase.calculators.lammps.unitconvert import convert
from ase.io import iread, write
from ase.io.lammpsdata import write_lammps_data
import numpy as np

from src.contracts import limits
from src.science.potential import load_carbon_potential
from src.science.relax import check_supported
from src.science.reuse import load_reuse

THERMOSTAT_DAMPING_PS = .025  # Fixed physical time across timestep-refinement runs.
TRAJECTORY_STRIDE = 10
METAL_BOLTZMANN_EV_PER_K = 8.617343e-5
METAL_MVV2E = 1.0364269e-4
# Constants from the pinned backend, not guessed from another unit system:
# https://github.com/lammps/lammps/blob/stable_29Sep2021_update2/src/update.cpp#L163


def trajectory_steps(spec):
    total = spec.md.thermostat_steps + spec.md.nve_steps
    return sorted(set(range(0, total + 1, TRAJECTORY_STRIDE)) | {0, spec.md.thermostat_steps, total})


def write_md_data(atoms, path):
    prism = Prism(atoms.cell.array, pbc=atoms.pbc)
    # ASE's automatic skew tolerance can drop a small but real relaxed defect tilt.
    write_lammps_data(path, atoms, specorder=["C"], masses=True, units="metal",
                      atom_style="atomic", prismobj=prism, force_skew=True)
    return prism


def read_thermo_history(directory, total):
    initial = np.loadtxt(directory / "md_initial.thermo", ndmin=2)
    series = np.loadtxt(directory / "md.thermo", ndmin=2)
    if initial.shape != (1, 9) or series.ndim != 2 or series.shape[1] != 9:
        raise ValueError("Unexpected MD history columns")
    # fix ave/time can sample step zero when the run starts. Accept that one duplicate
    # only when it agrees with the explicit run-0 record; never discard real steps.
    if series[0, 0] == 0:
        if not np.allclose(series[0], initial[0], atol=1e-9, rtol=1e-12):
            raise ValueError("MD initial records disagree")
        thermo = series
    else:
        thermo = np.vstack([initial, series])
    if thermo.shape != (total + 1, 9) or not np.isfinite(thermo).all() or not np.array_equal(thermo[:, 0], np.arange(total + 1)):
        raise ValueError("MD did not return the exact approved finite step history")
    return thermo


def run_md(spec, directory: Path):
    check_supported(spec)
    settings = spec.md
    if spec.calc_type.value != "md" or settings is None:
        raise ValueError("The MD worker requires an MD spec")
    atoms, reused = load_reuse(spec, directory)
    model = load_carbon_potential(spec.potential_id)
    executable = shutil.which("lmp") or shutil.which("lmp_serial")
    if executable is None:
        raise RuntimeError("LAMMPS is missing from the worker")
    construction = atoms.info["construction"]
    (directory / "candidate.json").write_text(json.dumps(construction, indent=2) + "\n")
    prism = write_md_data(atoms, directory / "atoms.data")
    shutil.copy2(model.path, directory / "BNC.tersoff")
    velocity_seed = 1 + spec.seed % 900_000_000
    timestep_ps = settings.timestep_fs / 1000.
    # Fixed trusted templates based on LAMMPS velocity / fix nvt / fix nve / fix ave/time
    # documentation: https://docs.lammps.org/velocity.html
    # https://docs.lammps.org/fix_nh.html https://docs.lammps.org/fix_nve.html
    # https://docs.lammps.org/fix_ave_time.html
    commands = f'''units metal
atom_style atomic
boundary p p f
read_data atoms.data
pair_style tersoff
pair_coeff * * BNC.tersoff C
neighbor 0.3 bin
neigh_modify every 1 delay 0 check yes
timestep {timestep_ps:.17g}
velocity all create {settings.temperature_K:.17g} {velocity_seed} mom yes rot no dist gaussian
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
'''
    if settings.thermostat_steps:
        commands += (f"fix startup all nvt temp {settings.temperature_K:.17g} {settings.temperature_K:.17g} {THERMOSTAT_DAMPING_PS:.17g}\n"
                     f"run {settings.thermostat_steps}\nunfix startup\n")
    commands += f"fix production all nve\nrun {settings.nve_steps}\nunfix production\nunfix record\n"
    # No momentum removal, rescaling, barostat or other force/velocity modification in NVE.
    (directory / "in.lammps").write_text(commands)
    process = subprocess.run([executable, "-in", "in.lammps", "-log", "log.lammps", "-screen", "screen.txt"],
                             cwd=directory, capture_output=True, text=True, timeout=limits.MAX_WALL_SECONDS - 15)
    if process.returncode:
        raise RuntimeError("LAMMPS MD failed; inspect log.lammps")
    total = settings.thermostat_steps + settings.nve_steps
    thermo = read_thermo_history(directory, total)
    wanted = trajectory_steps(spec)
    frames = {}
    dump = directory / "md.dump"
    if dump.stat().st_size > 64_000_000:
        raise ValueError("MD trajectory text exceeds its bounded size")
    for frame in iread(dump, index=":", format="lammps-dump-text", specorder=["C"], prismobj=prism):
        step = int(frame.info["timestep"])
        if step in wanted:
            frame.new_array("parent_index", atoms.arrays["parent_index"].copy())
            frames[step] = frame
    if sorted(frames) != wanted:
        raise ValueError("MD trajectory does not cover its bounded sample steps")
    ordered = [frames[s] for s in wanted]
    positions = np.array([f.positions for f in ordered])
    velocities = np.array([convert(f.get_velocities(), "velocity", "ASE", "metal") for f in ordered])
    forces = np.array([f.get_forces() for f in ordered])
    cells = np.array([f.cell.array for f in ordered])
    np.savez_compressed(directory / "md.npz", step=thermo[:, 0].astype(int), time_ps=thermo[:, 1],
                        temperature_K=thermo[:, 2], potential_energy_eV=thermo[:, 3],
                        kinetic_energy_eV=thermo[:, 4], total_energy_eV=thermo[:, 5],
                        pressure_bar=thermo[:, 6:9], trajectory_step=np.array(wanted, dtype=int),
                        positions_A=positions, velocities_A_per_ps=velocities, forces_eV_per_A=forces,
                        cell_A=cells, atomic_numbers=atoms.numbers, parent_index=atoms.arrays["parent_index"])
    for name, index in [("initial", 0), ("final", -1)]:
        row = thermo[wanted[index]]
        np.savez(directory / f"{name}.npz", energy_eV=np.array(row[3]), forces_eV_per_A=forces[index],
                 positions_A=positions[index], cell_A=cells[index], atomic_numbers=atoms.numbers,
                 pressure_bar=row[6:9], parent_index=atoms.arrays["parent_index"])
        write(directory / f"{name}.extxyz", ordered[index])
    write(directory / "trajectory.extxyz", ordered)
    version = next((line for line in (directory / "screen.txt").read_text().splitlines()
                    if line.startswith("LAMMPS (")), "unknown")
    return dict(format_version="md1.0", method_version="graphene-md-v1", cell_policy="fixed_saved_cell",
                construction=construction, reused_structure=reused.model_dump(mode="json"),
                potential_sha256=model.sha256, lammps_version=version, iterations=0,
                initial_lattice_constant_A=reused.initial_lattice_constant_A,
                initial_displacement_std_A=0., vacuum_padding_A=reused.vacuum_padding_A,
                md_series=dict(timestep_fs=settings.timestep_fs, velocity_seed=velocity_seed,
                               thermostat="nvt" if settings.thermostat_steps else "none",
                               thermostat_steps=settings.thermostat_steps, nve_steps=settings.nve_steps,
                               thermostat_damping_ps=THERMOSTAT_DAMPING_PS, degrees_of_freedom=3 * len(atoms) - 3,
                               carbon_mass_amu=float(atoms.get_masses()[0])))
