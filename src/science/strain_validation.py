"""Validate every strain point and fit only the recorded numerical arrays."""

from pathlib import Path
import zipfile

from ase import Atoms
from ase.neighborlist import neighbor_list
import numpy as np

from src.contracts.schemas import CheckResult, Correction, FailureClass, SimulationSpec, ValidationObservation
from src.science.elastic_fit import (MAX_CUBIC_FRACTION, MAX_STRESS_ENERGY_DIFFERENCE,
    MAX_WINDOW_CURVATURE_CHANGE, MIN_QUADRATIC_R2, fit_energy_curve)
from src.science.validation import MAX_RESIDUAL_STRESS_2D_N_PER_M, load_snapshot, validate_graphene
from src.security.paths import output_file
from src.worker.results import WorkerResult


def load_strain_arrays(directory: Path, spec: SimulationSpec, count: int) -> dict[str, np.ndarray]:
    path = output_file(directory, "strain.npz")
    with zipfile.ZipFile(path) as archive:
        if sum(a.file_size for a in archive.infolist()) > 8_000_000:
            raise ValueError("Strain output exceeds its size limit")
    points = spec.strain.points
    shapes = {"strains": (points,), "energy_eV": (points,), "forces_eV_per_A": (points, count, 3),
              "positions_A": (points, count, 3), "cell_A": (points, 3, 3), "pressure_bar": (points, 3),
              "atomic_numbers": (count,), "parent_index": (count,), "iterations": (points,)}
    with np.load(path, allow_pickle=False) as data:
        if set(data.files) != set(shapes) or len(data.files) != len(shapes):
            raise ValueError("Unexpected strain output fields")
        arrays = {key: data[key] for key in data.files}
    for key, shape in shapes.items():
        value = arrays[key]
        if (value.shape != shape or not np.issubdtype(value.dtype, np.number)
                or np.iscomplexobj(value) or not np.isfinite(value).all()):
            raise ValueError(f"Invalid strain array: {key}")
    expected = np.linspace(-spec.strain.max_strain_fraction, spec.strain.max_strain_fraction, points)
    if not np.allclose(arrays["strains"], expected, atol=1e-15, rtol=0):
        raise ValueError("Strain points differ from the approved request")
    if (not np.issubdtype(arrays["iterations"].dtype, np.integer)
            or np.any(arrays["iterations"] < 0) or np.any(arrays["iterations"] > spec.relax.max_iterations)):
        raise ValueError("Strain stage exceeded the approved iteration limit")
    if not np.all(arrays["atomic_numbers"] == 6) or np.any(np.linalg.det(arrays["cell_A"]) <= 0):
        raise ValueError("Invalid strain elements/cell")
    return arrays


def strain_metrics(spec: SimulationSpec, reference: dict, arrays: dict) -> dict[str, float]:
    axis = 0 if spec.strain.direction == "zigzag" else 1
    lateral = 1 - axis
    ref_cell = reference["cell_A"]
    area = float(np.linalg.norm(np.cross(ref_cell[0], ref_cell[1])))
    result = fit_energy_curve(arrays["strains"], arrays["energy_eV"], area, float(reference["energy_eV"]))
    heights = arrays["cell_A"][:, 2, 2]
    stress = -arrays["pressure_bar"] * heights[:, None] * 1e-5  # bar * angstrom -> N/m
    nominal = stress[:, axis] * arrays["cell_A"][:, lateral, lateral] / ref_cell[lateral, lateral]
    slope = float(np.polyfit(arrays["strains"], nominal, 1)[0])
    result.update(stress_slope_Y_2D_N_per_m=slope,
                  stress_energy_relative_difference=abs(slope - result["Y_2D_N_per_m"]) / max(abs(result["Y_2D_N_per_m"]), 1e-15),
                  series_max_force_eV_per_A=float(np.linalg.norm(arrays["forces_eV_per_A"], axis=2).max()),
                  max_transverse_stress_2D_N_per_m=float(np.abs(stress[:, lateral]).max()),
                  max_shear_stress_2D_N_per_m=float(np.abs(stress[:, 2]).max()),
                  max_axial_strain_error=float(np.max(np.abs(arrays["cell_A"][:, axis, axis] / ref_cell[axis, axis] - 1 - arrays["strains"]))),
                  max_vacuum_change_A=float(np.max(np.abs(heights - ref_cell[2, 2]))),
                  poisson_ratio=float(-np.polyfit(arrays["strains"], arrays["cell_A"][:, lateral, lateral] / ref_cell[lateral, lateral] - 1, 1)[0]))
    return result


def validate_strain(run_id: str, spec: SimulationSpec, directory: Path) -> ValidationObservation:
    base = validate_graphene(run_id, spec, directory)
    if any(c.name == "structured_output" and not c.passed for c in base.checks):
        return base
    checks, corrections = list(base.checks), list(base.allowed_corrections)
    values, units = dict(base.values), dict(base.units)

    def check(name, passed, measured=None, unit=None, tolerance=None, message="", failure=FailureClass.fixable):
        checks.append(CheckResult(name=name, passed=bool(passed), measured=measured, unit=unit,
                                  tolerance=tolerance, message=message, failure_class=None if passed else failure))
    try:
        meta = WorkerResult.model_validate_json(output_file(directory, "result.json").read_text())
        if meta.format_version != "phase4.1" or meta.strain_series is None or meta.construction is None:
            raise ValueError("Strain result requires Phase 4 metadata")
        axis = 0 if spec.strain.direction == "zigzag" else 1
        if (meta.strain_series.direction != spec.strain.direction or meta.strain_series.axial_axis != axis
                or meta.strain_series.reference_iterations != meta.iterations):
            raise ValueError("Strain metadata differs from the requested axes/reference")
        count = len(meta.construction.parent_indices)
        reference = load_snapshot(directory, "final", count)
        arrays = load_strain_arrays(directory, spec, count)
        if (arrays["parent_index"].tolist() != meta.construction.parent_indices
                or arrays["iterations"].tolist() != meta.strain_series.point_iterations):
            raise ValueError("Strain series lost its parent map or stage iteration records")
        zero = np.flatnonzero(np.abs(arrays["strains"]) < 1e-15)
        if bool(len(zero)) != meta.strain_series.zero_point_reuses_reference:
            raise ValueError("Zero-reference reuse record is inconsistent")
        if len(zero) and (not np.isclose(arrays["energy_eV"][zero[0]], reference["energy_eV"], atol=1e-12, rtol=0)
                          or not np.allclose(arrays["cell_A"][zero[0]], reference["cell_A"], atol=1e-10, rtol=0)):
            raise ValueError("Zero-strain output differs from the relaxed reference")
        if len(zero):
            i = zero[0]
            if arrays["iterations"][i] != 0 or any(not np.allclose(arrays[k][i], reference[k], atol=1e-10, rtol=0)
                    for k in ["forces_eV_per_A", "positions_A", "pressure_bar"]):
                raise ValueError("Reused zero-strain arrays differ from the reference")
        metrics = strain_metrics(spec, reference, arrays)
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as error:
        check("strain_structured_output", False, message=str(error), failure=FailureClass.model_limitation)
        return ValidationObservation(run_id=run_id, checks=checks, values=values, units=units,
                                     allowed_corrections=list(dict.fromkeys(corrections)))
    check("strain_structured_output", True, message="Finite approved point arrays, construction map and stage records")
    topology_ok = True
    ref_atoms = Atoms(numbers=reference["atomic_numbers"], positions=reference["positions_A"], cell=reference["cell_A"], pbc=[True, True, False])
    ref_edges = set(zip(*neighbor_list("ij", ref_atoms, 1.85)))
    for positions, cell in zip(arrays["positions_A"], arrays["cell_A"]):
        atoms = Atoms(numbers=arrays["atomic_numbers"], positions=positions, cell=cell, pbc=[True, True, False])
        distance = atoms.get_all_distances(mic=True)
        np.fill_diagonal(distance, np.inf)
        topology_ok &= bool(distance.min() > 0.8 and set(zip(*neighbor_list("ij", atoms, 1.85))) == ref_edges)
    check("strain_topology", topology_ok, message="Neighbor graph unchanged from reference at 1.85 angstrom cutoff")
    check("fixed_axial_strain", metrics["max_axial_strain_error"] <= 1e-8, metrics["max_axial_strain_error"], tolerance=1e-8)
    check("strain_fixed_vacuum", metrics["max_vacuum_change_A"] <= 1e-8, metrics["max_vacuum_change_A"], "angstrom", 1e-8)
    check("strain_max_force", metrics["series_max_force_eV_per_A"] <= spec.relax.force_tolerance_eV_per_A,
          metrics["series_max_force_eV_per_A"], "eV/angstrom", spec.relax.force_tolerance_eV_per_A)
    for key, name in [("max_transverse_stress_2D_N_per_m", "zero_transverse_stress"), ("max_shear_stress_2D_N_per_m", "zero_shear_stress")]:
        check(name, metrics[key] <= MAX_RESIDUAL_STRESS_2D_N_PER_M, metrics[key], "N/m", MAX_RESIDUAL_STRESS_2D_N_PER_M)
    check("positive_curvature", metrics["Y_2D_N_per_m"] > 0, metrics["Y_2D_N_per_m"], "N/m")
    check("strain_fit_quality", metrics["quadratic_R2"] >= MIN_QUADRATIC_R2, metrics["quadratic_R2"], "R2", MIN_QUADRATIC_R2)
    check("small_cubic_term", metrics["cubic_energy_fraction"] <= MAX_CUBIC_FRACTION, metrics["cubic_energy_fraction"], tolerance=MAX_CUBIC_FRACTION)
    check("window_stability", metrics["inner_window_curvature_change"] <= MAX_WINDOW_CURVATURE_CHANGE,
          metrics["inner_window_curvature_change"], tolerance=MAX_WINDOW_CURVATURE_CHANGE)
    check("stress_energy_consistency", metrics["stress_energy_relative_difference"] <= MAX_STRESS_ENERGY_DIFFERENCE,
          metrics["stress_energy_relative_difference"], tolerance=MAX_STRESS_ENERGY_DIFFERENCE)
    if not topology_ok or any(not c.passed for c in checks if c.name in {"strain_fit_quality", "small_cubic_term", "window_stability", "positive_curvature"}):
        corrections.append(Correction.reduce_strain_range)
    if any(not c.passed for c in checks if c.name in {"strain_max_force", "zero_transverse_stress", "zero_shear_stress", "stress_energy_consistency"}):
        corrections.append(Correction.tighten_force_tolerance)
    if not next((c.passed for c in checks if c.name == "residual_in_plane_stress"), False):
        corrections.append(Correction.relax_cell_first)
    values.update(metrics)
    values["E_2D"] = metrics["Y_2D_N_per_m"]  # Compatibility with the existing shared example.
    units.update({key: "dimensionless" for key in metrics})
    units.update({"Y_2D_N_per_m": "N/m", "E_2D": "N/m", "Y_3D_TPa": "TPa", "thickness_m": "m",
                  "reference_area_A2": "angstrom^2", "quadratic_coefficient_eV": "eV", "linear_coefficient_eV": "eV",
                  "offset_eV": "eV", "max_fit_residual_eV": "eV", "max_vacuum_change_A": "angstrom",
                  "series_max_force_eV_per_A": "eV/angstrom", "max_transverse_stress_2D_N_per_m": "N/m",
                  "max_shear_stress_2D_N_per_m": "N/m", "stress_slope_Y_2D_N_per_m": "N/m"})
    isolation_ok = any(c.name == "worker_isolation" and c.passed for c in checks)
    return ValidationObservation(run_id=run_id, checks=checks, values=values, units=units,
                                 allowed_corrections=list(dict.fromkeys(corrections)) if isolation_ok else [])
