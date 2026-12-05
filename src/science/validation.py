"""Phase 2 checks read typed metadata and numerical arrays, never log assertions."""

from __future__ import annotations

from pathlib import Path
import zipfile

import numpy as np
from ase import Atoms
from ase.neighborlist import neighbor_list

from src.contracts import limits
from src.contracts.schemas import (
    CalcType, CheckResult, Correction, FailureClass, SimulationSpec, ValidationObservation,
)
from src.science.potential import load_carbon_potential
from src.security.paths import output_file
from src.worker.results import WorkerResult

MAX_RESIDUAL_STRESS_2D_N_PER_M = 0.05  # Pilot setting, to review/freeze before evaluation.
ARRAY_KEYS = {"energy_eV", "forces_eV_per_A", "positions_A", "cell_A", "atomic_numbers", "pressure_bar"}


def load_snapshot(directory: Path, name: str, expected_atoms: int) -> dict[str, np.ndarray]:
    path = output_file(directory, f"{name}.npz")
    with zipfile.ZipFile(path) as archive:
        if sum(item.file_size for item in archive.infolist()) > 8_000_000:
            raise ValueError("Numerical output exceeds its size limit")
    with np.load(path, allow_pickle=False) as data:
        if set(data.files) != ARRAY_KEYS:
            raise ValueError("Unexpected fields in numerical output")
        arrays = {key: data[key] for key in data.files}
    expected = {"energy_eV": (), "forces_eV_per_A": (expected_atoms, 3),
                "positions_A": (expected_atoms, 3), "cell_A": (3, 3),
                "atomic_numbers": (expected_atoms,), "pressure_bar": (3,)}
    for key, shape in expected.items():
        if arrays[key].shape != shape or not np.isfinite(arrays[key]).all():
            raise ValueError(f"Invalid numerical field: {key}")
    if not np.all(arrays["atomic_numbers"] == 6):
        raise ValueError("Worker output contains unexpected elements")
    if np.linalg.det(arrays["cell_A"]) <= 1e-6 or arrays["cell_A"][2, 2] <= 0:
        raise ValueError("Worker output has an invalid cell")
    return arrays


def validate_pristine(run_id: str, spec: SimulationSpec, directory: Path) -> ValidationObservation:
    checks = []
    corrections = []

    def check(name, passed, *, measured=None, unit=None, tolerance=None,
              failure=FailureClass.fixable, message=""):
        checks.append(CheckResult(name=name, passed=bool(passed), measured=measured, unit=unit,
                                  tolerance=tolerance, failure_class=None if passed else failure,
                                  message=message))

    try:
        meta_path = output_file(directory, "result.json")
        if meta_path.stat().st_size > 65536:
            raise ValueError("Worker metadata exceeds its size limit")
        meta = WorkerResult.model_validate_json(meta_path.read_text())
        if meta.spec.model_dump(mode="json") != spec.model_dump(mode="json"):
            raise ValueError("Worker result does not match the approved calculation")
        if meta.potential_sha256 != load_carbon_potential(spec.potential_id).sha256:
            raise ValueError("Worker used a different potential file")
        count = limits.ATOMS_PER_CELL[spec.cell_shape] * int(np.prod(spec.supercell))
        before = load_snapshot(directory, "initial", count)
        after = load_snapshot(directory, "final", count)
    except (ValueError, OSError, zipfile.BadZipFile, KeyError) as error:
        check("structured_output", False, failure=FailureClass.model_limitation, message=str(error))
        return ValidationObservation(run_id=run_id, checks=checks)

    isolation = meta.isolation
    isolated = isolation.is_restricted()
    check("worker_isolation", isolated, failure=FailureClass.model_limitation,
          message="Non-root, read-only root, no network/capabilities, no-new-privileges, CPU/memory limits")
    check("structured_output", True, message="Typed metadata and finite arrays match the approved spec/model")
    initial_energy, final_energy = float(before["energy_eV"]), float(after["energy_eV"])
    force = float(np.linalg.norm(after["forces_eV_per_A"], axis=1).max())
    atoms = Atoms(numbers=after["atomic_numbers"], positions=after["positions_A"],
                  cell=after["cell_A"], pbc=[True, True, False])
    distances = atoms.get_all_distances(mic=True)
    np.fill_diagonal(distances, np.inf)
    minimum_distance = float(distances.min())
    coordination = np.bincount(neighbor_list("i", atoms, 1.85), minlength=count)
    check("pristine_geometry", minimum_distance > 0.8 and np.all(coordination == 3),
          measured=minimum_distance, unit="angstrom", message="Separated atoms with three carbon neighbors")
    vacuum_height = float(after["cell_A"][2, 2])
    check("fixed_vacuum", abs(vacuum_height - before["cell_A"][2, 2]) < 1e-8,
          measured=vacuum_height, unit="angstrom")
    stress_2d = float(np.abs(after["pressure_bar"]).max() * vacuum_height * 1e-5)
    if spec.calc_type == CalcType.relax:
        assert spec.relax is not None
        check("max_force", force <= spec.relax.force_tolerance_eV_per_A, measured=force,
              unit="eV/angstrom", tolerance=spec.relax.force_tolerance_eV_per_A)
        check("energy_nonincreasing", final_energy <= initial_energy + 1e-6,
              measured=final_energy - initial_energy, unit="eV", tolerance=1e-6)
        if force > spec.relax.force_tolerance_eV_per_A:
            if meta.iterations >= spec.relax.max_iterations and spec.relax.max_iterations < limits.MAX_RELAX_ITERATIONS:
                corrections.append(Correction.increase_iterations)
            corrections.append(Correction.change_minimizer)
        if spec.relax.relax_cell:
            passed = stress_2d <= MAX_RESIDUAL_STRESS_2D_N_PER_M
            check("residual_in_plane_stress", passed, measured=stress_2d, unit="N/m",
                  tolerance=MAX_RESIDUAL_STRESS_2D_N_PER_M)
            if not passed:
                corrections.append(Correction.tighten_force_tolerance)
    values = {"energy_eV": final_energy, "energy_eV_per_atom": final_energy / count,
              "lattice_constant_A": float(np.linalg.norm(after["cell_A"][0]) / spec.supercell[0]),
              "in_plane_area_A2": float(np.linalg.norm(np.cross(after["cell_A"][0], after["cell_A"][1]))),
              "initial_energy_eV": initial_energy, "initial_max_force_eV_per_A": float(
                  np.linalg.norm(before["forces_eV_per_A"], axis=1).max()),
              "max_force_eV_per_A": force, "atom_count": float(count),
              "residual_stress_2D_N_per_m": stress_2d, "iterations": float(meta.iterations)}
    return ValidationObservation(run_id=run_id, checks=checks, values=values,
                                 units={"energy_eV": "eV", "energy_eV_per_atom": "eV/atom",
                                        "lattice_constant_A": "angstrom", "in_plane_area_A2": "angstrom^2",
                                        "max_force_eV_per_A": "eV/angstrom", "atom_count": "count",
                                        "initial_energy_eV": "eV", "initial_max_force_eV_per_A": "eV/angstrom",
                                        "residual_stress_2D_N_per_m": "N/m", "iterations": "count"},
                                 allowed_corrections=list(dict.fromkeys(corrections)) if isolated else [])
