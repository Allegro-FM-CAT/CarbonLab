# Restricted worker (owner: Li)

Phase 3 supports **pristine, single-vacancy and two divacancy-candidate energy/relaxation tools**, plus checked formation-energy analysis on the host. DV 0 is an unseeded adjacent missing pair; DV 1 uses the same pair with a local bond-closure seed. Their final ring topologies are not assumed. CG/SD support in-plane cell relaxation; FIRE supports fixed-cell atomic relaxation only. Strain/MD, DV variants 2-3 and saved-structure reuse remain rejected.

**Current checkpoint (Dec 5):** six formation-study jobs and two separate variable-cell method checks passed in the restricted Linux ARM64 worker. All **55 automated tests** pass. [Phase 3 results](../docs/PHASE3_RESULTS.md) include the measured energies, size sensitivity, JSON/CSV/plot, independent ASE comparison and scientific limitations. Numerical pass status is not experimental-accuracy validation. The [original H1 pilot](../docs/PHASE2_HANDOFF.md) and [Phase 2 smoke evidence](../evals/worker/phase2_smoke.json), including unknown-input rejection, remain historical records.

Li's Mac uses **Colima with Docker Engine**, context `colima-carbonlab`. After a persistent `com.docker.vmnetd` warning, Docker Desktop and its active helpers were removed. The standalone Homebrew CLI, build plugin and keychain helper work independently; Colima data and images were preserved. No macOS security protection was disabled.

## Build and run

Start your Docker runtime, then from the repository root with the project environment activated:

```bash
python -m pip install -r requirements.txt -r requirements-physics.txt
docker build -f docker/Dockerfile -t carbonlab-worker:phase3 .
python -m src.worker.defect_study
```

The host needs the physics packages too: its validator uses ASE/SciPy and its analysis uses NumPy/Matplotlib. The numerical job itself runs inside the image. The study command runs six bounded fixed-cell jobs: 4×4 pristine/SV/DV 0/DV 1 and 6×6 pristine/SV. It produces formation-energy artifacts only after every selected run passes. `python -m src.worker.pilot` remains available for the one-job pristine regression. Both are explicitly invoked development harnesses using `InMemoryStore`, not UI approval or persistent-memory demonstrations. Their actual numerical files persist under `runtime/runs/`; the study manifest is under `runtime/defect-studies/`.

The worker requires a Linux Docker runtime exposing cgroup v2 CPU/memory limits. The entry point refuses execution if its isolation checks fail. The tested image uses Python 3.12.14, Debian Bookworm LAMMPS (29 Sep 2021, Update 2), and the pinned Python packages in `requirements-physics.txt` and `docker/requirements-worker.txt`. Host LAMMPS is not required for container jobs. The Debian LAMMPS package is not version-pinned; each run records the actual backend version and immutable local image ID. Rebuilding later can produce a different image.

### Li's Mac: start the Colima runtime

Colima and the standalone CLI/plugins are already configured on Li's Mac. On another Apple Silicon Mac, install `colima`, `docker`, `docker-buildx` and `docker-credential-helper` with Homebrew. For Homebrew's build plugin, include `/opt/homebrew/lib/docker/cli-plugins` in the existing Docker config's `cliPluginsExtraDirs`; the standalone Mac credential helper is `osxkeychain`. Then, from the repository root:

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

The command-line harnesses print their explicitly requested numerical plans first. The production agent must use its own reviewed plan and user approval; do not copy the harness's test-plan setup into the app's approval flow.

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

The object supplies `submit_job(spec)`, `get_job(run_id)`, `validate_result(run_id)` and now `analyze_result(run_ids)`. Analysis needs explicit matching pristine references in the supplied run list. It verifies saved-file hashes and compatible calculation conditions before writing per-defect JSON, a comparison JSON/CSV and the plot. All jobs, checks and artifacts go through `ExperimentStore`. Tian's durable SQLite store can replace the test stand-in. Keep fake and real database modes separate when wiring the UI.

Variable-cell jobs start at the recorded 2.46 Å lattice; fixed-cell jobs use the numerical reference minimum 2.49204894 Å. Relaxation uses deterministic 0.02 Å coordinate perturbations. These are implementation defaults, not parameters attributed to the paper. The 20 Å cell height stays fixed. Residual in-plane stress uses that cell height to convert LAMMPS pressure to 2D force/length; it does not define a 3D graphene thickness. Fixed-cell formation comparisons intentionally retain stress, while requested variable-cell runs must pass the residual-stress check.
