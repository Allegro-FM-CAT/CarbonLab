# Phase 3: vacancy calculations and formation energies

**Completed December 5, 2026.** Implementation: `dc2c1cb` on `feature/physics-tools`. Eight real restricted-container jobs passed: six for the formation-energy study and two separate cell-relaxation checks. At that checkpoint, **55 automated tests passed**.

**Later update:** [Phase 4 elasticity](PHASE4_RESULTS.md) is complete and the current suite has 69 tests. The measurements below remain the original Phase 3 record. On the current branch, build the `phase4` image shown below.

The calculations and comparisons are implemented and checked. Their numerical pass status does not establish experimental accuracy or a ground-state defect structure. The bare vacancy candidates retain dangling bonds, and reconstructed ring labels have not been assigned.

## Method and candidate definitions

- **Model:** the unchanged, hash-checked Lindsay-Broido 2010 carbon parameters in `BNC.tersoff`, alias `tersoff_c`.
- **Main comparison:** 4×4 primitive parent cells (32 atoms), periodic in-plane, fixed pristine lattice constant **2.49204894 Å**, fixed **20 Å** vacuum cell height, free atomic motion. The lattice constant comes from the recorded native-ASE reference minimum; it is an implementation default, not a paper setting.
- **Relaxation:** CG; at most 500 iterations; requested maximum atomic force ≤0.01 eV/Å. Starting coordinate perturbations have standard deviation 0.02 Å with seed 42. Convergence is checked from final force arrays, not exit status or a log claim.
- **SV:** remove one deterministic central parent atom.
- **DV 0:** remove that atom and one adjacent neighbor; no local bond-closure seed.
- **DV 1:** remove the same adjacent pair and start its two neighboring atom pairs at **1.65 Å** separation. These are starting positions, not constrained final bond lengths. All atoms then relax freely.
- **Size check chosen before execution:** repeat pristine and SV in a 6×6 primitive parent cell (72 atoms), with the same lattice, model and relaxation conditions.

Every run records the removed parent indices, surviving atom map, initial/final structures and numerical arrays, potential hash, image ID, backend/package versions, settings and validation. Variants 0 and 1 are implemented; optional variants 2 and 3 remain rejected.

## Measured results

`E_form = E_defect - (N_defect / N_pristine) * E_pristine`, in **eV per defect**, using the matching checked pristine run at each size.

| Candidate | Parent / remaining atoms | Formation energy (eV) | Final max force (eV/Å) | Iterations | Two-coordinate atoms* |
|---|---:|---:|---:|---:|---:|
| SV, 4×4 | 32 / 31 | 0.593620 | 0.003330 | 26 | 3 |
| DV 0, unseeded | 32 / 30 | 0.885572 | 0.003469 | 26 | 4 |
| DV 1, bond-seeded | 32 / 30 | 10.886207 | 0.002898 | 42 | 0 |
| SV, 6×6 | 72 / 71 | 0.545223 | 0.003423 | 31 | 3 |

*Coordination uses a 1.85 Å neighbor cutoff. Three-coordinate atoms alone do not establish a particular ring reconstruction.

The unseeded DV candidate is lower than the bond-seeded candidate by **10.000635 eV** for these local states. This ranks these two calculated candidates; it is not a claim about the relative energies of named V2(5-8-5) and V2(555-777) structures.

The 6×6 minus 4×4 SV formation-energy change is **−0.048397 eV**. This is one size-sensitivity measurement, not proof of infinite-size convergence. The six jobs took about **5.78 seconds** in total submit-job wall time, excluding image building, analysis and independent checks.

![Actual formation energies for the calculated vacancy candidates](../evals/worker/phase3_formation_energies.png)

The unusually low bare-vacancy values are preserved as measured. These candidates have different topology/conditions from reconstructed defects reported in the review; the selected potential was fitted primarily to lattice dynamics. Independent implementation agreement does not establish physical accuracy. Do not tune parameters to reproduce the literature ranges or present these values as validated experimental predictions. See the [source/method notes](../reference-paper/carbon_method_notes.md).

## Independent checks and comparison guards

- All six main jobs passed seven checks each: isolation, structured output/atom map, connected geometry, fixed vacuum, fixed cell, maximum force and non-increasing energy.
- Native ASE independently evaluated every actual final LAMMPS geometry. Maximum energy difference: **2.28e-13 eV**; maximum force-component difference: **3.04e-13 eV/Å**.
- Separate primitive and rectangular SV jobs tested variable in-plane cell relaxation with fixed vacuum. They passed in 198 and 109 iterations, with residual in-plane stress **0.000323** and **0.000442 N/m**, respectively. These runs are excluded from the fixed-cell formation-energy comparison.
- Formation analysis requires approved, successfully executed and validated runs; unchanged saved-file hashes; matching parent cell, potential, image, method and boundary/convergence convention; and an explicitly supplied matching pristine reference. Missing/mismatched references or changed arrays fail before analysis artifacts are written.
- Force, geometry, hash and reference failures are covered by tests. No full-system self-correction demonstration is claimed: these eight numerical jobs all passed. Phase 5 still needs a genuine failed/corrected agent workflow.

The optional cell relaxation uses independent `x`, `y` and `xy` targets for a defect, following the [LAMMPS box/relax interface](https://docs.lammps.org/fix_box_relax.html). Fixed-cell runs intentionally retain residual stress; zero-stress acceptance is not applied to a fixed-strain calculation.

## Reproduce and connect

From the repository root with Colima/Docker running:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-physics.txt
docker build -f docker/Dockerfile -t carbonlab-worker:phase4 .
python -m src.worker.defect_study
```

This runs the six-job formation study and creates a new manifest under ignored `runtime/defect-studies/`. It is an explicitly invoked numerical-development harness with `InMemoryStore`, not the Streamlit approval or durable-memory demonstration. The two additional variable-cell diagnostics are recorded in the evidence file; they are not part of this six-job command.

Tian can keep the existing submission/validation connection and call the new analysis method after all selected runs pass:

```python
jobs = PhysicsJobTools(store)  # Same store as the controller.
# Submit and validate the specs in the approved plan; collect their run IDs.
artifacts = jobs.analyze_result(run_ids)  # Include pristine references and defect runs.
```

Analysis saves per-defect JSON, a comparison JSON/CSV and the plot through `ExperimentStore`. Reference run IDs and the formula remain in the output. Tian still needs to connect analysis into the agent/report flow; no automatic production approval is supplied by the CLI harness. Keep real/fake data separate and test combined code before the final merge.

The current default image tag is `carbonlab-worker:phase4`; rebuild after updating the checkout. Original image/results remain historical evidence. Strain energy is now supported; MD, optional DV variants 2-3 and saved-structure reuse remain rejected. No shared-contract edit was needed for Phases 3-4.

## Saved evidence

- [Machine-readable settings, results, checks, versions and output hashes](../evals/worker/phase3_defects.json)
- [Formation-energy CSV](../evals/worker/phase3_formation_energies.csv)
- Original local manifest: `runtime/defect-studies/defects-study-9c76b747/summary.json`.
- Pristine references: `run-50e5ce95d9cd48a7` (4×4), `run-e426774a9b994ab0` (6×6). Defect and diagnostic run IDs are in the evidence file.

Phase 4 is now complete. **Phase 5: reuse and full tool integration** is next; the agent correction example and combined evaluation remain open.
