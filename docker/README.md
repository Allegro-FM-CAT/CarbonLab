# Restricted worker (owner: Li)

The current worker supports pristine/SV/two-DV energy/relaxation, formation analysis, small-strain Young’s modulus, checked saved-structure reuse and **short fixed-cell MD with NVE conservation checks**. MD starts from a checked saved relaxation. DV 0/1 remain candidate labels without assigned ring topology; variants 2–3 and MD tensile tests remain unsupported.

**Current checkpoint (Dec 5):** 99 science/worker tests and 228 combined tests pass. [Short MD](../docs/SHORT_MD.md) records real timestep-refinement and failure/correction checks. [Phase 4](../docs/PHASE4_RESULTS.md), [Phase 3](../docs/PHASE3_RESULTS.md) and the [original H1](../docs/PHASE2_HANDOFF.md) remain historical measurement records. Numerical checks do not establish physical accuracy or equilibrium properties.

Li's Mac uses **Colima with Docker Engine**, context `colima-carbonlab`. After a persistent `com.docker.vmnetd` warning, Docker Desktop and its active helpers were removed. The standalone Homebrew CLI, build plugin and keychain helper work independently; Colima data and images were preserved. No macOS security protection was disabled.

## Build and run

Start your Docker runtime, then from the repository root with the project environment activated:

```bash
python -m pip install -r requirements.txt -r requirements-physics.txt
docker build -f docker/Dockerfile -t carbonlab-worker:md1 .
python -m src.worker.elastic_study
```

The host needs the physics packages too: its validator uses ASE/SciPy and analysis uses NumPy/Matplotlib. Numerical jobs run inside the image. `python -m src.worker.md_study` runs the documented MD pilot/refinement; its results are under `runtime/md-studies/`. The elasticity harness runs eight directional series with pilot-established windows; see [the exact method and correction history](../docs/PHASE4_RESULTS.md). `python -m src.worker.defect_study` still runs the six-job formation study, and `python -m src.worker.pilot` runs one pristine regression. These explicitly invoked development harnesses use `InMemoryStore`, not UI approval or persistent-memory demonstrations. Numerical files persist under `runtime/runs/`; manifests are under `runtime/elastic-studies/` and `runtime/defect-studies/`.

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

The development command-line harnesses run their documented bounded plans when explicitly invoked. The production agent must use its own reviewed plan and user approval; do not copy the harness's test-plan setup into the app's approval flow.

## Execution restrictions

`DockerRunner` resolves the local image tag to its immutable image ID before running. It starts one fresh container with:

- Network disabled; no published ports; all capabilities dropped; no-new-privileges.
- A non-root user and read-only root filesystem, with a bounded writable `/tmp`.
- Only the generated run directory mounted at `/job`; no home, credentials, database or Docker socket mount.
- 2 CPUs, 2 GB RAM (including swap allowance), 64 processes and a 300-second host wall-time limit. Timed-out containers are removed.
- A strain job includes its reference and 5-9 points; each minimization obeys the requested iteration cap, while the same 300-second wall limit covers the entire series. Per-stage counts are recorded.
- An MD job has at most 1,000 combined thermostat/NVE steps, with every-step energy history and a bounded trajectory; it uses the same 300-second cap.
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

The object supplies `build_candidate(...)`, `submit_job(spec)`, `get_job(run_id)`, `validate_result(run_id)` and `analyze_result(run_ids)`. Analyze strain groups separately from formation groups. Formation analysis needs explicit matching pristine reference runs; elastic analysis uses each series' relaxed reference and saves 2D moduli, effective 3D values, point CSVs and fit/comparison plots. It checks saved-file hashes and per-series quality before publishing. Completed checked results remain analyzable after plan supersession; new submission still requires an approved matching plan. All jobs/checks/artifacts go through `ExperimentStore`. Tian's SQLite store can replace the stand-in; keep fake and real data separate.

Ordinary variable-cell relaxations start at 2.46 Å; fixed-cell jobs and strain-parent construction use the numerical reference minimum 2.49204894 Å. Reference relaxation uses seeded 0.02 Å coordinate perturbations. Strain points start independently from the stress-relaxed reference. These are implementation defaults, not paper settings. Cell height stays at 20 Å. It converts pressure to 2D stress but is never the physical thickness: only effective 3D moduli use 0.335 nm. Fixed-cell formation comparisons retain stress; strain runs require relaxed transverse/shear stress and a checked zero-stress reference.

## Phase 5 integration

The current image supports checked saved-relaxation reuse. The host stages only a hash-checked snapshot in the new job folder; no extra mount is added. Follow [the H2 handoff](../docs/PHASE5_INTEGRATION.md) for the isolated combined app and real-mode startup.

## Short MD and core evaluation

The default full-capability image is now `carbonlab-worker:md1`. Use [SHORT_MD.md](../docs/SHORT_MD.md) for results, limits, the combined MD app and the `CARBONLAB_ENABLE_MD=1` opt-in. MD histories are analyzed separately from static energy/strain groups. Thermal force fluctuations and changing potential energy are expected; conservation uses total energy in NVE only.

The Phase 6 candidate core-evaluation driver still resolves `carbonlab-worker:phase5` to its immutable image at startup. Keep that existing core image on Li’s Mac; do not retag the MD build as `phase5`. The MD extension leaves the 32-workflow core task/reference protocol unchanged.
