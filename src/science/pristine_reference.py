"""Trusted development reference, not an agent job or sandboxed worker.

Run from the repository root: python -m src.science.pristine_reference
Optional independent comparison: add --compare-lammps.
Only fixed-size pristine carbon calculations are performed; outputs stay in runtime/.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import time
from uuid import uuid4

import numpy as np
from ase.io import write
from scipy.optimize import minimize_scalar

from src.science.potential import load_carbon_potential
from src.science.structures import build_pristine_graphene

REPO_ROOT = Path(__file__).resolve().parents[2]


def run_reference(*, compare_lammps: bool = False) -> Path:
    started = time.perf_counter()
    tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:6]
    output = REPO_ROOT / "runtime" / "physics-reference" / tag
    output.mkdir(parents=True, exist_ok=False)
    potential = load_carbon_potential()
    evaluations = []

    def energy_at(a: float) -> float:
        sheet = build_pristine_graphene(lattice_constant_A=float(a))
        sheet.calc = potential.ase_calculator()
        energy = float(sheet.get_potential_energy())
        if not np.isfinite(energy):
            raise ValueError("Non-finite energy during lattice minimization")
        evaluations.append((float(a), energy / len(sheet)))
        return energy

    fit = minimize_scalar(energy_at, bounds=(2.4, 2.6), method="bounded",
                          options={"xatol": 1e-7, "maxiter": 30})
    if not fit.success:
        raise RuntimeError("Pristine lattice minimization did not converge")
    atoms = build_pristine_graphene(lattice_constant_A=float(fit.x))
    atoms.calc = potential.ase_calculator()
    energy = float(atoms.get_potential_energy())
    forces = atoms.get_forces()
    write(output / "pristine.extxyz", atoms)

    # A non-equilibrium geometry tests force signs/derivatives instead of zero by symmetry.
    probe = atoms.copy()
    probe.positions[0] += [0.023, -0.017, 0.011]
    probe.calc = potential.ase_calculator()
    probe_energy = float(probe.get_potential_energy())
    probe_forces = probe.get_forces()
    write(output / "displaced.extxyz", probe)
    fd_forces = []
    step = 1e-5
    for axis in range(3):
        sides = []
        for sign in (1, -1):
            displaced = probe.copy()
            displaced.positions[0, axis] += sign * step
            displaced.calc = potential.ase_calculator()
            sides.append(float(displaced.get_potential_energy()))
        fd_forces.append(-(sides[0] - sides[1]) / (2 * step))
    fd_error = float(np.max(np.abs(probe_forces[0] - fd_forces)))
    checks = {"finite_energy_and_forces": bool(np.isfinite(energy) and np.isfinite(forces).all()),
              "force_finite_difference": fd_error < 1e-5}
    comparison = None
    if compare_lammps:
        from ase.calculators.lammps import Prism
        from ase.io.lammpsdata import write_lammps_data

        command = shutil.which("lmp_serial") or shutil.which("lmp")
        if command is None:
            raise RuntimeError("LAMMPS executable not found for the requested comparison")
        work = output / "lammps"
        work.mkdir()
        prism = Prism(probe.cell.array, pbc=probe.pbc)
        write_lammps_data(work / "atoms.data", probe, specorder=["C"], masses=True,
                          units="metal", atom_style="atomic", prismobj=prism)
        shutil.copy2(potential.path, work / "BNC.tersoff")
        # Fixed trusted input, not a command string supplied by a user/model.
        # Explicit file logs avoid the ASE wrapper's /dev/stdout dependency on this Mac.
        (work / "in.reference").write_text('''units metal
atom_style atomic
boundary p p f
read_data atoms.data
pair_style tersoff
pair_coeff * * BNC.tersoff C
thermo_style custom step pe
thermo 1
run 0
print "$(pe:%.16g)" file energy.txt screen no
write_dump all custom forces.dump id fx fy fz modify sort id format float %.16g
''')
        process = subprocess.run(
            [command, "-in", "in.reference", "-log", "log.lammps", "-screen", "screen.txt"],
            cwd=work, capture_output=True, text=True, timeout=30,
        )
        if process.returncode:
            raise RuntimeError(f"LAMMPS reference failed; inspect {work / 'log.lammps'}")
        other_energy = float((work / "energy.txt").read_text())
        lines = (work / "forces.dump").read_text().splitlines()
        header = next(i for i, line in enumerate(lines) if line.startswith("ITEM: ATOMS "))
        columns = lines[header].split()[2:]
        data = np.loadtxt(lines[header + 1:], ndmin=2)
        if not np.array_equal(data[:, columns.index("id")], np.arange(1, len(probe) + 1)):
            raise ValueError("LAMMPS force records have missing or unordered atom IDs")
        other_forces = prism.vector_to_ase(data[:, [columns.index(c) for c in ["fx", "fy", "fz"]]])
        comparison = {
            "executable": command, "energy_eV": other_energy,
            "energy_difference_eV": abs(other_energy - probe_energy),
            "max_force_component_difference_eV_per_A": float(np.max(np.abs(other_forces - probe_forces))),
        }
        checks["ase_lammps_agreement"] = (comparison["energy_difference_eV"] < 1e-6 and
                                          comparison["max_force_component_difference_eV_per_A"] < 1e-5)

    # Extra samples make the lattice curve useful for visual inspection.
    for a in np.linspace(float(fit.x) - 0.06, float(fit.x) + 0.06, 9):
        energy_at(float(a))
    with (output / "lattice_scan.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["lattice_constant_A", "energy_eV_per_atom"])
        writer.writerows(sorted(evaluations))
    os.environ["MPLCONFIGDIR"] = str(output / "matplotlib-cache")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    points = np.array(sorted(evaluations))
    fig, ax = plt.subplots(figsize=(6.4, 4.2), layout="constrained")
    ax.plot(points[:, 0], points[:, 1], "o-", markersize=4)
    ax.axvline(float(fit.x), color="tab:orange", linestyle="--", label=f"Minimum: {fit.x:.5f} Å")
    ax.set(xlabel="Graphene lattice constant (Å)", ylabel="Energy (eV/atom)",
           title="Lindsay–Broido 2010: pristine graphene reference")
    ax.legend()
    fig.savefig(output / "lattice_scan.png", dpi=160)
    plt.close(fig)

    result = {
        "kind": "trusted_local_development_reference", "agent_job": False, "sandboxed": False,
        "created_at": datetime.now(timezone.utc).isoformat(), "atom_count": len(atoms),
        "potential_id": potential.potential_id, "potential_sha256": potential.sha256,
        "backend": "ASE native Tersoff", "lattice_constant_A": float(fit.x),
        "energy_eV": energy, "energy_eV_per_atom": energy / len(atoms),
        "max_force_eV_per_A": float(np.linalg.norm(forces, axis=1).max()),
        "finite_difference_step_A": step, "max_finite_difference_error_eV_per_A": fd_error,
        "displaced_geometry_energy_eV": probe_energy, "lammps_comparison": comparison,
        "checks": checks, "passed": all(checks.values()),
        "python": platform.python_version(), "architecture": platform.machine(),
        "versions": {name: version(name) for name in ["ase", "numpy", "scipy", "matplotlib"]},
        "wall_seconds": time.perf_counter() - started,
        "scope": "Pristine symmetry-preserving lattice reference only; no defect/strain job or agent execution.",
    }
    (output / "reference.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"output": str(output), **result}, indent=2))
    if not result["passed"]:
        raise RuntimeError(f"Reference checks failed; see {output / 'reference.json'}")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare-lammps", action="store_true")
    args = parser.parse_args()
    run_reference(compare_lammps=args.compare_lammps)
