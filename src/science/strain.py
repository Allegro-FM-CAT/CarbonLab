"""Bounded zero-temperature uniaxial series with free lateral/shear stress."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import time

from ase import Atoms
from ase.calculators.lammps import Prism
from ase.io.lammpsdata import write_lammps_data
import numpy as np

from src.contracts import limits
from src.contracts.schemas import CalcType, SimulationSpec
from src.science.potential import load_carbon_potential
from src.science.relax import DISPLACEMENT_STD_A, VACUUM_PADDING_A, _save_snapshot, check_supported
from src.science.structures import EQUILIBRIUM_LATTICE_A, build_graphene_candidate


def _arrays(path: Path) -> dict[str, np.ndarray]:
    with np.load(path, allow_pickle=False) as data:
        return {k: data[k] for k in data.files}


def _stage(spec: SimulationSpec, atoms: Atoms, directory: Path, name: str,
           cell_targets: str, executable: str, deadline: float) -> tuple[dict, dict, int, str]:
    """A fixed LAMMPS template; name/targets come only from this module, never the model."""
    prism = Prism(atoms.cell.array, pbc=atoms.pbc)
    write_lammps_data(directory / f"{name}.data", atoms, specorder=["C"], masses=True,
                      units="metal", atom_style="atomic", prismobj=prism, force_skew=True)
    settings = spec.relax
    assert settings is not None
    commands = f'''units metal
atom_style atomic
boundary p p f
read_data {name}.data
pair_style tersoff
pair_coeff * * BNC.tersoff C
neighbor 0.3 bin
neigh_modify every 1 delay 0 check yes
thermo_style custom step pe fmax fnorm pxx pyy pxy lx ly lz xy
thermo_modify flush yes format float %.16g
thermo 1
run 0
print "$(pe:%.17g) $(pxx:%.17g) $(pyy:%.17g) $(pxy:%.17g)" file {name}_initial.scalars screen no
write_dump all custom {name}_initial.dump id type x y z fx fy fz modify sort id format float %.17g
fix cell all box/relax {cell_targets} couple none vmax 0.001
min_style {settings.minimizer}
min_modify dmax 0.1
minimize 0.0 {settings.force_tolerance_eV_per_A:.17g} {settings.max_iterations} {settings.max_iterations * 20}
unfix cell
run 0
print "$(pe:%.17g) $(pxx:%.17g) $(pyy:%.17g) $(pxy:%.17g) $(step:%.0f)" file {name}.scalars screen no
write_dump all custom {name}.dump id type x y z fx fy fz modify sort id format float %.17g
'''
    (directory / f"{name}.in").write_text(commands)
    remaining = deadline - time.perf_counter()
    if remaining <= 0:
        raise RuntimeError("Strain series exhausted its total worker wall-time budget")
    result = subprocess.run([executable, "-in", f"{name}.in", "-log", f"{name}.log", "-screen", f"{name}.screen"],
                            cwd=directory, capture_output=True, text=True, timeout=remaining)
    if result.returncode:
        raise RuntimeError(f"LAMMPS strain stage {name} failed; inspect {name}.log")
    before = np.loadtxt(directory / f"{name}_initial.scalars", ndmin=1)
    after = np.loadtxt(directory / f"{name}.scalars", ndmin=1)
    if before.shape != (4,) or after.shape != (5,) or not (np.isfinite(before).all() and np.isfinite(after).all()):
        raise ValueError("Invalid structured strain-stage output")
    iterations = int(after[4])
    if not 0 <= iterations <= settings.max_iterations:
        raise ValueError("Strain stage exceeded the approved minimizer iteration limit")
    for suffix, scalars in [("_initial", before), ("", after)]:
        _save_snapshot(directory, name + suffix, prism, float(scalars[0]), scalars[1:4], atoms.arrays["parent_index"])
    version = next((line for line in (directory / f"{name}.screen").read_text().splitlines()
                    if line.startswith("LAMMPS (")), "unknown")
    return _arrays(directory / f"{name}_initial.npz"), _arrays(directory / f"{name}.npz"), iterations, version


def run_strain_series(spec: SimulationSpec, directory: Path) -> dict:
    check_supported(spec)
    if spec.calc_type != CalcType.strain_energy or spec.strain is None:
        raise ValueError("The strain worker requires strain_energy settings")
    deadline = time.perf_counter() + limits.MAX_WALL_SECONDS - 15
    model = load_carbon_potential(spec.potential_id)
    executable = shutil.which("lmp") or shutil.which("lmp_serial")
    if executable is None:
        raise RuntimeError("LAMMPS is missing from the worker")
    shutil.copy2(model.path, directory / "BNC.tersoff")
    atoms = build_graphene_candidate(spec.cell_shape, spec.supercell, spec.defect, spec.divacancy_variant,
                                     EQUILIBRIUM_LATTICE_A, VACUUM_PADDING_A)
    reused = None
    if spec.input_structure_run_id:
        from src.science.reuse import load_reuse
        atoms, reused = load_reuse(spec, directory)
    construction = atoms.info["construction"]
    (directory / "candidate.json").write_text(json.dumps(construction, indent=2) + "\n")
    if reused is None:
        displacements = np.random.default_rng(spec.seed % 2**32).normal(0, DISPLACEMENT_STD_A, (len(atoms), 3))
        atoms.positions += displacements - displacements.mean(axis=0)
        atoms.wrap()
    # x/y/xy targets are independent; the cell height is never a relaxed variable.
    before, reference, reference_iterations, version = _stage(
        spec, atoms, directory, "reference", "x 0.0 y 0.0 xy 0.0", executable, deadline)
    for suffix in ["npz", "extxyz"]:
        shutil.copy2(directory / f"reference_initial.{suffix}", directory / f"initial.{suffix}")
        shutil.copy2(directory / f"reference.{suffix}", directory / f"final.{suffix}")
    shutil.copy2(directory / "reference.log", directory / "log.lammps")
    shutil.copy2(directory / "reference.in", directory / "in.lammps")
    ref_atoms = Atoms(numbers=reference["atomic_numbers"], positions=reference["positions_A"],
                      cell=reference["cell_A"], pbc=[True, True, False])
    ref_atoms.new_array("parent_index", reference["parent_index"].copy())
    axis = 0 if spec.strain.direction == "zigzag" else 1
    strains = np.linspace(-spec.strain.max_strain_fraction, spec.strain.max_strain_fraction, spec.strain.points)
    snapshots, point_iterations = [], []
    for index, strain in enumerate(strains):
        name = f"strain_{index:03d}"
        if abs(strain) < 1e-15:
            snapshot, iterations = reference, 0
            for suffix in ["npz", "extxyz"]:
                shutil.copy2(directory / f"reference.{suffix}", directory / f"{name}.{suffix}")
        else:
            strained = ref_atoms.copy()
            cell = strained.cell.array.copy()
            cell[:, axis] *= 1 + strain
            strained.set_cell(cell, scale_atoms=True)
            targets = "y 0.0 xy 0.0" if axis == 0 else "x 0.0 xy 0.0"
            _, snapshot, iterations, _ = _stage(spec, strained, directory, name, targets, executable, deadline)
        snapshots.append(snapshot)
        point_iterations.append(iterations)
    np.savez(directory / "strain.npz", strains=strains,
             energy_eV=np.array([s["energy_eV"] for s in snapshots]),
             forces_eV_per_A=np.array([s["forces_eV_per_A"] for s in snapshots]),
             positions_A=np.array([s["positions_A"] for s in snapshots]),
             cell_A=np.array([s["cell_A"] for s in snapshots]),
             pressure_bar=np.array([s["pressure_bar"] for s in snapshots]),
             atomic_numbers=reference["atomic_numbers"], parent_index=reference["parent_index"],
             iterations=np.array(point_iterations, dtype=int))
    return dict(format_version="phase4.1", method_version="graphene-strain-v1", cell_policy="full_xy",
                construction=construction, potential_sha256=model.sha256, lammps_version=version,
                iterations=reference_iterations,
                initial_lattice_constant_A=reused.initial_lattice_constant_A if reused else EQUILIBRIUM_LATTICE_A,
                initial_displacement_std_A=0.0 if reused else DISPLACEMENT_STD_A,
                vacuum_padding_A=reused.vacuum_padding_A if reused else VACUUM_PADDING_A,
                reused_structure=reused.model_dump(mode="json") if reused else None,
                strain_series=dict(direction=spec.strain.direction, axial_axis=axis,
                                   reference_iterations=reference_iterations, point_iterations=point_iterations,
                                   lateral_and_shear_relaxed=True,
                                   zero_point_reuses_reference=bool(np.any(np.abs(strains) < 1e-15))))
