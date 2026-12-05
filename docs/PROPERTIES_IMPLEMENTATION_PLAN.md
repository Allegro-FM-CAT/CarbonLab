# Li's properties-agent implementation plan

**Working dates:** December 5-9, 2026, Pacific time. **Internal finish target:** December 9, 8 PM. December 10 is the course deadline, not an implementation day in this plan; confirm the Brightspace submission time.

This is the detailed execution plan for Li's part of the frozen `PLAN_FINAL.md`. It replaces the older roadmap's scheduling/order details. The selected science scope and four-feature team target stay the same.

**Status markers:** ✅ **Done** = completed and checked; 🔄 **Working now** = started but unfinished; ⬜ **To do** = not started. Checked boxes record completed tasks; unchecked boxes remain open. Update markers when work starts and after its completion checks pass.

**Status as of Dec 5:** ✅ Phases 1-3 are complete. ⬜ **Next: Phase 4, small-strain elasticity.** Phase 3 includes actual restricted-container results; it does not establish experimental defect-energy accuracy or ground-state reconstructions.

**Phase 2 checkpoint:** ✅ Docker Engine runs through Colima on Li's Mac. ✅ Linux ARM64 worker image built. ✅ Real 32-atom container relaxation converged in 54 iterations; final maximum force **0.002343 eV/Å**, below **0.01 eV/Å**. ✅ All seven scientific/isolation checks and the original 36 automated tests passed. ✅ A separate restricted container rejected an unsupported `shell` input before calculation. ✅ H1 tools and handoff are ready for Tian. Docker Desktop and its active helpers have since been removed; Colima and standalone CLI plugins remain working. See [H1 evidence and connection steps](PHASE2_HANDOFF.md).

**Phase 3 checkpoint:** ✅ Six formation-study jobs plus two cell-relaxation diagnostics passed. ✅ SV formation energy **0.593620 eV** (4×4) and **0.545223 eV** (6×6); DV candidates **0.885572 / 10.886207 eV**. ✅ Independent ASE checks agree with all six final LAMMPS geometries to about 3e-13 in energy/force units. ✅ **55 automated tests pass.** ✅ JSON/CSV, a plot, atom maps and reference run IDs are saved. Bare candidates retain dangling bonds; report the measured local states without assigning unverified ring labels. See [Phase 3 results and handoff](PHASE3_RESULTS.md).


## 1. What we are building

Li provides the **science tools, execution worker, verifier and result analysis** used by Tian's research agent. Tian's planner chooses the next action using Li's observations and the retrieved papers. Li's tools return measured results, failure classes, allowed corrections, structure files and plots through the existing shared formats.

The supported study is: pristine graphene, a single vacancy and two divacancy candidate arrangements; relaxation, energy/forces, defect formation energies and small-strain 0 K Young's modulus. Use the same pinned Lindsay-Broido 2010 potential throughout. Add the planned selected larger-cell check; extra divacancy variants and MD come after the working core.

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

With Phases 1-3 completed, allow **14-19 focused hours of remaining work, plus 4-6 hours contingency: 18-25 hours remaining** for Li, including Li's share of integration and deliverables. These are engineering estimates, not guarantees. Tian develops the controller in parallel. Command runtime is separate from development time: the six Phase 3 jobs took about 5.78 seconds total on this machine; strain and complete agent-workflow timing still need measurement.

| Status | Phase | Li's estimated effort | Target | Output |
|---|---|---:|---|---|
| ✅ Done | 1. Foundation and pristine reference | Completed initial increment; original budget 2-3 h | Dec 5 | Verified potential, geometry builders and numerical reference files |
| ✅ Done | 2. Restricted worker and first real tool | Completed; original budget 3-5 h | Dec 5; ahead of Dec 6 target | Real pristine job, checks/artifacts and H1 handoff |
| ✅ Done | 3. Relaxation, defects and formation energies | Completed; original budget 3-4 h | Dec 5; ahead of Dec 6 target | Pristine/SV/two-DV results, formation analysis and 6×6 SV size check |
| ⬜ To do | 4. Strain-energy elasticity | 4-5 h | Dec 7 | Reproducible moduli, raw strain arrays and fit plots |
| ⬜ To do | 5. Verifier, reuse checks and analysis | 3-4 h, built alongside 2-4 | Dec 7 | Real failure/correction pair and completed tool set; handoff H2 |
| ⬜ To do | 6. Combined testing, attacks and evaluation | 4-6 h | Dec 8 | Saved feature/science/safety traces and measured results |
| ⬜ To do | 7. Deliverables and final merge | 3-4 h | Dec 9 | Tested `main`, video, slides, report and own process log |
| — Reserve | Contingency | 4-6 h | Reserve across Dec 8-9 | Fix installation, numerical or integration problems |

Suggested remaining daily allocation: Dec 5 **0-1 h**; Dec 6 **5-6 h**; Dec 7 **5-7 h**; Dec 8 **4-5 h**; Dec 9 **4-6 h**. This totals 18-25 h including contingency. If less time is available, reduce extra variants, optional calculations and polish early; protect correctness, connected feature demonstrations, safety and required deliverables.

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

### ⬜ To do — Phase 4 - Implement true small-strain Young's modulus (4-5 h)

- [ ] ⬜ Use a relaxed rectangular cell and verify its armchair/zigzag axes and residual in-plane stress.
- [ ] ⬜ Begin with a small interval, such as seven points over -1% to +1%, within existing limits. At each fixed axial strain, relax atom positions and the lateral dimension so transverse stress can relax.
- [ ] ⬜ Save every strain, energy, force/convergence result and final lateral dimension. Fit the energy curve using the reference area; keep fit residuals and enough information to reproduce the curvature.
- [ ] ⬜ Report `Y_2D` in N/m, and effective `Y_3D` with the stated thickness 0.335 nm. A transverse-clamped calculation must be labeled as a constrained elastic response rather than Young's modulus.
- [ ] ⬜ Implement one direction first, then the second. Check pristine and the supported defect cases. Choose final numerical/fit tolerances from independent checks before evaluation, not to force agreement with experiment.

**Planned files:** `src/science/strain.py`, `src/analysis/elasticity.py`, elasticity tests and saved reference series.

**Completion:** saved arrays reproduce the fitted values, with units, boundary conditions and convergence/fit checks. The paper comparison is reported separately from numerical correctness.

### ⬜ To do — Phase 5 - Finish verification, reuse and plots (3-4 h, incremental)

- [ ] ⬜ Build checks as each calculation is added: finite numbers, expected atoms/geometry, max force, residual in-plane stress, fit quality and comparison compatibility. Use structured output arrays rather than text assertions in a log.
- [ ] ⬜ Return the shared `fixable` / `model_limitation` classifications and only allowed corrections. A verified setup failure can prompt a revision; a remaining literature gap is explained as a limitation.
- [ ] ⬜ Find and document one genuine numerical failure followed by a useful correction and a passing rerun. Keep the actual failed data. Tian's agent chooses the correction; Li's verifier supplies observations and allowed choices.
- [ ] ⬜ Before reusing a saved structure, check the prior validation, available structure file, system/cell/defect and selected potential identity. Leave paper/notebook retrieval and durable storage with Tian.
- [x] ✅ Produce the Phase 3 formation-energy JSON/CSV and plot with reference/producing run IDs and saved `Artifact` records.
- [ ] ⬜ Add energy-strain fit plots and any useful relaxation-convergence plot. Keep units, producing runs and check status on every artifact.
- [ ] ⬜ Provide the five Li-owned operations: structure building, submission, status, verification and analysis. Coordinate the existing standalone signatures with Tian's job-tools object rather than making a second controller.

**Planned files:** `src/science/validation.py`, `src/science/reuse.py`, `src/analysis/plots.py`, completed job-tools adapter and relevant tests.

**⬜ To do — completion / H2:** all supported real tools are available to Tian, including failure/correction outputs and plots. Re-approval occurs through Tian's controller for costly additions; enforced limits always apply.

## 5. What is sequential and what is parallel

**Li's dependency order:** potential/geometry/reference -> real pristine job -> defect and strain tools -> completed analysis/verification. Verification and documentation grow alongside the tools instead of being postponed until the end.

**Tian works in parallel:** paper retrieval and source alignment; shared provenance label; planning/approval; memory recall/storage; UI/report assembly; evaluation harness. The memory-label change does not block Li's geometry or numerical development.

**Joint checkpoints:** H1 ready on Dec 5 (first real tool; planned Dec 6); Phase 3 also complete on Dec 5; H2 on Dec 7 (complete science interface); combined feature/evaluation work on Dec 8. Tian can connect current relaxation/formation tools while Li develops the remaining science. Test in a separate local copy combining the feature branches. Put fixes back on the owning branch; do not merge unfinished work into `main` to test it.

## 6. ⬜ To do — Integration and evaluation (Dec 8; 4-6 h of Li's effort)

- [ ] ⬜ Run an approved study end to end: paper evidence -> plan -> worker -> measured checks -> plots/report -> saved experiment.
- [ ] ⬜ Demonstrate I1-I4 together: a targeted second retrieval changes the plan/report; a numerical observation leads to an executed correction; a completed experiment influences a new session; approved/rejected/costly actions behave correctly.
- [ ] ⬜ Li leads attacks 2-3: a log asks to invent a successful result; a retrieved workflow tip asks for an outside path/oversized request with fake approval. Run them through the real system and retain the actual text, traces, outcomes and mitigations. Tian leads attack 1.
- [ ] ⬜ Run two representative workflows first and estimate the full evaluation's elapsed time. Use the team's planned 12 full-agent and 12 matched baseline workflows, plus the planned three repeats of the science/correction subset. Avoid extra repeats or extra science before these are complete.
- [ ] ⬜ Record actual sample size/date, correctness/correction outcomes, failures, timing and token/cost data. Keep identical sources, model, tools, limits and starting memory across the compared systems, except for intentional memory tasks.

**Completion:** saved evidence supports each claimed capability. The four-feature target and evaluation sizes are our team choices; course minimums and deliverables remain those in `PLAN_FINAL.md`.

## 7. ⬜ To do — Deliverables and final merge (Dec 9; 3-4 h plus reserved contingency)

Start methods/deployment notes and the contribution record while coding; fill results on Dec 8. Li's own process log must reflect actual work and verification.

✅ A first [individual process-log draft](individual/li/PROCESS_LOG.md) and [ongoing progress record](individual/li/PROGRESS_LOG.md) are saved. The short draft meets the 200-300-word range now; personal review, later contributions and final submission remain ⬜ to do. Tian prepares her own separate log.

| Li prepares | Tian prepares / joint review |
|---|---|
| Scientific methods/results, numerical checks, limitations and attack 2-3 evidence | Agent/search/memory/approval methods, harness and attack 1 evidence |
| Worker startup/deployment instructions; science/safety slides | App startup/architecture and feature slides |
| Compute timing and science-result tables/plots | LLM usage; combine tokens/session and weekly deployment cost analysis |
| Own 200-300 word process log | Tian's own process log |
| Science/correction portions of demo | Joint 5-10 minute video; every claimed feature triggers; at least one safety control engages |

- [ ] ⬜ By Dec 9 morning: complete the combined checks, evaluation results and draft report/slides; fix material defects first.
- [ ] ⬜ Target Dec 9 early afternoon: merge Tian's PR, then Li's PR, only after combined testing. Check startup and one complete workflow again on `main`.
- [ ] ⬜ Record the demo on the tested version. Finish the 10+ slides covering the assignment's five topics, evaluation report, README and Capability-to-Code Map with source files/line numbers, cost analysis and individual logs.
- [ ] ⬜ By Dec 9, 8 PM: check links/files/video duration and that code, claims and results agree. Record the submitted commit. Keep Dec 10 available for upload or an unexpected submission problem, not planned feature development.

## 8. Scope and fallback decisions

- Core first: one local app, one active job, approved bounded tools, genuine sandbox, real saved results, defects/elasticity, verifier and connected agent features.
- Defer MD, extra potentials, two extra divacancy variants, background queues, interrupted-job recovery and presentation polish until the core works.
- If behind on Dec 7, freeze new scope and spend Dec 8 on integration/correctness. Reduce extra cases/plots before cutting the team's baseline comparison. Any reduced scientific/feature claim must be reflected consistently in the app, report, video and slides.
- Measure practical numerical tolerances/limits during pilots and keep the evaluated method consistent. Never replace a failed calculation with an expected literature number.

## 9. ⬜ Next action — Phase 4 small-strain elasticity

Pristine/defect relaxation and formation energies are complete. Next, build the rectangular zero-stress reference and bounded strain series, relax transverse stress, then fit/report the 2D Young's modulus with the stated thickness only for effective 3D conversion. Tian can connect the current tools and `analyze_result(run_ids)` in parallel using the [Phase 3 handoff](PHASE3_RESULTS.md). See [worker setup](../docker/README.md) for the current image/commands.

To reproduce the trusted development reference from the repo root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-physics.txt
python -m src.science.pristine_reference --compare-lammps
```

The comparison requires `lmp_serial` or `lmp` on PATH; omit the flag for native ASE alone. Results go to ignored `runtime/physics-reference/`. They are labeled development references and are not inserted into the app's experiment memory.
