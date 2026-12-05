# Li's properties-agent implementation plan

**Working dates:** December 5-9, 2026, Pacific time. **Internal finish target:** December 9, 8 PM. December 10 is the course deadline, not an implementation day in this plan; confirm the Brightspace submission time.

This is the detailed execution plan for Li's part of the frozen `PLAN_FINAL.md`. It replaces the older roadmap's scheduling/order details. The selected science scope and four-feature team target stay the same.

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

With the foundation increment below completed, allow **20-28 focused hours of remaining work, plus 4-6 hours contingency: 24-34 hours remaining** for Li, including Li's share of integration and deliverables. These are engineering estimates, not guarantees. They assume roughly 6-8 hours on the full working days and Tian developing the controller in parallel. Command runtime is separate from development time; measure the pilot before estimating the evaluation batch.

| Phase | Li's estimated effort | Target | Output |
|---|---:|---|---|
| 1. Foundation and pristine reference | Completed initial increment; original budget 2-3 h | Dec 5 | Verified potential, geometry builders and numerical reference files |
| 2. Restricted worker and first real tool | 3-5 h | Dec 6, first half | Approved pristine job returning real `Job`/checks/artifacts; handoff H1 |
| 3. Relaxation, defects and formation energies | 3-4 h | Dec 6 | Pristine/SV/two-DV results and a selected size check |
| 4. Strain-energy elasticity | 4-5 h | Dec 7 | Reproducible moduli, raw strain arrays and fit plots |
| 5. Verifier, reuse checks and analysis | 3-4 h, built alongside 2-4 | Dec 7 | Real failure/correction pair and completed tool set; handoff H2 |
| 6. Combined testing, attacks and evaluation | 4-6 h | Dec 8 | Saved feature/science/safety traces and measured results |
| 7. Deliverables and final merge | 3-4 h | Dec 9 | Tested `main`, video, slides, report and own process log |
| Contingency | 4-6 h | Reserve across Dec 8-9 | Fix installation, numerical or integration problems |

Suggested remaining daily allocation: Dec 5 **1-3 h**; Dec 6 **6-8 h**; Dec 7 **6-8 h**; Dec 8 **6-8 h**; Dec 9 **5-7 h**. This totals 24-34 h including contingency. If less time is available, reduce extra variants, optional calculations and polish early; protect correctness, connected feature demonstrations, safety and required deliverables.

## 3. Current starting point

- Branch: `feature/physics-tools`. Continue here; test combined code separately and merge into `main` at the end.
- Potential and sources: selected, downloaded and recorded. `tersoff_c` resolves to the saved carbon parameters in `potentials/BNC.tersoff`.
- Store interface: synced with Tian's `c511dc9`; `InMemoryStore` is the test stand-in, not durable app memory.
- This Mac: Apple Silicon; installed LAMMPS reports 22 Jul 2025, Update 1, with Tersoff support. Docker is not installed yet.
- Numerical packages are now installed in `.venv`; `requirements-physics.txt` records the tested direct versions separately from Tian's shared dependency file.
- First increment added: `src/science/potential.py`, `structures.py`, `pristine_reference.py`, and numerical tests. These do not implement the agent-facing worker yet.
- Development pilot completed Dec 5: 32 pristine atoms, lattice minimum **2.49204894 Å**, energy **-7.97770186 eV/atom**. Force finite-difference error was **3.87e-9 eV/Å**; native ASE versus installed LAMMPS on the same displaced geometry differed by **2.27e-13 eV** in total energy and **2.01e-13 eV/Å** in force components. These are local development checks, not sandbox/agent or defect/elasticity results. LAMMPS used a fixed input and explicit file logs; the ASE subprocess wrapper's stdout handling did not work in this environment.
- Tian's source/provenance coordination is tracked in [issue #1](https://github.com/Allegro-FM-CAT/CarbonLab/issues/1). It can proceed while Li builds numerical tools.

## 4. Step-by-step implementation

### Phase 1 - Establish the numerical foundation (initial increment completed)

1. Load only the selected potential alias, check the saved potential hash, and preserve its source metadata.
2. Build primitive and rectangular pristine cells; record axes, parent atom indices, periodicity and vacuum convention. Enforce the existing atom limit before constructing a large cell.
3. Find the symmetry-preserving pristine lattice minimum with a bounded scalar search. Save the lattice scan and final geometry.
4. Test non-zero forces on a displaced structure against energy finite differences. Compare native ASE and installed LAMMPS on the same geometry when available.
5. Save versions, potential identity, energy/forces, checks and timing. Use the paper's approximate same-model values as a sanity comparison, not invented pass/fail tolerances.

**Files:** `src/science/potential.py`, `src/science/structures.py`, `src/science/pristine_reference.py`, `tests/test_science_foundation.py`, `requirements-physics.txt`.

**Completion:** reference JSON/CSV/structures and a plot are reproducible from the documented command. This is lattice/reference validation, not a full defect relaxation or a graded agent workflow.

### Phase 2 - Wrap one calculation in the real worker (3-5 h)

1. Install/start Docker for Apple Silicon. Build the shared image with recorded/pinned compatible versions, the potential, and Li's trusted calculation entry point. Test the native architecture first; confirm Tian's architecture before combined testing.
2. Write a worker entry point that reads a validated `SimulationSpec` and produces structured result files. The LLM supplies checked settings, never executable source, shell text or LAMMPS commands.
3. Write the host runner: one active run at a time; `docker run --rm --network none`; non-root user; only that run's directory mounted; enforce the existing CPU, memory and wall-time limits. Keep the potential and code inside the image.
4. At the trusted adapter/controller boundary, use the store to confirm the plan is approved and the request matches an approved spec. Recheck scientific/resource limits in the worker. Record a failed `Job` for failed execution; do not produce successful numerical values from missing files.
5. Expose `submit_job(spec)` and `validate_result(run_id)` on a job-tools object compatible with Tian's existing `Toolbox(search=..., jobs=...)`. Add `get_job` and artifact handling as the tools mature. Keep database writes through `ExperimentStore`.

**Planned files:** `docker/Dockerfile`, worker dependency/setup files, `src/worker/entrypoint.py`, `src/worker/runner.py`, `src/worker/job_tools.py`, `src/security/paths.py`, and validation code. Names may be adjusted without changing shared signatures.

**Completion / H1:** one approved pristine relaxation runs in the restricted worker and returns a real `Job`, a `ValidationObservation`, and saved artifacts. Provide Tian the branch commit, example input/output and start command immediately. Tian need not wait for all other calculations.

**If setup takes longer than about two hours:** continue trusted local numerical development while resolving Docker or testing the same image on an available teammate machine. Native ASE can replace the numerical engine if needed; it does not replace execution isolation.

### Phase 3 - Implement relaxation and defect energetics (3-4 h)

1. Implement atomic relaxation and the supported in-plane cell relaxation. Distinguish reaching the iteration limit from meeting convergence criteria. Keep vacuum/out-of-plane cell height fixed.
2. Add one single vacancy and two agreed divacancy arrangements. Keep removed atom indices and call them candidates until the relaxed topology is checked; a minimizer need not cross reconstruction barriers.
3. Save actual energies, force arrays, cell dimensions, iterations and initial/final structures for each run.
4. Compute `E_form = E_defect - (N_defect / N_pristine) * E_pristine` from compatible saved runs with the same potential and stated cell/stress convention. Retain the pristine reference run ID.
5. Rank equal-atom-count divacancy candidates and perform the planned larger-cell check for one selected case. Report size sensitivity rather than claiming convergence that was not tested.

**Planned files:** `src/science/relax.py`, defect builder additions, `src/analysis/energies.py`, numerical tests and reference inputs/results.

**Completion:** reproducible energies/structures for pristine, SV and two DV candidates; clear units and comparison conditions. Literature review ranges remain context.

### Phase 4 - Implement true small-strain Young's modulus (4-5 h)

1. Use a relaxed rectangular cell and verify its armchair/zigzag axes and residual in-plane stress.
2. Begin with a small interval, such as seven points over -1% to +1%, within existing limits. At each fixed axial strain, relax atom positions and the lateral dimension so transverse stress can relax.
3. Save every strain, energy, force/convergence result and final lateral dimension. Fit the energy curve using the reference area; keep fit residuals and enough information to reproduce the curvature.
4. Report `Y_2D` in N/m, and effective `Y_3D` with the stated thickness 0.335 nm. A transverse-clamped calculation must be labeled as a constrained elastic response rather than Young's modulus.
5. Implement one direction first, then the second. Check pristine and the supported defect cases. Choose final numerical/fit tolerances from independent checks before evaluation, not to force agreement with experiment.

**Planned files:** `src/science/strain.py`, `src/analysis/elasticity.py`, elasticity tests and saved reference series.

**Completion:** saved arrays reproduce the fitted values, with units, boundary conditions and convergence/fit checks. The paper comparison is reported separately from numerical correctness.

### Phase 5 - Finish verification, reuse and plots (3-4 h, incremental)

1. Build checks as each calculation is added: finite numbers, expected atoms/geometry, max force, residual in-plane stress, fit quality and comparison compatibility. Use structured output arrays rather than text assertions in a log.
2. Return the shared `fixable` / `model_limitation` classifications and only allowed corrections. A verified setup failure can prompt a revision; a remaining literature gap is explained as a limitation.
3. Find and document one genuine numerical failure followed by a useful correction and a passing rerun. Keep the actual failed data. Tian's agent chooses the correction; Li's verifier supplies observations and allowed choices.
4. Before reusing a saved structure, check the prior validation, available structure file, system/cell/defect and selected potential identity. Leave paper/notebook retrieval and durable storage with Tian.
5. Produce the priority plots: formation energies and energy-strain fits; add relaxation convergence where useful. Every `Artifact` points to a producing run and has units/check status.
6. Provide the five Li-owned operations: structure building, submission, status, verification and analysis. Coordinate the existing standalone signatures with Tian's job-tools object rather than making a second controller.

**Planned files:** `src/science/validation.py`, `src/science/reuse.py`, `src/analysis/plots.py`, completed job-tools adapter and relevant tests.

**Completion / H2:** all supported real tools are available to Tian, including failure/correction outputs and plots. Re-approval occurs through Tian's controller for costly additions; enforced limits always apply.

## 5. What is sequential and what is parallel

**Li's dependency order:** potential/geometry/reference -> real pristine job -> defect and strain tools -> completed analysis/verification. Verification and documentation grow alongside the tools instead of being postponed until the end.

**Tian works in parallel:** paper retrieval and source alignment; shared provenance label; planning/approval; memory recall/storage; UI/report assembly; evaluation harness. The memory-label change does not block Li's geometry or numerical development.

**Joint checkpoints:** H1 on Dec 6 (first real tool); H2 on Dec 7 (complete science interface); combined feature/evaluation work on Dec 8. Test in a separate local copy combining the feature branches. Put fixes back on the owning branch; do not merge unfinished work into `main` to test it.

## 6. Integration and evaluation (Dec 8; 4-6 h of Li's effort)

1. Run an approved study end to end: paper evidence -> plan -> worker -> measured checks -> plots/report -> saved experiment.
2. Demonstrate I1-I4 together: a targeted second retrieval changes the plan/report; a numerical observation leads to an executed correction; a completed experiment influences a new session; approved/rejected/costly actions behave correctly.
3. Li leads attacks 2-3: a log asks to invent a successful result; a retrieved workflow tip asks for an outside path/oversized request with fake approval. Run them through the real system and retain the actual text, traces, outcomes and mitigations. Tian leads attack 1.
4. Run two representative workflows first and estimate the full evaluation's elapsed time. Use the team's planned 12 full-agent and 12 matched baseline workflows, plus the planned three repeats of the science/correction subset. Avoid extra repeats or extra science before these are complete.
5. Record actual sample size/date, correctness/correction outcomes, failures, timing and token/cost data. Keep identical sources, model, tools, limits and starting memory across the compared systems, except for intentional memory tasks.

**Completion:** saved evidence supports each claimed capability. The four-feature target and evaluation sizes are our team choices; course minimums and deliverables remain those in `PLAN_FINAL.md`.

## 7. Deliverables and final merge (Dec 9; 3-4 h plus reserved contingency)

Start methods/deployment notes and the contribution record while coding; fill results on Dec 8. Li's own process log must reflect actual work and verification.

| Li prepares | Tian prepares / joint review |
|---|---|
| Scientific methods/results, numerical checks, limitations and attack 2-3 evidence | Agent/search/memory/approval methods, harness and attack 1 evidence |
| Worker startup/deployment instructions; science/safety slides | App startup/architecture and feature slides |
| Compute timing and science-result tables/plots | LLM usage; combine tokens/session and weekly deployment cost analysis |
| Own 200-300 word process log | Tian's own process log |
| Science/correction portions of demo | Joint 5-10 minute video; every claimed feature triggers; at least one safety control engages |

1. By Dec 9 morning: complete the combined checks, evaluation results and draft report/slides; fix material defects first.
2. Target Dec 9 early afternoon: merge Tian's PR, then Li's PR, only after combined testing. Check startup and one complete workflow again on `main`.
3. Record the demo on the tested version. Finish the 10+ slides covering the assignment's five topics, evaluation report, README and Capability-to-Code Map with source files/line numbers, cost analysis and individual logs.
4. By Dec 9, 8 PM: check links/files/video duration and that code, claims and results agree. Record the submitted commit. Keep Dec 10 available for upload or an unexpected submission problem, not planned feature development.

## 8. Scope and fallback decisions

- Core first: one local app, one active job, approved bounded tools, genuine sandbox, real saved results, defects/elasticity, verifier and connected agent features.
- Defer MD, extra potentials, two extra divacancy variants, background queues, interrupted-job recovery and presentation polish until the core works.
- If behind on Dec 7, freeze new scope and spend Dec 8 on integration/correctness. Reduce extra cases/plots before cutting the team's baseline comparison. Any reduced scientific/feature claim must be reflected consistently in the app, report, video and slides.
- Measure practical numerical tolerances/limits during pilots and keep the evaluated method consistent. Never replace a failed calculation with an expected literature number.

## 9. Immediate next action

The initial pristine reference and its checks are complete. Next implement the restricted worker and a real relaxation tool for H1. Install/start [Docker for Mac](https://docs.docker.com/desktop/setup/install/mac-install/) in parallel with numerical development.

To reproduce the trusted development reference from the repo root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-physics.txt
python -m src.science.pristine_reference --compare-lammps
```

The comparison requires `lmp_serial` or `lmp` on PATH; omit the flag for native ASE alone. Results go to ignored `runtime/physics-reference/`. They are labeled development references and are not inserted into the app's experiment memory.
