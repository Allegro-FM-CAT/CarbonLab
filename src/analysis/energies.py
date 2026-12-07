"""Formation energies from compatible, validated run files, with explicit reference IDs."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from src.contracts.schemas import Artifact, CalcType, Defect, SimulationSpec
from src.memory.store import ExperimentStore
from src.science.validation import load_snapshot, validate_graphene
from src.security.paths import output_file, run_directory
from src.worker.results import WorkerResult


def formation_energy_eV(defect_energy: float, defect_atoms: int, pristine_energy: float, pristine_atoms: int) -> float:
    if (not all(math.isfinite(x) for x in (defect_energy, pristine_energy))
            or type(defect_atoms) is not int or type(pristine_atoms) is not int
            or not 0 < defect_atoms < pristine_atoms):
        raise ValueError("Formation energy needs finite energies and valid defect/pristine atom counts")
    return defect_energy - (defect_atoms / pristine_atoms) * pristine_energy


@dataclass
class CheckedRun:
    run_id: str
    directory: Path
    spec: SimulationSpec
    meta: WorkerResult
    arrays: dict[str, np.ndarray]
    image_id: str
    observed_values: dict[str, float]
    study_id: str

    @property
    def count(self) -> int:
        return len(self.arrays["atomic_numbers"])


def load_checked_run(run_id: str, store: ExperimentStore, runtime_root: Path, *, allow_energy=False) -> CheckedRun:
    directory = run_directory(runtime_root, run_id)
    job, observation = store.get_job(run_id), store.get_validation(run_id)
    if job is None or job.status != "succeeded" or observation is None or not observation.passed:
        raise ValueError(f"Run {run_id} has no successful job and passing validation")
    plan = store.get_plan(job.plan_id)
    spec = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
    allowed = {CalcType.relax, CalcType.energy} if allow_energy else {CalcType.relax}
    if spec is None or plan.status not in {"approved", "superseded"} or spec.calc_type not in allowed:
        raise ValueError("Formation analysis requires an approved relaxation, not an energy-only result")
    artifacts = {a.path: a for a in store.list_artifacts(run_id)}
    names = ["initial.npz", "final.npz", "result.json", "execution.json", "candidate.json"]
    if spec.input_structure_run_id:
        names += ["reuse.json", "reuse_input.npz"]
    for name in names:
        path = output_file(directory, name)
        artifact = artifacts.get(name)
        if artifact is None or not artifact.sha256 or hashlib.sha256(path.read_bytes()).hexdigest() != artifact.sha256:
            raise ValueError(f"Validated file changed or has no saved hash: {run_id}/{name}")
    fresh = validate_graphene(run_id, spec, directory)
    if not fresh.passed:
        raise ValueError(f"Run {run_id} no longer passes the numerical checks")
    meta = WorkerResult.model_validate_json(output_file(directory, "result.json").read_text())
    if meta.format_version != "phase3.1" or meta.construction is None:
        raise ValueError("Formation analysis needs Phase 3 construction metadata")
    arrays = load_snapshot(directory, "final", len(meta.construction.parent_indices))
    execution = json.loads(output_file(directory, "execution.json").read_text())
    return CheckedRun(run_id, directory, spec, meta, arrays, execution["image_id"], fresh.values, plan.study_id)


def check_comparison(defect: CheckedRun, reference: CheckedRun) -> str:
    if defect.spec.defect == Defect.none or reference.spec.defect != Defect.none:
        raise ValueError("A vacancy run must be compared with a pristine run")
    if (defect.study_id != reference.study_id
            or defect.spec.cell_shape != reference.spec.cell_shape
            or defect.spec.supercell != reference.spec.supercell):
        raise ValueError("References must be explicitly supplied from the same study and parent-cell size/shape")
    if (defect.image_id != reference.image_id or defect.meta.potential_sha256 != reference.meta.potential_sha256
            or defect.meta.method_version != reference.meta.method_version):
        raise ValueError("References use different worker images, methods or potential parameters")
    if (defect.meta.initial_lattice_constant_A != reference.meta.initial_lattice_constant_A
            or defect.meta.vacuum_padding_A != reference.meta.vacuum_padding_A
            or defect.spec.relax.relax_cell != reference.spec.relax.relax_cell
            or defect.spec.relax.force_tolerance_eV_per_A != reference.spec.relax.force_tolerance_eV_per_A):
        raise ValueError("References use incompatible lattice/vacuum/strain conventions")
    removed = 1 if defect.spec.defect == Defect.single_vacancy else 2
    if reference.count - defect.count != removed:
        raise ValueError("Reference and vacancy atom counts do not match the requested defect")
    if not defect.spec.relax.relax_cell:
        if not np.allclose(defect.arrays["cell_A"], reference.arrays["cell_A"], atol=1e-8, rtol=0):
            raise ValueError("Fixed-strain formation energies require the same final cell")
        return "fixed pristine lattice; atomic positions relaxed"
    return "independently relaxed in-plane zero-stress cells; fixed vacuum"


def analyze_formation_energies(run_ids: list[str], store: ExperimentStore, runtime_root: Path) -> list[Artifact]:
    if not run_ids or len(run_ids) != len(set(run_ids)):
        raise ValueError("Supply unique pristine and defect run IDs")
    runs = [load_checked_run(r, store, runtime_root) for r in run_ids]
    conditions = {(r.study_id, r.spec.cell_shape, r.spec.relax.relax_cell,
                   r.spec.relax.force_tolerance_eV_per_A, r.meta.initial_lattice_constant_A,
                   r.meta.vacuum_padding_A, r.meta.potential_sha256, r.meta.method_version, r.image_id)
                  for r in runs}
    if len(conditions) != 1:
        raise ValueError("A comparison/size study must use one study, method, image and boundary/convergence convention")
    references = [r for r in runs if r.spec.defect == Defect.none]
    defects = [r for r in runs if r.spec.defect != Defect.none]
    if not references or not defects:
        raise ValueError("Supply both pristine references and vacancy runs")
    artifacts: list[Artifact] = []

    def artifact(run: CheckedRun, name: str, kind: str):
        path = output_file(run.directory, name)
        result = Artifact(artifact_id=f"{run.run_id}:{name}", run_id=run.run_id, path=name,
                          kind=kind, units={"formation_energy": "eV/defect"}, check_status="passed",
                          sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        store.save_artifact(result)
        artifacts.append(result)

    rows = []
    for defect in defects:
        candidates = [r for r in references if r.study_id == defect.study_id
                      and r.spec.cell_shape == defect.spec.cell_shape and r.spec.supercell == defect.spec.supercell]
        if len(candidates) != 1:
            raise ValueError("Each vacancy needs exactly one explicitly supplied matching pristine reference")
        reference = candidates[0]
        convention = check_comparison(defect, reference)
        energy, bulk_energy = float(defect.arrays["energy_eV"]), float(reference.arrays["energy_eV"])
        row = dict(run_id=defect.run_id, reference_run_id=reference.run_id,
                   label=defect.meta.construction.label, defect=defect.spec.defect.value,
                   divacancy_variant=defect.spec.divacancy_variant,
                   cell_shape=defect.spec.cell_shape, supercell=list(defect.spec.supercell),
                   parent_atoms=reference.count, defect_atoms=defect.count,
                   energy_eV=energy, pristine_energy_eV=bulk_energy,
                   mu_carbon_eV=bulk_energy / reference.count,
                   formation_energy_eV=formation_energy_eV(energy, defect.count, bulk_energy, reference.count),
                   max_force_eV_per_A=float(np.linalg.norm(defect.arrays["forces_eV_per_A"], axis=1).max()),
                   force_tolerance_eV_per_A=defect.spec.relax.force_tolerance_eV_per_A,
                   minimizer=defect.spec.relax.minimizer,
                   two_coordinate_atoms=int(defect.observed_values["two_coordinate_atoms"]),
                   three_coordinate_atoms=int(defect.observed_values["three_coordinate_atoms"]),
                   convention=convention, potential_sha256=defect.meta.potential_sha256,
                   image_id=defect.image_id, topology="candidate; no ring label assigned")
        rows.append(row)
    # All comparisons must pass before any analysis artifact is written.
    for row, defect in zip(rows, defects):
        output_file(defect.directory, "formation_energy.json", required=False).write_text(json.dumps(row, indent=2) + "\n")
        artifact(defect, "formation_energy.json", "data")
    ranked = []
    for reference in references:
        group = [r for r in rows if r["reference_run_id"] == reference.run_id and r["defect"] == "divacancy"]
        if len(group) > 1:
            group = sorted(group, key=lambda r: r["formation_energy_eV"])
            ranked.append({"reference_run_id": reference.run_id,
                           "ordered_run_ids": [r["run_id"] for r in group],
                           "energy_spread_eV": group[-1]["formation_energy_eV"] - group[0]["formation_energy_eV"],
                           "note": "Local candidate comparison only; equal energies can represent the same relaxed basin."})
    sv = sorted([r for r in rows if r["defect"] == "single_vacancy"], key=lambda r: r["parent_atoms"])
    sizes = []
    if len(sv) == 2 and sv[0]["parent_atoms"] != sv[1]["parent_atoms"]:
        sizes.append({"defect": "single_vacancy", "run_ids": [r["run_id"] for r in sv],
                      "larger_minus_smaller_eV": sv[1]["formation_energy_eV"] - sv[0]["formation_energy_eV"],
                      "note": "Size sensitivity at the stated conditions; not proof of infinite-size convergence."})
    summary = {"formula": "E_defect - (N_defect / N_pristine) * E_pristine",
               "units": "eV per defect (not per removed atom)", "rows": rows,
               "divacancy_rankings": ranked, "size_sensitivity": sizes,
               "limitations": ["Candidate starting structures can relax into different local minima; no global-minimum search was performed.",
                               "Coordination uses a 1.85 angstrom cutoff; no reconstructed ring label is assigned.",
                               "Numerical checks and agreement between two implementations do not validate physical defect energies.",
                               "Literature ranges for reconstructed defects and other methods are context, not fitted targets."],
               "scope": "Numerical pilot; no experimental accuracy, ring reconstruction or full agent evaluation claimed."}
    anchor = references[0]
    output_file(anchor.directory, "formation_comparison.json", required=False).write_text(json.dumps(summary, indent=2) + "\n")
    artifact(anchor, "formation_comparison.json", "data")
    with output_file(anchor.directory, "formation_comparison.csv", required=False).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    artifact(anchor, "formation_comparison.csv", "data")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = [("SV" if r["defect"] == "single_vacancy" else ("DV 0: unseeded" if r["divacancy_variant"] == 0 else "DV 1: bond-seeded"))
              + f"\n{r['parent_atoms']} parent atoms" for r in rows]
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    bars = ax.bar(labels, [r["formation_energy_eV"] for r in rows], color=["#376f91" if r["defect"] == "single_vacancy" else "#ce8054" for r in rows])
    ax.bar_label(bars, fmt="%.3f eV", padding=4)
    boundary = "fixed pristine lattice" if not anchor.spec.relax.relax_cell else "relaxed in-plane stress"
    ax.set(ylabel="Formation energy (eV per defect)",
           title=f"Graphene vacancy candidates - {boundary}\nLindsay-Broido 2010 optimized Tersoff",
           xlabel="Starting candidate labels; no reconstructed ring topology assigned")
    ax.margins(y=0.2)
    fig.savefig(output_file(anchor.directory, "formation_comparison.png", required=False), dpi=180)
    plt.close(fig)
    artifact(anchor, "formation_comparison.png", "plot")
    return artifacts
