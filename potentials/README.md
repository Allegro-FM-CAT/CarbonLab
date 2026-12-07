# Selected carbon potential

**Model:** Lindsay-Broido 2010 optimized Tersoff. **Shared API alias:** `tersoff_c`.

`BNC.tersoff` is an unchanged copy from the official LAMMPS repository. Its header explicitly attributes the carbon interactions to Lindsay and Broido, Phys. Rev. B 81, 205441 (2010), DOI: [10.1103/PhysRevB.81.205441](https://doi.org/10.1103/PhysRevB.81.205441). Preserve the upstream header and accompanying `LAMMPS_COPYING`.

[Provenance](provenance.json) records the exact upstream revision, download URL and file SHA-256. `src/science/potential.py` resolves `tersoff_c` to this pinned file and checks its SHA-256. The restricted worker records the potential identity with its run results. Runtime loading/checking and independent ASE/LAMMPS consistency checks are implemented; see the method notes for scientific limits.

For one carbon atom type in LAMMPS:

```lammps
units metal
pair_style tersoff
pair_coeff * * /path/to/BNC.tersoff C
```

Only carbon is part of our application. With this mapping, the B/N entries are unused. The `C C C` entry has `h = -0.930` and `B = 430.0 eV`, matching Table 3 of the saved Lindsay-Broido manuscript (PDF p. 10). No parameters were edited or generated from OCR.

The LAMMPS build needs the MANYBODY package. `metal` units use eV, Å and ps. See the official [Tersoff documentation](https://docs.lammps.org/pair_tersoff.html) and [units documentation](https://docs.lammps.org/units.html).

ASE's native Tersoff calculator can load LAMMPS-format parameters using `Tersoff.from_lammps(...)`. If that fallback is used, compare its energy and forces with the LAMMPS backend on the same geometry before treating them as interchangeable. See [ASE documentation](https://docs.ase-lib.org/ase/calculators/tersoff.html).

Scientific conditions and limitations are in [the method notes](../reference-paper/carbon_method_notes.md). Next implementation tasks are in [the properties roadmap](../docs/PROPERTIES_ROADMAP.md).
