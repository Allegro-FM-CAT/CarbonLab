# Li's properties-agent roadmap

Updated December 5, 2026. This implements `PLAN_FINAL.md`; it does not add homework requirements or expand the science scope. Dates below are working targets. The project is due December 10; check Brightspace for the exact submission time.

## Where we are

- **Done:** your branch `feature/physics-tools`; shared interfaces; carbon source catalog and evidence seeds; Lindsay-Broido 2010 potential selected and saved with provenance.
- **Ready to read:** four main carbon papers plus the Lindsay-Broido erratum. PDFs/full text stay local; short evidence and method notes are tracked.
- **Environment checked:** this Mac is Apple Silicon. `/opt/homebrew/bin/lmp_serial -h` reports LAMMPS 22 Jul 2025, Update 1, and lists `tersoff` support. Docker is not installed, and ASE/NumPy/Matplotlib are not yet installed in the project `.venv`. No calculation with our potential has run yet.
- **Still to build:** real simulation tools, restricted worker, numerical verifier, analysis/plots and connection to Tian's agent. The existing fake tool responses are examples, not scientific results.

## The picture

```mermaid
flowchart TD
    S["Done: papers, potential, shared formats"] --> L1["Li: worker setup and first real pristine run"]
    L1 --> L2["Li: defects, elasticity, verifier and plots"]
    S --> A["Tian in parallel: retrieval, plans, approval and memory"]
    L1 -. "Connect the first working tool early" .-> I["Both: combined app in a local test copy"]
    L2 --> I
    A --> I
    I --> E["Both: feature tests, science checks, attacks and evaluation"]
    E --> F["Final merge, demo and submission"]
```

Li's science modules build in order. Tian can work in parallel using the agreed examples, then connect real tools as they become ready. We can test combined code repeatedly while keeping development on the two feature branches and merging into `main` at the end.

## Step 1 - Set up the worker (Dec 5-6)

1. Install/start [Docker Desktop for Mac](https://docs.docker.com/desktop/setup/install/mac-install/) on this Mac and confirm the teammate's CPU architecture.
2. Build the shared worker image with compatible, recorded Python/ASE/LAMMPS/NumPy/Matplotlib versions and the saved potential. Confirm LAMMPS has `tersoff` support.
3. Use the plan's simple per-job worker: no network, non-root user, only the job directory mounted, and the existing CPU/memory/time limits. One active run at a time is enough.
4. Start the pilot on Li's machine first; confirm the same image/reference job on Tian's machine before combined testing. If using the ASE-native fallback, retain the same parameters and execution isolation.

**Done when:** a small approved test job can run in the restricted worker and write only its own output files. Record actual software versions; Docker alone does not prove numerical compatibility.

## Step 2 - Get one real pristine result (Dec 5-6)

1. Build pristine graphene with periodicity in-plane and fixed vacuum out of plane. Start with the plan's small cell; relax the in-plane lattice instead of forcing the experimental lattice constant.
2. Run relaxation with the pinned Lindsay-Broido parameters. Save initial/final structures, settings, iterations, energies, maximum forces and timing.
3. Check finite values, atom count, separation/connectivity, convergence and residual in-plane stress. Check forces against finite differences on one displaced structure.
4. Compare with the paper's approximate same-model values (manuscript p. 14): lattice constant 2.492 Å and cohesive energy -7.978 eV/atom. Investigate differences before choosing final tolerances.
5. Return the existing `Job`, `ValidationObservation` and `Artifact` formats. Save enough real outputs for Tian to connect this tool immediately.

**Done when:** one repeatable calculation produces checked files and values through the agreed interface. This is our next concrete milestone.

## Step 3 - Add vacancies and formation energies (Dec 6-7)

1. Build one single-vacancy candidate and the agreed divacancy arrangements. Save the removed atom indices.
2. Relax them using the same potential and comparison convention as the pristine reference. Inspect the relaxed structures before assigning reconstructed ring labels.
3. Compute formation energies from saved outputs: `E_form = E_defect - (N_defect / N_pristine) * E_pristine`. Link every defect result to its pristine reference run.
4. Compare arrangements with the same removed-atom count, then run the planned larger-cell check on one selected case, within the existing atom limit.

**Done when:** a table and structure files support the reported energies/ranking, with cell-size sensitivity and reconstruction limits stated. Banhart's review values are context, not acceptance intervals.

## Step 4 - Add small-strain elasticity (Dec 6-7)

1. Use a relaxed rectangular cell with known armchair/zigzag axes and near-zero in-plane stress.
2. Start with 5-9 points over a small strain interval, for example -1% to +1%. At each fixed axial strain, relax atomic positions and the lateral cell dimension.
3. Save strain, energy, forces and lateral dimensions at every point. Fit the energy curvature using the relaxed reference area.
4. Report the 2D modulus in N/m. For effective 3D values, state `t = 0.335 nm`; never use the vacuum height as thickness.
5. Check convergence and fit quality, and make a labeled energy-strain plot. Record the final supported numerical settings before evaluation.

**Done when:** the modulus and fit can be reproduced from saved arrays with units and boundary conditions. Lee's experimental result is a comparison, not a required output.

## Step 5 - Finish checks, plots and tool connections (start after Step 2; target Dec 7)

- Build the verifier while adding the science tools. It returns measured checks, `fixable` or `model_limitation`, and only the allowed corrections in the shared contract.
- Confirm one genuine setup failure and a useful correction, such as insufficient relaxation iterations followed by a converged rerun. Keep failed and corrected results. Do not require every proposed failure mode to occur.
- Add plots from saved data: relaxation convergence, formation energies and energy-strain fits. Include run IDs, units and method information.
- Implement/connect `build_candidate`, `submit_job`, `get_job`, `validate_result` and `analyze_result`. Check that saved structures are compatible before reuse.
- The approved study plan controls execution. A correction adding jobs, a larger cell or extra strain points goes back through Tian's approval flow. Never let approval bypass job limits.

**Done when:** Tian's controller can call the real tools and use their observations to choose the next action. The verifier reports the failure; the agent chooses a permitted revision and executes it.

## What Tian builds in parallel

- Paper search with source/page citations, including a targeted second retrieval when evidence is missing.
- Study planning and approval, followed by tool calls using the shared formats.
- Persistent storage of completed experiments and retrieval/reuse in a later session.
- Streamlit views of job progress, observations, plots and reports; evaluation harness.

Use `tersoff_c` as the existing API alias. No shared schema change is needed for this selection. Tian can use `carbon_evidence.json` now; the full source corpus can be rebuilt with `prepare_local_corpus.py` after obtaining the local PDFs.

## Step 6 - Test the connected agent (Dec 7-8)

Combine the branches in a separate local test copy using the final plan's Git workflow. Put fixes back on the responsible feature branch and rebuild the test copy as needed.

| Test | What must actually happen |
|---|---|
| I1: iterative retrieval | Missing evidence triggers another search and affects a real plan or report |
| I2: self-correction | A measured failure causes an agent-selected revision, an executed rerun and a new check |
| I3: memory | Completed work survives restart and affects a follow-up plan or calculation |
| I4: approval | Approved work runs; rejected work does not; costly additions ask again |

Also run the planned three prompt-injection attacks against the real system, recording outcomes and mitigations. Run the team's planned 12 tasks on both the full agent and one-pass baseline (24 workflows), and the planned repeated science/correction subset. Report actual counts and failures; these evaluation sizes are team choices from the final plan.

**Done when:** every feature we claim has a real trace and demonstrable behavior. The course minimum is three advanced features; our target remains four. Freeze the evaluated method/criteria and collect timing, token and cost data.

## Step 7 - Package and merge (Dec 9-10)

1. Finish the evaluation report, README startup steps and Capability-to-Code Map with source files and line numbers.
2. Prepare the required 5-10 minute video, 10+ slides covering the assignment's five topics, cost analysis and each person's own 200-300 word process log.
3. Check a clean startup and a complete workflow on combined code. Follow the final plan: merge Tian's PR, then Li's PR, into `main`; run the startup/workflow check again on `main`.
4. Submit the consistent code, results and presentation package by the Brightspace deadline.

Keep MD and additional potentials for after the core workflow works. The next task is **Step 1, then one real pristine result in Step 2**.
