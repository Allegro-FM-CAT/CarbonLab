"""Checked MD histories and NVE conservation plots from saved numerical arrays."""

import csv
import hashlib
import json

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

from src.contracts.schemas import Artifact, CalcType
from src.science.md_metrics import MAX_NVE_THERMAL_ENERGY_FRACTION
from src.science.md_validation import load_md_arrays, validate_md
from src.security.paths import output_file, run_directory


def analyze_md(run_ids, store, runtime_root):
    if not run_ids or len(run_ids) != len(set(run_ids)):
        raise ValueError("Supply unique checked MD run IDs")
    prepared = []
    for rid in run_ids:
        job, obs = store.get_job(rid), store.get_validation(rid)
        plan = store.get_plan(job.plan_id) if job else None
        spec = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
        if (job is None or job.status != "succeeded" or obs is None or not obs.passed or spec is None
                or spec.calc_type != CalcType.md or plan.status not in {"approved", "superseded"}):
            raise ValueError("MD analysis requires a successful checked approved historical MD job")
        directory = run_directory(runtime_root, rid)
        artifacts = {a.path: a for a in store.list_artifacts(rid)}
        for name in ["md.npz", "initial.npz", "final.npz", "result.json", "execution.json", "reuse.json", "reuse_input.npz"]:
            path = output_file(directory, name)
            artifact = artifacts.get(name)
            if artifact is None or artifact.sha256 != hashlib.sha256(path.read_bytes()).hexdigest():
                raise ValueError("MD data changed or lacks an immutable validation record")
        fresh = validate_md(rid, spec, directory)
        if not fresh.passed:
            raise ValueError("MD run no longer passes its numerical checks")
        arrays = load_md_arrays(directory, spec, int(fresh.values["atom_count"]))
        prepared.append((rid, directory, spec, fresh, arrays))
    outputs = []
    for rid, directory, spec, obs, arrays in prepared:
        paths = {name: output_file(directory, name, required=False) for name in ["md_summary.json", "md_thermo.csv", "md_history.png"]}
        payload = {"run_id": rid, "input_structure_run_id": spec.input_structure_run_id, "settings": spec.md.model_dump(),
                   "values": obs.values, "units": obs.units,
                   "nve_guard": "max |E(t)-E(start NVE)| / [0.5*(3N-3)*kB*Ttarget] <= 0.01",
                   "scope": "Short fixed-cell numerical MD demonstration; no equilibrium, diffusion, thermal-conductivity or tensile-strength claim"}
        paths["md_summary.json"].write_text(json.dumps(payload, indent=2) + "\n")
        with paths["md_thermo.csv"].open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["step", "time_ps", "phase", "temperature_K", "potential_energy_eV", "kinetic_energy_eV", "total_energy_eV"])
            for i, step in enumerate(arrays["step"]):
                writer.writerow([int(step), arrays["time_ps"][i], "nve" if step >= spec.md.thermostat_steps else "thermostat_startup",
                                 *[arrays[k][i] for k in ["temperature_K", "potential_energy_eV", "kinetic_energy_eV", "total_energy_eV"]]])
        start = spec.md.thermostat_steps
        time = arrays["time_ps"]
        nve_time = time[start:] - time[start]
        count = obs.values["atom_count"]
        fig, axes = plt.subplots(1, 3, figsize=(13, 3.8), layout="constrained")
        axes[0].plot(time, arrays["temperature_K"])
        axes[0].axvline(time[start], color="black", linestyle="--", label="NVE begins")
        axes[0].axhline(spec.md.temperature_K, color="grey", linestyle=":", label="Startup target")
        axes[0].set(xlabel="Time (ps)", ylabel="Temperature (K)", title="Short temperature history")
        axes[0].legend(fontsize=8)
        for key, label in [("potential_energy_eV", "Potential"), ("kinetic_energy_eV", "Kinetic"), ("total_energy_eV", "Total")]:
            delta = (arrays[key][start:] - arrays[key][start]) / count
            axes[1].plot(nve_time, delta, label=label)
        axes[1].set(xlabel="Time since NVE start (ps)", ylabel="Energy change (eV/atom)", title="NVE energy exchange")
        axes[1].legend(fontsize=8)
        delta = (arrays["total_energy_eV"][start:] - arrays["total_energy_eV"][start]) / count
        axes[2].plot(nve_time, delta, label="Measured")
        bound = MAX_NVE_THERMAL_ENERGY_FRACTION * obs.values["thermal_kinetic_scale_eV"] / count
        axes[2].axhline(bound, color="grey", linestyle="--", label="Thermal-scale guard")
        axes[2].axhline(-bound, color="grey", linestyle="--")
        axes[2].set(xlabel="Time since NVE start (ps)", ylabel="Total-energy change (eV/atom)", title="NVE conservation check")
        axes[2].ticklabel_format(axis="y", style="sci", scilimits=(0, 0)); axes[2].legend(fontsize=8)
        fig.suptitle(f"Short MD: {spec.md.timestep_fs:g} fs, {spec.md.temperature_K:g} K startup; {rid}", fontsize=11)
        fig.savefig(paths["md_history.png"], dpi=160); plt.close(fig)
        for name, kind in [("md_summary.json", "data"), ("md_thermo.csv", "data"), ("md_history.png", "plot")]:
            artifact = Artifact(artifact_id=f"{rid}:{name}", run_id=rid, path=name, kind=kind,
                                check_status="passed", sha256=hashlib.sha256(paths[name].read_bytes()).hexdigest(),
                                units={"energy": "eV", "time": "ps", "temperature": "K"})
            store.save_artifact(artifact); outputs.append(artifact)
    return outputs
