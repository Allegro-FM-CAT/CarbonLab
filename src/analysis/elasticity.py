"""Checked strain-energy fits, CSVs and scientific plots for the agent's analysis tool."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from src.contracts.schemas import Artifact, CalcType
from src.science.strain_validation import load_strain_arrays, validate_strain
from src.science.validation import load_snapshot
from src.security.paths import output_file, run_directory
from src.worker.results import WorkerResult


def analyze_elasticity(run_ids, store, runtime_root: Path) -> list[Artifact]:
    if not run_ids or len(set(run_ids)) != len(run_ids):
        raise ValueError("Provide unique checked strain-series run IDs")
    checked = []
    for run_id in run_ids:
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
        meta = WorkerResult.model_validate_json(output_file(directory, "result.json").read_text())
        arrays = load_strain_arrays(directory, spec, len(meta.construction.parent_indices))
        reference = load_snapshot(directory, "final", len(meta.construction.parent_indices))
        execution = json.loads(output_file(directory, "execution.json").read_text())
        checked.append((run_id, directory, spec, meta, observation, arrays, reference, execution["image_id"]))
    # Approved revisions may tighten convergence or reduce the fitting window. Those
    # settings are reported per run; each accepted derivative must pass the same checks.
    conditions = {(store.get_plan(s.plan_id).study_id, s.cell_shape, s.supercell,
                   m.method_version, m.potential_sha256, image)
                  for _, _, s, m, _, _, _, image in checked}
    if len(conditions) != 1:
        raise ValueError("Compare elastic results only within one study, cell size, method, image and potential")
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

    for run_id, directory, spec, meta, obs, arrays, reference, image in checked:
        values = obs.values
        row = dict(run_id=run_id, defect=spec.defect.value, divacancy_variant=spec.divacancy_variant,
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
                   potential_sha256=meta.potential_sha256, image_id=image,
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
    anchor_id, directory = checked[0][0:2]
    output_file(directory, "elastic_comparison.json", required=False).write_text(json.dumps({"rows": summaries,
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
    ax.set_xlabel(f"{summaries[0]['parent_atoms']} parent atoms; {window_note}", fontsize=9)
    fig.savefig(output_file(directory, "elastic_comparison.png", required=False), dpi=180); plt.close(fig)
    for name, kind in [("elastic_comparison.json", "data"), ("elastic_comparison.csv", "data"), ("elastic_comparison.png", "plot")]:
        save_artifact(anchor_id, directory, name, kind)
    return produced
