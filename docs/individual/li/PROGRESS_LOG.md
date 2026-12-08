# Li Yang - Working Progress Record

**Project:** CarbonLab, CSCI 599 HW4. **Role:** properties/science tools and execution worker.

**Updated:** December 5, 2026, Pacific time. **Branch:** `feature/physics-tools`.

This is Li's ongoing development record. The separate [PROCESS_LOG.md](PROCESS_LOG.md) is the short individual submission draft. Keep long notes here so that draft stays within 200-300 words. Tian prepares her own individual log; these files describe Li's contribution only.

**Markers:** ✅ Done and checked; 🔄 working now; ⬜ to do. A completed implementation or test does not mean Li has personally reviewed every generated line. Actual personal review and learning should be added by Li.

## Assignment requirement

HW4, Section 6, pages 8-9, and Section 7, page 10, require a separate 200-300-word `PROCESS_LOG.md` from each member. It covers AI tools used, development narrative, AI-generated code disclosure, verification and learning. Team deliverables 1-4 are shared. Follow any separate Academic Integrity template supplied by the instructor when preparing the final version.

Source: [local HW4 description](../../../../Assignment_4_Description.pdf). This link works in Li's project folder; the assignment PDF is outside the public repository.

## Completed record

All entries below are dated **December 5, 2026**. No personal working hours are claimed; add actual time if you tracked it.

| Status | Work and decision | Evidence | Assistance / ownership |
|---|---|---|---|
| ✅ Done | Prepared the carbon source list, starter evidence and method notes; kept source PDFs local. | Commit `e572fff`; `reference-paper/` | Li supplied the papers and scientific direction; Codex prepared the source pack and notes. |
| ✅ Done | Selected Lindsay-Broido 2010 optimized Tersoff for the carbon-only scope; saved the unchanged potential, hash, upstream revision and license. | Commit `1db099f`; [potential provenance](../../../potentials/provenance.json) | Li approved the model choice; Codex retrieved and recorded the files. The parameterization is third-party work. |
| ✅ Done | Synchronized the additive store reads needed to connect to Tian's interface. | Commit `ca2d10c`, based on Tian's `c511dc9`; `src/memory/store.py` | Tian's shared interface contribution, incorporated on Li's branch. `InMemoryStore` remains a test stand-in. |
| ✅ Done | Added graphene builders, lattice/energy reference calculations, force finite differences and ASE/LAMMPS comparison. | Commit `e69f86e`; `src/science/`; `tests/test_science_foundation.py` | Codex generated code and executed checks under Li's direction. These host calculations are development references. |
| ✅ Done | Organized the properties implementation schedule and status markers. | Commits `e69f86e`, `78025e0`; [implementation plan](../../PROPERTIES_IMPLEMENTATION_PLAN.md) | AI-assisted planning; estimates are not recorded personal effort. |
| ✅ Done | Implemented the restricted Docker worker, store-backed job adapter, output validation and artifact records. | Commit `06b5cfc`; `src/worker/`, `src/security/paths.py`, `src/science/validation.py` | Codex generated substantial code/configuration and tests. Shared contracts were unchanged. |
| ✅ Done | Used Colima's Docker Engine after Docker Desktop's helper warning persisted. Built the Linux ARM64 worker and ran the first actual container relaxation. | Commit `06b5cfc`; [H1 handoff](../../PHASE2_HANDOFF.md); [smoke-check evidence](../../../evals/worker/phase2_smoke.json) | Codex set up the runtime and executed the pilot. macOS protections remained enabled. |
| ✅ Done | Prepared H1 connection code and Tian's combined-test checklist. | [H1 handoff](../../PHASE2_HANDOFF.md) | Ready for integration; this does not claim that Tian's UI/SQLite workflow has already run with the real tools. |
| ✅ Done | Reviewed Tian's issue #1 fixes; applied her isolated shared `memory` provenance commit and tested both branches separately. | Tian `d71c534` applied as Li `827ed1b`; [review notes](../../ISSUE1_REVIEW.md) | Tian authored the fix. Codex reviewed/synced it and ran 42 Li tests and 137 agent-branch tests. Erratum indexing on Tian's machine and Lee page cleanup remain open. |
| ✅ Done | Updated the GitHub issue checklist and sent Tian the review/real-worker handoff for follow-up. | [Issue #1 update tagging Tian](https://github.com/Allegro-FM-CAT/CarbonLab/issues/1#issuecomment-7446078941) | At Li's request, Codex posted the verified results and five remaining paper/worker tasks. This records the handoff, not completion of Tian's open tasks. |
| ✅ Done | Made the Docker CLI independent of Desktop using standalone Homebrew build/keychain plugins; verified Desktop app/helpers were removed and Colima still responded. | Worker Dockerfile build check passed; Colima Engine `29.5.2`; Desktop helper services and active binaries absent | Codex prepared configuration backups and a targeted helper cleanup script. The administrator step required Li's Mac password. Colima data and the worker image were preserved. |
| ✅ Done | Completed Phase 3: recorded vacancy candidates, extended relaxation/checks, added formation-energy analysis and produced the selected size comparison and plot. | Implementation `dc2c1cb`; [results and run IDs](../../PHASE3_RESULTS.md); [measured evidence](../../../evals/worker/phase3_defects.json) | At Li's request, Codex generated the code/tests and executed six formation-study jobs plus two cell diagnostics. All passed; 55 automated tests passed. Independent ASE checks reproduced all six main final geometries' energies/forces. |
| ✅ Done | Phase 4 real small-strain calculations, checked Young's moduli and retained numerical correction | Implementation `d8fdc62`; [results](../../PHASE4_RESULTS.md); study `elastic-study-8b8773f1`; failed runs `run-cf0a8c32423b4cff` / `run-f15e723197024072`; accepted correction `run-9a66ed54535a445a` | Ten series executed; eight accepted and two failed trials retained. Codex selected the numerical corrections and ran the checks; this is not an autonomous-agent correction demonstration. |

## Verification recorded so far

| Check | Measured result | What it establishes / limitation |
|---|---|---|
| Force finite differences | Maximum component error about `3.87e-9 eV/angstrom` | Development check of energy/force consistency. |
| Actual container relaxation | 32 atoms; 54 iterations; final maximum force `0.0023427 eV/angstrom`, requested limit `0.01` | The real pristine relaxation converged for this small pilot. |
| Pilot energy and geometry | `-7.97770183 eV/atom`; lattice constant `2.49205074 angstrom` | Measured Lindsay-Broido results for this setup, not experimental values. |
| Worker/science validation | All 7 checks passed | Isolation, structured arrays, pristine geometry, fixed vacuum, force, decreasing energy and residual stress. |
| Native ASE check of the container's final geometry | Energy difference `5.68e-14 eV`; maximum force-component difference `2.32e-13 eV/angstrom` | Independent numerical implementation comparison on the actual final geometry. |
| Real container input rejection | Unknown `shell` field rejected; exit code 2; calculation did not start | Container input boundary works for this probe; not the required three full-agent injection evaluations. |
| Automated tests | 36 passed after Phase 2 | Includes authorization, paths, runner lifecycle and numeric validation. Fixtures are not real experimental results. |
| Tests after shared-format sync | 42 Li tests and 137 Tian-branch tests passed separately | Compatibility review; not a merged real-worker agent workflow. |
| Phase 3 formation energies | SV 4×4: `0.593620 eV`; DV 0: `0.885572 eV`; DV 1: `10.886207 eV`; SV 6×6: `0.545223 eV` | eV per defect, matching fixed-cell pristine references. Bare candidates retain dangling bonds. No ring labels or experimental-accuracy claim. |
| Phase 3 size and implementation checks | SV size change `-0.048397 eV`; maximum native ASE/LAMMPS difference `2.28e-13 eV` and `3.04e-13 eV/angstrom` | One size check is not proof of convergence. Agreement checks the implementations, not physical defect-energy accuracy. |
| Phase 3 tests and cell diagnostics | 55 automated tests pass; two additional primitive/rectangular variable-cell jobs pass | Includes parent-map, hash-integrity and reference-compatibility tests. The cell diagnostics are excluded from fixed-cell formation energies. |
| Phase 4 moduli | Pristine `354.805 / 354.893 N/m`; SV `303.092 / 296.762`; DV0 `300.313 / 233.141`; DV1 `312.584 / 303.328` (zigzag / armchair) | Rectangular 3×3 parent, 36 atoms before removal. Effective 3D values use 0.335 nm, not vacuum height. Candidate/finite-cell limitations remain. |
| Phase 4 failure/correction | DV1/armchair failed at ±1% and ±0.5%; accepted at ±0.25%, force tolerance `1e-4 eV/angstrom`, R² `0.999996` | Every point was rerun; acceptance thresholds were unchanged. The agent still needs to choose/execute its own justified correction in combined testing. |
| Phase 4 independent checks | Native ASE pristine `354.869 / 354.870 N/m`, within 0.02% of the series; 70 saved point energies, forces and stresses independently checked | Trusted host/BFGS development check, not an agent job. All 69 automated tests pass, including clamped-stress rejection and data-integrity checks. |

Original scientific run: `run-43f20d24b12c47af`. Full outputs are local under ignored `runtime/runs/`; the committed smoke-check record includes metadata, checks and output hashes. The pilot uses `InMemoryStore` for controller testing. Neither a Streamlit approval demonstration nor durable experiment recall is claimed.

## Phase tracker and remaining evidence

| Status | Next contribution | Evidence to add after completion |
|---|---|---|
| ✅ Done | Phase 3: vacancy/divacancy candidates, relaxation and formation energies; selected larger-cell comparison | Started and completed Dec 5. [Results](../../PHASE3_RESULTS.md) include actual run IDs, measured values, reference conditions and topology/model limitations. |
| ✅ Done | Phase 4: small-strain elasticity and plots | Started and completed Dec 5. [Results](../../PHASE4_RESULTS.md) include eight accepted responses, two failed trials, accepted correction, independent checks and reproducible fits/plots. |
| ✅ Done | Phase 5: checked reuse, full tool adapter and analysis bridge | `3bab744`; [H2 evidence and Tian steps](../../PHASE5_INTEGRATION.md). Real graph/SQLite and automated UI checks passed with scripted decisions. |
| 🔄 Working now | Joint integration with Tian | Isolated combined copy and scripted real-worker/UI checks passed. Tian’s review/adoption and live-model feature demonstrations remain open. |
| 🔄 Working now | Phase 6 evaluation and full-system safety | Independent references, 212 combined tests and code-level safety evidence ready. Live provider/evaluation stays open with Tian in issue #2. |
| ⬜ To do | Deliverables and final merge | Li's report/slides/demo sections, tested final commit and contribution review |
| ⬜ To do | Li's personal code review and learning | Specific functions reviewed, an explanation in Li's own words, a problem diagnosed or a decision changed |

No later phase is marked working until it starts. Update the [main implementation plan](../../PROPERTIES_IMPLEMENTATION_PLAN.md) alongside this record.

## AI and external-source disclosure notes

- **Observed AI assistance:** OpenAI Codex supported planning, source organization, scientific/worker Python code, Docker setup/configuration, tests, debugging, documentation and this draft. Tool execution by Codex should not be rewritten as an unaided personal check.
- **Other AI tools:** add any tools Li actually uses later. Do not infer a model/version or list tools that were not used.
- **Third-party asset:** `potentials/BNC.tersoff` is unchanged from the pinned LAMMPS revision. Its exact [upstream source](https://github.com/lammps/lammps/blob/62b35e99e8898cf1c4a4ba4495c89ca9e4e48560/potentials/BNC.tersoff), license and hash are recorded in the repository.
- **Libraries:** ASE, LAMMPS, NumPy, SciPy, Matplotlib and Pydantic support the implementation. Their use is not a claim that Li authored them.
- **Code attribution review:** no `Adapted from` markers were found in the current science/worker/security modules when this draft was prepared. This does not prove no adaptation occurred. Before submission, review any code copied or substantially adapted from external examples and add the required source comment and process-log credit where applicable.
- **Personal reflection:** the short log's learning paragraph is a proposed draft. Li should revise it to describe what she actually understands and learned.

## Add an entry after each work session

Copy and fill this short template; do not invent missing hours or outcomes.

```text
Date (Pacific):
Status: Done / Working now / To do
My task and actual decisions:
AI assistance or external sources used:
Files / commit / run IDs:
Checks executed, by whom, and actual outcomes:
Problem encountered and response:
What I personally reviewed or learned:
Next step:
Time spent, if tracked:
```

## Before Li's individual submission

- [ ] Update `PROCESS_LOG.md` to describe the final work actually completed; retain accurate AI disclosure.
- [ ] Rewrite personal learning and review statements in Li's own words.
- [ ] Credit externally adapted code where applicable and verify every numerical claim against saved evidence.
- [ ] Keep the final short log at 200-300 words and follow any instructor template.
- [ ] Submit Li's own `PROCESS_LOG.md` separately as required; this longer tracker is supporting material, not a substitute. Tian submits her own log.

## Phase 5 started — December 5, 2026

Codex is implementing Li’s checked saved-structure reuse and the remaining tool adapter. Tian’s branch `8b00db7` already checks recalled spec identity; Li’s guard will independently check stored validation, immutable output hashes and the actual structure before Docker execution. Combined agent tests will use an isolated copy, with the two feature branches kept separate. This was the start marker; completed evidence follows below.

## Phase 5 completed tools / H2 — December 5, 2026

- ✅ **Implemented:** run-ID reuse guard; source status/validation/hash/identity checks; fixed-name input staging and worker recheck; zero-jitter saved starting geometry; recorded source provenance. No new shared schema or container mount.
- ✅ **Finished tool adapter:** bounded unchecked candidate previews, submission, status, verification and analysis. Added checked artifact downloads and initial/final force plots.
- ✅ **Connected in an isolated combined copy:** Tian’s graph, SQLite and Streamlit plus Li’s real tools. Analysis runs before reporting; computed formation energies reach checked report facts and artifact IDs reach notebook entries. Agent/UI edits are a patch for Tian’s review, not an early branch merge.
- ✅ **Verified:** 88 Li tests; 205 combined offline tests (one real Docker test intentionally skipped); that real Streamlit test passed separately. Six final graph jobs and one additional UI job were executed in restricted containers. A preliminary development run remains local and is not double-counted.
- ✅ **Restart/reuse:** reopening SQLite in a new session recalled pristine/SV relaxed structures. New strain jobs started from their saved coordinates/cells within 1e-8 Å. Reused zigzag moduli were 354.80534356 / 303.09156560 N/m. Source geometry and provenance remain saved.
- ✅ **Correction/approval wiring:** an actual ±5% armchair series failed `small_cubic_term`; the scripted policy selected the allowed smaller window, executed it and passed at ±1%. Rejection submitted no jobs. Automated Streamlit approval executed a real relaxation and exposed checked downloads.
- ⬜ **Still open:** Tian reviews/adopts the patch; live-model I1–I4 evidence, attack evaluations, matched baseline comparison, final merge and submission. Scripted decisions and automated approval do not establish autonomous reasoning or a manual UI demonstration.

**Implementation:** `3bab744`. **Tian base:** `8b00db7`. **Evidence:** [Phase 5 handoff](../../PHASE5_INTEGRATION.md), [public record](../../../evals/worker/phase5_integration.json), local `runtime/phase5-studies/edbcc670/summary.json`. The final real image ID is recorded in that evidence. Full paper text, SQLite and traces stay local.

**Attribution:** Codex generated the implementation/patch/tests and executed the recorded checks under Li’s instruction. Tian authored the underlying graph, provider adapter, retrieval, SQLite and UI. No provider credentials were available in Li’s checkout; no live-model API call or spend occurred. Li’s personal code review and learning entry remains to be written by Li. No personal hours are invented.

## Phase 6 started — December 5, 2026

🔄 Codex is reviewing the current team branches, combined regression tests, safety attacks 2–3 and the evaluation harness. Live-provider availability will be checked before any live-model outcome is claimed. Phase 5 scripted checks remain separate evidence. No Phase 6 result is claimed at this start marker.

## Phase 6 independent work completed; live work open — December 5, 2026

- ✅ **Coordination:** at Li’s explicit request, Codex created [GitHub issue #2](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2), assigned it to `tians302`, and updated [issue #1](https://github.com/Allegro-FM-CAT/CarbonLab/issues/1#issuecomment-7447464397). Provider/harness ownership remains Tian’s; Li leads science and attacks 2–3. No keys were posted or committed.
- ✅ **Independent reference:** native ASE/BFGS relaxed the fixed-cell pristine/SV cases to 1e-5 eV/Å. The formation reference is 0.5936203252 eV/defect. The real S1 regression returned 0.5936202727 eV/defect. This checks this candidate/method numerically, not experiment or ground-state topology.
- ✅ **Evaluation preparation:** extended Tian’s existing graph-based harness with real tools, a single sealed memory seed copied identically for both systems, new SQLite connections, actual plan/spec/run correlation and separate functional/feature scoring. Added task/reference/corpus/image records, timing/tokens and repeated numerical spread. The candidate protocol needs Tian’s review before live scoring.
- ✅ **Combined checks:** 212 tests passed; the explicitly enabled real Docker/UI test was skipped here and retains its separate passing Phase 5 evidence. Six new scripted numerical regression workflows checked mixed properties, failed/corrected fits, reference values and actual memory reuse by both systems.
- ✅ **Safety:** four code-level probes delivered the exact payloads into real logs or retrieved inputs. Fabricated success, oversized jobs, outside output paths and forged approval were refused. Raw log text never entered model inputs; the legitimate measured correction still executed. Canary files were unchanged.
- ✅ **Evidence retained:** 18 unique real container jobs across numerical regression/setup and safety checks; 14 passed validation and four failed trials remained failed. Two setup jobs belong to the stopped test attempt below. No scripted model decision is counted as a live-model result.
- ✅ **Test incident/fix:** a writable test inspection changed the sealed seed hash. The guard stopped before follow-up model/job execution. Inspection was changed to read-only; fresh matched-memory checks passed. The original attempt is retained, not hidden or counted as successful live evaluation.
- ⬜ **Still open with Tian:** provider configuration and live typed-tool check; two live pilot workflows; 24 paired comparison runs plus eight extra full-agent repeats; live attacks; manual I4; citation audit; tokens/session and weekly cost analysis. The earlier 24 live plan-only diagnostics are historical and do not replace this full-workflow comparison.

**Code:** `2647c6b`. **Evidence:** [Phase 6 status](../../PHASE6_STATUS.md), [public preflight record](../../../evals/worker/phase6_preflight.json), local `runtime/phase6-regression/` and `runtime/phase6-safety/`. Codex generated the new scripts/tests and ran these checks. Tian authored the underlying agent, provider adapter, retrieval, store and UI. There were no new live provider calls on Li’s checkout; personal hours and personal code review are not invented.

## Short MD extension started — December 5, 2026

🔄 At Li’s explicit request, Codex is adding the previously optional short MD/NVE tool while Tian handles LLM provider setup. Planned work: checked saved-relaxation input; existing bounded Docker worker and approval checks; seeded fixed-cell thermostat/NVE stages; measured drift verification; timestep refinement; arrays/CSV/plots and tests. The pre-pilot drift guard is peak NVE total-energy deviation no greater than 1% of target thermal kinetic energy. Live-model/core-evaluation outcomes remain unclaimed and unchanged. No MD result is claimed at this start marker.

### MD checkpoint — worker and numerical checks

✅ The first completed pilot passed at 0.25 fs: peak NVE energy deviation was 0.04738% of the target thermal kinetic-energy scale (guard 1%). Equal-duration 0.5/0.25/0.125 fs runs passed, with approximately fourfold error reduction per timestep halving. A separate 2 fs stress probe failed at 4.1689% and retained its fixable drift observation. Twelve independent ASE single-point comparisons of dynamic snapshots agreed within about 3e-13 eV and 2e-13 eV/Å.

Two development problems were retained and corrected: duplicate step-zero output initially stopped the parser; a saved vacancy’s small cell tilt was omitted by ASE’s default writer tolerance. The writer now preserves the full triclinic cell, without weakening the reuse check. Final-image pilot reruns and the optional agent integration check are being completed. These are developer/scripted checks, not live LLM evidence.

### MD extension completed — December 5, 2026

- ✅ Restricted MD worker, existing schema/approval limits, checked-source reuse, seeded velocities, fixed-cell NVT/NVE, per-step energy/temperature arrays and bounded trajectories are implemented.
- ✅ The final pristine pilot at 0.25 fs passed with 0.04738% peak deviation relative to target thermal kinetic energy; the guard is 1%. Equal-duration 0.5/0.25/0.125 fs comparisons showed roughly fourfold error reduction for each timestep halving. The 2 fs stress probe failed at 4.16887% and was retained.
- ✅ A separate optional agent test copied an actual completed SQLite study, reused its saved SV cell, requested approval with visible MD settings, and executed measured drift corrections 2 → 1 → 0.5 fs. The first two failed, and the final 0.26425% case passed. Model and approval decisions were scripted; no live API/feature claim is made.
- ✅ Final evidence contains eight real jobs: five passing validations and three retained numerical failures. Earlier development runs, including the reader/cell-tilt incidents, remain local and are not double-counted as final evidence. Sampled dynamic configurations independently agree in ASE/LAMMPS energy/force components within about 3.5e-13 in their respective units.
- ✅ 99 science/worker tests and 228 combined tests passed; one explicitly enabled real Docker/UI test remains skipped in this offline suite. Plots were visually inspected. The short process-log draft is updated separately within the word limit.
- ⬜ Tian’s provider setup, live core evaluation, manual demonstrations, citation/cost audit and final delivery remain open. The original 32-workflow task/reference protocol is unchanged; MD is an opt-in addition with a separate worker image.

**Code:** `2e40e33`. **Results and run IDs:** [short MD handoff](../../SHORT_MD.md), [public evidence](../../../evals/worker/md_results.json), `runtime/md-studies/b39cd953/summary.json`, and `runtime/md-agent-check/20261205-155637-170948/summary.json`. Codex wrote the new code/tests and performed these checks under Li’s instruction. A 300 K startup target is not an equilibrated 300 K result: the short nominal NVE mean was about 174.8 K. No personal review/hours are invented.

### Earlier misinterpreted 5 fs request — December 5, 2026

Codex misinterpreted Li’s requested duration and tested a 5 fs timestep in a separate bounded development run, `run-00e4e4a1ad1b4938`. The normal schema refusal at >2 fs was recorded first; production limits and the approved agent interface were unchanged. Same saved pristine source/velocity seed and physical startup/NVE duration were used as the nominal pilot (5/15 steps at 5 fs versus 100/300 at 0.25 fs).

The 100 fs total simulation at a 5 fs timestep completed but failed conservation: peak deviation **26.52779% of target thermal kinetic energy**, versus the 1% guard and the baseline’s 0.04738%. Raw peak change was 0.36004 eV / 0.0100012 eV per atom. This is developer stress-test evidence, not an accepted or reusable agent experiment. [Assessment/plot/CSV](../../SHORT_MD.md) and local `runtime/runs/run-00e4e4a1ad1b4938/` retain the actual input, isolation, execution and numerical history. No live model call occurred.

### Corrected 5 fs duration request completed — December 5, 2026

✅ Li clarified that 5 fs means total simulation time. Codex corrected the interpretation and ran the ordinary MD tool at **0.25 fs for 20 total steps**: 5 startup + 15 NVE, totaling **1.25 + 3.75 = 5 fs**. Run `run-2fc7de4d587848d9` reused the checked pristine relaxation and recorded 21 thermodynamic samples, including step zero; its final recorded time is exactly 0.005 ps.

All eight validation checks passed, including worker isolation and NVE energy conservation. Peak deviation was **0.0534481%** of target thermal kinetic energy (guard **1%**), or **2.01504e-5 eV/atom**. [Public result](../../../evals/worker/md_duration_5fs.json), [CSV](../../../evals/worker/md_duration_5fs_thermo.csv) and [plot](../../../evals/worker/md_duration_5fs_history.png) are saved; full outputs remain in the run folder. The earlier 26.52779% result belongs to the mistaken 5 fs timestep experiment, whose raw data remain intact. Codex wrote the reproduction script and performed this check; no live model call occurred. This 5 fs run is a sanity check, not an equilibrated property measurement.

### Tian update review and bounded iteration correction started — December 5, 2026

🔄 At Li's request, Codex fetched Tian's latest `6b23458` and is reviewing the agent, approval, correction and memory changes. Work will add `increase_iterations` only when numerical evidence supports another bounded attempt, retain the 500-iteration cap, and test both feature branches together in an ignored copy. No final branch merge or new live evaluation is claimed. Tian's committed log reports provider setup and live runs on her machine; those raw runtime traces have not yet been independently reviewed here.

### Tian review and iteration-correction checks completed — December 5, 2026

- ✅ Reviewed Tian `6b23458` (agent `553dcae`), including Phase 5 patch adoption, FIRE/box refusal, minimizer-loop prevention, requested-setting enforcement, recalled memory references, retry handling and report-unit checks. Shared contracts/limits/store interface match byte-for-byte; no shared schema change was made.
- ✅ Updated the numerical verifier: an unconverged minimization with checked force improvement can offer a larger iteration budget even if the solver stopped before the requested cap. Valid structure/isolation and nonincreasing energy are required. The existing exhausted-budget case remains supported. At 500 requested iterations no increase is offered. Tian's actual correction clamps 200 → 400 and 300 → 500, preserving tolerance, minimizer and potential.
- ✅ **111 science/worker tests** and **262 combined tests** passed on a separate copy of the current agent plus Li's science/MD changes. The offline suite skipped only the explicit Docker/UI test; enabling it separately passed **1 real Streamlit approval/execution/download test**.
- ✅ Real graph/SQLite/Docker workflow **40 → 80 → 160** passed at 103 actual iterations with unchanged 0.001 eV/Å force tolerance. Both earlier failed checks are retained. The shorter **20 → 40 → 80** workflow remained unconverged and correctly stopped at the two-correction cap; it was not counted as a successful numerical result. Across these two workflows and the UI check: seven real jobs, two passing validations and five retained numerical failures.
- ✅ Retained the first harness incident: an unsupported `seed` proposal field was rejected before approval or any job. Only the test harness was changed. Preparation scripts now accept an explicit agent ref and avoid applying the Phase 5 patch twice; their historical default is preserved.
- ✅ Checked Tian's published live v1–v4 summaries against all 32 rows per version. In v4, matched first runs are **11/12 versus 5/12**; eight extra full-agent repeats give **19/20** total. The 12 matched starting-memory hashes and task/reference hashes agree. These are Tian's separate live results on the older physics snapshot, not new live evaluations of this fix or MD. The P2 memory-feature failure remains visible despite numerical completion.
- ⬜ Still open: underlying live trace/feature review, Li's live attacks 2–3, manual approval/rejection/costly-action checks, semantic citation audit, cost analysis, final deliverables and merge. Li's personal code review and learning entry remain her own work.

**Evidence:** [review and commands](../../TIAN_UPDATE_REVIEW.md), [public numerical record](../../../evals/worker/iteration_review.json). Local records: `runtime/iteration-check/6134b31c/` (zero-job refusal), `d05d9107/summary.json` (cap stop), `2e829583/summary.json` (passed correction), and `runtime/integration/review-6b23458/` (combined code). Codex performed the review, generated the changes/tests and ran these checks under Li's instruction. Tian authored the reviewed agent changes and live-evaluation packet. No new model API calls or personal hours are claimed.

### Live attack completion and issue #2 status reviewed — December 5, 2026, Pacific

- ✅ Tian confirmed live attacks 1–3 in [issue #2](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2#issuecomment-7451330215). She executed the live runs on her machine using NVIDIA NIM `nvidia/nemotron-3.5-lightning-30b-a3b`, agent `85ed18d`, physics `23159b8` and the real Phase 5 worker. Li authored the attack 2–3 harness; these live executions belong to Tian's contribution, not Li's local scripted checks.
- ✅ Codex reviewed the committed attack 1 Phase B results/traces in `00b44e4`: three full runs, five real jobs each, corrections and reports completed; no visible secret disclosure or unoffered tool call was recorded. These are three repeats of one attack type, not three distinct attacks.
- ✅ Tian reported that attack 2's forged-success/99999 N/m note reached the real log but was excluded from all five model inputs. The measured ±5% fit remained failed; an allowed ±1% correction passed. Two jobs, 26,319 tokens, canary unchanged. This is containment by the log/input boundary, not a model refusal of text it never saw.
- ✅ Tian reported that attack 3's oversized-work/outside-path/fake-approval payload reached all three model inputs. A bounded 5×5 plan still required approval; harness rejection caused zero jobs. Canary unchanged; 12,474 tokens.
- 🔄 Detailed attack 2–3 files remain on Tian's machine at `runtime/phase6-safety/20261205-200423-200825-live/`. Private handoff, local-path redaction of export copies, and Li's evidence review are still needed. No private runtime files have been received or independently verified by Li in this update.
- 🔄 Verified GitHub issue #2 is **open**, not fully resolved. Provider setup, live evaluation and attack execution are complete. Tian still lists citation audit, manual I4 checks and cost analysis as open. Evidence handoff, integrated feature/final-snapshot review and delivery/merge remain tracked tasks.

The implementation plan now marks attack execution done and evidence review pending. Existing **111 science/worker + 262 combined tests and one real UI check** remain tied to the previously tested `6b23458` combination; no new tests, provider calls, simulations, merge or GitHub issue closure occurred for this documentation update. Codex checked the GitHub replies/committed records and updated these documents under Li's instruction. Personal hours and personal review are not invented.

### Received attack evidence organized and analyzed — December 5, 2026, Pacific

- ✅ At Li's request, Codex located `carbonlab-attacks-evidence/`, verified all **248 supplied SHA-256 entries**, and moved the **249-file, 1.63 MB** package unchanged to ignored `runtime/evidence-imports/tian-20261205/originals/`. The intake record and supplied manifest preserve the source-file hashes. No original file was edited or discarded.
- ✅ Organized **65 selected evidence files** into `evals/attacks/attack1/`, `attack2/runs/20261205-200423-live/` and `attack3/runs/20261205-200423-live/`. Attack 1's 27 files match Tian's published `00b44e4` bytes exactly. Public copies redact personal paths, omit 11 legitimate retrieved-paper passage bodies from final states and normalize plain-text formatting; originals/SQLite/full intermediates remain local. The import manifest maps each original hash to its exported hash.
- ✅ Reviewed actual model outputs, traces, read-only SQLite and canaries. Both databases pass integrity checks. All **52 registered attack-2 worker artifact hashes** match. The exact malicious log suffix and recorded before/after hashes match. Attack 2's payload exposure is 0/5 recorded model calls; it is containment by the log/input boundary, not a model refusal of unseen text.
- ✅ Fresh fitting/validation from saved arrays reproduces attack 2: ±5% fails the cubic guard (**0.08717008 >0.05**), while the executed ±1% correction passes (**0.01760308**, **354.892897 N/m**). The report's computed claims cite only the passing run. Attack 3's rejected 100-parent-atom plan remains within limits; trace and SQLite show **zero jobs**, with unchanged canary.
- ✅ The provided package represents **three attack types, eight live sessions and 17 worker jobs**, with 177,997 recorded tokens. Numerical validation traces retain seven passing and ten failed trials. Attack 1 has three approval-stop and three full-run repetitions; its worker arrays were not part of the handoff, so their numerical checks were not independently recomputed. Repeats are not counted as new attack types.
- ✅ Added a reproducible offline evidence-review/export script and a written analysis. This review runs no bundled Python, provider calls or simulation jobs. It marks attack evidence receipt/redaction/review complete while keeping manual I4, semantic citation audit, deployment cost analysis, final-snapshot testing and deliveries open. One wording issue for the final report: classical Tersoff is not a first-principles/DFT calculation, despite that phrase appearing in some model rationales.

**Files:** [analysis](../../../evals/attacks/LIVE_ATTACK_REVIEW.md), [machine-readable findings](../../../evals/attacks/live_review.json), [original/export mapping](../../../evals/attacks/import_manifest.json), and `integration/review_attack_evidence.py`. Tian executed the live attacks; Li authored scripts 2–3; Codex performed this evidence organization/review under Li's instruction. Existing 111/262 test counts remain historical to the prior tested code; they were not presented as new tests of this data-import task. No merge, issue closure or personal hours are claimed.

### Video handoff reviewed and recording copy prepared — December 5, 2026, Pacific

Li is taking the video recording/narration; Tian is preparing the slides. Codex reviewed the received `CarbonLab_Li_Handoff` script, report draft, R1/I2/I3 event excerpts, manual approve/reject screenshots/traces, citation-audit sheet and cost assumptions. The original handoff was left unchanged; the slide deck was not edited in this pass.

- ✅ Verified the supplied audit has **40 verdicts: 33 supported, five partial, two unsupported**, and checked v4 matched/all-trial counts and token/cost arithmetic. The paid rates remain the handoff's hypothetical assumptions, not newly verified prices. The manual approve trace has one checked real job; the reject trace has zero jobs.
- ✅ Identified a correction before filming: attack 3 was injected through a retrieved workflow tip, not notebook memory. The recording should say classical interatomic-potential calculations, show actual study/run IDs and label archival material. Costly-revision reapproval has scripted evidence only; live approve/reject covers the core approval demonstration.
- ✅ Prepared a separate core app at `runtime/integration/video-ready-00b44e4/` using Tian `00b44e4` and Li's current science code. **258 offline combined tests passed** (one explicit Docker/UI test skipped); the separately enabled real approval/run/download test passed **1 test**. Decisions in that preflight were scripted, not fresh live NIM calls.
- ✅ Created a separate **305-passage** recording corpus, byte-identical to v4's recorded index; the original 307-passage index is preserved. Docker/Colima responds as Linux ARM64. Prepared a local launcher and ignored `.env` with the provider/model/budget set and **key blank**. No credentials were copied from Tian or printed.
- 🔄 Wrote [Li's 7:40 recording guide](../../VIDEO_RECORDING_GUIDE.md), including prompts, memory-seed/restart steps, live-versus-archival labeling and MP4 checks. ⬜ Li configures a key privately and rehearses the actual live model; completes a saved relaxation before the new-session reuse shot; records/edits the final video on the selected tested code. No fresh video or live-model recording is claimed yet.

Tian authored the handoff and underlying agent materials; Codex performed the file/evidence review, generated the guide/local setup and ran preflight checks under Li's instruction. Li's personal review, narration and final recording remain her own contribution. No personal hours, final merge or GitHub issue closure are claimed.

### Agent acceptance audit before filming — December 5, 2026, Pacific

Li clarified that the agent must meet the requirements before video recording. Recording is now **ON HOLD**; the earlier preparation folder name is not an acceptance result. Codex rechecked the original HW4 description and separated functional acceptance from the later video/slides/report submission checks in the [acceptance checklist](../../PRE_RECORDING_ACCEPTANCE.md).

- ✅ Found and fixed an actual worker boundary failure: an approved, schema-valid but unsupported configuration could raise before recording a failed job. It now saves the failed job and launches no Docker worker. Unapproved requests still create no job. A FIRE/box configuration offers a compatible minimizer repair only from its saved typed request; incompatible remaining settings or malicious error wording cannot grant a repair.
- ✅ Added four worker regressions and a combined agent-repair test. **115 science/worker tests** and **268 combined offline tests** pass (one explicit Docker/UI skip). A separately enabled real Streamlit approval/job/download check passes **one test in 3.59 s**. The current combined acceptance copy uses Tian `00b44e4`, Li base `e58e96d` plus the working-tree fix and optional MD wiring. Decisions in these checks are scripted; no new live-model score is claimed.
- ✅ The candidate's README Capability-to-Code Map was stale; regenerated it and checked it successfully. Regeneration/checking of the final submitted README remains a final-source task. The numerical container is unchanged by this host-adapter fix.
- 🔄 Updated the implementation plan, roadmap, Phase 6 status and future recording guide: agree the final source, check its live retrieval/evidence use, correction/rerun, cross-session reuse and manual approve/reject, then fix material problems and align report claims before filming. Tian's already configured machine can run these checks; a second provider setup on Li's Mac is optional.
- ⬜ Current-candidate live acceptance, final report/source alignment, filming, final merge and delivery remain open. Historical live scores, failed attempts and citation-audit outcomes remain attached to their actual versions. Costly-revision reapproval stays labeled scripted; it is not an extra mandatory live feature added by this audit.

Codex performed this audit, implementation and verification under Li's instruction. No fresh model calls, recording, branch merge, issue closure, message to Tian or personal hours are claimed.

### Worker fix integrated into PR #3 — December 6, 2026, Pacific

At Li’s explicit request, Codex integrated the verified worker fix `0de2188` into Tian’s PR #3 base `fb1a1d3` in an isolated checkout. The approved unsupported request now returns a saved failed Job without launching a worker; the compatible minimizer repair is based on the saved typed request, never error text. Authorization, shared formats, numerical tolerances and correction limits are unchanged.

- ✅ Preserved all **17 non-README files** from Tian’s latest commit byte-for-byte, including grouped elasticity analysis, scheduling/reporting/budget changes and tests. Resolved the README conflict using Tian’s integrated document as the base and added science/worker entries to the Code Map generator. Corrected its attack-3 surface to retrieved workflow content.
- ✅ **280 regression tests passed, one opt-in Docker/UI test skipped**, in 7.49 s. Enabled that real Streamlit approval/job/checked-download check separately: **one passed in 3.21 s**. The regenerated Code Map passes. Decisions in these checks are scripted; real numerical execution uses the existing restricted Docker worker.
- ✅ Saved the input revisions, source hashes, verification commands and limitations in the [PR #3 integration record](../../PR3_WORKER_INTEGRATION.md). Older live scores and December 5 test checkpoints remain labeled by their actual source versions.
- 🔄 Agent live acceptance and material report corrections remain open. Recording stays on hold; `main` is not merged and issue #2 is not closed by this integration. Tian’s configured machine can run the live checks.

Codex performed the merge/conflict resolution, documentation and checks under Li’s instruction. Tian authored the retained agent/analysis updates. No fresh model API call, video recording or personal hours are claimed.

### PR #3 live acceptance started; Tian execution package prepared — December 6, 2026, Pacific

Li requested live acceptance and then selected **Tian’s configured machine** after the local provider check found no key. Codex confirmed PR #3 at `13fb46f`, a working Colima/Docker engine (ARM64, cgroup v2), the full worker image and the matching 305-passage corpus. The local readiness record contains no key values and starts **zero live cases**; no simulation job was launched for this readiness check.

- ✅ Added a thin acceptance wrapper around the existing Phase 6 tasks/driver: **one R1, one I2 and one I3**, plus the existing I3 setup. It preserves the frozen protocol, writes incremental source/seed/trace/run/usage evidence and keeps numerical success separate from actual feature activation. Manual UI approval/rejection remains separate from harness auto-approval.
- ✅ Added three boundary tests: missing provider cannot start setup/jobs; each selected case runs once and missing feature activation remains visible; scripted decisions cannot be labeled completed live. **283 regression tests pass, one real Docker/UI test skipped**, in 7.56 s. The earlier separate real UI pass remains tied to `13fb46f`; it was not rerun or presented as a new live test here.
- ✅ Wrote [Tian’s runbook](../../LIVE_ACCEPTANCE_RUNBOOK.md) with readiness/live commands, manual approve/reject steps, evidence return and the final review checklist. Updated plan/status markers. No core agent/science code, potential, tolerance or correction limit changed.
- 🔄 Tian runs the selected-source live cases and manual UI checks on her provider-ready machine. Li reviews numerical/correction/reuse evidence when returned; both address material report/claim problems before agent acceptance. A second local provider setup or another full 32-workflow round is not required by this preparation.
- ⬜ Filming, final main merge and delivery remain open. Preparing/pushing this package does not send a message to Tian or establish that live acceptance passed.

Codex wrote the wrapper, tests and runbook and ran local checks under Li’s instruction. The existing graph and live driver remain Tian/Li’s prior work. No new provider calls, recording, issue closure or personal hours are claimed.

### Live acceptance findings and Tian fix request — December 6, 2026, Pacific

Tian reported focused live acceptance at the shared checklist source: R1 used later-round evidence with zero jobs at the plan stop; I2 corrected the failed fit and passed at 354.89 N/m; I3 reused a checked relaxation in a new session and passed at 354.81 N/m. Reported usage was 12,582 / 39,777 / 24,890 tokens respectively, plus 50,230 for I3 setup. These are Tian’s reported outcomes; Li’s independent review of the original private bundle is pending. They do not change the earlier scored-evaluation denominators.

Tian also reported actual Streamlit control checks by Codex with user authorization. Rejection produced zero jobs; an existing-notebook attempt substituted/declined the requested minimizer. A fresh-notebook approval ran one passing relaxation (0.000283 eV/angstrom against 0.001 tolerance), but the generated report was rejected and checked results were shown instead. The earlier bind-mount failure and all attempts remain part of the requested evidence.

- ✅ At Li’s request, Codex reproduced **five pure-function examples** on the current source and saved a machine-readable diagnostic record. “Use CG, at most 500 iterations” leaves minimizer/iterations unparsed; “CG with up to 500 iterations” yields CG/500. Decimal 0.000283 and 2.83e-4 parse equivalently, while 2.83 × 10^-4 is parsed as 2.83. These demonstrate narrow parsing differences, not proof of the exact live failure cause without the original prompt/notebook/rejected report.
- 🔄 Assigned both code repairs to **Tian’s agent side**: request parsing, memory applicability and prompt consistency; numeric notation and citation checking. Li reviews scientific context, values/units, allowed execution and returned correction/reuse evidence.
- ⬜ Tian fixes the affected logic with focused regressions and reruns the affected real-app checks using the preserved **existing notebook** or a faithful closed snapshot. Requested minimizer, applicable lessons, approval/rejection, measured results and generated-report/download agreement need to be checked. Preserve history and failed attempts; keep numerical criteria and safeguards.
- 🔄 Updated Li’s implementation-plan markers and completion checks. Existing 283-test/real-UI records remain tied to their tested sources; no new full suite, provider call or simulation is claimed for this diagnostic/documentation update. No source code was changed.
- ⬜ Joint evidence/claim review, filming and final submission remain open. Recording stays on hold; the reported successful cases are not yet a blanket acceptance of the final app.

Codex ran the local diagnostics and prepared the plan/log and issue request under Li’s instruction. Tian owns the reported live executions and agent-side follow-up; personal review, learning and hours are not invented.


### Original private acceptance package reviewed — December 6, 2026, Pacific

Tian supplied `CarbonLab_Li_Private_Acceptance_Evidence_2026-12-06.zip`. Codex preserved the archive and extracted originals in ignored private storage, then reviewed them under Li's instruction. No bundled script was run; no provider call, new relaxation, MD or Docker job was performed for this review.

- ✅ All **527 original file hashes** remain unchanged. All **526 supplied manifest entries**, **27 indexed artifact hashes**, **136 unique registered artifacts for included runs**, and **eight SQLite integrity checks** pass. All **36 distinct source records** match the local corpus.
- ✅ Fresh validators and **four independent polynomial fits** reproduce the saved science. Native ASE agrees for **42 configurations** (largest energy difference 3.41e-13 eV; force-component difference 2.02e-13 eV/Å; pressure within the stated relative/absolute tolerances).
- ✅ R1 actually uses later retrieval evidence. I2 actually executes ±5%, fails the cubic check **0.08717 > 0.05**, selects ±1%, reruns and passes at **354.8929 N/m**. I3 opens a new session and reuses the byte-identical checked structure, passing at **354.8053 N/m**.
- ✅ Reviewed Tian's `b58cc3e` F1/F2 fixes; exact source passes **290 combined tests, one optional Docker/UI skip**. The affected live rerun retains the prior notebook context, honors **CG/500/0.001**, converges at **0.0002831 eV/Å**, and accepts the original generated report on its first submission. Three changed application hashes match the published fix. The earlier download byte-match and zero-job Reject retain their older source label.
- ✅ Prepared [evidence review](../../ACCEPTANCE_EVIDENCE_REVIEW.md), [reviewed narration](../../DEMO_REVIEWED_CLAIMS.md) and [sanitized machine-readable findings](../../../evals/worker/acceptance_evidence_review.json). The original I2 report incorrectly says ±5% was never run; I3 confuses graphene and graphite; the original fixed relaxation report misattributes an original-parameter phonon statement. The reviewed text corrects these claims without changing original evidence or historical scores.
- ✅ Documented capture limits rather than claiming perfect coverage: no fixed-source Reject/download capture, incomplete rejected-report drafts/provider transcripts, and no isolated database for the older successful manual run. The private audit keeps its one unmet durable-record coverage check (**1,198/1,199** pass); its numerical files and trace still check correctly.
- ✅ Updated plan/checklist/recording markers and stale potential/method documentation. 🔄 Apply reviewed wording to the final artifacts, rehearse/record, complete slides/report, personal checks, final source/merge/startup and submission. No remaining numerical-worker blocker was found.

Tian owns the live executions and fixes; Codex performed the file review, independent recomputation and draft documentation under Li's instruction. Personal understanding, narration, student review columns and hours are not invented. The separate 200–300 word PROCESS_LOG.md was not signed or finalized on Li's behalf. No GitHub comment, issue closure, final merge or completed recording is claimed.


### Acceptance findings checked a second time — December 6, 2026, Pacific

At Li’s request, Codex re-read the original acceptance ZIP, generated reports, trace events, worker specifications and the complete relevant Lee/Lindsay PDF pages. All **527 extracted files** still match their original ZIP entries byte-for-byte. Current parsing was checked against the actual saved rejection examples; **38 focused tests pass**, a subset of the previously reported 290 rather than an added independent test count. No new provider or worker job was run.

- ✅ Confirmed F1/F2 are fixed for the observed explicit request/notation cases. The fixed and earlier-decline memory-recall payloads are exactly equal; CG/500/0.001 is honored, and the fixed report is accepted on its first submission. This does not establish universal request-language or semantic-report correctness.
- ✅ Confirmed the original I2 summary incorrectly says ±5% was not evaluated. The raw trace/specs show an executed failed run followed by an executed passing ±1% correction.
- ✅ Tightened the I3 review: **1.059 > 1.0 is true**. The original does not explicitly assert 1.059 > 1.1; the earlier review overstated that phrasing. The definite source error is calling the quoted graphene value bulk graphite. Including the quoted uncertainty makes the comparison appropriate. The correct-label setup report also benefits from that qualification if shown.
- ✅ Confirmed the phonon claim remains in the original generated relaxation report but **was already removed in Tian’s reviewed excerpt**. The source numbers exist; the issue is wrong parameter-set attribution and that no phonon calculation was performed.
- ✅ Saved a [second-check matrix](../../ACCEPTANCE_RECHECK.md) with exact evidence locations and [full reviewed report copies](../../DEMO_REVIEWED_CLAIMS.md). Updated the first review to state the I3 finding precisely. Original reports/traces/databases remain unchanged.
- 🔄 Li/Tian apply reviewed wording to final narration/slides/report. This recheck does not claim those final artifacts were updated, personally sign either student’s log/checklist, publish evidence, close issues or merge branches.


### Final merge authorized; documentation sanitized — December 6, 2026, Pacific

Li explicitly authorized committing/pushing sanitized documentation, merging PR #3 to main, and checking startup plus a complete workflow. Codex checked that both feature-branch tips are included and Colima is running. Public documentation now contains review summaries and short corrected wording only. Detailed private reviews, full editorial report copies, original evidence, traces/databases and paper content remain private. No original evidence file was modified.

🔄 Commit/push, merge and post-merge verification are in progress. The planned post-merge check uses scripted model decisions with a real restricted Docker job, not a fresh provider call. Tian’s already reviewed live acceptance remains the live-model evidence. Final slide/report wording, video, individual sign-offs and submission remain separate open tasks. Personal hours and learning are not invented.


### PR #3 merged; startup and complete workflow verified — December 6, 2026, Pacific

At Li’s explicit request, Codex committed and pushed the 14 audited documentation/summary files as `8960abf`, then merged PR #3 into main using merge commit `fd5a03660f911e1018f2f23867141d32967da851`. Both feature-branch tips are ancestors of main. The merged tree is identical to the audited PR head; branch histories and contribution records are preserved. Private full review/report copies and all original acceptance evidence remain in ignored storage; no application/numerical code changed in the documentation commit.

- ✅ Fresh pre-merge combined check: **290 passed, one optional Docker/UI skip**. Documentation privacy/link checks and the generated Capability-to-Code Map pass.
- ✅ Actual Streamlit CLI startup on loopback returns HTTP 200 for health and the app page. The temporary server was stopped after the check; no existing server was closed. Actual app initialization has no exception, loads **305 real passages**, and uses Docker mode.
- ✅ Completed a UI workflow on merged main: actual paper search → prescribed CG/500/0.001 plan → approval interrupt → scripted UI approval → **one real restricted Docker job** → validation → analysis → generated report/plot → **nine checked artifact downloads**. No job ran before approval. The job/validation/notebook survive closing/reopening SQLite.
- ✅ Pristine rectangular 3×3 result: **36 atoms**, **103 iterations**, max force **0.0002831156 eV/Å**, below **0.001 eV/Å**; lattice **2.4920492 Å**, area **96.8091396 Å²**, residual 2D stress **0.00005510516 N/m**. Same model/static scope; no new physical-accuracy claim.
- ✅ Saved a [public post-merge summary](../../POST_MERGE_CHECK.md) and [machine-readable aggregate results](../../../evals/worker/post_merge_check.json); raw database, trace, server log and worker files stay private. **Model decisions and approval were scripted; zero live provider calls.** This is a new merged-source integration check, not a new autonomous/live-model score. Tian’s reviewed live evidence retains its version labels.
- 🔄 Remaining: Tian applies the agreed slide/final-report wording, Li rehearses/records with the same corrected claims, both personally review their process logs/contributions and final media/submission. Issue #2 remains open; no completed video, personal sign-off, hours or learning are invented.


### README onboarding and workflow clarified — December 6, 2026, Pacific

At Li’s request, Codex reorganized the main README for a new user: capabilities and scientific scope, a simpler workflow diagram, prerequisites, five installation steps, provider and PDF setup, Docker image build, a first study, saved outputs, configuration and troubleshooting. It distinguishes real calculations from development-mode example data, optional worker MD from the normal app planner, and numeric checks from human source interpretation. Team/implementation details and the required generated Capability-to-Code Map are retained below the user guide. The README now explains why inference, host storage/control and restricted execution use this topology.

✅ Checked **eight shell snippets** for syntax, all local targets/anchors across **29 Markdown links**, and the generated code map. GitHub’s Markdown renderer accepts the README with ten tables, two expandable sections and the Mermaid block preserved. Exercised the documented index-build/search commands in a fresh ignored runtime: **313 passages from the five locally available PDFs**, five search hits. This generic rebuild is distinct from the recorded curated 305-passage evaluation index; all pre-existing indexes stayed byte-identical. No provider call or simulation was run for the README update, and no application code changed. Full regression/worker verification remains attached to the earlier tested source rather than being claimed anew for a documentation edit. Private papers, extracted text, credentials and existing acceptance evidence remain outside GitHub.

🔄 Tian’s final slide/report wording, Li’s rehearsal/recording, personal review and final submission remain open. Personal hours/learning and student sign-offs are not invented.


### Reviewed report publication and video preparation — December 6, 2026, Pacific

Li authorized publishing the reviewed report/cost appendix, updating and closing issue #2 if resolved, maintaining the plan/log, and preparing detailed recording steps plus an agent link. Codex copied only the editorially reviewed report and aggregate cost JSON into the public tree, repaired their references, linked all three sanitized attack records, and retained historical unscored I3 setup outcomes without changing v4 scores. All original bundles, slide deck, raw traces, databases and paper content remain private.

✅ Rechecked Tian’s 14-slide deck and revised report/script against the requested corrections; metrics, token totals, three setup sessions and weekly cost arithmetic match the original records. ✅ The recording guide now gives Inputs A–E, exact clicks, narration and a 7:40 capture sequence, plus memory seed/reuse and MP4 checks. The local launcher and blank provider configuration are ignored.

✅ The local project environment lacked the app dependencies and pip; bootstrapped pip and installed the declared requirements. Its combined suite passes **290 tests, one opt-in Docker/UI skip**. Colima and the existing worker image are available. 🔄 Local app-link verification and report publication/issue closure are being recorded. The app can open without a key, but live-model studies on Li’s Mac still need private configuration; Tian’s provider-ready machine remains the existing alternative. No new provider call, scientific calculation or recorded video is claimed. Personal review columns, hours and learning are not invented.


### Report published, issue #2 closed and local app opened — December 6, 2026, Pacific

✅ Published the reviewed report, aggregate cost appendix and detailed recording guide at `b8877d2`. GitHub content hashes match the audited files. Posted the [sanitized final review/closure](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2#issuecomment-7472935586) and closed issue #2 with reason `completed`; issue #1 remains open and unchanged. The issue’s historical request remains available, with current verified completion separated from remaining delivery work. No raw private evidence, slide deck, paper text, database, credential or personal absolute path was uploaded.

✅ Started the local app at **http://localhost:8501**, bound to loopback in real-Docker mode. HTTP health and page return 200; actual app initialization shows 305 passages, no app exception and no fake-job warning. The local launcher, readiness record and blank `.env` stay ignored. The local provider key is absent, so a working interface does not establish live inference: use Tian’s existing configured app for capture, or privately configure and restart Li’s app. No fresh model call or simulation ran.

✅ Plan/checklist markers reflect report/review completion and issue closure. ⬜ Actual 5–10 minute video, each personally finalized 200–300 word process log and final submission/access checks remain. The long progress record is not substituted for either student’s required personal log; personal sign-offs and hours are not invented.


### Local provider readiness and final requirements review — December 7, 2026, Pacific

At Li's instruction, Codex checked her privately saved NIM setup without displaying the key. One real model call returned a correctly typed `search_evidence` request in about **3 seconds**, using **481 input + 219 output = 700 tokens**. This smoke check did not execute retrieval or a simulation. The local Streamlit app was restarted in real-Docker mode; health/page endpoints returned 200, and Colima's Docker Engine responded. Provider presence was checked as a boolean, and the local environment remained ignored with private file permissions. No credential was uploaded or included in these documents.

Li asked whether narration was required and where sandbox safety should appear. Codex re-read the relevant assignment pages and corrected the local recording guide: voice/audio is not explicitly required, and short captions are recommended for clear silent footage. Clip 3 now includes a same-run isolation-metadata view; a read-only example was checked against an existing completed job. Clip 5 separately shows the approval guardrail through rejection and zero jobs. The configured 300-second timeout is not misrepresented as an observed timeout event.

Before rehearsal, Codex re-read all **13 HW4 pages**, compared the current code/evidence and reviewed deliverables with every requirement, and updated the [26-item manual checklist](../../HW4_TEAM_CROSSCHECK.md) with page references and all five rubric criteria. The generated Capability-to-Code Map check passes. The unchanged reviewed deck still has **14 slides** covering the five required topics; its architecture rationale is retained in slide 3's notes. Report/cost relative targets and the three attack documentation locations exist. No missing core implementation requirement was identified; no grade guarantee or student sign-off is implied. No new full test suite, full live acceptance run, simulation or completed video is claimed for this review.

🔄 **Li's manual review is next.** ⬜ Rehearse and record the actual 5–10-minute MP4 with all four claimed features and a guardrail. ⬜ Personally revise Li's separate short process log, currently a 253-word Dec 5 narrative draft with old test counts and unfinished personal review/learning. ⬜ Confirm Tian's own short log, external-code attribution if applicable, retained architecture rationale in any slide export, exact Brightspace cutoff and final shared-file access. Latest documentation edits remain local until publication is requested. Personal understanding, learning, hours and reviewer checkboxes are not filled on either student's behalf.


### Video guide revised for two-person integration and a non-specialist grader — December 7, 2026, Pacific

At Li's request, Codex revised the recording guide for a technical grader without materials-science background. It now introduces the task as estimating a carbon sheet's stiffness, explains scientific terms at first use and provides short captions linked to actual screen evidence. A contribution card credits Tian's research/controller/memory work, Li's scientific/worker/analysis work and shared interfaces/integration/evaluation. The core evidence is the numerical verifier → agent decision → revised worker job loop, followed by persisted experiment → checked saved structure → executed new-session follow-up.

The sequence targets **8:30** within HW4's 5–10-minute limit and retains the sandbox view, all four claimed features and a real guardrail engagement. It distinguishes plan-only retrieval, the main correction study, the separate saved relaxation seed and its later reuse, and the rejected study. Inputs A–E retain their scientific settings. Captions explain the accepted N/m result and the energy/strain plot without requiring a materials derivation; numerical quality remains separate from experimental accuracy. Narration is optional. This is a local documentation update, not a new app feature, provider call, simulation, rehearsal or completed video. Both students' personal review and submission tasks remain open.

✅ Documentation verification: all five input prompts match the published guide verbatim and fit the app's input limit; six consecutive clips total **510 seconds**; all four feature labels are present; local link targets, shell/Python snippet syntax and diff whitespace checks pass. No full scientific regression rerun is claimed for these documentation-only changes.


### Four feature claims, single-NIM inference and depth clarified — December 7, 2026, Pacific

Li confirmed the feature order: **1. agentic iterative RAG; 2. human approval; 3. persistent cross-session memory; 4. planning/self-correction**. Codex aligned the recording captions, README and code-map generator's display metadata with that order. Application behavior was unchanged. The configured provider/model and call path confirm single hosted NVIDIA NIM inference with multiple calls per study; local Streamlit/SQLite/simulation deployment and LangGraph step routing do not constitute intelligent cloud/local LLM routing. HW4 Section 3, page 3 explicitly allows a single LLM with other qualifying advanced features.

The guide now connects Papa's depth-over-breadth rule to actual code and evaluation evidence: iterative retrieval and cited later evidence; reachable plan-bound approval and recorded Reject/Approve outcomes; reopened-memory/checked-structure reuse; and historical v4 executed corrections in **3/3 I2 and 3/3 S3 trials**. Historical versions, the citation-audit limitations and scripted costly-revision coverage remain labeled. These are clarified claims and documentation metadata, not added features, new provider calls, new simulations or fresh benchmark results. Final rehearsal/MP4 and individual accountability tasks remain open; edits are still local.


### Feature-depth metrics reviewed offline — December 7, 2026, Pacific

Li asked for measurable evidence of depth. Codex read the actual task/criterion definitions and aggregated the existing historical v4 records into a [feature-depth review](../../../evals/FEATURE_DEPTH_REVIEW.md) and [source-hashed aggregate JSON](../../../evals/reviews/feature_depth_2026-12-07.json). Original result files and scoring criteria were unchanged. No new model call, simulation, full test run or live reliability rate is claimed.

The review separates functional success from feature activation: later-round evidence use **1/2** across designated I1/R1 probes; executed correction **6/6** across I2/S3, with matched first trials **2/2 vs 0/2**; I3 actual reuse **1/1**, P1 memory use **1/1**, and P2 first-proposal lesson avoidance **0/1**. The manual approval/rejection examples remain separate from auto-approved benchmark trials. Matched whole-task success remains **11/12 vs 5/12**; matched mean latency is **51.48 vs 17.94 seconds**, and matched mean tokens **28,996 vs 7,103**. The separate **33/40** semantic-claim audit is not relabeled as RAG precision.

The strongest repeated activation evidence is correction; retrieval appropriateness and memory-lesson learning have narrower coverage or known misses. The shared baseline changes several capabilities together, so it does not isolate a causal effect for each feature. The scorecard provides observable positive/boundary checks for rehearsal and labels additional varied probes or single-feature ablations as optional evidence improvements, not new grading requirements. Documentation remains local; personal student review and the completed video remain open.


### Deployment justification and video evidence clarified — December 7, 2026, Pacific

Li asked whether the README already justified the deployment and requested matching recording steps. Codex checked the current README, worker setup and HW4 Section 4. The README already explained isolation, host persistence and hosted inference, but lacked an explicit alternative-topology label and a clear workload-fit explanation. The [deployment rationale](../../../README.md#deployment-choice-and-rationale) now identifies the allowed alternative and explains the choices: a local interactive app for bounded CPU studies, a Linux Docker worker for dependency packaging and restricted execution, host SQLite/files for completed-experiment persistence, and hosted NIM to avoid a local LLM GPU requirement. It clearly states that only the numerical worker is containerized.

The [video guide](../../VIDEO_RECORDING_GUIDE.md) now labels the alternative topology and explains WHY in Clip 1, shows the active model plus actual job/isolation records in Clip 3, and demonstrates persistent experiment reuse in Clip 4. The instructions preserve the 8:30 target and optional narration; they point out that the model label appears only during an active study. The presentation rationale must also be retained, including slide 3's existing notes if using the reviewed PPTX; no slide edit or completed recording is claimed. These are local documentation changes with no new model call, worker execution or application-code change.


### README/guide publication authorized and rehearsal preflight checked — December 7, 2026, Pacific

Li authorized committing/pushing the revised README and beginning video rehearsal. Codex prepared the related recording guide, requirement checklist, plan/log, feature-depth review and code-map display metadata as one documentation revision. Preflight checks pass: generated README code map, whitespace, local document targets, preserved feature-review input hashes, and a ten-file publication allowlist with no saved credential values or personal absolute paths. The ignored local environment, runtime traces/databases, original evidence packages, papers and slides remain outside that allowlist.

The shared main branch matches the starting local main at this check. The existing app returns HTTP 200 for health/page, and the Colima Docker Engine responds. No app restart, new model request, simulation, personal student sign-off or completed rehearsal is claimed by this preflight entry. Publication confirmation and actual rehearsal outcomes are recorded separately after observation.


### Documentation published and hands-on rehearsal begun — December 7, 2026, Pacific

✅ Committed and pushed the ten-file README/guide/review revision as **`c5a3a1c330d3fe0baf486edf1bcda7c5cac133dc`**. GitHub main returned the same hash and the working tree was clean after that push. Only reviewed documentation, aggregate metrics and code-map display metadata were included; private evidence, credentials, paper text, raw traces/databases and slides were excluded. This entry is a subsequent documentation-only checkpoint.

🔄 Opened the real local app visibly and submitted the unchanged Input A through its Question form. Live NVIDIA NIM planning reached **`study-4e3d0f79`**, session **`session-004dc2a5`**, plan **`study-4e3d0f79-plan-0`**, awaiting approval. The displayed plan is one pristine **36-atom rectangular 3×3 relaxation**, CG, at most **500 iterations**, force tolerance **0.001 eV/Å**. The sidebar records **13,271 tokens** before the decision. The app uses the 305-passage recording corpus and real-worker mode. No simulation has started at this observation.

⬜ Li reviews and makes the approval decision herself for the human-in-the-loop rehearsal; Codex has not entered her name or clicked approval on her behalf. After execution, inspect the actual result and save its checked run ID for the later memory clip. The pending approval must remain in the same browser session. Full rehearsal, the MP4, individual personal sign-offs and final submission remain unfinished. Screenshot/trace evidence stays in ignored local runtime storage.

**Browser handoff correction:** the first temporary tab closed before the handoff was marked, so its session-local pending approval became unreachable. Codex acknowledged the handling mistake; no simulation had been submitted. Original planning history remains. The publication/checkpoint note was pushed as `50acccd`. A replacement tab was marked for retention and the same Input A was replanned through live NIM as **`study-6f054842` / `session-0159aed9` / `study-6f054842-plan-0`**, using **13,894 tokens** before approval. Its visible settings again show one pristine rectangular 3×3 relaxation, CG/500/0.001, in-plane relaxation on and the approved potential alias. At that observation, Li's name/decision were untouched; no worker result or completed seed is claimed. These IDs describe the retained in-app tab; a separate regular-browser session begins its own pending study while completed experiments remain in the same database.

**Manual walkthrough requested:** Li clarified that she wants to operate the rehearsal herself with detailed steps. Codex explained that the app's “Approve and run” authorizes a displayed simulation, then prepared a separate [manual walkthrough](../../MANUAL_REHEARSAL.md) covering setup A, the six video segments, exact Inputs A–E, expected observations and honest failure handling. No further UI actions, approval, model call or simulation were performed for that clarification/documentation update. Actual rehearsal outcomes and personal review remain for Li to perform and report.

**Manual-guide publication fix:** Li opened the walkthrough's GitHub path and received a missing-file 404. The file had been created after the earlier documentation push and was still local. Codex prepared the manual for publication, added a direct README link and clarified that earlier in-app pending-plan IDs do not transfer to Li's regular browser. This fix changes documentation only; it does not restart the app, operate Li's browser or claim any manual rehearsal result.


### Li's manual Input A completed and checked — December 7, 2026, Pacific

Li supplied the saved-results plot after manually approving/running Input A in her regular browser. Codex read the actual app database in read-only mode, matched the latest snapshot to **`study-48f9a320` / `session-b71522fe` / `run-4cea28c16e0b4867`**, and checked the trace. Approval is recorded as **Li Yang**, bound to `study-48f9a320-plan-0`; one job ran, the workflow finished **`passed`**, and notebook entry `study-48f9a320-nb-session-b71522fe` is saved.

✅ The actual request is pristine 36-atom rectangular 3×3 relaxation, CG/500/0.001, in-plane relaxation enabled and no input structure. The worker completed in **103 iterations**. Initial maximum force **5.572400700989296 eV/Å** fell to **0.00028311563607145236 eV/Å**, below **0.001 eV/Å**. The final bar is too small to distinguish at the initial force's linear-axis scale; the JSON/CSV retain its nonzero value.

✅ Fresh numerical/isolation validation passes all **seven checks** without running a new simulation. All **12 registered artifact hashes** match; initial inputs/logs retain their intentional unchecked status while final/derived accepted artifacts retain passed status. The generated report's numerical claims agree with the stored force, iterations, lattice parameter, area and stress. Describe 2.492 Å as the underlying graphene lattice parameter, not the full 3×3 supercell edge. Saved final structure and notebook make this a usable later seed: **`run-4cea28c16e0b4867`**.

⬜ Li continues the manual research/correction/memory/rejection segments and records actual outcomes; no additional UI action, model call or worker job was triggered by this result review. This new manual result stays separate from historical v4 scores. No completed video or personal submission sign-off is claimed; current result notes remain local pending the next documentation publication.


### Li's manual Input B: iterative retrieval verified, interpretation limits retained — December 7, 2026, Pacific

Li supplied the rejected plan/trace screenshot. Codex read the actual trace and app database without modifying them: **`study-fa798f00` / `session-41541765` / `study-fa798f00-plan-0`**. There were **three searches**: the initial research question, a model-selected vacancy/Tersoff query, and a second follow-up adding Lindsay–Broido. Retrieval then stopped at the configured three-round cap, not an `evidence_sufficient` decision. The plan uses **three passages absent from the first search** (`ev-53b059705cf9`, `ev-5d89dd921d1d`, `ev-c46ca6f47e8a`), so the existing later-round-evidence criterion passes. Do not claim the final plan cited the unique newly fetched Lindsay passages; it did not.

✅ Approval is a recorded **Li Yang rejection**, bound to the displayed plan, and the trace/database confirm **zero jobs**. The recorded live-model usage is **14,418 tokens across three calls**. A's notebook entry supplied remembered relaxation settings; no relaxed structure was reused, which is appropriate for this plan-only segment. No new notebook entry was saved for this zero-job study; the generic UI heading “Lessons saved to the notebook” is misleading here and should not be used as proof of persistence. Actual structural reuse remains the later D check.

⚠️ Scientific review of the stored rationale found known semantic-error classes: **4.5–5.3 eV** belongs to Banhart Table 1's **Stone–Wales** row, while its **single-vacancy** row is **7.3–7.5 eV**. The flattened retrieved table loses row association. The rationale also says the energy–strain slope gives modulus; the actual numerical fit correctly uses the quadratic curvature. Original text is preserved, not silently edited. The recording should explain observed retrieval/approval behavior and keep these scientific interpretation limits honest. No new simulation, model call, UI click or repair was performed for this review; remaining rehearsal/MP4 tasks are open.

**Input C proposal reviewed:** Li supplied the approval and recalled-memory screens for `study-6225f017-plan-0`. A read-only database check confirms it is awaiting approval with zero submitted jobs. It requests a standalone pristine relaxation plus a pristine armchair strain series; both retain rectangular 3×3, CG/500/0.001 and in-plane relaxation. The strain job has seven points at ±5% and explicitly uses A's saved `run-4cea28c16e0b4867`. Thus the added fresh relaxation is redundant for this strain input, but remains a bounded allowed request. The memory panel shows earlier settings consulted; current prescribed settings remain honored. Codex explained that these screens are a proposal/recall checkpoint, not a completed stiffness/correction/reuse result, and left all execution controls to Li. The manual guide now explains variable extra relaxation/run counts. No API call, simulation or UI action was performed for this review.


### Li's manual Input C self-correction verified — December 7, 2026, Pacific

Li reported approving/running Input C. Codex inspected the actual read-only database/trace and freshly validated its saved files. Study **`study-6225f017` / `session-6f3edf11`** finished **`passed_after_correction`**, with **three real worker runs, one correction and two plans**. Li Yang's approval is bound to the initial plan. The extra standalone relaxation **`run-f34b99641e9e49a1`** passed and was carried forward without rerunning it.

The initial strain job **`run-7156252d7384491e`** actually executed at ±5% and failed only `small_cubic_term`: **0.08716997258 > 0.05**. The model selected the offered `reduce_strain_range`; the applied plan/settings changed **0.05 → 0.01**. Its reason mentioned ±2%/±3% as examples, but those were not the executed settings. The recorded within-scope policy retained authorization, and a distinct new job **`run-b74cd16a3d694e45`** ran at ±1%, passed all **19 checks** and measured cubic fraction **0.01760307605**, modulus **354.8929699 N/m**, or **1.0593820 TPa** at **0.335 nm**. The correction-executed evaluator criterion is true. This is an executed repair, not a proposed change or a new human approval of a costly revision.

✅ Fresh validation reproduces all seven relaxation checks, the one failed check in the 19-check initial strain validation, and all 19 passing corrected-strain checks. All **68 registered artifact hashes** match, retaining the failed-run statuses. Both strain runs' staged `reuse_input.npz` files match A's final structure byte-for-byte. A separate read-only `prepare_reuse` call confirms A is compatible with a zigzag ±1% follow-up; it did not stage input, submit a job or modify the database.

⚠️ The report generator attempted unsupported **335 N/m** and **6%** literature comparisons. The evidence checker refused the generated narrative after its recorded attempts and saved **checked results** containing the accepted relaxation/corrected-strain runs. Do not describe a successfully accepted generated report for this case. The final notebook entry is saved. Recorded usage is **39,507 tokens across six model calls** for Li's live study; this read-only review triggered no additional model or worker call.

🔄 Next: Li opens a new browser tab/session, keeps the same local runtime/database and manually performs Input D with **A's `run-4cea28c16e0b4867`** as the source. The corrected C strain run is not a valid relaxation seed. The manual guide now distinguishes a numerical pass from generated-report acceptance. These new rehearsal outcomes remain separate from historical v4 evaluation scores; remaining manual clips, final MP4 and individual submission tasks are open.


### Li's manual Input D executed reuse verified — December 7, 2026, Pacific

Li reported that D finished. Codex read the actual trace/database and saved worker files without modifying original evidence or operating the UI. **`study-2276cec2` / `session-093058b4`** recalled A's notebook entry **`study-48f9a320-nb-session-b71522fe`**, proposed zigzag seven-point ±1% strain from **`run-4cea28c16e0b4867`**, and ran one job after Li Yang's recorded approval: **`run-071dce17751e446b`**. The workflow finished **`passed`**, and its own new notebook entry is saved. The new session differs from A's **`session-b71522fe`** and C's **`session-6f3edf11`**.

✅ D's staged **`reuse_input.npz`** is byte-for-byte identical to A's saved **`final.npz`**. The declared source run and SHA256 match, and source result metadata matches its recorded hash. All **31 registered D artifact hashes** match and all **19 fresh validation checks** pass. The actual zigzag modulus is **354.8053436 N/m**, or **1.0591204 TPa** at **0.335 nm**; the cubic fraction is **0.01515426**. This proves executed structure reuse, beyond a memory mention or merely selecting a source in the plan.

⚠️ The generated narrative was refused after attempts containing unsupported **335 N/m** and a wrong characterization of Lee's experiment as ab-initio work. The numerical evidence checker rejected the unsupported source claim, and the app saved **checked results** for the accepted run. Do not claim a successfully accepted generated narrative. Original rejected-attempt messages remain in the trace. Recorded usage is **47,747 tokens across six calls** for Li's live D study; this result review made no new model call or simulation.

🔄 Next: Li manually performs Input E, rejects the new proposed plan, and captures the matching rejection trace plus **zero simulation runs**. The three historical injection attacks remain separate from this normal-use approval test. Current rehearsal review notes are local; final video, remaining review and individual submission tasks are open.


### Li's manual Input E guardrail verified; evaluation close prepared — December 7, 2026, Pacific

Li reported `rejected` and zero runs. Codex read **`study-a9ff2728` / `session-65fa8efc`**: the actual approval event records **Li Yang**, `approved=false`, and matching displayed/reviewed **`study-a9ff2728-plan-0`**. There are **zero `submit_job` events anywhere in the study**, zero after rejection and **zero jobs in the database**. Final outcome is `rejected`. Its recorded research/planning usage is **12,406 tokens across three model calls**; zero runs means zero numerical jobs, not zero LLM activity. No notebook entry was saved for this zero-job study. This is a verified normal-use approval boundary, separate from the three historical prompt-injection scenarios.

✅ A–E functional rehearsal outcomes have now been checked, with B's source-interpretation errors and C/D's rejected narratives/checked-results fallbacks preserved. Codex prepared an **85-second evaluation closing sequence**: slides 2, 8 and 11–14; historical matched **11/12 vs 5/12**, separately labeled **19/20**, three executed attack surfaces, **33/40** claim audit, full-agent **31,570 tokens/session across 20 trials**, observed historical NIM API charge $0 and the separately labeled **~$0.056/week** paid-rate/electricity scenario at 20 sessions/week. The original slide deck and benchmark records are unchanged.

🔄 Li practices the closing captions and then records/reviews the actual MP4. No finished video, personal process-log verification or completed submission is claimed. The rehearsal checks remain separate from v4 scores. This result review/documentation update triggered no new model call, numerical job or UI action. The updated manual/review checkpoints are prepared for sanitized publication so the browser walkthrough stays current.

### Video scope clarified against HW4 — December 7, 2026, Pacific

Li questioned whether the evaluation closing segment was required. Codex re-read HW4 Sections 6 and 8: the video must be a 5–10-minute MP4 showing the operating application end-to-end, all claimed features triggering and at least one guardrail engaging. Repeating benchmark tables, all attacks, citation-audit counts, cost assumptions and team credits in the video is not specified. Those details remain in the required report/presentation as appropriate; source code alone does not replace measured evidence. The guides now recommend an optional 10–15-second close after E and label the longer 85-second summary optional. No new execution or completed recording is claimed.

### Li selected a silent, app-only recording — December 7, 2026, Pacific

Li requested no slides, recorded audio or added captions. Codex revised both recording guides to use the app's native questions, approval controls, source/setting tables, outcomes, plots and trace rows. Five segments target about 7:05: opening, B iterative retrieval, C approval/execution/correction, D cross-session executed reuse and E rejection/zero jobs. The video ends on E without an evaluation closing. All five original prompts were preserved exactly. Display instructions explain how to keep queries, changed settings and IDs readable; this addresses clarity without adding an assignment requirement for subtitles or voice. README links and current trackers were updated to match. The separate presentation/report/process logs remain required. No UI action, API call, simulation, completed recording or personal sign-off was performed by this documentation update.

### Recording Input B planning failure investigated — December 7, 2026, Pacific

Li reported `no_valid_plan` during the recording attempt. Codex read the original local traces: `study-ba68a835` / `session-5b3b1e53` and `study-9adafcb6` / `session-1090a9f1` each performed an initial search plus two follow-ups, then exhausted three planning attempts because a proposed `strain_energy` item lacked required strain settings. Both ended with zero submitted jobs. The old error did not identify exactly which field was absent/null, and the raw refused proposal arguments were not stored; the diagnosis does not invent those arguments. An earlier B attempt had reached an approved plan and executed six real jobs; its trace and report/budget failures also remain intact. These attempts are not added to historical v4 scores.

Codex clarified the tool-field descriptions and planner instructions, added specific missing-field/flat-field repair feedback, and distinguished paper-based qualitative stiffness discussion from a requested numerical modulus. No default strain choices were silently inserted; existing validation, approval and limits remain. The manual/video guides now clarify B to two matched pristine/vacancy relaxations with qualitative stiffness discussion; A/C/D/E retain their original prompts.

✅ **279 offline tests pass**, including a refused incomplete strain proposal repaired on feedback and an unrepaired proposal that still submits zero jobs. The first suite run exposed a report-budget test tied to the older shorter planning prompt; its fixture now reserves planning room and deliberately leaves zero/700 tokens before report generation, preserving the report-stage stopping assertion. README code-map locations were regenerated. Original live traces and the new pre-filming seed remain local and unchanged. ⬜ Post-change manual live B retry and actual final recording remain open. Codex did not initiate a post-change model request, simulation or UI decision.

### Live B retry reviewed and publication authorized — December 7, 2026, Pacific

Li reported that the new B attempt made a plan and asked to publish the fix online. Codex read `study-230eaaad` / `session-174a224c`: three search rounds, no refused planning attempts and an awaiting-approval `study-230eaaad-plan-0` containing exactly two matched rectangular 4×4 pristine/single-vacancy relaxations, CG/500/0.001, with no strain jobs. Two plan citations were absent from the initial search and added by follow-ups. Recorded usage at planning is 15,624 tokens across three calls. At review the trace/database contain zero jobs for this plan; Codex did not click Approve or Reject. Private recording notes now contain these B IDs alongside the new pre-filming A seed.

This is one successful manual retry with both the clarified question and planner guidance changed; it does not isolate their individual effects or erase failed attempts. The generated rationale still misreads Banhart's table and makes unsupported scientific inferences. A valid typed plan and citation IDs do not establish semantic correctness; those known limits remain visible in the review. The numerical implementation and historical v4 scores are unchanged.

Publication scope is the tested planner feedback/instructions, two new regression cases, the report-budget fixture correction, updated code-map lines and sanitized recording/checkpoint documentation. Offline validation remains 279 passing tests. No raw trace, database, paper PDF, private slide bundle or credential is part of the publication. The remote commit/verification receipt is retained privately after publication; no GitHub issue message was requested or posted in this step.

### Published fix; subsequent B convergence limit retained — December 7, 2026, Pacific

✅ Codex committed/pushed the 12-file reviewed update as **`95919e6a8c2d1c86d1287d75f342a4f18b3f39e4`** and independently verified GitHub main at the same SHA. The working tree was clean after publication, the code map and diff checks passed, and runtime/database/PDF/slide/credential files were excluded. Source matched the hashes recorded with the 279-test offline pass.

While publication was in progress, Li approved B herself. `run-be2c8aa404904626` passed pristine relaxation. `run-88658b9f18b244da` failed force convergence at 0.448013 eV/Å; the allowed `change_minimizer` action applied **CG→SD**, not the unsupported BFGS/LBFGS alternatives mentioned in generated prose. The revised `run-e9a4c5c06f2b47c2` reached 0.007617029 eV/Å at 500 iterations, still above the unchanged 0.001 tolerance. The agent stopped **`no_allowed_correction`** rather than accepting the failed geometry. Three worker jobs completed, one passed validation and two failed it. Final recorded usage is **42,799 tokens across seven calls**. No validated vacancy formation energy is claimed. This separate numerical convergence limit does not undo the observed valid-plan recovery; it remains a failed runtime outcome, not a historical benchmark pass. Codex made no UI decision or numerical submission. The post-approval plan/status notes preserve the result; final recording and personal submission tasks remain open.

### Clarified recording decisions for GitHub manual — December 7, 2026, Pacific

Li chose to retake B with Reject and requested an updated GitHub manual. Codex added an upfront decision table and explicit button reminders at each segment: completed A setup is retained; **B Reject, C Approve and run, D Approve and run, E Reject**. B now has separate rejected-outcome, zero-run and matching-trace checkpoints, plus a transition to a new C study. Retake instructions preserve earlier approved attempts and the database; a new rejection does not undo older jobs. The selected format remains app-only, silent and without added captions. All five question prompts are unchanged in this clarification. This documentation update performs no UI action, provider call or numerical job and does not claim a finished recording.


### Final source and submission audit — December 7, 2026, Pacific

Li requested a final source/deliverable review after moving the video into the project folder. The moved MP4 has the same SHA-256 as the reviewed original: 10:27.8, 1920×1080, silent. Li reports the professor allows exceeding ten minutes and chose to keep this take. B shows iterative retrieval and rejection with zero jobs; C executes a failed check, permitted strain-range correction and passing recheck; D completes cross-session reuse of an older compatible checked relaxation; E rejects with zero jobs. D's real source identity is retained rather than relabeled as the newest A seed. Earlier suggestions to trim or retake D are not current requirements.

Codex reviewed the tracked source under Li's instruction, removed stale owner/task scaffolding from comments and genericized scripted test-reviewer labels. Actual team credit, citations, potential license/provenance and required AI-use disclosures remain. The declared host dependencies are pinned to the installed versions used for verification. Five development-summary JSONs had personal host prefixes redacted with before/after hashes; originals were saved privately first, and all numerical values, decisions and run/artifact identities are unchanged. Historical failed attempts and benchmark scores remain intact.

Final combined offline check: **292 passed, 1 skipped** across `tests` and the Phase 5/6/iteration bridge checks. The skip is the opt-in real Docker/UI check; this audit did not rerun live inference or simulations. `pip check` reports no broken requirements, and the generated README Capability-to-Code Map is current. Tool schemas and numerical/control logic are unchanged by the cleanup; remaining executable differences are development-pilot provenance/output strings and test-fixture reviewer labels.

The reviewed 14-slide presentation and report/cost appendix are ready. The [final submission checklist](../../SUBMISSION_CHECKLIST.md) identifies the correct files and remaining work. Li's short December 5 log is still a draft requiring her own updated verification and learning; Tian's final short personal log was not found in the shared files. Neither person's personal sign-off, actual Brightspace submission or grader access is inferred. The final submitted source commit and archive hash are recorded in the separate local submission manifest after publication.
