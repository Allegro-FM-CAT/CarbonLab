"""Trusted fixed-template LAMMPS energy/relaxation of graphene vacancy candidates."""

from __future__ import annotations

from pathlib import Path
import json
import shutil
import subprocess

import numpy as np
from ase.calculators.lammps import Prism
from ase.calculators.singlepoint import SinglePointCalculator
from ase.io import read, write
from ase.io.lammpsdata import write_lammps_data

from src.contracts import limits
from src.contracts.schemas import CalcType, Defect, RULES_VERSION, SimulationSpec
from src.science.potential import load_carbon_potential
from src.science.structures import EQUILIBRIUM_LATTICE_A, build_graphene_candidate

VACUUM_PADDING_A = 10.0
DISPLACEMENT_STD_A = 0.02


def check_supported(spec: SimulationSpec) -> None:
    if spec.rules_version != RULES_VERSION:
        raise ValueError("Unsupported scientific rules version")
    if spec.calc_type not in (CalcType.energy, CalcType.relax, CalcType.strain_energy, CalcType.md):
        raise ValueError("Unsupported calculation type")
    if spec.defect != Defect.none:
        count = limits.ATOMS_PER_CELL[spec.cell_shape] * int(np.prod(spec.supercell))
        if count < 32 or min(spec.supercell) < 3:
            raise ValueError("Vacancy candidates need at least 32 parent atoms and three repeats per direction")
        if spec.defect == Defect.divacancy and spec.divacancy_variant not in (0, 1):
            raise ValueError("Implemented divacancy candidates are variants 0 and 1")
    if spec.input_structure_run_id is not None:
        from src.security.paths import RUN_ID
        if not RUN_ID.fullmatch(spec.input_structure_run_id):
            raise ValueError("Reuse requires a generated worker run ID, never a path")
    if (spec.md is not None and spec.calc_type != CalcType.md) or (spec.strain is not None and spec.calc_type != CalcType.strain_energy):
        raise ValueError("MD/strain settings must match the calculation type")
    if spec.calc_type == CalcType.md:
        if spec.md is None or spec.input_structure_run_id is None or spec.relax is not None:
            raise ValueError("Short MD requires MD settings and a checked saved relaxation; no new relaxation settings")
        return
    if spec.calc_type == CalcType.strain_energy:
        if spec.cell_shape != "rectangular" or not spec.relax or not spec.relax.relax_cell:
            raise ValueError("Young's modulus requires a rectangular parent and relaxed reference/lateral stress")
    if spec.calc_type == CalcType.energy and spec.relax is not None:
        raise ValueError("Use calc_type=relax to request relaxation")
    if spec.relax and spec.relax.relax_cell and spec.relax.minimizer == "fire":
        raise ValueError("LAMMPS FIRE does not support box relaxation; use cg or sd")


def _save_snapshot(directory: Path, name: str, prism: Prism, energy: float, pressure: np.ndarray,
                   parent_indices: np.ndarray) -> None:
    atoms = read(directory / f"{name}.dump", format="lammps-dump-text", specorder=["C"], prismobj=prism)
    forces = atoms.get_forces()
    atoms.new_array("parent_index", parent_indices.copy())
    atoms.calc = SinglePointCalculator(atoms, energy=energy, forces=forces)
    np.savez(directory / f"{name}.npz", energy_eV=np.array(energy), forces_eV_per_A=forces,
             positions_A=atoms.positions, cell_A=atoms.cell.array, atomic_numbers=atoms.numbers,
             pressure_bar=pressure, parent_index=parent_indices)
    write(directory / f"{name}.extxyz", atoms)


def run_graphene(spec: SimulationSpec, directory: Path) -> dict:
    """Called by the restricted worker; not an LLM-accessible host-execution API."""
    check_supported(spec)
    if spec.calc_type in (CalcType.strain_energy, CalcType.md):
        raise ValueError("Strain energy and MD use their dedicated bounded workers")
    potential = load_carbon_potential(spec.potential_id)
    executable = shutil.which("lmp") or shutil.which("lmp_serial")
    if executable is None:
        raise RuntimeError("LAMMPS is missing from the worker")
    variable_cell = bool(spec.relax and spec.relax.relax_cell)
    lattice = 2.46 if variable_cell else EQUILIBRIUM_LATTICE_A
    atoms = build_graphene_candidate(spec.cell_shape, spec.supercell, spec.defect,
                                     spec.divacancy_variant, lattice, VACUUM_PADDING_A)
    reused = None
    if spec.input_structure_run_id:
        from src.science.reuse import load_reuse
        atoms, reused = load_reuse(spec, directory)
        lattice = reused.initial_lattice_constant_A
    construction = atoms.info["construction"]
    (directory / "candidate.json").write_text(json.dumps(construction, indent=2) + "\n")
    cell_policy = "fixed_pristine_lattice"
    if variable_cell:
        cell_policy = "isotropic_xy" if spec.defect == Defect.none else "full_xy"
    if spec.calc_type == CalcType.relax and reused is None:
        rng = np.random.default_rng(spec.seed % 2**32)
        displacements = rng.normal(0.0, DISPLACEMENT_STD_A, (len(atoms), 3))
        atoms.positions += displacements - displacements.mean(axis=0)
        atoms.wrap()
    prism = Prism(atoms.cell.array, pbc=atoms.pbc)
    write_lammps_data(directory / "atoms.data", atoms, specorder=["C"], masses=True,
                      units="metal", atom_style="atomic", prismobj=prism, force_skew=cell_policy == "full_xy")
    shutil.copy2(potential.path, directory / "BNC.tersoff")
    commands = ['''units metal
atom_style atomic
boundary p p f
read_data atoms.data
pair_style tersoff
pair_coeff * * BNC.tersoff C
neighbor 0.3 bin
neigh_modify every 1 delay 0 check yes
thermo_style custom step pe fmax fnorm pxx pyy pxy lx ly lz
thermo_modify flush yes format float %.16g
thermo 1
run 0
print "$(pe:%.17g) $(pxx:%.17g) $(pyy:%.17g) $(pxy:%.17g)" file initial.scalars screen no
write_dump all custom initial.dump id type x y z fx fy fz modify sort id format float %.17g
''']
    if spec.calc_type == CalcType.relax:
        settings = spec.relax
        assert settings is not None
        if settings.relax_cell:
            # Full xy stress relaxation for an anisotropic defect; z and vacuum remain fixed.
            # Syntax: https://docs.lammps.org/fix_box_relax.html
            keywords = "x 0.0 y 0.0 couple xy" if cell_policy == "isotropic_xy" else "x 0.0 y 0.0 xy 0.0 couple none"
            commands.append(f"fix cell all box/relax {keywords} vmax 0.001\n")
        commands.append(f"min_style {settings.minimizer}\nmin_modify dmax 0.1\n")
        commands.append(f"minimize 0.0 {settings.force_tolerance_eV_per_A:.17g} "
                        f"{settings.max_iterations} {settings.max_iterations * 20}\n")
        if settings.relax_cell:
            commands.append("unfix cell\n")
    commands.append('''run 0
print "$(pe:%.17g) $(pxx:%.17g) $(pyy:%.17g) $(pxy:%.17g) $(step:%.0f)" file final.scalars screen no
write_dump all custom final.dump id type x y z fx fy fz modify sort id format float %.17g
''')
    (directory / "in.lammps").write_text("".join(commands))
    process = subprocess.run(
        [executable, "-in", "in.lammps", "-log", "log.lammps", "-screen", "screen.txt"],
        cwd=directory, capture_output=True, text=True, timeout=limits.MAX_WALL_SECONDS - 15,
    )
    if process.returncode:
        raise RuntimeError("LAMMPS execution failed; inspect the run's log.lammps")
    before = np.loadtxt(directory / "initial.scalars", ndmin=1)
    after = np.loadtxt(directory / "final.scalars", ndmin=1)
    if before.shape != (4,) or after.shape != (5,) or not (np.isfinite(before).all() and np.isfinite(after).all()):
        raise ValueError("Missing or non-finite structured LAMMPS output")
    _save_snapshot(directory, "initial", prism, float(before[0]), before[1:4], atoms.arrays["parent_index"])
    _save_snapshot(directory, "final", prism, float(after[0]), after[1:4], atoms.arrays["parent_index"])
    iterations = int(after[4])
    if spec.relax and iterations > spec.relax.max_iterations:
        raise ValueError("LAMMPS exceeded the approved iteration limit")
    version = next((s.strip() for s in (directory / "screen.txt").read_text().splitlines()
                    if s.startswith("LAMMPS (")), "unknown")
    return {"format_version": "phase3.1", "method_version": "graphene-vacancies-v1",
            "construction": construction, "cell_policy": cell_policy,
            "potential_sha256": potential.sha256, "lammps_version": version,
            "iterations": iterations, "initial_lattice_constant_A": lattice,
            "initial_displacement_std_A": DISPLACEMENT_STD_A if spec.calc_type == CalcType.relax and reused is None else 0.0,
            "vacuum_padding_A": reused.vacuum_padding_A if reused else VACUUM_PADDING_A,
            "reused_structure": reused.model_dump(mode="json") if reused else None}
