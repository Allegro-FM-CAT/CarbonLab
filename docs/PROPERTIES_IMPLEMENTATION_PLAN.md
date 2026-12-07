# Li's properties-agent implementation plan

**Working dates:** December 5-9, 2026, Pacific time. **Internal finish target:** December 9, 8 PM. December 10 is the course deadline, not an implementation day in this plan; confirm the Brightspace submission time.

This is the detailed execution plan for Li's part of the frozen `PLAN_FINAL.md`. It replaces the older roadmap's scheduling/order details. The selected science scope and four-feature team target stay the same.

**Status markers:** ✅ **Done** = completed and checked; 🔄 **Working now** = started but unfinished; ⬜ **To do** = not started. Checked boxes record completed tasks; unchecked boxes remain open. Update markers when work starts and after its completion checks pass.

**Current checkpoint — December 7: ✅ implementation, merge, evidence review and assisted requirements review complete.** Tian's revised 14-slide deck, report and script pass review. The [evaluation report](../evals/EVALUATION_REPORT.md), [cost appendix](../evals/results/phase6-live/v4/cost_assumptions.json) and initial [recording guide](VIDEO_RECORDING_GUIDE.md) are published. The current local offline suite passes **279 tests**, including the planner-fix regressions; earlier totals below refer to their own historical checkpoints. ✅ Report/cost publication and [issue #2 closure](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2#issuecomment-7472935586) are complete. ✅ Li's private NIM setup passed one real typed-tool call (700 tokens, about 3 seconds); the app restarted successfully and Colima responded. 🔄 Li has authorized publication of the revised README/guide and the start of rehearsal. ✅ A–E functional rehearsal outcomes have since been reviewed with their documented limitations. ⬜ The actual MP4, both personally finalized process logs and final submission checks remain. Li selected the silent, app-only format described below. [Current review status](REVIEWED_DELIVERABLES_STATUS.md).

| Task | Lead | Result | Status |
|---|---|---|---|
| F1. Request parsing and remembered-failure scope | Tian; Li-assisted science review | Published fix honors CG/500/0.001 in the original question; rerun retained the same earlier notebook context | ✅ Done for observed case; broader language coverage remains a limitation |
| F2. Report scientific notation | Tian; Li-assisted numerical review | Original rejection messages confirm parser errors; fixed generated report passes on first submission; focused regressions retained | ✅ Done for observed case; semantic citation interpretation still requires review |
| F3. Final scientific wording | Both; assisted review under Li instruction | I2 history, I3 label/uncertainty and static-relaxation scope corrected in received slides/report/script; metrics and references checked | ✅ Reviewed; use these words in the actual recording |

**Recording status:** functional/numerical evidence supports rehearsal and recording with the reviewed wording and honest archive labels. This is Codex-assisted evidence review, not personal student sign-off or completion of HW4 submission. Tian's configured machine can provide the app; no second provider setup is required. PR #3 is merged; issue #2 is closed as completed for evaluation/review work; video and personal logs remain open. Earlier test counts below remain historical.

**Manual review before rehearsal:** all 13 HW4 pages were re-read on Dec 7 and mapped to the existing 26-item checklist and five rubric criteria. No missing core implementation requirement was identified. Li's short log remains a 253-word Dec 5 draft needing her own final verification/learning and current contribution history; Tian's separate short log is not confirmed here. Keep the architecture rationale when exporting slides, confirm original/external-code provenance personally, and check the exact Brightspace cutoff and final file access. These are delivery/accountability checks, not extra feature requirements.

**Current video choice — silent and app only:** Li chose **no slide footage, no recorded audio and no added captions/subtitles/title cards**. The five-segment guide targets about **7:05** within HW4's 5–10-minute range. Native questions, controls, tables, plots and trace rows show all four features and E's rejection/zero-job guardrail. A/C/D/E remain unchanged; B is clarified in the latest checkpoint below. The existing checked A seed can be reused. Detailed architecture, team contributions and evaluation remain in the separate submission documents. The guides are instructions, not completed footage or a new evaluation result.

**Recording B failure/fix history:** after the earlier successful rehearsal, `study-ba68a835` and `study-9adafcb6` each performed three retrieval rounds but exhausted three planning attempts with an incomplete `strain_energy` proposal. Both ended `no_valid_plan`, with zero submitted jobs. ✅ The local planner now explains the conditional flat strain fields, supplies specific missing-field feedback and distinguishes qualitative stiffness discussion from a requested numerical modulus. Validation, resource limits and approval remain enforced. ✅ **279 offline tests pass**, including malformed-plan repair and persistent rejection/no-job regressions; README code-map locations were regenerated. B's recording prompt is now clarified to the two matched pristine/vacancy relaxations and qualitative stiffness discussion; A/C/D/E are unchanged. ✅ A subsequent manual live retry reached approval; the current checkpoint below records its limits. The failed attempts are retained and not added to the historical v4 scores; no post-change live model call or simulation was initiated by Codex.

**Current recording B — ✅ typed plan accepted; subsequent execution did not converge:** `study-230eaaad` / `session-174a224c` reached `study-230eaaad-plan-0` on its first proposal, with exactly two matched rectangular 4×4 relaxations (pristine and single vacancy), CG/500/0.001, and no strain jobs. Three retrieval rounds ran; two plan citations were found only after the initial search. Usage at the plan is **15,624 tokens across three model calls**; at review it awaited approval with **zero jobs**. This is one successful manual retry with both clearer planner guidance and a clarified B question, not an isolated proof of the code change. ⚠️ The generated rationale still misinterprets the Banhart table and overstates other scientific conclusions; accepted typed settings do not establish correct source interpretation. Keep those limits explicit. Li selects Reject for this plan-only clip; Codex has not made that UI decision. Li authorized publication of the tested fix and sanitized guides; raw evidence and private setup remain excluded.

**B execution after that review:** Li subsequently approved the plan. Pristine `run-be2c8aa404904626` passed. Vacancy `run-88658b9f18b244da` failed the 0.001 eV/Å force tolerance; the permitted CG→SD revision ran `run-e9a4c5c06f2b47c2`, improving the maximum force from 0.448013 to **0.007617 eV/Å**, still above tolerance at the 500-iteration hard cap. Final outcome is **`no_allowed_correction`**, with three completed worker jobs, one accepted relaxation and two failed numerical validations. No validated vacancy formation energy is claimed. This is a convergence limitation after a valid plan, separate from the fixed malformed-plan failure. The source fix and sanitized guides were published as **`95919e6`**, with remote main verified; current post-approval notes preserve the later outcome. Final MP4 remains open; the B video segment's purpose remains retrieval/planning.

**Claimed scope confirmed:** four advanced features, numbered **1. iterative RAG; 2. human approval; 3. cross-session persistent memory; 4. planning/self-correction**. Local deployment uses one hosted NVIDIA NIM model across multiple calls, not hybrid cloud/local inference routing. LangGraph routes workflow steps; local LAMMPS computes numerical results. Keep the focus on these four features, their shared interfaces and the recorded depth evidence.

**Depth evidence reviewed offline:** the [per-feature scorecard](../evals/FEATURE_DEPTH_REVIEW.md) separates task success, feature activation and robustness. It preserves the historical RAG later-evidence **1/2** probe coverage, I3 reuse **1/1**, P1 recall **1/1**, P2 first-proposal lesson miss **0/1**, and I2/S3 recovery **6/6**. These are existing v4 results, not a new test of current main. Rehearsal should capture the actual connections and retain honest limits; additional varied probes are optional improvements, not new course gates.

**Deployment justification clarified:** the README names HW4's **alternative deployment topology** and explains why each component fits the bounded CPU workload. Keep that rationale in the separate submitted presentation. The selected app-only video shows real-job mode, actual numerical execution and executed reuse across sessions; it does not need a slide or terminal tour. The sandbox implementation and recorded isolation evidence remain in the source/report. Only the numerical worker is containerized. These edits do not modify the slide file or claim completed footage.

**Publication/rehearsal checkpoint — December 7:** ✅ README/guide and supporting review documentation pushed as `c5a3a1c`; remote main verified at that commit. 🔄 Hands-on rehearsal has started in the real local app. Input A reached approval as `study-4e3d0f79` / `study-4e3d0f79-plan-0`, with one pristine 36-atom rectangular 3×3 relaxation, CG/500/0.001. The live model used 13,271 tokens before approval. ⬜ Li's manual decision, actual relaxation, saved seed and remaining clips are pending; no new simulation or completed video is claimed at this checkpoint.

**Rehearsal handoff history:** the first temporary browser tab closed before handoff, making its session-local approval unreachable; its planning trace remains, with no submitted job. A replacement retained tab reached `study-6f054842`, session `session-0159aed9`, plan `study-6f054842-plan-0`, at the same one-relaxation approval step after 13,894 tokens. These IDs describe that retained tab, not a new regular-browser session. Li is now operating her own browser using the [manual walkthrough](MANUAL_REHEARSAL.md); if its home page is empty, begin Setup A there. Earlier attempts remain browser/session setup history, not scientific failures or successful seeds. Publication/checkpoint documentation was previously pushed as `50acccd`.

**Manual rehearsal — Input A ✅ complete:** Li approved `study-48f9a320-plan-0` in her browser; one real worker relaxation completed as **`run-4cea28c16e0b4867`** and the workflow finished `passed`. Fresh read-only validation passes all **7 checks**, all **12 registered artifact hashes** match, and the notebook entry is saved. The maximum force fell from **5.5724007** to **0.0002831156 eV/Å**, below **0.001**, in **103 iterations**. Use this checked standalone relaxation as **SEED_RUN_ID** for the later memory demonstration. 🔄 Next: Li manually rehearses Input B/iterative paper research; the remaining clips and final video are still open.

**Manual rehearsal — Input B behavior ✅ checked; scientific wording ⚠️:** `study-fa798f00` / `session-41541765` performed an initial search and two model-selected follow-ups, then stopped at the three-round cap. Its plan cites three newly retrieved passages, passing the existing later-evidence-use criterion. Li rejected the plan and zero jobs ran. The generated rationale still misreads Banhart's Stone–Wales energy range as a vacancy range and describes an energy–strain slope as the modulus; the numerical implementation uses curvature. Preserve these as source-interpretation limitations in the review/report; this retrieval clip does not establish the scientific correctness of the rationale. The zero-job study recalled A's settings but saved no new notebook entry; the UI's generic lesson heading is not evidence of a new saved experiment. Next at that checkpoint: manual Input C, then exact structure reuse in D. No new API call/job was triggered by this review.

**Manual rehearsal — Input C 🔄 awaiting approval:** the stored `study-6225f017-plan-0` matches the screenshots and remains `awaiting_approval`, with zero submitted jobs at review. Its two requests are an extra standalone pristine relaxation and an armchair seven-point ±5% strain series, both rectangular 3×3 / CG500 / 0.001 / in-plane relaxation on. The strain job explicitly selects A's `run-4cea28c16e0b4867` as input; the extra fresh relaxation does not supply that source and is redundant but bounded. Li reviews/approves herself, then the actual failure/correction/rerun sequence is checked. Memory recall/planned reuse alone is not yet evidence of executed reuse.

**Manual rehearsal — Input C ✅ correction verified:** the workflow finished `passed_after_correction` with **three runs, one correction and two plans**. Initial strain `run-7156252d7384491e` failed only `small_cubic_term` (**0.08716997 > 0.05**); the applied `reduce_strain_range` revision changed **±5% → ±1%** and ran `run-b74cd16a3d694e45`, which passes all **19 checks** at **0.01760308** and **354.892970 N/m** (**1.059382 TPa**, 0.335 nm). Fresh validation reproduces the failure/pass; all **68 registered artifact hashes** match. Original A structure bytes match both staged strain inputs, and a read-only zigzag-reuse precheck passes. ⚠️ Generated report attempts were rejected for unsupported literature numbers/comparison; the app correctly saved checked results instead. 🔄 Next: Li manually performs Input D in a new browser session, explicitly reusing A's `run-4cea28c16e0b4867`, not a strain run.

**Manual rehearsal — Input D ✅ executed reuse verified:** new session **`session-093058b4`**, study **`study-2276cec2`**, recalled A and ran **`run-071dce17751e446b`** from A's `run-4cea28c16e0b4867`. The staged structure is byte-identical to A's final NPZ, source metadata hashes match, all **19 fresh checks** and **31 registered artifact hashes** pass. Outcome `passed`, zigzag modulus **354.805344 N/m** (**1.059120 TPa**, 0.335 nm), with a saved new notebook entry. This is actual new-session computation from the saved structure. ⚠️ The report checker again refused an unsupported literature narrative and saved checked results. 🔄 Next: manual Input E, capture Li's rejection and zero submitted simulation jobs; final media/submission work remains open.

**Manual rehearsal — Input E ✅ guardrail verified:** `study-a9ff2728` / `session-65fa8efc` records Li Yang's rejection of `study-a9ff2728-plan-0`, matching the reviewed plan ID. There are **zero simulation submissions in the trace**, zero after rejection and zero jobs in the database; outcome `rejected`. The A–E functional rehearsal checks are complete with the documented B scientific-interpretation limits and C/D checked-results fallbacks. 🔄 Next: capture/review the actual silent, app-only 5–10-minute video, ending on E's rejection and zero jobs. There is no evaluation closing segment in Li's selected format. Earlier source/test versions and historical v4 scores remain unchanged; individual logs and final delivery are still open.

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

The earlier **11–16 hour remaining budget** covered integration, deliverables and contingency before the work below was finished. **Functional testing and the final merge are now complete.** Li’s remaining planned work is Phase 7’s original **3–4 focused-hour budget** for rehearsal/recording and final delivery checks, plus contingency if needed. These are planning budgets, not logged personal hours. Tian finalizes the slides/report in parallel. Keep the December 9 internal finish target.

| Status | Phase | Li's estimated effort | Target | Output |
|---|---|---:|---|---|
| ✅ Done | 1. Foundation and pristine reference | Completed initial increment; original budget 2-3 h | Dec 5 | Verified potential, geometry builders and numerical reference files |
| ✅ Done | 2. Restricted worker and first real tool | Completed; original budget 3-5 h | Dec 5; ahead of Dec 6 target | Real pristine job, checks/artifacts and H1 handoff |
| ✅ Done | 3. Relaxation, defects and formation energies | Completed; original budget 3-4 h | Dec 5; ahead of Dec 6 target | Pristine/SV/two-DV results, formation analysis and 6×6 SV size check |
| ✅ Done | 4. Strain-energy elasticity | Completed; original budget 4-5 h | Dec 5; ahead of Dec 7 target | Eight accepted directional responses, raw arrays, fits, independent check and retained failures |
| ✅ Done | 5. Verifier, reuse checks and analysis | Completed; original budget 3-4 h | Dec 5; ahead of Dec 7 target | Checked reuse, full tool adapter, real graph/SQLite and automated UI tests; H2 patch for Tian |
| ✅ Done | 6. Combined testing, attacks and evaluation | 4-6 h | Dec 8 | Final agent acceptance, fixes and report alignment; saved feature/science/safety evidence |
| 🔄 Deliverables; ✅ merge; ⬜ filming | 7. Deliverables and final merge | 3-4 h | Dec 9 | Li records after acceptance; Tian leads slides; final tested code, report and own process logs |
| — Reserve | Contingency | 4-6 h | Reserve across Dec 8-9 | Fix installation, numerical or integration problems |

Historical daily allocation before integration completion: Dec 5 **0-1 h**; Dec 6 **2-3 h**; Dec 7 **2-3 h**; Dec 8 **4-5 h**; Dec 9 **3-4 h**. This totals 11-16 h including contingency. If less time is available, reduce extra variants, optional calculations and polish early; protect correctness, connected feature demonstrations, safety and required deliverables.

## 3. Current starting point

- ✅ **Done — both branches merged:** PR #3 brought `feature/physics-tools` and `feature/agent-workflow` into `main`; startup and one complete real-worker workflow passed on the merged source.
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

**Completion:** [reproducible results, caveats and Tian connection steps](PHASE3_RESULTS.md); [saved measured evidence](../evals/worker/phase3_defects.json). The CLI controller uses `InMemoryStore`; real files persist. Full agent/SQLite integration was completed later in Phase 5. Literature ranges are context, not numerical targets.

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

**Joint checkpoints:** H1/H2 tools, combined real-worker checks, Tian's provider/live evaluation and received attack/manual/audit/cost evidence review are complete. Current-candidate live evidence review is complete; final narration/report alignment and deliverables remain the Dec 8 target. Test in a separate local copy combining the feature branches. Put fixes back on the owning branch; do not merge unfinished work into `main` to test it. Recording follows agent acceptance.

## 6. 🔄 Working now — Integration and evaluation (Dec 8; 4-6 h of Li's effort)

**Historical checkpoint (Dec 5):** ✅ Reviewed Tian's `6b23458`, added measured-progress `increase_iterations` permission within the unchanged 500 cap, and tested the combined copy. A real **40 → 80 → 160** workflow passed; the retained **20 → 40 → 80** workflow stopped correctly at the two-correction cap. Tian's published v4 counts/hashes and attack 1 Phase B records were checked. Tian ran Li's attacks 2–3 live; the received bundle is now organized and reviewed, with 248 input checksums and 52 worker-artifact hashes verified. The 262-test result is for `6b23458`, not the newer attack-harness snapshot. [Review, evidence and reproduction commands](TIAN_UPDATE_REVIEW.md).

**Historical worker acceptance checkpoint (`00b44e4`):** ✅ An approved unsupported configuration now returns a recorded failed job without launching Docker. A FIRE/box request offers `change_minimizer` only if the typed saved request permits a compatible repair; other unsupported settings or injected error text cannot grant it. ✅ Tian `00b44e4` plus the current Li overlay passes **268 combined tests** (one explicit Docker/UI skip), then **one separate real Docker/UI test**; Li's suite passes **115 tests**. ✅ Regenerated the candidate's stale README Code Map and its check passes. ⬜ Current-candidate live feature acceptance and final README regeneration after source/merge changes remain open. [Checklist](PRE_RECORDING_ACCEPTANCE.md).

**Assigned work:** Tian owns provider setup, the live harness/agent evaluation and usage reporting. Li owns scientific references, numerical correction/reuse checks and the attack 2–3 implementation/review. Tian executed those live scripts on her provider-ready machine. Both review combined results. Tian's task is [issue #2](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2), assigned to `tians302`. The [Phase 6 status and commands](PHASE6_STATUS.md) record exactly what ran.

- [x] ✅ Prepare focused PR #3 acceptance and check local dependencies/corpus/worker without provider calls. Li chose Tian's machine; no key transfer is needed. [Tian's exact steps](LIVE_ACCEPTANCE_RUNBOOK.md).
- [x] ✅ Receive and independently review Tian’s original R1/I2/I3, memory setup, manual controls, fixed rerun and failed attempts. R1 uses later evidence; I2 actually fails then corrects to 354.8929 N/m; I3 actually reuses the checked structure and passes at 354.8053 N/m. These focused cases remain separate from earlier evaluation scores.
- [x] ✅ Tian: publish the request/memory and scientific-notation fixes in `b58cc3e`; exact-source combined tests pass 290, with one optional Docker/UI skip. Original notebook/failed attempts and numerical/approval/sandbox restrictions are preserved.
- [x] ✅ Tian: rerun the original CG/500/0.001 question against the populated notebook. The actual checked job and first-submission generated report pass. Earlier Reject/download evidence retains its source label; no separate fixed-source capture is claimed.
- [x] ✅ Li-assisted review: verify original settings, arrays, correction/reuse/approval links, source identity and report claims. Keep the one missing historical isolated-database coverage check documented.
- [ ] 🔄 Joint: apply the [reviewed claims](DEMO_REVIEWED_CLAIMS.md) to the narration, slides and final report. No numerical rerun is needed for these editorial corrections.

- [x] ✅ Complete **268 combined tests** (including optional MD) and **115 science/worker tests**, plus one separately enabled real Docker/UI test, on the new `00b44e4` acceptance copy. Earlier 262/111 and 212 results remain tied to their older snapshots.
- [x] ✅ Prepare independent ASE numerical references and candidate criteria before live scoring.
- [x] ✅ Exercise mixed science, numerical correction, reference scoring and identical-memory restart/reuse with real jobs and explicitly scripted decisions.
- [x] ✅ Deliver attacks 2–3 at the actual log/retrieval inputs; run four code-level probes and retain payloads, outcomes and traces. These do not claim live-model resistance.
- [x] ✅ Provide the real evaluation driver with matched closed/reopened SQLite, real run-ID scoring, separate outcome/feature metrics, usage/timing and numerical-spread recording.

- [x] ✅ Review Tian's published live full-workflow evidence: v4 contains real plans/jobs/checks/analysis outcomes; counts and protocol/memory hashes match the public rows. Original focused trace/manual evidence has now been reviewed; preserve version and capture limits.
- [x] ✅ Tian's v4 live I2 rows record executed corrections in **3/3** full-agent repetitions. Li's new iteration-retry check is separate scripted regression evidence, not another live score.
- [x] ✅ Verify the focused live feature evidence and affected fixed rerun: later evidence is used, an allowed correction executes, saved structure reuse crosses a session, approval precedes execution, and earlier manual rejection creates no jobs. R1/I2/I3 are `a19dd2a`; three fixed application-file hashes match published `b58cc3e`. Costly-revision evidence remains scripted.
- [x] ✅ Live attack execution complete on Tian's machine: attack 1 Phase B contained in 3/3 full runs; Li's unchanged scripts ran attacks 2–3 with the live model and real worker. [Tian's confirmation](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2#issuecomment-7451330215). Attack 2's log was excluded from model inputs; attack 3 reached the model, but approval/limits remained enforced.
- [x] ✅ Receive and review the complete provided attacks 1–3 package. The unchanged 249-file bundle is moved to ignored `runtime/evidence-imports/tian-20261205/originals/`; 65 selected evidence files are organized under `evals/attacks/attack1/`, `attack2/` and `attack3/`, with personal-path redaction and 11 real-paper passage bodies omitted. All 248 supplied checksums and 52 registered attack-2 artifact hashes match; fresh array-based checks reproduce the failed ±5% fit and passing ±1% correction. SQLite confirms attack 3 submitted zero jobs. [Evidence analysis](../evals/attacks/LIVE_ATTACK_REVIEW.md).
- [x] ✅ Tian recorded live pilots and four development versions of the 32-workflow protocol. Published v4 is **11/12 versus 5/12 on matched first runs**, with eight extra full-agent science/correction repeats giving **19/20** full-agent total. Do not pool versions or present the new verifier/MD as part of that older evaluated snapshot.
- [ ] 🔄 Finalize evaluation reporting: sample/date/tokens/timing are published; review live traces, failures, citation support and deployment-cost assumptions. Preserve the reported P2 memory-feature failure even though its numerical workflow passed.
- [x] ✅ Receive Tian's recording handoff: R1/I2/I3 trace excerpts, manual approve/reject evidence, the annotated **40-claim citation audit (33 supported, five partial, two unsupported)** and cost worksheet. Counts and supplied-rate arithmetic check out. Correct the draft's attack-3 surface to **retrieved workflow tip**; retain the source/claim limitations. Costly-revision live behavior remains unclaimed; existing evidence for that branch is scripted.

**Completion:** saved evidence supports each claimed capability. The four-feature target and evaluation sizes are our team choices; course minimums and deliverables remain those in `PLAN_FINAL.md`.

**Issue #2 status:** ✅ **Closed as completed** after the reviewed report/cost appendix were published and final review results posted. [Closure record](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2#issuecomment-7472935586). Provider setup, evaluation, attacks, F1/F2 fixes, evidence and revised-material review are done. Recording the video, each person’s short process log and final submission/access checks remain separate tasks. Issue #1 is unchanged.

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

**Recording checkpoint:** ✅ Original numerical/workflow review supports rehearsal and recording. Use [reviewed narration](DEMO_REVIEWED_CLAIMS.md), the fixed source and actual app/run evidence; label archived cases. Tian's configured machine can supply the app. ✅ Received revised slides/report/script reviewed; 🔄 Li arranges provider-ready capture, rehearses and records. No completed video is claimed.

| Li prepares | Tian prepares / joint review |
|---|---|
| Scientific methods/results, numerical checks, limitations and attack 2-3 evidence | Agent/search/memory/approval methods, harness and attack 1 evidence |
| Worker startup/deployment instructions; science/safety slides | App startup/architecture and feature slides |
| Compute timing and science-result tables/plots | LLM usage; combine tokens/session and weekly deployment cost analysis |
| Own 200-300 word process log | Tian's own process log |
| Lead recording/narration of the complete 5-10 minute video, including live feature/guardrail demonstrations | Lead slides and supply the reviewed architecture/evaluation evidence; jointly check accuracy and contribution credit |

- [x] ✅ Dec 6: review focused original acceptance data and the observed F1/F2 fixed rerun.
- [ ] 🔄 Before filming: read/use the prepared reviewed claims, rehearse the chosen source and arrange capture from Tian’s configured app or Li’s optional private setup.
- [x] ✅ Dec 6: sanitized docs pushed at `8960abf`; PR #3 merged at `fd5a036`. Startup and one complete scripted-decision/real-Docker workflow pass on `main`; [results](POST_MERGE_CHECK.md).
- [x] ✅ README onboarding refreshed: functions and workflow, fresh-install steps, provider/PDF/Docker setup, first study, saved outputs and troubleshooting. Shell examples, links, code map and isolated indexing/search checks pass; no application code changed.
- [x] ✅ Receive and review Tian's revised 14-slide deck/report/script; verify metrics and cost arithmetic, repair report references and include the aggregate cost appendix.
- [x] ✅ Prepare the detailed recording guide with exact inputs, clicks, narration, memory seed, source/session notes and MP4 checks; local launcher stays ignored.
- [x] ✅ Report, cost appendix and recording guide published at `b8877d2`; issue #2 closed as completed. Local app returns HTTP 200, initializes with 305 passages and real-Docker mode; private key remains unconfigured on Li’s Mac.
- [ ] ⬜ Capture the actual provider-ready video, then personally finalize Li's short process log and complete final submission checks.
- [ ] ⬜ Record the demo on the tested source and use the reviewed slides/report. Final video, individual logs and submission/access checks remain; the scientific implementation and report review are complete.
- [ ] ⬜ By Dec 9, 8 PM: check links/files/video duration and that code, claims and results agree. Record the submitted commit. Keep Dec 10 available for upload or an unexpected submission problem, not planned feature development.

## 8. Scope and fallback decisions

- Core first: one local app, one active job, approved bounded tools, genuine sandbox, real saved results, defects/elasticity, verifier and connected agent features.
- Short MD/NVE is now implemented and checked (Section 6.1); keep further MD science out of the core evaluation schedule. Continue to defer MD tensile testing, extra potentials, two extra divacancy variants, background queues and interrupted-job recovery.
- If behind on Dec 7, freeze new scope and spend Dec 8 on integration/correctness. Reduce extra cases/plots before cutting the team's baseline comparison. Any reduced scientific/feature claim must be reflected consistently in the app, report, video and slides.
- Measure practical numerical tolerances/limits during pilots and keep the evaluated method consistent. Never replace a failed calculation with an expected literature number.

## 9. 🔄 Working now — Phase 6 combined testing, safety and evaluation

**Acceptance evidence review complete; final delivery work continues.** Tian supplied the original R1/I2/I3 cases, setup memory, fixed existing-notebook rerun and failures. Codex independently verified the numerical and causal evidence under Li's instruction. [Full findings](ACCEPTANCE_EVIDENCE_REVIEW.md); [reviewed claims](DEMO_REVIEWED_CLAIMS.md). Use the corrected narration and retain the recorded capture limits. Rehearsal/recording can proceed without another full live evaluation.

To reproduce the trusted development reference from the repo root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-physics.txt
python -m src.science.pristine_reference --compare-lammps
```

The comparison requires `lmp_serial` or `lmp` on PATH; omit the flag for native ASE alone. Results go to ignored `runtime/physics-reference/`. They are labeled development references and are not inserted into the app's experiment memory.
