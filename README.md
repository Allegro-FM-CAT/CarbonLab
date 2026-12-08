# CarbonLab

**A paper-guided research agent for small graphene simulations.**

Ask a question, review a study plan, approve the calculations, and inspect checked results and plots. CarbonLab connects literature search and an LLM planner to ASE-based structures, a restricted LAMMPS worker, scientific validation, and saved experiment memory.

Built by **Tian** (agent workflow, retrieval, memory and UI) and **Li** (simulation tools, worker, scientific checks and analysis) for CSCI 599 HW4.

[Capabilities](#what-you-can-do) · [Workflow](#workflow) · [Deployment](#deployment-choice-and-rationale) · [Installation](#install-and-run) · [First study](#first-study) · [Results](#results-and-memory) · [Troubleshooting](#troubleshooting) · [Submission checklist](docs/SUBMISSION_CHECKLIST.md)

## What you can do

| Function | What happens |
|---|---|
| **Research papers** | Search local PDFs, make follow-up searches when needed, and cite the source and PDF page. |
| **Approve execution** | Review the exact settings before a job runs. More jobs, atoms or strain points require approval again. |
| **Reuse earlier experiments** | Recall saved results and lessons across sessions; reuse a compatible relaxed structure after checking its identity and files. |
| **Plan and correct a study** | Turn the question into bounded calculations. If a measured check fails, choose a permitted revision and rerun the affected calculation, up to two corrections. |
| **Analyze and plot** | Produce checked numerical summaries, CSV/JSON tables, structure files, plots and a cited Markdown report. |

The first four rows are the project's four advanced agent features, in claim order: **1. Agentic RAG with iterative retrieval; 2. Human-in-the-loop approval workflows; 3. Long-term memory with cross-session persistence; 4. Multi-step planning with self-correction.** They operate through the same study workflow.

### Scientific scope

| Calculation | Supported output |
|---|---|
| Energy and relaxation | Pristine graphene, a single vacancy and two divacancy candidates; energies, forces, lattice/area and convergence checks. |
| Defect formation energy | A defect calculation compared with a matching pristine reference, reported per defect. |
| Small-strain Young's modulus | Armchair or zigzag strain-energy fits, 2D modulus in N/m, quality checks and comparison plots. Effective TPa values explicitly use a thickness convention. |
| Short MD — optional extension | A worker/development tool with temperature/energy histories and an NVE energy-drift check. The normal app's planner does not expose MD; see [the extension guide](docs/SHORT_MD.md). |

Calculations use the pinned **Lindsay–Broido optimized Tersoff carbon potential**. This is a classical, small-cell research prototype. Defect candidates are not verified ground-state reconstructions, and numerical consistency does not establish experimental accuracy. See [method notes](reference-paper/carbon_method_notes.md) and [potential provenance](potentials/README.md).

## Workflow

```mermaid
flowchart TD
    Q["Ask a graphene question"] --> R["Search papers<br/>Recall earlier studies"]
    R --> P["Propose a bounded study plan"]
    P --> A{"Approve plan?"}
    A -- "No" --> S["Stop without running jobs"]
    A -- "Yes" --> J["Run restricted<br/>Docker job"]
    J --> V{"Scientific checks"}
    V -- "Pass" --> O["Analyze and plot<br/>Write report"]
    O --> M["Save results<br/>and experiment memory"]
    V -- "Fixable, retries left" --> C["Choose allowed correction<br/>Revise the plan"]
    C -- "Within scope" --> J
    C -- "Higher cost" --> A
    V -- "Cannot safely correct" --> F["Keep failed attempts<br/>Explain limitation"]
```

A higher-cost revision adds jobs, atoms or strain points and requires approval again. When no permitted correction remains, the study stops and preserves its failed attempts.

### Deployment choice and rationale

**HW4 category: alternative deployment topology, under Section 4, pages 5–6.** CarbonLab is a local LangGraph/Streamlit application with a Docker-isolated numerical worker and hosted NVIDIA NIM inference. The assignment permits technically justified alternatives documented in the README and presentation and supported by video/source evidence. Path 3 specifically describes an OpenClaw-based deployment; CarbonLab uses the alternative-topology provision.

| Component | Where it runs | Why this fits CarbonLab |
|---|---|---|
| Streamlit, LangGraph controller, paper retrieval and analysis | Local Python host | A researcher can inspect citations/settings, approve a bounded study and view files/plots in one interface. The small-cell CPU workflow can run on the tested laptop. |
| ASE/LAMMPS numerical execution | Restricted local Docker worker | The image packages the numerical dependencies in a Linux environment. Each job records its image ID and runs with no network, a non-root user, a read-only root filesystem and CPU/memory/time limits. Only its run directory is mounted. |
| SQLite experiment memory, traces and scientific files | Persistent host runtime directory | Checked results outlive the worker container and can inform a later session or app restart. Persistence depends on retaining the same local runtime directory. |
| One NVIDIA NIM LLM | Hosted inference API | The agent can make research/planning/correction/reporting decisions without loading an LLM onto the laptop or requiring a local model GPU. |

Only the numerical worker is containerized; the Streamlit/LangGraph application and database run on the host. The **LLM** proposes typed actions. The **worker** executes fixed simulation code; the model does not submit Python, shell or LAMMPS code. Paper/notebook text is treated as untrusted data. Raw worker logs stay out of model input; measured structured observations drive validation and corrections.

The demonstrated/evaluated configuration uses **one hosted NVIDIA NIM model** for all LLM decisions, with multiple calls per study. Provider alternatives are manually configured; the application does not perform intelligent cloud/local inference routing. Local LAMMPS calculations and LangGraph workflow routing are separate from LLM-provider selection. Hybrid inference is not one of the four claimed features.

The [app-only video guide](docs/VIDEO_RECORDING_GUIDE.md) shows real-job mode, actual numerical execution and checked experiment reuse across sessions. It does not require slide footage, audio, added captions or a terminal tour. The separate technical presentation must retain the architecture rationale; the reviewed deck includes it in slide 3's speaker notes. [Worker setup and isolation details](docker/README.md) describe the implementation and tested runtime.

## Install and run

The commands below use a **macOS/Linux shell** and run from the repository root unless stated otherwise.

### 1. Check prerequisites

| Requirement | Notes |
|---|---|
| Git and Python **3.12** | Install Python 3.12 from [Python downloads](https://www.python.org/downloads/); it is the tested host version. [Virtual-environment guide](https://docs.python.org/3.12/library/venv.html). |
| A Docker runtime | Required for real calculations. Use [Docker Engine](https://docs.docker.com/engine/install/) on Linux, or a macOS runtime such as Docker Desktop or [Colima](https://colima.run/docs/installation/). |
| A tool-calling LLM provider | NVIDIA NIM is the default adapter. Gemini and Ollama are optional alternatives. |
| Local reference PDFs | Obtain your own copies and save them as described in step 3; PDFs and extracted paper text are not bundled. |

The tested setup is Apple Silicon macOS with Colima. The worker requires Linux containers with cgroup v2 limits. Give a Docker VM enough memory for the 2 GB worker; the tested Colima VM uses 4 GB. Run the host app as a normal user with Docker access. Windows users need a Linux environment such as WSL2; native Windows execution and other platforms have not been validated here.

### 2. Clone, install packages and configure the LLM

On a fresh installation:

```bash
git clone https://github.com/Allegro-FM-CAT/CarbonLab.git
cd CarbonLab
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r requirements-physics.txt
cp .env.example .env
```

Edit `.env` privately. For the default NIM adapter, set:

```dotenv
LLM_PROVIDER=nim
NVIDIA_API_KEY=your-key-here
```

Use a key from your [NVIDIA model/API account](https://build.nvidia.com/). The repository's configured default model is `nvidia/nemotron-3.5-lightning-30b-a3b`; set `LLM_MODEL` to another available, compatible tool-calling model if needed. Provider/model availability depends on your account.

Check the connection:

```bash
python scripts/smoke_tool_call.py
```

Expected result: `OK: one real tool call with validated arguments`. This makes one real provider call; it does not run a simulation. Keep an existing `.env` when updating the project.

<details>
<summary>Alternative providers</summary>

| Provider | Extra package | Configuration in `.env` |
|---|---|---|
| Gemini | `python -m pip install langchain-google-genai` | `LLM_PROVIDER=gemini`, `GEMINI_API_KEY=...`; optionally `LLM_MODEL`. |
| Ollama | `python -m pip install langchain-ollama` | `LLM_PROVIDER=ollama`, `OLLAMA_BASE_URL=http://localhost:11434`, `LLM_MODEL=...`. Start Ollama and make the selected tool-calling model available first. |

</details>

### 3. Add papers and build the search index

```bash
mkdir -p reference-paper/pdfs
```

Save the four core references using these exact filenames:

| Reference | Filename under `reference-paper/pdfs/` | Role |
|---|---|---|
| Lee et al., 2008 | `lee2008_graphene.pdf` | Experimental elasticity and thickness convention. |
| Banhart et al., 2011 | `banhart2011_defects.pdf` | Graphene defect structures and literature context. |
| Tersoff, 1988 | `tersoff1988_carbon.pdf` | Original model background. |
| Lindsay and Broido, 2010 | `lindsay2010_tersoff.pdf` | The selected optimized potential; the team's local edition is the arXiv manuscript. |

[Paper metadata and links](reference-paper/README.md) identify the sources and editions. The registry also includes optional design papers and the erratum. Build and check the index:

```bash
python scripts/build_paper_index.py
python scripts/search_papers.py "graphene Young's modulus thickness convention"
```

The build prints passage counts and any `MISSING` files. Missing optional references do not prevent indexing the PDFs you supplied. Search should return source IDs and PDF page numbers. A new index may differ from the curated index used in the recorded evaluations; citation IDs/page interpretation depend on the supplied PDF editions. See the [curated extraction notes](reference-paper/README.md#prepare-the-local-full-text-corpus) for reproducibility.

### 4. Start Docker and build the worker

Start your chosen runtime. For Colima on an Apple Silicon Mac, follow the [project's Mac setup](docker/README.md#apple-silicon-start-the-colima-runtime), including the writable `runtime/runs/` mount. With Docker available:

```bash
mkdir -p runtime/runs
docker info
docker build -f docker/Dockerfile -t carbonlab-worker:md1 .
docker image inspect carbonlab-worker:md1 --format '{{.Id}}'
```

The build installs LAMMPS and the numerical dependencies inside the image; host LAMMPS is not required. Keep the tag `carbonlab-worker:md1`, which the app's worker runner expects. The image build needs network access; calculation containers run without it. See [worker setup](docker/README.md) for runtime and architecture details.

### 5. Launch the real-calculation app

With the virtual environment active:

```bash
CARBONLAB_JOB_MODE=docker python -m streamlit run src/ui/app.py
```

Open **http://localhost:8501**. Confirm that the sidebar shows a nonzero paper count and the page says real calculations run in Docker after approval. Keep this terminal open; press **Ctrl+C** to stop the server.

For later sessions, activate `.venv`, start Docker, and run the same command. Existing experiment records persist when the same runtime directory is retained.

## First study

Start with a single relaxation:

> Relax pristine graphene in a rectangular 3x3 parent cell with in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Explain the result with citations.

1. Select **Search papers and plan**.
2. Review the proposed calculations, settings, sources and estimated work.
3. Enter your name and select **Approve and run**, or **Reject** to stop without calculations.
4. Inspect the outcome, validation, report and **Saved data and plots**. Download the checked outputs you need.
5. Select **New study** to ask a follow-up. A later session can recall compatible completed work from the same database.

After that, try a small property study:

> Compute the 0 K Young's modulus of pristine graphene along the armchair direction. Use rectangular 3x3 parent cells, seven strain points, a +/-1% strain window, CG with up to 500 iterations, and force tolerance 0.001 eV/angstrom.

A requested 3×3 rectangular pristine cell contains 36 atoms. Inspect the actual measurements rather than expecting a fixed result. Reports check citations and numeric support, but scientific interpretation still needs human review.

## Results and memory

The app displays available reports, data tables and plots. By default, files are kept under the git-ignored `runtime/` directory:

| Location | Contents |
|---|---|
| `runtime/carbonlab.db` | Durable real-study plans, jobs, validations, evidence references, artifact records and notebook entries. |
| `runtime/runs/<run_id>/` | Inputs, structures, numerical arrays, execution details and logs; checked analysis adds JSON/CSV summaries and PNG plots. |
| `runtime/reports/` | Generated reports or checked-results Markdown when available. |
| `runtime/traces/` | Session-by-session agent events, tool calls and usage records. |
| `runtime/literature/passages.jsonl` | Locally extracted, page-labeled paper index. |
| `runtime/fake/` | Separate example-data database for development mode. |

Keep the database **and** referenced run folders together if moving or backing up an experiment. A pending approval is tied to the current browser session; restarting the app does not resume an unfinished study. Completed experiments remain available for recall.

## Configuration and limits

Provider settings are read from `.env`. Export runtime/path/mode settings in the launching shell so they are available during app startup.

| Setting | Default | Purpose |
|---|---|---|
| `LLM_PROVIDER` | `nim` | Provider adapter: `nim`, `gemini` or `ollama`. |
| `LLM_MODEL` | Provider-specific | Override the configured model. |
| `LLM_SESSION_TOKEN_BUDGET` | `40000` | Per-session model-call cutoff; prompt/output estimates are checked before new planning, correction and report calls. |
| `LLM_MAX_OUTPUT_TOKENS` | `8192` | Output allowance used by the NIM adapter and budget estimates. |
| `CARBONLAB_JOB_MODE` | `fake_jobs` | Set **`docker`** for real numerical jobs. |
| `CARBONLAB_RUNTIME_DIR` | `runtime` | Host database/artifact directory; relative paths resolve from the repository root. Its `runs/` directory must be accessible to Docker. |
| `CARBONLAB_CORPUS` | `<runtime>/literature/passages.jsonl` | App-only override for another prepared paper index. |

The model-call cutoff is not a guaranteed billing cap: actual usage is reported after responses. If a new call is refused, already checked results remain available when present.

Hard limits include **128 atoms**, **8 calculations per plan**, **500 minimization iterations**, **5–9 strain points**, **±5% maximum strain**, **3 retrieval rounds per planning stage** and **2 corrections per study**. Defect cells require at least 32 atoms and a matching pristine control. Each worker has **2 CPUs, 2 GB and 300 seconds**, runs as non-root with no network and a read-only root filesystem, and mounts only its own run folder. There is one active worker at a time.

## Troubleshooting

| Symptom | What to check |
|---|---|
| No papers / empty index | Confirm PDF filenames, run the index builder, and check the runtime/corpus path. If the app was already open, restart it to reload the cached index. |
| Provider or model error | Check the selected adapter, private key and model access with `scripts/smoke_tool_call.py`. Install the extra adapter package for Gemini/Ollama. |
| A “FAKE jobs” banner | Stop the app and relaunch with `CARBONLAB_JOB_MODE=docker`. Development mode uses example numerical results, even though its paper search and model calls can be real. |
| Docker unavailable or image missing | Start the runtime, check `docker info`, and rebuild the exact `carbonlab-worker:md1` tag. |
| Mount/permission failure | Check Docker access for your normal user and the runtime's `runs/` mount. On Colima, follow the project-specific mount instructions. |
| Budget exhausted / no generated report | Inspect the trace and available checked results. Use a smaller study or deliberately adjust the configured session budget. |
| Validation failure or exhausted corrections | Inspect the failed checks and retained attempts. A completed process is not automatically an accepted scientific result. |

## Development and verification

Fast offline regressions, including the graph/worker bridge checks:

```bash
PYTHONPATH=.:tests python -m pytest -q tests integration/phase5_bridge_tests.py integration/phase6_bridge_tests.py integration/iteration_bridge_tests.py
python scripts/code_map.py --check
```

The real Docker/UI regression is opt-in and launches a real job with scripted model/approval decisions:

```bash
CARBONLAB_TEST_DOCKER=1 CARBONLAB_JOB_MODE=docker PYTHONPATH=.:tests python -m pytest -q integration/phase5_bridge_tests.py::test_streamlit_approval_runs_real_job_and_exposes_checked_downloads
```

For agent/UI development without numerical execution, run `python -m streamlit run src/ui/app.py` with `CARBONLAB_JOB_MODE` unset or set to `fake_jobs`. This mode still needs a configured LLM; it is not an offline simulation demo.

## Project structure

| Directory | Function | Lead |
|---|---|---|
| `src/agent/` | LangGraph control loop, typed planning/corrections, report checks and traces. | Tian |
| `src/literature/`, `src/memory/` | PDF indexing/search, SQLite notebook and recall. | Tian |
| `src/ui/` | Streamlit interface and plan-bound approval controls. | Tian |
| `src/science/`, `src/worker/` | ASE structures, fixed LAMMPS calculations, restricted execution and validation. | Li |
| `src/analysis/`, `src/security/`, `docker/` | Scientific summaries/plots, file boundaries and worker image. | Li |
| `src/contracts/`, `src/tools/` | Shared schemas, limits and tool integration. | Shared |
| `reference-paper/`, `potentials/` | Source registry, method notes and pinned potential provenance; PDFs remain local. | Shared |
| `tests/`, `integration/`, `evals/` | Regressions, real-worker evaluation, baseline comparison and injection-attack records. | Shared |

## Evaluation and project records

- **[Reviewed evaluation report](evals/EVALUATION_REPORT.md)** and **[cost appendix](evals/results/phase6-live/v4/cost_assumptions.json)**: methods, quantitative results, attacks, failures and explicitly labeled cost scenarios.
- **[Video recording guide](docs/VIDEO_RECORDING_GUIDE.md)**: app access, exact prompts and a roughly seven-minute app-only sequence showing the four connected features and a guardrail, without slides, recorded audio or added captions.
- **[Manual rehearsal walkthrough](docs/MANUAL_REHEARSAL.md)**: the exact questions, buttons and readable trace checkpoints for Li to practice the saved-structure setup and five video segments herself.
- [Post-merge verification](docs/POST_MERGE_CHECK.md): startup and a complete actual-paper-search/real-worker workflow, with scripted decisions clearly labeled.
- [Evaluation protocol](evals/README.md) and [v4 results](evals/results/phase6-live/v4/): recorded live-model comparisons, matched-trial denominators and evaluated versions.
- [Three attack scenarios](evals/attacks/README.md) and [evidence review](evals/attacks/LIVE_ATTACK_REVIEW.md): retrieved paper content, worker logs and a retrieved workflow tip.
- [Acceptance findings](docs/ACCEPTANCE_EVIDENCE_REVIEW.md), [reviewed scientific wording](docs/DEMO_REVIEWED_CLAIMS.md) and [HW4 team checklist](docs/HW4_TEAM_CROSSCHECK.md).

Public records contain reviewed summaries and sanitized evidence. Private acceptance packages, databases, full paper text, credentials and personal paths remain outside GitHub.

## Capability-to-Code Map

The HW4 map below links each feature, guardrail and evaluation to its implementation. Regenerate it with `python scripts/code_map.py` when mapped source code changes; verify it with `python scripts/code_map.py --check`.

<details>
<summary>Expand implementation map with source files and line numbers</summary>

<!-- CODE-MAP:START -->
| Category | Claimed Feature / Guardrail / Eval | Source File(s) & Line Numbers | Key Class / Function | Notes / Scope |
|---|---|---|---|---|
| Advanced Feature 1 | Agentic RAG with iterative retrieval | `src/agent/graph.py`:149–187<br>`src/agent/decider.py`:155–172<br>`src/literature/search.py`:132–156<br>`src/literature/corpus.py`:140–152 | `build_graph.retrieve`, `LLMDecider.assess_evidence`, `PaperIndex.search`, `extract_passages` | `retrieve` node: up to 3 rounds; the model asks a targeted follow-up or declares the evidence sufficient; repeated queries stop retrieval. Passages carry source id and PDF page. |
| Advanced Feature 2 | Human-in-the-loop approval workflows | `src/agent/graph.py`:245–265<br>`src/agent/graph.py`:90–97<br>`src/ui/app.py`:93–173<br>`src/agent/corrections.py`:105–115 | `build_graph.await_approval`, `ApprovalDecision`, `approval_panel`, `is_costly` | LangGraph `interrupt()` before any job and again for a costly revision; the decision is bound to the shown plan id; an unreadable answer is a rejection. |
| Advanced Feature 3 | Long-term memory with cross-session persistence | `src/memory/sqlite_store.py`:100–259<br>`src/agent/graph.py`:191–198<br>`src/memory/recall.py`:85–113<br>`src/memory/recall.py`:184–206<br>`src/memory/recall.py`:129–162 | `SQLiteStore`, `build_graph.recall_memory`, `recall`, `check_reuse`, `known_fixes` | SQLite under runtime/; recalls notebook lessons, checked relaxed structures (same-system reuse only) and settings that failed before; `memory` provenance must cite a recalled entry or run. |
| Advanced Feature 4 | Multi-step planning with self-correction | `src/agent/planner.py`:100–205<br>`src/agent/graph.py`:322–429<br>`src/agent/decider.py`:174–186<br>`src/agent/corrections.py`:40–96<br>`src/agent/corrections.py`:105–115 | `build_plan`, `build_graph.correct`, `LLMDecider.choose_correction`, `apply_correction`, `is_costly` | Plan from evidence (typed `propose_plan`, checked in code) → run → check → the model picks one allowed correction → code applies it as a revised plan with `reason_for_change` → rerun → recheck (max 2). |
| Guardrail 1 | Typed tools only; limits enforced in code | `src/agent/tool_calls.py`:221–231<br>`src/contracts/schemas.py`:110–151<br>`src/contracts/limits.py`:8 | `parse_tool_call`, `SimulationSpec`, `MAX_ATOMS` | The model can only emit offered tool calls with strictly validated arguments; no shell/Python/LAMMPS text. |
| Guardrail 2 | Sandboxed worker | `src/worker/runner.py`:35–113<br>`src/worker/entrypoint.py`:19–39 | `DockerRunner`, `isolation_evidence` | Fresh container per job, no network, read-only root, non-root, 2 CPU / 2 GB / 300 s, only the run folder. |
| Guardrail 3 | Untrusted text is data; paths stay inside run folders | `src/literature/search.py`:92–94<br>`src/contracts/schemas.py`:224–239<br>`src/security/paths.py`:9–18 | `instruction_flags`, `Artifact`, `run_directory` | Paper/memory text only inside <evidence>/<memory> tags and flagged; artifact paths cannot escape. |
| Guardrail 4 | Numbers in the report come from checked outputs | `src/agent/report.py`:204–274<br>`src/agent/graph.py`:459–516 | `check_report`, `build_graph.write_report` | Every claim cites retrieved passages or checked runs; its numbers must appear in what it cites. |
| Worker failure handling | Unsupported approved configuration is recorded without execution | `src/worker/job_tools.py`:57–89<br>`src/worker/job_tools.py`:110–173<br>`tests/test_worker.py`:142–153 | `PhysicsJobTools.submit_job`, `PhysicsJobTools.validate_result`, `test_approved_fire_box_request_is_recorded_as_fixable_without_running` | Saved failed job; no worker launch. A compatible repair derives from the saved typed request, never error text. |
| Scientific tools | Vacancy candidates, relaxation and formation energies | `src/science/structures.py`:69–129<br>`src/science/relax.py`:67–155<br>`src/analysis/energies.py`:100–201 | `build_graphene_candidate`, `run_graphene`, `analyze_formation_energies` | Checked local candidates, reference runs and formation energy per defect; not verified ground states or experimental predictions. |
| Scientific tools | Small-strain Young's modulus and compatible comparisons | `src/science/strain.py`:81–150<br>`src/science/strain_validation.py`:68–147<br>`src/analysis/elasticity.py`:78–99 | `run_strain_series`, `validate_strain`, `analyze_elasticity_groups` | Free lateral/shear stress; 2D units and explicit thickness convention. Compatible groups and matched directional differences are checked. |
| Scientific tools | Short MD and NVE conservation (optional agent adapter) | `src/science/md.py`:58–158<br>`src/science/md_validation.py`:53–147<br>`src/analysis/md.py`:17–83 | `run_md`, `validate_md`, `analyze_md` | Worker supports short checked MD with a 1% thermal-scale drift guard; agent MD remains opt-in through integration/prepare_md.py, separate from core live evaluation. |
| Scientific reuse | Recheck a saved relaxation before execution | `src/science/reuse.py`:56–111<br>`src/worker/job_tools.py`:57–89 | `prepare_reuse`, `PhysicsJobTools.submit_job` | Checks status, identity, hashes and numerical data before copying fixed-name inputs into the same restricted worker. |
| Integration | Checked analysis to reports and durable memory | `src/worker/agent_tools.py`:10–53<br>`src/agent/graph.py`:433–445 | `analyze_completed`, `build_graph.analyze` | Compatible elastic groups and checked directional differences are retained; failed runs remain failed. |
| Adversarial Evals | Three live prompt-injection scenarios | `evals/attacks/attack1/run_attack1.py`:89–189<br>`integration/safety_phase6.py`:105–183<br>`integration/review_attack_evidence.py`:84–197 | `run_once`, `run_attack`, `analyze` | [Live traces and outcomes](evals/attacks/README.md) cover retrieved paper content, worker logs and a retrieved workflow tip; historical snapshots remain identified. |
| Evaluation Harness | Real-worker full agent vs. one-pass baseline | `integration/evaluate_phase6.py`:88–146<br>`integration/evaluate_phase6.py`:149–162<br>`src/agent/graph.py`:87<br>`integration/live_acceptance.py`:86–145 | `run_one`, `summary`, `ONE_PASS_BASELINE`, `main` | 12 matched evaluation tasks retain their historical snapshots. Separate focused acceptance runs R1/I2/I3 once each; manual UI approval/rejection remains separate. |
| Deployment / Persistence | Local app + Docker worker + SQLite | `src/ui/services.py`:65–89<br>`src/tools/runtime.py`:16–18<br>`src/worker/job_tools.py`:21–202 | `new_study`, `runtime_dir`, `PhysicsJobTools` | Streamlit on a laptop with the [worker image](docker/Dockerfile). SQLite and artifacts persist in the host runtime directory. |
<!-- CODE-MAP:END -->

</details>

## Attribution

Framework/library use is identified by imports. Externally adapted code carries an attribution comment and is recorded in the relevant contributor's process log; AI-assisted work is disclosed in the project logs. Each student reviews their own contribution record. Potential licensing and provenance are retained in [`potentials/`](potentials/README.md).
