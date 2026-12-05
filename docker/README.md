# Restricted worker (owner: Li)

Phase 2 supports **pristine graphene energy and relaxation**, including CG/SD in-plane cell relaxation. FIRE is supported for fixed-cell atomic relaxation only. Defects, strain/MD and saved-structure reuse are rejected until their scientific tools/checks are implemented.

**Verification checkpoint (Dec 5):** the Linux ARM64 image built successfully and the actual restricted-container relaxation passed all seven checks. The 32-atom cell converged in 54 iterations to a maximum force of 0.002343 eV/Å, below the requested 0.01 eV/Å. All 36 automated tests pass. An additional real container rejected an unknown `shell` input field before creating LAMMPS input. See the [H1 handoff](../docs/PHASE2_HANDOFF.md) and [recorded smoke-check evidence](../evals/worker/phase2_smoke.json).

Li's Mac uses **Colima with Docker Engine**, with context `colima-carbonlab`. Docker Desktop 4.94.0 still triggers a macOS `com.docker.vmnetd` warning and can remain closed. The downloaded app/helper passed signature checks, but no cause for the alert is assumed. No macOS security protection was disabled.

## Build and run

Start your Docker runtime, then from the repository root with the project environment activated:

```bash
docker build -f docker/Dockerfile -t carbonlab-worker:phase2 .
python -m src.worker.pilot
```

The worker requires a Linux Docker runtime exposing cgroup v2 CPU/memory limits. The entry point refuses execution if its isolation checks fail. The tested image uses Python 3.12.14, Debian Bookworm LAMMPS (29 Sep 2021, Update 2), and the pinned Python packages in `requirements-physics.txt` and `docker/requirements-worker.txt`. Host LAMMPS is not required for container jobs. The Debian LAMMPS package is not version-pinned; each run records the actual backend version and immutable local image ID. Rebuilding later can produce a different image.

### Li's Mac: start the Colima runtime

Colima and the Docker CLI are already installed. On another Mac, install them with `brew install colima docker`. From the repository root:

```bash
mkdir -p runtime/runs
colima start carbonlab --runtime docker --vm-type vz \
  --cpus 2 --memory 4 --disk 20 \
  --mount "$PWD/runtime/runs:w" \
  --ssh-agent=false --ssh-config=false --port-forwarder none --binfmt=false
docker context use colima-carbonlab
docker info
```

The project VM shares only `runtime/runs`; each calculation container receives only its own run directory. The VM has 4 GB RAM, while each calculation is limited to 2 GB. If using `CARBONLAB_RUNTIME_DIR`, make its `runs` directory available to the VM instead. Keep real and fake runtime directories separate. For an already configured VM, `colima start carbonlab` restarts it; `colima stop carbonlab` stops it after work.

On a Mac using Docker Desktop instead, its bundled CLI is `/Applications/Docker.app/Contents/Resources/bin/docker`. The runner also checks that location and the user's `.docker/bin/docker` if `docker` is missing from PATH.

The pilot is the one explicitly authorized job requested by Li in Codex: 32 pristine atoms, seed 42, CG with cell relaxation, 500 iterations and a 0.01 eV/Å maximum-force criterion. It prints the approved settings first. This is not a demonstration of the Streamlit approval screen. The pilot uses `InMemoryStore` as its controller stand-in; the numerical files are real and persist under `runtime/runs/`.

## Execution restrictions

`DockerRunner` resolves the local image tag to its immutable image ID before running. It starts one fresh container with:

- Network disabled; no published ports; all capabilities dropped; no-new-privileges.
- A non-root user and read-only root filesystem, with a bounded writable `/tmp`.
- Only the generated run directory mounted at `/job`; no home, credentials, database or Docker socket mount.
- 2 CPUs, 2 GB RAM (including swap allowance), 64 processes and a 300-second host wall-time limit. Timed-out containers are removed.
- A host file lock enforcing one active job at a time. There is no unsandboxed execution fallback.

The build context is allowlisted in `.dockerignore`; paper PDFs, `.env`, host runtime data and virtual environments are not sent to the builder. Package installation needs networking during the image build; numerical jobs run with no network.

The image contains the pinned potential and Python/science dependencies. The run records the image ID, actual LAMMPS/package versions and potential hash. Build/test on each teammate's CPU architecture before claiming portability.

## Inputs, files and checks

The entry point accepts only `/job/spec.json`, validated with the existing `SimulationSpec`. It uses a fixed LAMMPS template, never model-written code/commands. The host adapter first verifies that the spec exactly matches a spec in an approved plan.

Each run keeps initial/final structures, numeric NPZ arrays, typed metadata, the LAMMPS input/log, host execution details and validation/artifact records in the store. Validation reads the numeric arrays and typed metadata; a line in a log cannot declare success.

Initial structures are marked unchecked input artifacts. A final structure is marked passed only when the run's scientific and isolation checks pass. A process that completes but misses force/stress criteria is an executed job with a failed validation, so the agent can choose an allowed correction.

## Tian's connection point

Use the same store for the controller and job tools:

```python
from src.worker.job_tools import PhysicsJobTools

jobs = PhysicsJobTools(store)
# On Tian's branch: toolbox = Toolbox(search=paper_index, jobs=jobs)
```

The object supplies `submit_job(spec)`, `get_job(run_id)` and `validate_result(run_id)`, and saves its `Job`, validation and artifacts through `ExperimentStore`. Tian's durable SQLite store can replace the test stand-in. Keep fake and real database modes separate when wiring the UI.

The pilot starts relaxation from a recorded 2.46 Å lattice and deterministic 0.02 Å coordinate perturbations. These are explicit implementation defaults, not parameters attributed to the paper. Vacuum padding is fixed at 10 Å on each side. Residual in-plane stress uses the actual cell height to convert LAMMPS pressure to 2D force/length; it does not define a 3D graphene thickness.
