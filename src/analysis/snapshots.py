"""Measured energy/force summaries for studies without a formation-energy comparison."""

import csv
import hashlib
import json

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

from src.analysis.energies import load_checked_run
from src.contracts.schemas import Artifact
from src.security.paths import output_file


def analyze_snapshots(run_ids, store, runtime_root):
    if not run_ids or len(run_ids) != len(set(run_ids)):
        raise ValueError("Supply unique checked run IDs")
    runs = [load_checked_run(r, store, runtime_root, allow_energy=True) for r in run_ids]
    rows = [{"run_id": r.run_id, "defect": r.spec.defect.value, "calc_type": r.spec.calc_type.value,
             "energy_eV": r.observed_values["energy_eV"],
             "max_force_eV_per_A": r.observed_values["max_force_eV_per_A"],
             "initial_max_force_eV_per_A": r.observed_values["initial_max_force_eV_per_A"],
             "input_structure_run_id": r.spec.input_structure_run_id} for r in runs]
    anchor = runs[0]
    outputs = {name: output_file(anchor.directory, name, required=False) for name in
               ["snapshot_summary.json", "snapshot_summary.csv", "snapshot_checks.png"]}
    outputs["snapshot_summary.json"].write_text(json.dumps(rows, indent=2) + "\n")
    with outputs["snapshot_summary.csv"].open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    fig, ax = plt.subplots(figsize=(7, 4))
    x = list(range(len(rows)))
    ax.bar([v - .18 for v in x], [r["initial_max_force_eV_per_A"] for r in rows], .36, label="Initial")
    ax.bar([v + .18 for v in x], [r["max_force_eV_per_A"] for r in rows], .36, label="Final")
    ax.set_xticks(x, [r.run_id for r in runs], rotation=15, ha="right", fontsize=8)
    ax.set_ylabel("Maximum atomic force (eV/Å)")
    ax.set_title("Checked saved structures")
    ax.legend(); fig.tight_layout()
    fig.savefig(outputs["snapshot_checks.png"], dpi=160); plt.close(fig)
    outputs = []
    for name, kind in [("snapshot_summary.json", "data"), ("snapshot_summary.csv", "data"),
                       ("snapshot_checks.png", "plot")]:
        path = output_file(anchor.directory, name)
        artifact = Artifact(artifact_id=f"{anchor.run_id}:{name}", run_id=anchor.run_id, path=name,
                            kind=kind, check_status="passed",
                            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                            units={"energy": "eV", "force": "eV/angstrom"})
        store.save_artifact(artifact); outputs.append(artifact)
    return outputs
