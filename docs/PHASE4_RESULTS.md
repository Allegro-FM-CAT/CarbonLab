# Phase 4: small-strain Young's modulus

**Completed December 5, 2026. Implementation: `d8fdc62`.** Ten real restricted-container strain series were executed: **eight accepted results and two earlier failed trials**, both retained. All **69 automated tests** pass.

## Method

- Rectangular 3×3 parent cells: 36 pristine atoms, 35 for SV, 34 for each DV candidate. The parent x axis is zigzag; y is armchair. Defect references may acquire a small shear tilt; the loading directions remain these Cartesian parent axes.
- Same pinned Lindsay-Broido 2010 carbon potential. Each series first relaxes atomic positions and all in-plane normal/shear stresses at zero strain, with fixed 20 Å cell height.
- Seven signed axial strain points. At each point the axial dimension is prescribed; atomic positions, the transverse dimension and the xy tilt relax. The reference is reused for the zero point. The final saved structure is the relaxed reference, not the last strained state.
- CG, at most 500 iterations per minimization. The entire multi-point container job retains the 300-second host wall limit, 2 CPUs, 2 GB RAM, offline/non-root/read-only restrictions and one active job. Reference and per-point iteration counts are recorded separately.
- Seven accepted series use ±1% with a 0.001 eV/Å maximum-force criterion. DV 1/armchair uses ±0.25% and 0.0001 eV/Å after the documented failed trials. These per-case starting settings are now in the reproduction harness; it does not silently retry a failed production plan.

Fit `U(epsilon)-U0 = a*epsilon^2 + b*epsilon + c`. Then `Y_2D = (2*a/A0)*16.02176634 N/m`. A second estimate comes from the slope of nominal axial stress. The lateral-length factor converts Cauchy stress to nominal stress before that comparison.

Only the effective 3D value uses `Y_3D = Y_2D / h`, with **h = 0.335 nm**. The simulation vacuum height is not physical graphene thickness. Laterally clamped data fail the transverse-stress check even if their energy curve fits well.

## Accepted results

| Candidate | Zigzag Y₂D (N/m) | Armchair Y₂D (N/m) | Effective 3D, zigzag / armchair (TPa) |
|---|---:|---:|---:|
| Pristine | 354.805 | 354.893 | 1.05912 / 1.05938 |
| Single vacancy | 303.092 | 296.762 | 0.90475 / 0.88586 |
| DV 0, unseeded | 300.313 | 233.141 | 0.89646 / 0.69594 |
| DV 1, bond-seeded | 312.584 | 303.328* | 0.93309 / 0.90546* |

*Narrower ±0.25% window and tighter force convergence; all seven points were recomputed. The same fit acceptance criteria apply to every accepted series. Per-run conditions are saved in the CSV/JSON.

![Accepted 2D Young's moduli](../evals/worker/phase4_moduli.png)

These are 0 K responses of finite periodic local candidate structures. Bare vacancies remain undercoordinated, reconstructed ring identities have not been assigned, and no experimental defect-modulus accuracy or global-minimum claim is made. The Lee experiment is context, not a fitting target.

## Checks and independent verification

Every accepted series passed **19 checks**, including reference geometry/force/stress, typed arrays and atom maps, unchanged neighbor topology, fixed axial strain and vacuum, pointwise forces, transverse/shear stress, positive curvature, fit quality, cubic contribution, window stability and energy/stress agreement.

Pilot criteria, set before the initial real batch and not loosened to accept a result:

| Check | Criterion |
|---|---|
| Reference and free transverse/shear stress | ≤0.05 N/m |
| Atomic force | ≤the requested tolerance at the reference and every point |
| Quadratic R² | ≥0.995 |
| Cubic energy fraction at the window edge | ≤5% |
| Curvature change after omitting outer points | ≤5% |
| Energy-curvature versus stress-slope modulus difference | ≤3% |

The accepted fits have **R² ≥0.999911** and energy/stress modulus differences below **0.011%**. One tightened reference reached its 500-iteration cap but met the declared maximum-atomic-force and residual-stress checks; the cap alone was not treated as proof of convergence.

Native ASE independently evaluated all **70 saved strain snapshots**, including the failed trials: maximum energy difference **3.98e-13 eV**, force-component difference **3.39e-13 eV/Å**, and 2D stress difference **3.05e-7 N/m**. Separately, a four-atom periodic pristine ASE/BFGS calculation at ±0.1% gave **354.869 / 354.870 N/m**, agreeing with the two LAMMPS series within **0.02%**. This host calculation is an independent development check, not an agent job.

## Retained failure and correction

The original DV 1/armchair series developed strong out-of-plane deformation at −1% (span about 0.716 Å), hit 500 iterations and missed the force limit. Its quadratic R² was 0.933; it is excluded from the accepted table. A ±0.5% rerun with tighter force tolerance still failed, with about 0.417 Å span at its compression endpoint. The ±0.25% rerun passed, with R² **0.999996**, preserving the original acceptance thresholds.

- Initial failed run: `run-cf0a8c32423b4cff`.
- First correction, still failed: `run-f15e723197024072`.
- Accepted second correction: `run-9a66ed54535a445a`.

![Retained failed trials and corrected narrow-window response](../evals/worker/phase4_correction_history.png)

The corrections were selected by the operator/Codex during numerical development. This is genuine failed/corrected simulation evidence, **not** the completed LLM-agent self-correction feature demonstration. Tian still needs to show the agent choosing and executing a justified revision.

## Files and reproduction

- [Comparison CSV](../evals/worker/phase4_moduli.csv) and [plot](../evals/worker/phase4_moduli.png).
- [Pristine energy/stress fit](../evals/worker/phase4_pristine_zigzag_fit.png) and [corrected DV 1/armchair fit](../evals/worker/phase4_dv1_armchair_fit.png).
- [Full settings, ten execution/validation records, point data, hashes and independent checks](../evals/worker/phase4_elasticity.json). Accepted per-point CSVs are in `evals/worker/phase4_points/`.
- Original local manifests: `runtime/elastic-studies/elastic-study-8b8773f1/summary.json`, `correction.json`, `correction_2.json`. Raw NPZ arrays, point structures and LAMMPS inputs/logs are under each recorded `runtime/runs/<run_id>/`.

From the repository root:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-physics.txt
docker build -f docker/Dockerfile -t carbonlab-worker:phase4 .
python -m src.worker.elastic_study
```

The current harness uses the pilot-established windows above and should reproduce eight accepted series; the saved initial failures remain separate evidence. It uses `InMemoryStore` and operator-invoked test approval. Actual numerical files persist, but it does not demonstrate Streamlit approval or durable experiment memory.

## Tian's connection point

The same `PhysicsJobTools(store)` supports `strain_energy` specs and `analyze_result(run_ids)`. Analyze strain groups separately from formation-energy groups. Validation returns `Y_2D_N_per_m`, `Y_3D_TPa`, explicit units/thickness and diagnostic values; `E_2D` is a compatibility alias for the shared example. Analysis saves JSON, point/comparison CSVs and fit/comparison plots through the store.

Completed validated runs remain analyzable after their plan becomes `superseded`; **new submission still requires an approved matching plan**. Comparison across approved revisions can use different reported windows/tolerances within the same study/cell/method/image/potential, with every accepted series passing the same checks. This permits a useful correction without rerunning seven already-passing cases.

Connect the analysis call and display to the controller/report, test the real SQLite/approval workflow, and replay the retained failure through the agent if used for the correction demo. MD, optional DV variants 2-3 and saved-structure reuse remain unsupported. Phase 5 is next; full integration/evaluation is still pending.

Implementation references: [LAMMPS box/relax](https://docs.lammps.org/fix_box_relax.html), [LAMMPS elasticity guidance](https://docs.lammps.org/Howto_elastic.html), and the locally installed ASE `FrechetCellFilter`/BFGS API for the independent check. Source-paper interpretation is in the [method notes](../reference-paper/carbon_method_notes.md).


**Later update:** Phase 5 now supports checked saved-relaxation reuse and the combined tool connection. Use [the current H2 handoff](PHASE5_INTEGRATION.md) and `carbonlab-worker:phase5`; the Phase 4 values/image above remain the historical measurement record.
