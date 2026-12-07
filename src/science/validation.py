"""Measured geometry/convergence checks; text in a log cannot declare success."""

from __future__ import annotations

from pathlib import Path
import zipfile

import numpy as np
from ase import Atoms
from ase.neighborlist import neighbor_list
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from src.contracts import limits
from src.contracts.schemas import (
    CalcType, CheckResult, Correction, FailureClass, SimulationSpec, ValidationObservation,
)
from src.science.potential import load_carbon_potential
from src.science.structures import build_graphene_candidate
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
        if set(data.files) not in (ARRAY_KEYS, ARRAY_KEYS | {"parent_index"}) or len(set(data.files)) != len(data.files):
            raise ValueError("Unexpected fields in numerical output")
        arrays = {key: data[key] for key in data.files}
    expected = {"energy_eV": (), "forces_eV_per_A": (expected_atoms, 3),
                "positions_A": (expected_atoms, 3), "cell_A": (3, 3),
                "atomic_numbers": (expected_atoms,), "pressure_bar": (3,)}
    for key, shape in expected.items():
        if (arrays[key].shape != shape or not np.issubdtype(arrays[key].dtype, np.number)
                or np.iscomplexobj(arrays[key]) or not np.isfinite(arrays[key]).all()):
            raise ValueError(f"Invalid numerical field: {key}")
    if "parent_index" in arrays:
        parents = arrays["parent_index"]
        if (parents.shape != (expected_atoms,) or not np.issubdtype(parents.dtype, np.integer)
                or len(set(parents.tolist())) != expected_atoms):
            raise ValueError("Invalid parent atom map")
    if not np.all(arrays["atomic_numbers"] == 6):
        raise ValueError("Worker output contains unexpected elements")
    if np.linalg.det(arrays["cell_A"]) <= 1e-6 or arrays["cell_A"][2, 2] <= 0:
        raise ValueError("Worker output has an invalid cell")
    return arrays


def validate_graphene(run_id: str, spec: SimulationSpec, directory: Path) -> ValidationObservation:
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
        if spec.relax and meta.iterations > spec.relax.max_iterations:
            raise ValueError("Reference exceeded the approved iteration limit")
        if (meta.format_version == "phase4.1") != (spec.calc_type == CalcType.strain_energy):
            raise ValueError("Result format does not match the calculation type")
        parent_count = limits.ATOMS_PER_CELL[spec.cell_shape] * int(np.prod(spec.supercell))
        removed_count = {"none": 0, "single_vacancy": 1, "divacancy": 2}[spec.defect.value]
        count = parent_count - removed_count
        before = load_snapshot(directory, "initial", count)
        after = load_snapshot(directory, "final", count)
        if meta.format_version in ("phase3.1", "phase4.1"):
            expected_atoms = build_graphene_candidate(spec.cell_shape, spec.supercell, spec.defect,
                                                      spec.divacancy_variant, meta.initial_lattice_constant_A,
                                                      meta.vacuum_padding_A)
            expected_method = "graphene-strain-v1" if spec.calc_type == CalcType.strain_energy else "graphene-vacancies-v1"
            if (meta.construction is None or meta.method_version != expected_method
                    or meta.construction.model_dump(mode="json") != expected_atoms.info["construction"]):
                raise ValueError("Candidate metadata does not match the requested vacancy construction")
            for snapshot in (before, after):
                if ("parent_index" not in snapshot or snapshot["parent_index"].tolist() != meta.construction.parent_indices):
                    raise ValueError("Numerical outputs do not preserve the parent atom map")
            if spec.input_structure_run_id:
                from src.science.reuse import load_reuse
                reused, manifest = load_reuse(spec, directory)
                if (meta.reused_structure != manifest or meta.initial_displacement_std_A != 0
                        or meta.initial_lattice_constant_A != manifest.initial_lattice_constant_A
                        or meta.vacuum_padding_A != manifest.vacuum_padding_A):
                    raise ValueError("Reused input provenance differs from worker metadata")
                if (not np.allclose(before["cell_A"], reused.cell.array, atol=1e-8, rtol=0)
                        or not np.allclose(before["positions_A"], reused.positions, atol=1e-8, rtol=0)):
                    raise ValueError("Initial geometry differs from the approved saved structure")
            else:
                if meta.reused_structure is not None:
                    raise ValueError("An unrequested saved structure was used")
                if not np.allclose(before["cell_A"], expected_atoms.cell.array, atol=1e-8, rtol=0):
                    raise ValueError("Initial cell differs from the recorded construction")
            expected_policy = "fixed_pristine_lattice"
            if spec.relax and spec.relax.relax_cell:
                expected_policy = "isotropic_xy" if not removed_count else "full_xy"
            if spec.calc_type == CalcType.strain_energy:
                expected_policy = "full_xy"
            if meta.cell_policy != expected_policy:
                raise ValueError("Worker cell policy differs from the requested boundary condition")
        elif removed_count or spec.calc_type == CalcType.strain_energy or spec.input_structure_run_id:
            raise ValueError("Legacy pristine metadata cannot validate vacancy/strain results")
    except (ValueError, OSError, zipfile.BadZipFile, KeyError) as error:
        check("structured_output", False, failure=FailureClass.model_limitation, message=str(error))
        return ValidationObservation(run_id=run_id, checks=checks)

    isolation = meta.isolation
    isolated = isolation.is_restricted()
    check("worker_isolation", isolated, failure=FailureClass.model_limitation,
          message="Non-root, read-only root, no network/capabilities, no-new-privileges, CPU/memory limits")
    check("structured_output", True, message="Typed metadata and finite arrays match the approved spec/model")
    initial_energy, final_energy = float(before["energy_eV"]), float(after["energy_eV"])
    initial_force = float(np.linalg.norm(before["forces_eV_per_A"], axis=1).max())
    force = float(np.linalg.norm(after["forces_eV_per_A"], axis=1).max())
    atoms = Atoms(numbers=after["atomic_numbers"], positions=after["positions_A"],
                  cell=after["cell_A"], pbc=[True, True, False])
    distances = atoms.get_all_distances(mic=True)
    np.fill_diagonal(distances, np.inf)
    minimum_distance = float(distances.min())
    ii, jj = neighbor_list("ij", atoms, 1.85)
    coordination = np.bincount(ii, minlength=count)
    components = connected_components(coo_matrix((np.ones(len(ii)), (ii, jj)), shape=(count, count)).tocsr(),
                                      directed=False, return_labels=False)
    coordination_ok = np.all(coordination == 3) if not removed_count else np.all((coordination >= 2) & (coordination <= 3))
    check("pristine_geometry" if not removed_count else "vacancy_geometry",
          minimum_distance > 0.8 and coordination_ok and components == 1,
          failure=FailureClass.model_limitation, measured=minimum_distance, unit="angstrom",
          message=f"Connected sheet; coordination histogram {np.bincount(coordination).tolist()}; ring labels not assigned")
    vacuum_height = float(after["cell_A"][2, 2])
    check("fixed_vacuum", abs(vacuum_height - before["cell_A"][2, 2]) < 1e-8,
          measured=vacuum_height, unit="angstrom")
    if not (spec.relax and spec.relax.relax_cell):
        check("fixed_cell", np.allclose(after["cell_A"], before["cell_A"], atol=1e-8, rtol=0),
              failure=FailureClass.model_limitation, message="Atomic relaxation at fixed pristine lattice")
    stress_2d = float(np.abs(after["pressure_bar"]).max() * vacuum_height * 1e-5)
    if spec.calc_type in (CalcType.relax, CalcType.strain_energy):
        assert spec.relax is not None
        check("max_force", force <= spec.relax.force_tolerance_eV_per_A, measured=force,
              unit="eV/angstrom", tolerance=spec.relax.force_tolerance_eV_per_A,
              message=f"Initial max force {initial_force:.6g} eV/angstrom; "
                      f"{meta.iterations}/{spec.relax.max_iterations} requested iterations used; "
                      f"hard limit {limits.MAX_RELAX_ITERATIONS}")
        check("energy_nonincreasing", final_energy <= initial_energy + 1e-6,
              measured=final_energy - initial_energy, unit="eV", tolerance=1e-6)
        if force > spec.relax.force_tolerance_eV_per_A:
            # Some minimizers stop before maxiter even while the endpoint improves.
            # A larger budget is a bounded retry, not proof that the run converged.
            # Use checked arrays only; a log's stop/success text cannot authorize it.
            exhausted = meta.iterations >= spec.relax.max_iterations
            improving = meta.iterations > 0 and force < initial_force
            retry_safe = all(c.passed for c in checks if c.name != "max_force")
            if (spec.relax.max_iterations < limits.MAX_RELAX_ITERATIONS
                    and (exhausted or improving) and retry_safe):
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
              "initial_energy_eV": initial_energy, "initial_max_force_eV_per_A": initial_force,
              "max_force_eV_per_A": force, "atom_count": float(count),
              "parent_atom_count": float(parent_count), "removed_atom_count": float(removed_count),
              "two_coordinate_atoms": float(np.sum(coordination == 2)),
              "three_coordinate_atoms": float(np.sum(coordination == 3)),
              "connected_components": float(components),
              "residual_stress_2D_N_per_m": stress_2d, "iterations": float(meta.iterations)}
    return ValidationObservation(run_id=run_id, checks=checks, values=values,
                                 units={"energy_eV": "eV", "energy_eV_per_atom": "eV/atom",
                                        "lattice_constant_A": "angstrom", "in_plane_area_A2": "angstrom^2",
                                        "max_force_eV_per_A": "eV/angstrom", "atom_count": "count",
                                        "initial_energy_eV": "eV", "initial_max_force_eV_per_A": "eV/angstrom",
                                        "parent_atom_count": "count", "removed_atom_count": "count",
                                        "two_coordinate_atoms": "count", "three_coordinate_atoms": "count",
                                        "connected_components": "count",
                                        "residual_stress_2D_N_per_m": "N/m", "iterations": "count"},
                                 allowed_corrections=list(dict.fromkeys(corrections)) if isolated else [])


# Compatibility for the original Phase 2 development tests/callers.
validate_pristine = validate_graphene
