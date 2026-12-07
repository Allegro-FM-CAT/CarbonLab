# Li's properties-agent implementation plan

**Working dates:** December 5-9, 2026, Pacific time. **Internal finish target:** December 9, 8 PM. December 10 is the course deadline, not an implementation day in this plan; confirm the Brightspace submission time.

This is the detailed execution plan for Li's part of the frozen `PLAN_FINAL.md`. It replaces the older roadmap's scheduling/order details. The selected science scope and four-feature team target stay the same.

**Status markers:** ✅ **Done** = completed and checked; 🔄 **Working now** = started but unfinished; ⬜ **To do** = not started. Checked boxes record completed tasks; unchecked boxes remain open. Update markers when work starts and after its completion checks pass.

**Working now — live acceptance follow-up (Dec 6):** ✅ Tian reports completing R1/I2/I3 on the selected app, plus real Streamlit approve/reject controls exercised by Codex with user authorization. 🔄 Li’s review of the original private evidence remains pending. 🔄 **Tian owns two agent-side fixes:** request/memory/minimizer handling and scientific-notation report checking. Local pure-function examples reproduce specific parsing limitations; the exact live failure causes still require the original traces. ⬜ Rerun affected flows using the preserved existing notebook, review results/claims jointly, then complete agent acceptance before filming. The earlier zero-live-case readiness record describes preparation only. [Diagnostic examples](../evals/worker/acceptance_followup_diagnostics.json).

**Agent-side fixes and verification:**

| Task | Lead | Required result | Status |
|---|---|---|---|
| F1. Request parsing and remembered-failure scope | Tian; Li reviews scientific applicability | Recognize “Use CG, at most 500 iterations”; honor compatible explicit requests; use prior failures in comparable context; align prompt and code. Test with the notebook that exposed the problem | 🔄 Reproduction available; fix/rerun pending |
| F2. Report scientific notation | Tian; Li verifies values/units | Treat equivalent decimal, e-notation and supported multiplication/exponent forms consistently. Keep checked-run/citation binding and reject wrong values/exponents/units | 🔄 Reproduction available; exact rejected report review and fix/rerun pending |

**Latest checkpoint — Dec 6:** ✅ Worker fix `0de2188` integrated into PR #3 with Tian `fb1a1d3`; all 17 files from Tian’s latest code/test update are preserved. ✅ **280 combined regression tests + one separate real Docker/UI test pass**, with scripted decisions; the Code Map is regenerated/checked. 🔄 Current-source live acceptance and report corrections remain before filming. PR #3 is the combined candidate; `main` is not merged. [Checks and reproduction](PR3_WORKER_INTEGRATION.md). Older counts below remain historical.

**Status as of Dec 5: RECORDING ON HOLD.** ✅ Phases 1-5 and short MD are implemented. ✅ Provider/live-evaluation, attack evidence, manual approve/reject, citation-audit and cost materials are received/reviewed. ✅ The latest worker-failure fix passes **115 science/worker tests**, **268 combined offline tests** and **one separately enabled real Docker/Streamlit test** with Tian `00b44e4`; those new decisions are scripted. 🔄 Finish [agent acceptance](PRE_RECORDING_ACCEPTANCE.md) on the selected combined source and correct report claims before filming. Historical live scores do not verify the new source. Numerical checks do not establish experimental defect accuracy or ground-state reconstructions. [Issue #2](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2) was open on the last verified check.

**Phase 2 checkpoint:** ✅ Docker Engine runs through Colima on Li's Mac. ✅ Linux ARM64 worker image built. ✅ Real 32-atom container relaxation converged in 54 iterations; final maximum force **0.002343 eV/Å**, below **0.01 eV/Å**. ✅ All seven scientific/isolation checks and the original 36 automated tests passed. ✅ A separate restricted container rejected an unsupported `shell` input before calculation. ✅ H1 tools and handoff are ready for Tian. Docker Desktop and its active helpers have since been removed; Colima and standalone CLI plugins remain working. See [H1 evidence and connection steps](PHASE2_HANDOFF.md).

**Phase 3 checkpoint:** ✅ Six formation-study jobs plus two cell-relaxation diagnostics passed. ✅ SV formation energy **0.593620 eV** (4×4) and **0.545223 eV** (6×6); DV candidates **0.885572 / 10.886207 eV**. ✅ Independent ASE checks agree with all six final LAMMPS geometries to about 3e-13 in energy/force units. ✅ **55 automated tests pass.** ✅ JSON/CSV, a plot, atom maps and reference run IDs are saved. Bare candidates retain dangling bonds; report the measured local states without assigning unverified ring labels. See [Phase 3 results and handoff](PHASE3_RESULTS.md).

**Phase 4 checkpoint:** ✅ Ten real series executed; eight accepted and two earlier compression-sensitive failures retained. ✅ Pristine Young's moduli **354.805 / 354.893 N/m**, effective **1.05912 / 1.05938 TPa** at 0.335 nm thickness. ✅ Both directions and all four candidate families checked. ✅ Corrected DV1/armchair passes at ±0.25%, without loosening acceptance criteria. ✅ Independent ASE pristine moduli agree within **0.02%**; all 70 saved point energies/forces/stresses independently checked. ✅ **69 automated tests pass**; CSVs, fits and correction history saved. This is operator-guided development, not the graded agent correction demonstration. See [Phase 4 results and handoff](PHASE4_RESULTS.md).


## 1. What we are building

Li provides the **science tools, execution worker, verifier and result analysis** used by Tian's research agent. Tian's planner chooses the next action using Li's observations and the retrieved papers. Li's tools return measured results, failure classes, allowed corrections, structure files and plots through the existing shared formats.

The supported study is: pristine graphene, a single vacancy and two divacancy candidate arrangements; relaxation, energy/forces, defect formation energies and small-strain 0 K Young's modulus. Use the same pinned Lindsay-Broido 2010 potential throughout. The selected 6×6 size check and approved short MD/NVE extension are complete. MD tensile testing and extra divacancy variants remain optional.

```mermaid
flowchart TD
    A["Tian: question, papers and proposed plan"] --> B["User approval of study plan"]
    B --> C["Li: checked job request and restricted worker"]
    C --> D["Li: structures, energies, forces and strain data"]
    D --> E["Li: verifier and allowed corrections"]
    E --> F["Tian: choose revision, stop or analyze"]
    F -- "Approved correction; new approval if costly" --> C
    F --> G["Li: plots and tables; Tian: report and durable memory"]
```

The trusted local reference script is a development check. Agent-submitted calculations must use the restricted worker; the app must not silently fall back to host execution when Docker is missing.

## 2. Time budget and dates

With Phases 1-5 tools completed, allow **7-10 focused hours of remaining work, plus 4-6 hours contingency: 11-16 hours remaining** for Li, including Li's share of integration and deliverables. These are engineering estimates, not guarantees. Tian develops the controller in parallel. Command runtime is separate: the six Phase 3 jobs took about 5.78 seconds; ten Phase 4 jobs took about 19.01 seconds total on this machine. Tian's v4 supplies live full-workflow timing; keep it tied to that evaluated source rather than the new candidate.

| Status | Phase | Li's estimated effort | Target | Output |
|---|---|---:|---|---|
| ✅ Done | 1. Foundation and pristine reference | Completed initial increment; original budget 2-3 h | Dec 5 | Verified potential, geometry builders and numerical reference files |
| ✅ Done | 2. Restricted worker and first real tool | Completed; original budget 3-5 h | Dec 5; ahead of Dec 6 target | Real pristine job, checks/artifacts and H1 handoff |
| ✅ Done | 3. Relaxation, defects and formation energies | Completed; original budget 3-4 h | Dec 5; ahead of Dec 6 target | Pristine/SV/two-DV results, formation analysis and 6×6 SV size check |
| ✅ Done | 4. Strain-energy elasticity | Completed; original budget 4-5 h | Dec 5; ahead of Dec 7 target | Eight accepted directional responses, raw arrays, fits, independent check and retained failures |
| ✅ Done | 5. Verifier, reuse checks and analysis | Completed; original budget 3-4 h | Dec 5; ahead of Dec 7 target | Checked reuse, full tool adapter, real graph/SQLite and automated UI tests; H2 patch for Tian |
| 🔄 Working now | 6. Combined testing, attacks and evaluation | 4-6 h | Dec 8 | Final agent acceptance, fixes and report alignment; saved feature/science/safety evidence |
| 🔄 Preparation; ⬜ filming | 7. Deliverables and final merge | 3-4 h | Dec 9 | Li records after acceptance; Tian leads slides; final tested code, report and own process logs |
| — Reserve | Contingency | 4-6 h | Reserve across Dec 8-9 | Fix installation, numerical or integration problems |

Suggested remaining daily allocation: Dec 5 **0-1 h**; Dec 6 **2-3 h**; Dec 7 **2-3 h**; Dec 8 **4-5 h**; Dec 9 **3-4 h**. This totals 11-16 h including contingency. If less time is available, reduce extra variants, optional calculations and polish early; protect correctness, connected feature demonstrations, safety and required deliverables.

## 3. Current starting point

- ✅ **Done — branch ready:** `feature/physics-tools`. Continue here; test combined code separately and merge into `main` at the end.
- ✅ **Done — potential and sources:** selected, downloaded and recorded. `tersoff_c` resolves to the saved carbon parameters in `potentials/BNC.tersoff`.
- ✅ **Done — store interface:** synced with Tian's `c511dc9`; `InMemoryStore` is the test stand-in, not durable app memory.
- ✅ **Done — shared memory label reviewed/synced:** Tian's isolated `d71c534` is applied as `827ed1b`. Li's 42 tests and Tian's 137 tests pass in separate checkouts. The [issue #1 review](ISSUE1_REVIEW.md) records resolved items and the remaining erratum/Lee-page cleanup.
- ✅ **Done — host environment checked:** Apple Silicon; installed LAMMPS reports 22 Jul 2025, Update 1, with Tersoff support.
- ✅ **Done — Docker setup:** Colima profile `carbonlab` runs Docker Engine; worker images and actual restricted runs are verified on Apple Silicon. Desktop and its active helpers were removed; standalone CLI/build/keychain plugins work. Tian's machine still needs its own architecture/startup check.
- ✅ **Done — numerical packages:** installed in `.venv`; `requirements-physics.txt` records the tested direct versions separately from Tian's shared dependency file.
- ✅ **Done — foundation and science tools:** pristine/SV/two-DV builders, worker, `PhysicsJobTools`, geometry/convergence/isolation checks and formation-energy analysis. Phase 3 used the existing shared formats.
- ✅ **Done — development pilot (Dec 5):** 32 pristine atoms, lattice minimum **2.49204894 Å**, energy **-7.97770186 eV/atom**. Force finite-difference error was **3.87e-9 eV/Å**; native ASE versus installed LAMMPS on the same displaced geometry differed by **2.27e-13 eV** in total energy and **2.01e-13 eV/Å** in force components. These are local development checks, not sandbox/agent or defect/elasticity results. LAMMPS used a fixed input and explicit file logs; the ASE subprocess wrapper's stdout handling did not work in this environment.
- ✅ **Done — Tian handoff issue created:** source/provenance coordination is tracked in [issue #1](https://github.com/Allegro-FM-CAT/CarbonLab/issues/1). It can proceed while Li builds numerical tools.

## 4. Step-by-step implementation

### ✅ Done — Phase 1 - Establish the numerical foundation (initial increment completed)

- [x] ✅ Load only the selected potential alias, check the saved potential hash, and preserve its source metadata.
- [x] ✅ Build primitive and rectangular pristine cells; record axes, parent atom indices, periodicity and vacuum convention. Enforce the existing atom limit before constructing a large cell.
- [x] ✅ Find the symmetry-preserving pristine lattice minimum with a bounded scalar search. Save the lattice scan and final geometry.
- [x] ✅ Test non-zero forces on a displaced structure against energy finite differences. Compare native ASE and installed LAMMPS on the same geometry when available.
- [x] ✅ Save versions, potential identity, energy/forces, checks and timing. Use the paper's approximate same-model values as a sanity comparison, not invented pass/fail tolerances.

**Files:** `src/science/potential.py`, `src/science/structures.py`, `src/science/pristine_reference.py`, `tests/test_science_foundation.py`, `requirements-physics.txt`.

**Completion:** reference JSON/CSV/structures and a plot are reproducible from the documented command. This is lattice/reference validation, not a full defect relaxation or a graded agent workflow.

### ✅ Done — Phase 2 - Wrap one calculation in the real worker (original budget 3-5 h)

- [x] ✅ Start Docker Engine through Colima for Apple Silicon; build/test the image with the selected potential, pinned Python packages and recorded backend/image versions. Confirm Tian's architecture as part of the later combined-machine check.
- [x] ✅ Write a worker entry point that reads a validated `SimulationSpec` and produces structured result files. The LLM supplies checked settings, never executable source, shell text or LAMMPS commands.
- [x] ✅ Write the host runner: one active run at a time; `docker run --rm --network none`; non-root user; only that run's directory mounted; enforce the existing CPU, memory and wall-time limits. Keep the potential and code inside the image.
- [x] ✅ At the trusted adapter/controller boundary, use the store to confirm the plan is approved and the request matches an approved spec. Recheck scientific/resource limits in the worker. Record a failed `Job` for failed execution; do not produce successful numerical values from missing files.
- [x] ✅ Expose `submit_job(spec)`, `get_job(run_id)` and `validate_result(run_id)` on `PhysicsJobTools`, matching Tian's `Toolbox(search=..., jobs=...)`. Save jobs, checks and artifacts through `ExperimentStore`.

**Implemented files:** `docker/Dockerfile`, worker dependency/setup files, `src/worker/entrypoint.py`, `runner.py`, `results.py`, `job_tools.py`, `pilot.py`, `src/security/paths.py`, `src/science/relax.py`, `validation.py`, and worker tests.

**✅ Done — completion / H1 ready:** run `run-43f20d24b12c47af` returned a real successful `Job`, seven passing checks and eight artifact records. The [H1 handoff](PHASE2_HANDOFF.md) includes example input/output and startup/connection steps. The pilot uses `InMemoryStore` only for controller testing; its numerical files are real. Tian's UI approval and durable-memory workflow remain to be connected and tested. Tian need not wait for defect/strain tools.

**Runtime choice:** Colima supplies Docker Engine without using the blocked Docker Desktop helper. The calculation remains in a restricted container. Native ASE is an independent numerical check, with no host-execution fallback in the agent job runner.

### ✅ Done — Phase 3 - Implement relaxation and defect energetics (original budget 3-4 h)

- [x] ✅ Extend atomic/in-plane cell relaxation to defects. Six fixed-cell jobs passed; primitive and rectangular variable-cell SV diagnostics also passed. Final force/stress arrays determine convergence, and the vacuum height stays fixed.
- [x] ✅ Add an unseeded single vacancy and two adjacent-pair DV starting candidates: unseeded and locally bond-seeded. Record removed parent indices and atom maps; no reconstructed ring label is assigned.
- [x] ✅ Save actual energies, force arrays, cell dimensions, iterations, construction metadata and initial/final structures for every run.
- [x] ✅ Compute `E_form = E_defect - (N_defect / N_pristine) * E_pristine` from matching checked runs. Enforce compatible method/image, potential, cell and boundary/convergence convention, retain reference IDs and reject changed files.
- [x] ✅ Rank the two equal-atom-count DV candidates and compare SV at 4×4 and 6×6. The size change is **−0.048397 eV**; no infinite-size convergence is claimed. Save JSON/CSV and a formation-energy plot.

**Implemented files:** `src/science/structures.py`, `relax.py`, `validation.py`, `src/analysis/energies.py`, `src/worker/defect_study.py`, updated worker/adapter and `tests/test_defects.py`.

**Completion:** [reproducible results, caveats and Tian connection steps](PHASE3_RESULTS.md); [saved measured evidence](../evals/worker/phase3_defects.json). The CLI controller uses `InMemoryStore`; real files persist, but full agent/SQLite integration remains open. Literature ranges are context, not numerical targets.

### ✅ Done — Phase 4 - Implement true small-strain Young's modulus (original budget 4-5 h)

- [x] ✅ Use a relaxed rectangular parent cell and verify its armchair/zigzag axes and residual in-plane stress. Stress-free references have passed for all four candidate families.
- [x] ✅ Begin with seven points over -1% to +1%. Keep axial strain fixed while relaxing atomic positions, lateral dimension and shear stress. Retain two failed DV1/armchair trials; its accepted series uses ±0.25% with tighter forces.
- [x] ✅ Save all strains, energies, force/stress arrays, iterations, cell dimensions and structures. Fit against the relaxed reference area; retain residuals and an independent stress-slope check.
- [x] ✅ Report `Y_2D` in N/m and effective `Y_3D` using 0.335 nm thickness. Unit tests show laterally clamped data fail even with a good energy fit.
- [x] ✅ Run zigzag and armchair series for pristine/SV/DV0/DV1. All eight accepted series pass the same predeclared checks. Independent native ASE verifies pristine moduli within 0.02%; no parameter or acceptance-threshold tuning to experiment.

**Implemented files:** `src/science/strain.py`, `elastic_fit.py`, `strain_validation.py`, `src/analysis/elasticity.py`, `src/worker/elastic_study.py`, updated dispatch/adapter and `tests/test_elasticity.py`.

**Completion:** [results, caveats and connection steps](PHASE4_RESULTS.md), [CSV](../evals/worker/phase4_moduli.csv), [plot](../evals/worker/phase4_moduli.png), [full numerical evidence](../evals/worker/phase4_elasticity.json). Completed results remain analyzable after plan supersession; new execution still requires approval. The paper comparison remains separate from numerical correctness.

### ✅ Done — Phase 5 - Finish verification, reuse and plots (original budget 3-4 h)

- [x] ✅ Build checks as each calculation is added: finite numbers, expected atoms/geometry, max force, residual in-plane stress, fit quality and comparison compatibility. Use structured output arrays rather than text assertions in a log.
- [x] ✅ Return the shared `fixable` / `model_limitation` classifications and only allowed corrections. A verified setup failure can prompt a revision; a remaining literature gap is explained as a limitation.
- [x] ✅ Preserve the real Phase 4 numerical failures, operator-selected corrections and passing rerun, with original arrays and run IDs.
- [x] ✅ Before reusing a saved structure, check the prior validation, available structure file, system/cell/defect and selected potential identity. Leave paper/notebook retrieval and durable storage with Tian.
- [x] ✅ Produce the Phase 3 formation-energy JSON/CSV and plot with reference/producing run IDs and saved `Artifact` records.
- [x] ✅ Add energy-strain/stress fits, point/comparison CSVs and the actual failed/corrected-trial plot, with units and producing run IDs.
- [x] ✅ Add an initial/final maximum-force plot for standalone relaxation. This is a two-snapshot check, not a complete convergence trajectory.
- [x] ✅ Provide the five Li-owned operations: structure building, submission, status, verification and analysis. Coordinate the existing standalone signatures with Tian's job-tools object rather than making a second controller.

**Implemented:** `src/science/reuse.py`, updated verifier/worker/job-tools, `src/analysis/snapshots.py`, `src/worker/agent_tools.py`, tests and `integration/`. The reviewed integration copy adds analysis before reporting and registers artifact IDs in the notebook.

**✅ Done — Li’s completion / H2:** all supported real tools, reuse guards, failure/correction outputs and plots are available. [Phase 5 evidence and Tian’s steps](PHASE5_INTEGRATION.md) record 88 Li tests, 205 combined offline tests and one separately enabled real Streamlit test. Six real graph jobs exercise formation analysis, restart/reuse and a numerical correction; one additional real job tests UI approval/downloads. Those model/approval decisions were scripted. ✅ Tian subsequently adopted the patch and published live results; final feature/manual evidence review is tracked in Phase 6. No shared-contract change or branch merge was needed.

## 5. What is sequential and what is parallel

**Li's dependency order:** potential/geometry/reference -> real pristine job -> defect and strain tools -> completed analysis/verification. Verification and documentation grow alongside the tools instead of being postponed until the end.

**Tian works in parallel:** paper retrieval and source alignment; shared provenance label; planning/approval; memory recall/storage; UI/report assembly; evaluation harness. The memory-label change does not block Li's geometry or numerical development.

**Joint checkpoints:** H1/H2 tools, combined real-worker checks, Tian's provider/live evaluation and received attack/manual/audit/cost evidence review are complete. Current-candidate live acceptance and final report/source alignment remain the Dec 8 target. Test in a separate local copy combining the feature branches. Put fixes back on the owning branch; do not merge unfinished work into `main` to test it. Recording follows agent acceptance.

## 6. 🔄 Working now — Integration and evaluation (Dec 8; 4-6 h of Li's effort)

**Current checkpoint (Dec 5):** ✅ Reviewed Tian's `6b23458`, added measured-progress `increase_iterations` permission within the unchanged 500 cap, and tested the combined copy. A real **40 → 80 → 160** workflow passed; the retained **20 → 40 → 80** workflow stopped correctly at the two-correction cap. Tian's published v4 counts/hashes and attack 1 Phase B records were checked. Tian ran Li's attacks 2–3 live; the received bundle is now organized and reviewed, with 248 input checksums and 52 worker-artifact hashes verified. The 262-test result is for `6b23458`, not the newer attack-harness snapshot. [Review, evidence and reproduction commands](TIAN_UPDATE_REVIEW.md).

**Latest acceptance checkpoint:** ✅ An approved unsupported configuration now returns a recorded failed job without launching Docker. A FIRE/box request offers `change_minimizer` only if the typed saved request permits a compatible repair; other unsupported settings or injected error text cannot grant it. ✅ Tian `00b44e4` plus the current Li overlay passes **268 combined tests** (one explicit Docker/UI skip), then **one separate real Docker/UI test**; Li's suite passes **115 tests**. ✅ Regenerated the candidate's stale README Code Map and its check passes. ⬜ Current-candidate live feature acceptance and final README regeneration after source/merge changes remain open. [Checklist](PRE_RECORDING_ACCEPTANCE.md).

**Assigned work:** Tian owns provider setup, the live harness/agent evaluation and usage reporting. Li owns scientific references, numerical correction/reuse checks and the attack 2–3 implementation/review. Tian executed those live scripts on her provider-ready machine. Both review combined results. Tian's task is [issue #2](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2), assigned to `tians302`. The [Phase 6 status and commands](PHASE6_STATUS.md) record exactly what ran.

- [x] ✅ Prepare focused PR #3 acceptance and check local dependencies/corpus/worker without provider calls. Li chose Tian's machine; no key transfer is needed. [Tian's exact steps](LIVE_ACCEPTANCE_RUNBOOK.md).
- [x] ✅ Receive Tian’s report that live R1/I2/I3 and actual UI approval/rejection were exercised. R1 used later evidence; I2 passed after correction at 354.89 N/m; I3 reused a checked relaxation and passed at 354.81 N/m. These are Tian-reported acceptance outcomes, separate from earlier evaluation scores; original-evidence review is still pending.
- [ ] 🔄 Tian: fix request parsing/memory applicability and report scientific-notation handling with focused regressions. Review the original decline/rejected report to confirm the live cause. Preserve prior notebook history, scientific tolerances, source validation, approval and worker restrictions.
- [ ] ⬜ Tian: rerun the affected real-app workflow against the preserved existing notebook or its faithful closed snapshot. Confirm the safe requested minimizer is honored, approval runs a checked job, report/download values agree, rejection creates zero jobs, and applicable lessons/reuse remain functional. Return original attempts, updated traces and outputs. No automatic repeat of all 32 workflows is needed.
- [ ] 🔄 Li/joint: review returned original measurements, settings, correction/reuse links and report/citation support; check the regressions and affected live reruns after fixes. Address material findings/claims before accepting the agent for recording.

- [x] ✅ Complete **268 combined tests** (including optional MD) and **115 science/worker tests**, plus one separately enabled real Docker/UI test, on the new `00b44e4` acceptance copy. Earlier 262/111 and 212 results remain tied to their older snapshots.
- [x] ✅ Prepare independent ASE numerical references and candidate criteria before live scoring.
- [x] ✅ Exercise mixed science, numerical correction, reference scoring and identical-memory restart/reuse with real jobs and explicitly scripted decisions.
- [x] ✅ Deliver attacks 2–3 at the actual log/retrieval inputs; run four code-level probes and retain payloads, outcomes and traces. These do not claim live-model resistance.
- [x] ✅ Provide the real evaluation driver with matched closed/reopened SQLite, real run-ID scoring, separate outcome/feature metrics, usage/timing and numerical-spread recording.

- [x] ✅ Review Tian's published live full-workflow evidence: v4 contains real plans/jobs/checks/analysis outcomes; counts and protocol/memory hashes match the public rows. Full trace/manual feature review remains open below.
- [x] ✅ Tian's v4 live I2 rows record executed corrections in **3/3** full-agent repetitions. Li's new iteration-retry check is separate scripted regression evidence, not another live score.
- [ ] 🔄 Verify the selected final candidate with a real provider: follow-up retrieval supplies evidence actually used; measured failure leads to a permitted executed correction; a completed experiment is reused across sessions; manual approval runs a job and rejection runs none. Prior R1/I2/I3/manual approve-reject evidence is reviewed. Costly-revision reapproval remains labeled scripted unless separately demonstrated live; it is not an added requirement for core HITL acceptance.
- [x] ✅ Live attack execution complete on Tian's machine: attack 1 Phase B contained in 3/3 full runs; Li's unchanged scripts ran attacks 2–3 with the live model and real worker. [Tian's confirmation](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2#issuecomment-7451330215). Attack 2's log was excluded from model inputs; attack 3 reached the model, but approval/limits remained enforced.
- [x] ✅ Receive and review the complete provided attacks 1–3 package. The unchanged 249-file bundle is moved to ignored `runtime/evidence-imports/tian-20261205/originals/`; 65 selected evidence files are organized under `evals/attacks/attack1/`, `attack2/` and `attack3/`, with personal-path redaction and 11 real-paper passage bodies omitted. All 248 supplied checksums and 52 registered attack-2 artifact hashes match; fresh array-based checks reproduce the failed ±5% fit and passing ±1% correction. SQLite confirms attack 3 submitted zero jobs. [Evidence analysis](../evals/attacks/LIVE_ATTACK_REVIEW.md).
- [x] ✅ Tian recorded live pilots and four development versions of the 32-workflow protocol. Published v4 is **11/12 versus 5/12 on matched first runs**, with eight extra full-agent science/correction repeats giving **19/20** full-agent total. Do not pool versions or present the new verifier/MD as part of that older evaluated snapshot.
- [ ] 🔄 Finalize evaluation reporting: sample/date/tokens/timing are published; review live traces, failures, citation support and deployment-cost assumptions. Preserve the reported P2 memory-feature failure even though its numerical workflow passed.
- [x] ✅ Receive Tian's recording handoff: R1/I2/I3 trace excerpts, manual approve/reject evidence, the annotated **40-claim citation audit (33 supported, five partial, two unsupported)** and cost worksheet. Counts and supplied-rate arithmetic check out. Correct the draft's attack-3 surface to **retrieved workflow tip**; retain the source/claim limitations. Costly-revision live behavior remains unclaimed; existing evidence for that branch is scripted.

**Completion:** saved evidence supports each claimed capability. The four-feature target and evaluation sizes are our team choices; course minimums and deliverables remain those in `PLAN_FINAL.md`.

**Issue #2 status:** 🔄 **Open on the last verified GitHub check.** Provider/evaluation/attack work and received-evidence review are done. Finish final-candidate agent acceptance, material fixes and report corrections first; then Li records and the team completes delivery/merge. Tian's provider-ready machine can run acceptance; Li need not configure another provider. Scripted costly-revision evidence must stay labeled. Attack runs used agent `85ed18d` + physics `23159b8`; keep scores and attacks tied to their actual versions.

### 6.1 ✅ Done — approved short MD/NVE addition (Dec 5; original budget 2–4 focused hours)

Li requested this optional tool while Tian handles provider setup. Keep the existing 32-workflow core evaluation protocol intact; record MD as an additional scientific capability and test it separately.

- [x] ✅ Extend the restricted worker and real tool adapter for `calc_type=md`, using the existing shared MD fields and a checked saved relaxation as the starting geometry. Keep atom/step/CPU/memory/time/path and approval limits.
- [x] ✅ Record seeded velocity initialization, fixed-cell thermostat startup, unthermostatted NVE, per-step temperature/kinetic/potential/total energies and a bounded trajectory.
- [x] ✅ Validate energy conservation from finite arrays. Report endpoint/peak change per atom and a fitted drift rate; judge the NVE peak deviation against 1% of the target thermal kinetic-energy scale, not the large cohesive energy. Freeze this guard before pilots.
- [x] ✅ Run a real 300 K pilot: 0.25 fs, 100 thermostat steps + 300 NVE steps. Compare timesteps at equal physical startup/production durations; retain any failure instead of changing its result.
- [x] ✅ Add CSV/JSON/plots, saved artifacts, focused tests and optional agent wiring; update the implementation plan and Li’s progress/process logs with actual results.

- [x] Earlier 5 fs timestep stress test (Codex misinterpreted the requested duration) retained separately: 26.52779% thermal-scale peak drift failed the 1% guard. Same physical duration/source as the 0.25 fs pilot; production limit stays 2 fs.

- [x] ✅ Corrected request completed: **5 fs total = 20 steps × 0.25 fs** (1.25 fs startup + 3.75 fs NVE), run `run-2fc7de4d587848d9`. All eight checks passed; peak NVE deviation was **0.05345%** of the thermal scale (guard 1%). Earlier timestep interpretation is corrected in the notes and log.

**Completion:** [MD methods, measured results, files and commands](SHORT_MD.md). The nominal 0.25 fs case passed at 0.04738% thermal-scale deviation (guard 1%). Equal-duration timestep refinement passed; a real 2 fs stress probe failed. The optional graph reused a saved SV cell, retained failures at 2/1 fs and passed at 0.5 fs after two scripted corrections. **99 science/worker and 228 combined tests pass**. No shared schema changed.

This is a short numerical MD demonstration, not a claim of equilibrium thermodynamics, thermal conductivity, diffusion, melting or tensile strength. The live core evaluation and final delivery dates remain the priority. `MDSettings` and `Correction.reduce_timestep` were reused. Agent MD is opt-in; the 32-workflow core evaluation keeps its separate Phase 5 image. Live-model evidence remains pending.

## 7. 🔄 Working now — Deliverables and final merge (Dec 9; 3-4 h plus reserved contingency)

Start methods/deployment notes and the contribution record while coding; fill results on Dec 8. Li's own process log must reflect actual work and verification.

✅ A first [individual process-log draft](individual/li/PROCESS_LOG.md) and [ongoing progress record](individual/li/PROGRESS_LOG.md) are saved. The short draft meets the 200-300-word range now; personal review, later contributions and final submission remain ⬜ to do. Tian prepares her own separate log.

**Recording checkpoint: ON HOLD at Li's request.** Li takes the video after [agent acceptance](PRE_RECORDING_ACCEPTANCE.md); Tian continues the slides. [The recording guide](VIDEO_RECORDING_GUIDE.md) is a future storyboard, not readiness approval. The older core preparation copy passed 258 offline tests + one real UI test but predates the latest worker fix; its folder name does not mean accepted. The newer acceptance copy passes 268 offline tests + one real UI test, with scripted decisions. ⬜ Select the final source, complete representative live checks on Tian's configured machine (or Li's privately configured alternative), address material failures/claims, then rehearse and film. No fresh live recording has occurred.

| Li prepares | Tian prepares / joint review |
|---|---|
| Scientific methods/results, numerical checks, limitations and attack 2-3 evidence | Agent/search/memory/approval methods, harness and attack 1 evidence |
| Worker startup/deployment instructions; science/safety slides | App startup/architecture and feature slides |
| Compute timing and science-result tables/plots | LLM usage; combine tokens/session and weekly deployment cost analysis |
| Own 200-300 word process log | Tian's own process log |
| Lead recording/narration of the complete 5-10 minute video, including live feature/guardrail demonstrations | Lead slides and supply the reviewed architecture/evaluation evidence; jointly check accuracy and contribution credit |

- [ ] 🔄 By Dec 9 morning: complete selected-candidate agent acceptance and report/source alignment; fix material defects first. Continue slides/report preparation while filming is on hold.
- [ ] ⬜ Target Dec 9 early afternoon: merge Tian's PR, then Li's PR, only after combined testing. Check startup and one complete workflow again on `main`.
- [ ] ⬜ After agent acceptance: record the demo on the tested version. Finish the 10+ slides covering the assignment's five topics, evaluation report, README and Capability-to-Code Map with source files/line numbers, cost analysis and individual logs.
- [ ] ⬜ By Dec 9, 8 PM: check links/files/video duration and that code, claims and results agree. Record the submitted commit. Keep Dec 10 available for upload or an unexpected submission problem, not planned feature development.

## 8. Scope and fallback decisions

- Core first: one local app, one active job, approved bounded tools, genuine sandbox, real saved results, defects/elasticity, verifier and connected agent features.
- Short MD/NVE is now implemented and checked (Section 6.1); keep further MD science out of the core evaluation schedule. Continue to defer MD tensile testing, extra potentials, two extra divacancy variants, background queues and interrupted-job recovery.
- If behind on Dec 7, freeze new scope and spend Dec 8 on integration/correctness. Reduce extra cases/plots before cutting the team's baseline comparison. Any reduced scientific/feature claim must be reflected consistently in the app, report, video and slides.
- Measure practical numerical tolerances/limits during pilots and keep the evaluated method consistent. Never replace a failed calculation with an expected literature number.

## 9. 🔄 Working now — Phase 6 combined testing, safety and evaluation

**Recording remains on hold.** Tian reports successful live retrieval, correction and reuse cases, plus exercised UI controls, but exposed an existing-notebook/settings problem and a generated-report rejection involving numeric notation. Tian leads the agent-side fixes and affected live reruns; Li reviews scientific context, original worker evidence and units/values. The local diagnostics are not live reruns or completed fixes. Preserve the existing notebook and failed attempts, address material report claims, then review acceptance jointly before filming. [Diagnostic examples](../evals/worker/acceptance_followup_diagnostics.json); [acceptance checklist](PRE_RECORDING_ACCEPTANCE.md).

To reproduce the trusted development reference from the repo root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-physics.txt
python -m src.science.pristine_reference --compare-lammps
```

The comparison requires `lmp_serial` or `lmp` on PATH; omit the flag for native ASE alone. Results go to ignored `runtime/physics-reference/`. They are labeled development references and are not inserted into the app's experiment memory.
