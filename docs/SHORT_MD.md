# Short MD and NVE conservation

**✅ Implemented and checked December 5, 2026.** Original code: `2e40e33`; original agent base: `8b00db7`. The [latest review](TIAN_UPDATE_REVIEW.md) checks the optional adapter against Tian `6b23458` with 262 combined tests. Tian's published live core evaluation uses its separate older physics snapshot; it does not include MD.

## What the tool does

1. Loads a **checked saved relaxation** by run ID. The existing store, hash, identity, numerical and path checks still apply. It preserves the actual saved cell, including small shear tilts.
2. Creates reproducible three-dimensional velocities with zero initial center-of-mass motion. The velocity seed is recorded.
3. Optionally runs fixed-cell NVT thermostat startup, then removes that thermostat and runs fixed-cell NVE. No velocity rescaling, momentum fix or barostat is applied during NVE.
4. Saves every step’s temperature, potential/kinetic/total energy and in-plane pressure, plus a bounded sampled trajectory with positions, velocities, forces and parent atom IDs.
5. Checks the measured NVE energy history and produces JSON, CSV and plots. The same approval, offline Docker, CPU/memory/time, atom and path limits apply.

The default pilot is **0.25 fs, 300 K startup target, 100 NVT steps + 300 NVE steps**: 0.025 ps startup and 0.075 ps NVE. The thermostat damping time stays fixed at 0.025 ps in timestep-refinement tests. Total requested MD steps remain capped at **1,000**, atoms at 128, CPUs at two, memory at 2 GiB and wall time at 300 s.

The method follows LAMMPS’s [velocity initialization](https://docs.lammps.org/velocity.html), [NVT thermostat](https://docs.lammps.org/fix_nh.html), [NVE velocity-Verlet integrator](https://docs.lammps.org/fix_nve.html) and [structured time output](https://docs.lammps.org/fix_ave_time.html). Unit constants match the measured LAMMPS 29 Sep 2021 Update 2 backend’s [`metal` constants](https://github.com/lammps/lammps/blob/stable_29Sep2021_update2/src/update.cpp#L163). No potential parameters were changed.

## Energy-drift check

Only the **NVE segment**, including its initial reference point, is scored. The free three-dimensional atoms use the [LAMMPS temperature convention](https://docs.lammps.org/compute_temp.html) with 3N−3 degrees of freedom. Physical total energy is `potential + kinetic`; energy added during thermostat startup is excluded.

```text
thermal scale = 0.5 × (3N − 3) × kB × target temperature
peak fraction = max |E(t) − E(start of NVE)| / thermal scale
pass when peak fraction ≤ 0.01
```

The **1% thermal-scale guard was recorded before the pilots**. The large negative cohesive energy is not used as the denominator. Outputs also report signed endpoint change per atom, peak change per atom and fitted slope in eV/atom/ps. The slope is descriptive over this short window, not a long-time extrapolation.

Other checks cover exact approved steps/time units, finite arrays, source/cell/atom-map consistency, endpoint snapshots, `PE + KE = total`, velocity/kinetic-energy/temperature consistency, sampled overlaps and atoms leaving the nonperiodic cell, and actual container isolation. MD does not use the minimization force threshold or require potential energy to decrease. A drift-only failure allows `reduce_timestep`; corrupted metadata/arrays do not.

## Measured results

Pristine graphene uses a rectangular 3×3 parent, 36 atoms, and seed 42. The first three rows use the same physical startup/NVE durations. Their time-step counts differ accordingly.

| Case | Timestep | Startup / NVE steps | Peak deviation as % of thermal scale | Outcome |
|---|---:|---:|---:|---|
| Finer | 0.125 fs | 200 / 600 | **0.01183%** | Passed |
| Nominal | 0.25 fs | 100 / 300 | **0.04738%** | Passed |
| Coarser | 0.5 fs | 50 / 150 | **0.18956%** | Passed |
| Separate large-step stress probe | 2 fs | 0 / 50 | **4.16887%** | Failed; retained |

Halving the timestep reduced the measured peak error by about fourfold in this test. The nominal peak is **1.786e-5 eV/atom**. Its fitted slope is about **−7.30e-6 eV/atom/ps**.

**300 K is the initial/thermostat target.** The very short nominal NVE segment averages about **174.8 K**. Startup is not sufficient to claim an equilibrated 300 K state. These runs demonstrate integration/conservation; they do not measure equilibrium thermodynamics, thermal conductivity, diffusion, melting or tensile strength.

![Nominal temperature and energy history](../evals/worker/md_nominal_history.png)

## Agent, memory and correction check

The optional adapter uses Tian’s existing graph, approval interrupt, SQLite and report checks. It does not add another controller or change the shared schema. MD request fields and `Correction.reduce_timestep` already existed. Static planning delegates to the original decider.

A separate **scripted-model** integration test copied a completed SQLite study, recalled its checked 35-atom single-vacancy relaxation, showed the MD timestep/temperature/counts/seed/source for approval, and ran real jobs:

| Timestep | NVE steps | Duration | Peak thermal-scale deviation | Outcome |
|---:|---:|---:|---:|---|
| 2 fs | 50 | 0.10 ps | 4.29506% | Failed |
| 1 fs | 50 | 0.05 ps | 1.07386% | Failed |
| 0.5 fs | 50 | 0.025 ps | 0.26425% | Passed |

The graph selected the allowed smaller-timestep correction twice, saved plan revisions and retained both failures. A checked MD summary, plot and CSV were attached to the final report/notebook. The correction retains 50 steps, so its physical duration shortens; it is distinct from the equal-duration refinement experiment above. No live provider call occurred in this test.

![Refinement and scripted corrections](../evals/worker/md_timestep_checks.png)

**Verification:** 99 science/worker tests and 228 combined tests passed; the separately enabled Docker/UI test remains skipped in the offline suite. Independent native ASE checks on sampled dynamic configurations agreed with LAMMPS within **3.5e-13 eV** in energy and **3.4e-13 eV/Å** in force components. Single-point agreement and trajectory-conservation checks establish different things; both are recorded.

Two development failures are retained separately: the first reader rejected a legitimate duplicate step-zero record, and the first vacancy trial lost a tiny tilt through ASE’s automatic skew tolerance. The reader now verifies the duplicate; the writer always preserves the full triclinic cell. Verification tolerances were not loosened.

## Files and commands

- [Measured evidence, checks, histories and hashes](../evals/worker/md_results.json).
- [Nominal CSV](../evals/worker/md_nominal_thermo.csv), [corrected vacancy CSV](../evals/worker/md_vacancy_corrected_thermo.csv), [history plot](../evals/worker/md_nominal_history.png) and [timestep plot](../evals/worker/md_timestep_checks.png).
- Local final pilot: `runtime/md-studies/b39cd953/summary.json`.
- Local graph/SQLite/trace/report: `runtime/md-agent-check/20261205-155637-170948/`.
- Individual run files: `runtime/runs/<run_id>/md.npz`, `trajectory.extxyz`, `md_summary.json`, `md_thermo.csv`, `md_history.png`, inputs/logs, initial/final snapshots and reuse provenance. Failed trials keep their raw arrays/checks and are excluded from accepted analysis.

The current full-capability image is `carbonlab-worker:md1`; the measured immutable ID is `sha256:a306d076e322a61883f785d84732d23f537d1e27912f215155a9b7a2e5bfe4bb`.

From Li’s checkout, with the existing Colima runs mount:

```bash
docker build -f docker/Dockerfile -t carbonlab-worker:md1 .
python -m src.worker.md_study
```

For the optional combined agent/UI:

```bash
python integration/prepare_md.py --destination runtime/integration/md-ready
```

In that combined copy, install both requirements files, use the original absolute runtime path for the Colima mount, and configure the provider privately. Enable `CARBONLAB_JOB_MODE=docker` and `CARBONLAB_ENABLE_MD=1`, then start Streamlit normally. First complete a relaxation study if the real database has no checked relaxation; then ask for short MD from the earlier structure. The MD plan table displays its actual dynamics settings before approval.

The adapter is [integration/md_decider.py](../integration/md_decider.py); [the small service patch](../integration/tian-md.patch) is for Tian’s review. The core Phase 6 driver still selects the separate `carbonlab-worker:phase5` tag and freezes its actual image ID at evaluation start. Keep that existing image on Li’s Mac; do not retag the MD build as `phase5`. Another machine can build the historical core image from checkpoint `23159b8` when reproducing that candidate protocol. MD does not change the core task/reference JSON or add scored runs to that comparison.

**Next:** finish the remaining joint work in [issue #2](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2); Tian's provider/core-evaluation evidence is now published. Live MD decisions are optional follow-up evidence; the completed MD checks use a scripted model.


## Requested 5 fs total-duration check — completed

Li clarified that **5 fs is the total simulation duration**. The ordinary MD tool ran **20 steps at 0.25 fs**: 5 startup steps (**1.25 fs**) followed by 15 NVE steps (**3.75 fs**). The saved thermodynamic history records steps 0–20 and ends at exactly **0.005 ps = 5 fs**. It reused the checked 36-atom pristine relaxation, with the same potential and seed as the earlier nominal pilot.

Run **`run-2fc7de4d587848d9`** completed in the restricted worker and passed all eight validation checks. Peak NVE energy deviation was **0.0534481% of the target thermal kinetic-energy scale**, below the **1%** guard; the raw peak change was **0.000725414 eV**, or **2.01504e-5 eV/atom**. This very short run is a numerical sanity check, not an equilibrated thermal-property measurement.

[Result and checks](../evals/worker/md_duration_5fs.json), [CSV](../evals/worker/md_duration_5fs_thermo.csv), [plot](../evals/worker/md_duration_5fs_history.png). Full local outputs are in `runtime/runs/run-2fc7de4d587848d9/`. Reproduce from this checkout with `python integration/md_5fs_duration.py`; it uses the existing checked source and normal MD interface. No production limit was changed and no live model was used.

## Earlier timestep misinterpretation — retained development data

Codex initially misinterpreted Li’s **5 fs duration** request as a **5 fs timestep**. The following stress-test data are retained for audit; they do not answer the corrected duration request. The normal API refused that timestep because its maximum remains **2 fs**. A separate development-only LAMMPS test under that mistaken interpretation used the same restricted/offline/non-root container profile; no production schema or limit was changed and no accepted agent Job was created.

The test reused the nominal pilot’s exact pristine source and velocity seed 43, with the same physical startup/NVE durations: **5 startup + 15 NVE steps** at 5 fs, versus **100 + 300 steps** at 0.25 fs. Both have 0.025 ps startup and 0.075 ps NVE. Thermostat damping remains 0.025 ps.

| Timestep | Peak NVE deviation (% target thermal energy) | 1% guard |
|---|---:|---|
| 0.25 fs | 0.04738% | Passed |
| 5 fs, development stress test | **26.52779%** | **Failed** |

LAMMPS completed that **100 fs total trajectory at a 5 fs timestep**, but completion did not establish numerical acceptance. Its peak total-energy change was **0.36004 eV**, or **0.0100012 eV/atom**. The default stays 0.25 fs; the normal maximum stays 2 fs.

[Comparison plot](../evals/worker/md_5fs_comparison.png), [raw CSV](../evals/worker/md_5fs_thermo.csv), [request/assessment/isolation evidence](../evals/worker/md_5fs_stress.json). Local files: `runtime/runs/run-00e4e4a1ad1b4938/`. The reproducible fixed development script is `integration/md_5fs_stress.py`; it is outside normal agent execution and does not register a reusable experiment.
