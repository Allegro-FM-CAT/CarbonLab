"""Measured short-MD checks. Thermal forces and changing potential energy are expected."""

from pathlib import Path
import zipfile

from ase import Atoms
import numpy as np

from src.contracts import limits
from src.contracts.schemas import CheckResult, Correction, FailureClass, ValidationObservation
from src.science.md import THERMOSTAT_DAMPING_PS, trajectory_steps
from src.science.md_metrics import MAX_NVE_THERMAL_ENERGY_FRACTION, nve_metrics
from src.science.potential import load_carbon_potential
from src.science.relax import check_supported
from src.science.reuse import load_reuse
from src.science.validation import load_snapshot
from src.security.paths import output_file
from src.worker.results import WorkerResult


def load_md_arrays(directory, spec, atom_count):
    path = output_file(directory, "md.npz")
    if path.stat().st_size > 8_000_000:
        raise ValueError("MD numerical file exceeds its size limit")
    with zipfile.ZipFile(path) as archive:
        if sum(x.file_size for x in archive.infolist()) > 8_000_000:
            raise ValueError("MD uncompressed arrays exceed their size limit")
    count = spec.md.thermostat_steps + spec.md.nve_steps + 1
    samples = len(trajectory_steps(spec))
    shapes = {"step": (count,), "time_ps": (count,), "temperature_K": (count,),
              "potential_energy_eV": (count,), "kinetic_energy_eV": (count,), "total_energy_eV": (count,),
              "pressure_bar": (count, 3), "trajectory_step": (samples,),
              "positions_A": (samples, atom_count, 3), "velocities_A_per_ps": (samples, atom_count, 3),
              "forces_eV_per_A": (samples, atom_count, 3), "cell_A": (samples, 3, 3),
              "atomic_numbers": (atom_count,), "parent_index": (atom_count,)}
    with np.load(path, allow_pickle=False) as data:
        if set(data.files) != set(shapes) or len(data.files) != len(shapes):
            raise ValueError("Unexpected MD numerical fields")
        arrays = {k: data[k] for k in data.files}
    for key, shape in shapes.items():
        arr = arrays[key]
        if (arr.shape != shape or not np.issubdtype(arr.dtype, np.number) or np.iscomplexobj(arr)
                or not np.isfinite(arr).all()):
            raise ValueError(f"Invalid MD field: {key}")
    for key in ["step", "trajectory_step", "parent_index", "atomic_numbers"]:
        if not np.issubdtype(arrays[key].dtype, np.integer):
            raise ValueError(f"MD index/element field must be integer: {key}")
    if not np.all(arrays["atomic_numbers"] == 6):
        raise ValueError("MD contains unexpected elements")
    return arrays


def validate_md(run_id, spec, directory: Path):
    checks = []
    def check(name, passed, *, measured=None, tolerance=None, unit=None, message="", fixable=False):
        checks.append(CheckResult(name=name, passed=bool(passed), measured=measured, tolerance=tolerance,
                                  unit=unit, message=message, failure_class=None if passed else
                                  FailureClass.fixable if fixable else FailureClass.model_limitation))
    try:
        check_supported(spec)
        path = output_file(directory, "result.json")
        if path.stat().st_size > 65536:
            raise ValueError("MD metadata exceeds its size limit")
        meta = WorkerResult.model_validate_json(path.read_bytes())
        source_atoms, manifest = load_reuse(spec, directory)
        count = len(source_atoms)
        if (meta.spec != spec or meta.format_version != "md1.0" or meta.method_version != "graphene-md-v1"
                or meta.cell_policy != "fixed_saved_cell" or meta.md_series is None
                or meta.reused_structure != manifest or meta.potential_sha256 != load_carbon_potential(spec.potential_id).sha256
                or meta.construction != manifest.construction or meta.iterations != 0
                or meta.initial_displacement_std_A != 0
                or meta.initial_lattice_constant_A != manifest.initial_lattice_constant_A
                or meta.vacuum_padding_A != manifest.vacuum_padding_A):
            raise ValueError("MD metadata differs from the approved request/model/source")
        md = meta.md_series
        if (md.timestep_fs != spec.md.timestep_fs or md.thermostat_steps != spec.md.thermostat_steps
                or md.nve_steps != spec.md.nve_steps or md.velocity_seed != 1 + spec.seed % 900_000_000
                or md.degrees_of_freedom != 3 * count - 3 or md.thermostat_damping_ps != THERMOSTAT_DAMPING_PS
                or md.thermostat != ("nvt" if spec.md.thermostat_steps else "none")
                or abs(md.carbon_mass_amu - source_atoms.get_masses()[0]) > 1e-8):
            raise ValueError("MD integration settings differ from the approved method")
        arrays = load_md_arrays(directory, spec, count)
        before, after = load_snapshot(directory, "initial", count), load_snapshot(directory, "final", count)
        if not np.array_equal(arrays["step"], np.arange(spec.md.thermostat_steps + spec.md.nve_steps + 1)):
            raise ValueError("MD history omitted or duplicated approved steps")
        if not np.array_equal(arrays["trajectory_step"], trajectory_steps(spec)):
            raise ValueError("MD trajectory does not match the bounded output schedule")
        if (not np.allclose(arrays["time_ps"], arrays["step"] * spec.md.timestep_fs / 1000, atol=1e-12, rtol=1e-10)
                or not np.all(np.diff(arrays["time_ps"]) > 0)
                or arrays["parent_index"].tolist() != manifest.construction.parent_indices):
            raise ValueError("MD time units or parent atom map changed")
        if (not np.allclose(arrays["positions_A"][0], source_atoms.positions, atol=1e-8, rtol=0)
                or not np.allclose(arrays["cell_A"], source_atoms.cell.array, atol=1e-8, rtol=0)):
            raise ValueError("MD changed the saved initial geometry or fixed cell")
        for snapshot, index in [(before, 0), (after, -1)]:
            if (not np.allclose(snapshot["positions_A"], arrays["positions_A"][index], atol=1e-8, rtol=0)
                    or not np.allclose(snapshot["forces_eV_per_A"], arrays["forces_eV_per_A"][index], atol=1e-8, rtol=0)
                    or not np.allclose(snapshot["cell_A"], arrays["cell_A"][index], atol=1e-8, rtol=0)
                    or not np.array_equal(snapshot["parent_index"], arrays["parent_index"])
                    or abs(float(snapshot["energy_eV"]) - arrays["potential_energy_eV"][index]) > 1e-8):
                raise ValueError("MD endpoint snapshots differ from the trajectory")
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as error:
        check("md_structured_output", False, message=str(error))
        return ValidationObservation(run_id=run_id, checks=checks)
    check("md_structured_output", True, message="Finite arrays, approved steps/units, saved source and fixed cell")
    restricted = meta.isolation.is_restricted()
    check("worker_isolation", restricted, message="Same bounded non-root/offline/read-only-root worker")
    check("md_energy_sum", np.allclose(arrays["total_energy_eV"], arrays["potential_energy_eV"] + arrays["kinetic_energy_eV"], atol=1e-8, rtol=0))
    check("md_kinetic_temperature", np.all(arrays["kinetic_energy_eV"] >= 0) and np.all(arrays["temperature_K"] >= 0)
          and np.allclose(arrays["kinetic_energy_eV"], .5 * md.degrees_of_freedom * md.boltzmann_eV_per_K * arrays["temperature_K"], atol=1e-8, rtol=1e-7))
    kinetic = .5 * md.carbon_mass_amu * md.mass_velocity_to_eV * np.sum(arrays["velocities_A_per_ps"]**2, axis=(1, 2))
    check("md_velocity_kinetic_consistency", np.allclose(kinetic, arrays["kinetic_energy_eV"][arrays["trajectory_step"]], atol=1e-8, rtol=5e-6))
    check("md_initial_temperature", np.isclose(arrays["temperature_K"][0], spec.md.temperature_K, atol=1e-6, rtol=1e-6),
          measured=float(arrays["temperature_K"][0]), unit="K", message="Seeded zero-COM initial velocities; target is not an equilibrium claim")
    minimum = float("inf")
    inside = True
    for positions in arrays["positions_A"]:
        atoms = Atoms(numbers=arrays["atomic_numbers"], positions=positions, cell=source_atoms.cell, pbc=[True, True, False])
        distance = atoms.get_all_distances(mic=True)
        np.fill_diagonal(distance, np.inf)
        minimum = min(minimum, float(distance.min()))
        inside &= bool(np.all(positions[:, 2] > 0) and np.all(positions[:, 2] < source_atoms.cell[2, 2]))
    check("md_sampled_geometry", minimum > .8 and inside, measured=minimum, unit="angstrom",
          message="No sampled overlap or atom leaving the nonperiodic cell; no static force threshold")
    values = nve_metrics(arrays["time_ps"], arrays["total_energy_eV"], spec.md.thermostat_steps, count, spec.md.temperature_K)
    drift_ok = values["nve_peak_fraction_thermal"] <= MAX_NVE_THERMAL_ENERGY_FRACTION
    check("nve_energy_drift", drift_ok, measured=values["nve_peak_fraction_thermal"],
          tolerance=MAX_NVE_THERMAL_ENERGY_FRACTION, unit="fraction of target thermal kinetic energy", fixable=True,
          message="NVE segment only; peak absolute total-energy change, not normalized by cohesive energy")
    values.update(energy_eV=float(arrays["potential_energy_eV"][-1]), atom_count=float(count),
                  md_target_temperature_K=spec.md.temperature_K,
                  nve_mean_temperature_K=float(np.mean(arrays["temperature_K"][spec.md.thermostat_steps:])),
                  nve_temperature_sd_K=float(np.std(arrays["temperature_K"][spec.md.thermostat_steps:])),
                  final_kinetic_energy_eV=float(arrays["kinetic_energy_eV"][-1]),
                  final_total_energy_eV=float(arrays["total_energy_eV"][-1]),
                  sampled_max_force_eV_per_A=float(np.linalg.norm(arrays["forces_eV_per_A"], axis=2).max()),
                  timestep_fs=spec.md.timestep_fs)
    units = {"energy_eV": "eV", "atom_count": "count", "md_target_temperature_K": "K", "nve_mean_temperature_K": "K",
             "nve_temperature_sd_K": "K", "final_kinetic_energy_eV": "eV", "final_total_energy_eV": "eV",
             "sampled_max_force_eV_per_A": "eV/angstrom", "timestep_fs": "fs", "nve_start_time_ps": "ps", "nve_duration_ps": "ps",
             "nve_initial_total_energy_eV": "eV", "thermal_kinetic_scale_eV": "eV", "nve_peak_energy_deviation_eV": "eV",
             "nve_peak_energy_deviation_eV_per_atom": "eV/atom", "nve_endpoint_energy_change_eV_per_atom": "eV/atom",
             "nve_fitted_drift_eV_per_atom_per_ps": "eV/atom/ps", "nve_peak_fraction_thermal": "dimensionless"}
    # Corruption/geometry/isolation errors are not repaired by pretending a timestep fixed them.
    only_drift = all(c.passed or c.name == "nve_energy_drift" for c in checks)
    corrections = [Correction.reduce_timestep] if restricted and only_drift and not drift_ok else []
    return ValidationObservation(run_id=run_id, checks=checks, values=values, units=units, allowed_corrections=corrections)
