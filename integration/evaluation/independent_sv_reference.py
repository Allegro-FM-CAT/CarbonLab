"""Trusted host development reference, never an agent job or scored agent result.

Independent native ASE/BFGS optimization of the fixed-cell S1 reference. No LAMMPS
results are read to choose the reference value or the numerical acceptance tolerance.
"""

import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from ase.io import write
from ase.optimize import BFGS

from src.science.potential import load_carbon_potential
from src.science.structures import EQUILIBRIUM_LATTICE_A, build_graphene_candidate


def main():
    folder = Path(__file__).resolve().parents[2] / "runtime/phase6-references"
    folder.mkdir(parents=True, exist_ok=True)
    potential = load_carbon_potential()
    rows = []
    started = time.perf_counter()
    for defect in ["none", "single_vacancy"]:
        atoms = build_graphene_candidate("primitive", (4, 4), defect)
        delta = np.random.default_rng(0).normal(0, .02, (len(atoms), 3))
        atoms.positions += delta - delta.mean(axis=0)
        atoms.wrap()
        atoms.calc = potential.ase_calculator()
        optimizer = BFGS(atoms, logfile=str(folder / f"{defect}.log"), maxstep=.1)
        converged = optimizer.run(fmax=1e-5, steps=500)
        row = dict(defect=defect, converged=bool(converged), iterations=optimizer.nsteps,
                   atoms=len(atoms), energy_eV=float(atoms.get_potential_energy()),
                   max_force_eV_per_A=float(np.linalg.norm(atoms.get_forces(), axis=1).max()))
        rows.append(row)
        write(folder / f"{defect}.extxyz", atoms)
        print(json.dumps(row), flush=True)
        if not converged:
            raise RuntimeError("Independent reference did not converge; do not freeze a target")
    reference = rows[1]["energy_eV"] - rows[1]["atoms"] / rows[0]["atoms"] * rows[0]["energy_eV"]
    result = dict(scope=__doc__, backend="native ASE Tersoff/BFGS", potential_sha256=potential.sha256,
                  cell_shape="primitive", supercell=[4, 4], lattice_constant_A=EQUILIBRIUM_LATTICE_A,
                  relax_cell=False, seed=0, force_tolerance_eV_per_A=1e-5, rows=rows,
                  formation_energy_eV=reference, wall_seconds=time.perf_counter() - started)
    (folder / "independent_sv.json").write_text(json.dumps(result, indent=2) + "\n")
    print("REFERENCE=" + str(folder / "independent_sv.json"), flush=True)


if __name__ == "__main__":
    main()
