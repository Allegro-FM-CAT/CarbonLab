# Pristine graphene relaxation demo

This reviewed excerpt comes from the live Streamlit study `study-3e9dbd43` and its checked Docker run `run-d3557c7841e142c1`.

CarbonLab relaxed a pristine rectangular 3×3 graphene cell with 36 atoms using the classical Lindsay–Broido optimized Tersoff potential. The plan used conjugate gradient with a 500-iteration limit, a force tolerance of 0.001 eV/Å, in-plane cell relaxation, and fixed vacuum.

| Checked measurement | Result |
|---|---:|
| Iterations | 103 |
| Maximum residual force | 2.83 × 10⁻⁴ eV/Å |
| Lattice constant | 2.492 Å |
| In-plane area | 96.81 Å² |
| Residual 2D stress | 5.51 × 10⁻⁵ N/m |

The residual force was below the requested tolerance. These values describe a single static relaxation with the selected classical potential.

The run's `snapshot_summary.json`, `snapshot_summary.csv`, and `snapshot_checks.png` are available in the private acceptance evidence. Use this excerpt for the archived study. For new footage, use the actual run ID and checked measurements shown in the app.
