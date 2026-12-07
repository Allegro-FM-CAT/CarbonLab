"""Checked strain-energy fits, CSVs and scientific plots for the agent's analysis tool."""

import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import numpy as np

from src.contracts.schemas import Artifact, CalcType, SimulationSpec, ValidationObservation
from src.memory.store import ExperimentStore
from src.science.strain_validation import load_strain_arrays, validate_strain
from src.science.validation import load_snapshot
from src.security.paths import output_file, run_directory
from src.worker.results import WorkerResult


@dataclass
class _CheckedStrainRun:
    run_id: str
    directory: Path
    spec: SimulationSpec
    metadata: WorkerResult
    observation: ValidationObservation
    arrays: dict[str, np.ndarray]
    reference: dict[str, np.ndarray]
    image_id: str
    study_id: str

    def comparison_key(self) -> tuple:
        # Approved revisions may tighten convergence or reduce the window. Those
        # settings are reported per run and each fit passes the same checks.
        return (self.study_id, self.spec.cell_shape, self.spec.supercell, self.metadata.method_version,
                self.metadata.potential_sha256, self.image_id)


def _load_checked_run(run_id: str, store: ExperimentStore, runtime_root: Path) -> _CheckedStrainRun:
    directory = run_directory(runtime_root, run_id)
    job, saved = store.get_job(run_id), store.get_validation(run_id)
    if job is None or job.status != "succeeded" or saved is None or not saved.passed:
        raise ValueError("Elastic analysis requires a successful and validated strain job")
    plan = store.get_plan(job.plan_id)
    spec = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
    if spec is None or plan.status not in {"approved", "superseded"} or spec.calc_type != CalcType.strain_energy:
        raise ValueError("Elastic analysis needs an approved strain_energy spec")
    artifacts = {a.path: a for a in store.list_artifacts(run_id)}
    for name in ["strain.npz", "initial.npz", "final.npz", "result.json", "candidate.json", "execution.json"]:
        p = output_file(directory, name)
        a = artifacts.get(name)
        if a is None or not a.sha256 or hashlib.sha256(p.read_bytes()).hexdigest() != a.sha256:
            raise ValueError(f"Validated strain file changed or lacks a saved hash: {name}")
    observation = validate_strain(run_id, spec, directory)
    if not observation.passed:
        raise ValueError("Strain series no longer passes its scientific checks")
    metadata = WorkerResult.model_validate_json(output_file(directory, "result.json").read_text())
    atoms = len(metadata.construction.parent_indices)
    arrays = load_strain_arrays(directory, spec, atoms)
    reference = load_snapshot(directory, "final", atoms)
    execution = json.loads(output_file(directory, "execution.json").read_text())
    image_id = execution.get("image_id") if isinstance(execution, dict) else None
    if not isinstance(image_id, str) or not image_id:
        raise ValueError("Elastic analysis requires a recorded worker image ID")
    return _CheckedStrainRun(run_id, directory, spec, metadata, observation, arrays, reference, image_id, plan.study_id)


def analyze_elasticity(run_ids, store, runtime_root: Path) -> list[Artifact]:
    """Analyze one explicitly comparable group."""
    if not run_ids or len(set(run_ids)) != len(run_ids):
        raise ValueError("Provide unique checked strain-series run IDs")
    checked = [_load_checked_run(run_id, store, runtime_root) for run_id in run_ids]
    if len({r.comparison_key() for r in checked}) != 1:
        raise ValueError("Compare elastic results only within one study, cell size, method, image and potential")
    artifacts, _ = _write_elastic_artifacts(checked, store)
    return artifacts


def analyze_elasticity_groups(run_ids: list[str], store: ExperimentStore,
                              runtime_root: Path) -> tuple[list[Artifact], list[str], list[dict]]:
    """Analyze a study's strain runs in compatible groups and retain usable groups on errors."""
    groups: dict[tuple, list[_CheckedStrainRun]] = {}
    produced: list[Artifact] = []
    errors: list[str] = []
    comparisons: list[dict] = []
    for run_id in dict.fromkeys(run_ids):
        try:
            run = _load_checked_run(run_id, store, runtime_root)
        except (ValueError, OSError) as error:
            errors.append(f"strain_energy analysis for {run_id}: {error}")
            continue
        groups.setdefault(run.comparison_key(), []).append(run)
    for group in groups.values():
        try:
            artifacts, differences = _write_elastic_artifacts(group, store)
            produced.extend(artifacts)
            comparisons.extend(differences)
        except (ValueError, OSError) as error:
            errors.append(f"strain_energy analysis for group starting at {group[0].run_id}: {error}")
    return produced, errors, comparisons


def _directional_differences(checked: list[_CheckedStrainRun]) -> list[dict]:
    # Within one compatible group, require identical specs apart from direction and IDs.
    pairs: dict[str, list[_CheckedStrainRun]] = {}
    for run in checked:
        key = run.spec.model_dump_json(exclude={"spec_id": True, "plan_id": True, "strain": {"direction"}})
        pairs.setdefault(key, []).append(run)

    differences = []
    for candidates in pairs.values():
        armchair = [r for r in candidates if r.spec.strain.direction == "armchair"]
        zigzag = [r for r in candidates if r.spec.strain.direction == "zigzag"]
        if len(armchair) != 1 or len(zigzag) != 1:
            continue
        a, z = armchair[0], zigzag[0]
        a_modulus = a.observation.values["Y_2D_N_per_m"]
        z_modulus = z.observation.values["Y_2D_N_per_m"]
        difference = abs(a_modulus - z_modulus)
        differences.append({
            "armchair_run_id": a.run_id,
            "zigzag_run_id": z.run_id,
            "absolute_difference_N_per_m": difference,
            "percent_difference": 200 * difference / (a_modulus + z_modulus),
        })
    return differences


def _write_elastic_artifacts(checked: list[_CheckedStrainRun],
                             store: ExperimentStore) -> tuple[list[Artifact], list[dict]]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    produced, summaries = [], []

    def save_artifact(run_id, directory, name, kind):
        p = output_file(directory, name)
        a = Artifact(artifact_id=f"{run_id}:{name}", run_id=run_id, path=name, kind=kind,
                     units={"Y_2D": "N/m", "Y_3D": "TPa", "strain": "dimensionless"},
                     check_status="passed", sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        store.save_artifact(a); produced.append(a)

    for run in checked:
        run_id, directory, spec = run.run_id, run.directory, run.spec
        meta, arrays, reference = run.metadata, run.arrays, run.reference
        values = run.observation.values
        row = dict(run_id=run_id, defect=spec.defect.value, divacancy_variant=spec.divacancy_variant,
                   cell_shape=spec.cell_shape, supercell_nx=spec.supercell[0], supercell_ny=spec.supercell[1],
                   method_version=meta.method_version,
                   direction=spec.strain.direction, parent_atoms=meta.construction.parent_atom_count,
                   atoms=len(meta.construction.parent_indices), Y_2D_N_per_m=values["Y_2D_N_per_m"],
                   strain_points=spec.strain.points, strain_half_window=spec.strain.max_strain_fraction,
                   requested_force_tolerance_eV_per_A=spec.relax.force_tolerance_eV_per_A,
                   Y_3D_TPa=values["Y_3D_TPa"], thickness_m=values["thickness_m"],
                   quadratic_R2=values["quadratic_R2"], cubic_energy_fraction=values["cubic_energy_fraction"],
                   inner_window_curvature_change=values["inner_window_curvature_change"],
                   stress_energy_relative_difference=values["stress_energy_relative_difference"],
                   max_force_eV_per_A=values["series_max_force_eV_per_A"],
                   max_transverse_stress_N_per_m=values["max_transverse_stress_2D_N_per_m"],
                   max_shear_stress_N_per_m=values["max_shear_stress_2D_N_per_m"],
                   reference_area_A2=values["reference_area_A2"], reference_energy_eV=float(reference["energy_eV"]),
                   potential_sha256=meta.potential_sha256, image_id=run.image_id,
                   boundary="prescribed axial engineering strain; lateral and shear stress relaxed; fixed vacuum")
        summaries.append(row)
        axis, lateral = meta.strain_series.axial_axis, 1 - meta.strain_series.axial_axis
        strains, energy = arrays["strains"], arrays["energy_eV"]
        nominal = (-arrays["pressure_bar"][:, axis] * arrays["cell_A"][:, 2, 2] * 1e-5
                   * arrays["cell_A"][:, lateral, lateral] / reference["cell_A"][lateral, lateral])
        fitted = values["quadratic_coefficient_eV"] * strains**2 + values["linear_coefficient_eV"] * strains + values["offset_eV"]
        with output_file(directory, "elastic_points.csv", required=False).open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["strain", "energy_eV", "delta_energy_eV", "quadratic_delta_eV", "residual_eV", "nominal_axial_stress_N_per_m", "lateral_length_A", "max_force_eV_per_A", "iterations"])
            for i in range(len(strains)):
                writer.writerow([strains[i], energy[i], energy[i]-float(reference["energy_eV"]), fitted[i],
                                 energy[i]-float(reference["energy_eV"])-fitted[i], nominal[i],
                                 arrays["cell_A"][i, lateral, lateral],
                                 np.linalg.norm(arrays["forces_eV_per_A"][i], axis=1).max(), arrays["iterations"][i]])
        payload = {"summary": row, "fit_values": values,
                   "formula": "Y_2D = (1/A0) * d2U/depsilon2; Y_3D = Y_2D / 0.335 nm",
                   "directions": "Cartesian axes of the rectangular parent: x zigzag, y armchair; relaxed defect reference may have shear tilt",
                   "scope": "0 K classical-potential local candidate response; not verified defect ground states or experimental predictions"}
        output_file(directory, "elastic_fit.json", required=False).write_text(json.dumps(payload, indent=2) + "\n")
        fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
        t = np.linspace(strains.min(), strains.max(), 150)
        curve = values["quadratic_coefficient_eV"]*t*t + values["linear_coefficient_eV"]*t + values["offset_eV"]
        axes[0].plot(strains*100, energy-float(reference["energy_eV"]), "o", label="Calculated")
        axes[0].plot(t*100, curve, label="Quadratic fit")
        axes[0].set(xlabel="Axial strain (%)", ylabel="Energy - reference (eV)")
        axes[0].legend()
        axes[1].plot(strains*100, nominal, "o-", color="#b66b43")
        axes[1].set(xlabel="Axial strain (%)", ylabel="Nominal axial stress (N/m)")
        name = "Pristine" if spec.defect.value == "none" else "Single vacancy" if spec.defect.value == "single_vacancy" else f"DV {spec.divacancy_variant} ({'unseeded' if spec.divacancy_variant == 0 else 'bond-seeded'})"
        fig.suptitle(f"{name}, {spec.strain.direction}: {values['Y_2D_N_per_m']:.2f} N/m")
        fig.savefig(output_file(directory, "elastic_fit.png", required=False), dpi=180)
        plt.close(fig)
        for name, kind in [("elastic_points.csv", "data"), ("elastic_fit.json", "data"), ("elastic_fit.png", "plot")]:
            save_artifact(run_id, directory, name, kind)
    anchor_id, directory = checked[0].run_id, checked[0].directory
    differences = _directional_differences(checked)
    output_file(directory, "elastic_comparison.json", required=False).write_text(json.dumps({"rows": summaries,
        "directional_differences": differences,
        "percent_difference_convention": "Absolute difference divided by the mean of the two moduli, as a percent.",
        "scope": "Matching 0 K local candidate responses; no defect ground-state or experimental-accuracy claim",
        "thickness_convention": "Only effective 3D values use 0.335 nm; vacuum height is not physical thickness"}, indent=2)+'\n')
    with output_file(directory, "elastic_comparison.csv", required=False).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(summaries[0]), lineterminator="\n")
        writer.writeheader(); writer.writerows(summaries)
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    labels = list(dict.fromkeys("Pristine" if r["defect"]=="none" else "SV" if r["defect"]=="single_vacancy" else f"DV {r['divacancy_variant']}" for r in summaries))
    largest_window = max(r["strain_half_window"] for r in summaries)
    for j, direction in enumerate(["zigzag", "armchair"]):
        group = [r for r in summaries if r["direction"]==direction]
        if group:
            names = ["Pristine" if r["defect"]=="none" else "SV" if r["defect"]=="single_vacancy" else f"DV {r['divacancy_variant']}" for r in group]
            positions = [labels.index(n) + (j-.5)*.35 for n in names]
            bars = ax.bar(positions, [r["Y_2D_N_per_m"] for r in group], width=.35, label=direction)
            ax.bar_label(bars, labels=[f"{r['Y_2D_N_per_m']:.1f}" + ("*" if r["strain_half_window"] < largest_window else "") for r in group], padding=3, fontsize=8)
    ax.set(xticks=range(len(labels)), xticklabels=labels, ylabel="2D Young's modulus (N/m)",
           title="Lindsay-Broido graphene candidates: free lateral/shear stress")
    ax.legend(); ax.margins(y=.15)
    windows = sorted({r["strain_half_window"] for r in summaries})
    window_note = f"Window +/-{largest_window*100:g}%" if len(windows)==1 else f"* Narrower window +/-{windows[0]*100:g}%; other fits +/-{largest_window*100:g}%"
    nx, ny = checked[0].spec.supercell
    ax.set_xlabel(f"{nx}×{ny} cell ({summaries[0]['parent_atoms']} parent atoms); {window_note}", fontsize=9)
    fig.savefig(output_file(directory, "elastic_comparison.png", required=False), dpi=180); plt.close(fig)
    for name, kind in [("elastic_comparison.json", "data"), ("elastic_comparison.csv", "data"), ("elastic_comparison.png", "plot")]:
        save_artifact(anchor_id, directory, name, kind)
    return produced, differences
