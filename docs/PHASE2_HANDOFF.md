# H1: real pristine job tools ready for Tian

**Completed December 5, 2026, on `feature/physics-tools`.** This handoff records the original real pristine energy/relaxation pilot. Agent integration, durable-memory testing and elasticity remain to finish; the later Phase 3 update is below.

**Later update:** Phase 3 defects/formation analysis is now complete; see [current support, measured results and connection steps](PHASE3_RESULTS.md). The H1 measurements below remain the original pristine pilot. On the current branch, build the `phase3` image shown below.

## What passed

The actual Docker container relaxed a 4×4 primitive graphene cell using the pinned Lindsay-Broido 2010 carbon parameters. It started from lattice constant 2.46 Å, seed 42 and 0.02 Å coordinate perturbations, using CG atomic/in-plane cell relaxation with a fixed 20 Å cell height.

| Measurement | Actual result |
|---|---:|
| Atoms | 32 |
| Iterations | 54 of the approved 500 |
| Initial maximum force | 4.296316 eV/Å |
| Final maximum force | 0.002343 eV/Å; criterion ≤0.01 |
| Final energy | -255.286459 eV total; -7.977702 eV/atom |
| Final lattice constant | 2.49205074 Å |
| Energy change | -1.188679 eV |
| Residual in-plane stress | 0.00029124 N/m; pilot criterion ≤0.05 |
| Whole submit-job time | 1.43 seconds; excludes image build |
| Scientific/isolation checks | 7 passed |
| Automated tests on Li's branch | 36 passed |

The seven checks cover isolation, structured output, pristine geometry, fixed vacuum height, maximum force, decreasing energy and residual in-plane stress. The stress tolerance is a pilot setting to review before evaluation. This is a small-cell implementation check, not proof of defect/elasticity accuracy.

The worker observed a non-root user, read-only root filesystem, loopback-only network, zero effective capabilities, no-new-privileges, a 2-CPU cgroup quota and a 2-GB cgroup memory limit. The host runner also sets a 64-process limit, a 300-second deadline and one active job. A separate real restricted container rejected an unsupported `shell` field before creating `in.lammps` or numerical results. These are worker checks; the team's three full-system prompt-injection evaluations remain to do.

Native ASE independently evaluated the actual final container geometry: energy differed by 5.68e-14 eV and force components by at most 2.32e-13 eV/Å. This is an additional numerical comparison, not an agent execution path.

## Start the worker and reproduce the pilot

Follow [Docker setup](../docker/README.md). Li's Mac uses the `carbonlab` Colima profile with Docker context `colima-carbonlab`. Docker Desktop and its active helpers have since been removed; standalone CLI plugins work. macOS protections remain enabled.

From the repository root:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-physics.txt
docker build -f docker/Dockerfile -t carbonlab-worker:phase3 .
python -m src.worker.pilot
```

The pilot creates a new run ID and writes `runtime/runs/<run_id>/pilot_summary.json`, initial/final structures and numeric arrays, metadata, input and logs. It runs the single job explicitly requested by Li; its controller is `InMemoryStore`. It does not demonstrate Streamlit approval or persistent experiment recall. The numerical output files persist on disk.

The original checked run is `run-43f20d24b12c47af`. Its full files remain in Li's ignored `runtime/runs/` directory. The public [smoke-check record](../evals/worker/phase2_smoke.json) includes settings, checks, versions, image ID and output hashes; it contains no home paths or credentials. It is evidence from this pilot, not a completed agent-vs-baseline evaluation.

## Tian: connect the real tool object

Use one store instance for the controller and job tools. In the separate combined-test copy containing both branches:

```python
from src.tools.toolbox import Toolbox
from src.worker.job_tools import PhysicsJobTools

jobs = PhysicsJobTools(store)
tools = Toolbox(search=paper_index, jobs=jobs)
# Give tools and the same store to the existing controller.
```

`submit_job(spec)` returns the shared `Job`; `get_job(run_id)` returns its status; `validate_result(run_id)` returns the shared `ValidationObservation`. The adapter saves jobs, checks and hashed artifacts through `ExperimentStore`. It sets `is_fake = False`. Tool signatures are unchanged. After H1, Tian's shared-format commit `d71c534` was synced to Li as `827ed1b`, allowing `memory` as a plan setting's provenance. It does not change execution approval. See the [issue #1 review](ISSUE1_REVIEW.md).

Example spec, copied from the successful pilot with placeholder IDs for the new study:

```json
{
  "spec_id": "pristine-relax-1",
  "plan_id": "study-plan-1",
  "calc_type": "relax",
  "potential_id": "tersoff_c",
  "defect": "none",
  "cell_shape": "primitive",
  "supercell": [4, 4],
  "seed": 42,
  "relax": {
    "max_iterations": 500,
    "force_tolerance_eV_per_A": 0.01,
    "relax_cell": true,
    "minimizer": "cg"
  }
}
```

The controller must save a plan containing that exact spec and record user approval before submitting it. The adapter rejects draft/rejected plans and changed settings. Do not copy the pilot's automatic test-plan setup into the production approval flow.

Tian's connection checks:

- [ ] Build the image and run the pilot on Tian's architecture; Li has verified ARM64 only.
- [ ] In the combined-test copy, connect real search, `PhysicsJobTools` and Tian's SQLite store to the existing controller. Use a separate real runtime/database from fake demos; for Colima, share that runtime's `runs` folder with the VM.
- [ ] Approve a pristine-only plan in the UI, run it, and show measured checks/artifacts. Test that rejection prevents execution and changed settings need a matching approved plan.
- [ ] Restart the app and check that real experiment records remain available. `InMemoryStore` in the CLI pilot is not evidence for this feature.
- [ ] Keep fixes on the owning feature branch. Perform combined testing before the final merge into `main`.

## Scope and next work

The original H1 scope was pristine `energy` and `relax`. Current support also includes SV, DV variants 0/1 and formation analysis; see [Phase 3](PHASE3_RESULTS.md). CG/SD can relax the in-plane cell; FIRE supports fixed-cell atomic relaxation only. Strain/MD, optional DV variants 2/3 and reuse of saved structures remain rejected. A completed process can still fail scientific validation; the controller should use `ValidationObservation`, not just `Job.status` or log text.

Phase 3 is now complete. Li's next science step is Phase 4 elasticity. Tian can connect the current submission/validation tools and `analyze_result(run_ids)` in parallel; the complete controller/UI/SQLite workflow still needs combined testing.
