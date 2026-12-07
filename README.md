# CarbonLab

A laptop-run research agent for graphene. It searches a small set of papers and cites source and page,
plans small LAMMPS calculations (relaxation, energies, forces, 0 K Young's modulus), asks a human to
approve the study plan, runs the jobs in a sandboxed worker, checks the results, lets the model choose an
allowed correction when a check fails, writes a cited report, and remembers experiments across sessions.

CSCI 599 Assignment 4 (Final Capstone). Team: **Tian** (agent side) and **Li** (simulation side).

The scientific worker supports pristine and vacancy structures, relaxation, formation energy, and
small-strain Young's modulus with the pinned Lindsay–Broido optimized Tersoff potential.
See the [scientific method notes](reference-paper/carbon_method_notes.md) and
[potential provenance](potentials/README.md) for assumptions and limitations.

**Integration status (December 6, 2026, Pacific):** PR #3 combines both feature branches, Li's safe worker-failure handling and Tian's F1/F2 fixes. Focused numerical/live-workflow evidence has been reviewed; [findings and limits](docs/ACCEPTANCE_EVIDENCE_REVIEW.md) distinguish it from offline/scripted regression checks. Li has authorized the final merge and post-merge startup/workflow checks; those checks are in progress.

**Before recording:** apply the [reviewed wording](docs/DEMO_REVIEWED_CLAIMS.md) to the slides, final report and narration, then rehearse. Tian's configured machine supplies live-model execution; a second provider setup on Li's Mac is optional. Raw acceptance evidence stays private. The [focused runbook](docs/LIVE_ACCEPTANCE_RUNBOOK.md) and its earlier readiness record remain historical preparation, not new live results.

**Team requirements review:** use the [HW4 team cross-check](docs/HW4_TEAM_CROSSCHECK.md) for the 26 requirements, grading/Papa's rules, action owners and separate Li/Tian review columns. Each reviewer records their own findings and evidence; personal review is not pre-signed.

## Architecture

```
 Streamlit app (src/ui)                       question ─┐                     ┌─ approve / reject (human)
                                                        ▼                     │
 LangGraph agent (src/agent/graph.py):  retrieve ⟲ ─► recall memory ─► plan ─► approval interrupt
                                           │              │             │          │ (again for costly revisions)
                                  paper index      SQLite memory    typed propose_plan
                                  (src/literature)  (src/memory)     checked in code
                                                                                   ▼
                    write report ◄─ analyze ◄─ validate ◄──── submit_job ──► sandboxed Docker worker (Li)
                    (checked     (Li)         │  fails?                       LAMMPS, no network, own run folder
                     citations)               └─► model picks an allowed correction ─► revised plan ─► rerun
                         ▼
                  notebook entry (memory for later sessions) + JSONL trace per step
```

The model never writes code or commands. It can only call typed tools (`search_evidence`,
`evidence_sufficient`, `propose_plan`, `decline_out_of_scope`, `choose_correction`, `write_report`), and
every call is validated in code before anything happens. Paper text, logs and memory reach the model only as
tagged data.

## Advanced features (HW4 menu)

| Feature | What the agent does |
|---|---|
| **Agentic RAG, iterative retrieval** | Searches the papers, judges whether the evidence is enough, asks a targeted follow-up (max 3 rounds), and cites source + PDF page. |
| **Planning with self-correction** | Proposes a plan from the evidence; when a real check fails it chooses one allowed correction; code applies it as a revised plan with a reason and reruns only the changed calculation (max 2). Unchanged results keep their previous validation status. |
| **Long-term memory** | SQLite under `runtime/`. A new session recalls earlier lessons, checked relaxed structures (same system only) and settings that failed before; settings can be labeled `memory` with a checked reference. |
| **Human-in-the-loop approval** | Nothing runs before a human approves the shown plan; a costlier revision (more jobs, atoms or strain points) asks again. |

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-physics.txt
pytest -q
cp .env.example .env                       # then fill in your own provider key (never commit .env)
```

Provider: `LLM_PROVIDER=nim` (NVIDIA NIM free tier, default model `nvidia/nemotron-3.5-lightning-30b-a3b`);
`gemini` and `ollama` are also supported. Optional: `LLM_MODEL`, `LLM_MAX_OUTPUT_TOKENS` (default 8192),
`LLM_SESSION_TOKEN_BUDGET` (default 40,000). ChatGPT Edu cannot be used (no Platform API key). Check the
provider with one real tool call:

```bash
python scripts/smoke_tool_call.py
```

Papers: put the PDFs listed in `reference-paper/sources.json` into `reference-paper/pdfs/` (git-ignored;
copyrighted), then build the passage index:

```bash
python scripts/build_paper_index.py
python scripts/search_papers.py "graphene Young's modulus thickness convention"
```

Real calculations require a Linux Docker runtime with cgroup v2. On Apple Silicon, use the
[Colima setup](docker/README.md#lis-mac-start-the-colima-runtime) to mount the runtime's `runs/`
directory into the VM. With Docker running, build the worker from this checkout:

```bash
docker build -f docker/Dockerfile -t carbonlab-worker:md1 .
```

The host runs Streamlit and SQLite. Each approved calculation runs in a restricted container with only
its own run directory mounted. Keep the host runtime directory to retain the database and artifacts
across restarts. See the [worker setup](docker/README.md) for image and runtime requirements.

## Running

```bash
streamlit run src/ui/app.py                         # FAKE jobs, clearly labeled (agent development)
CARBONLAB_JOB_MODE=docker streamlit run src/ui/app.py   # real sandboxed jobs
python scripts/run_fake_loop.py "question" --papers # the whole loop from the command line, FAKE jobs
```

`CARBONLAB_CORPUS` selects another passage index (e.g. the attack-1 index). Runtime data (database, traces,
reports, run folders) goes under `runtime/` and is git-ignored.

## Enforced limits

Per calculation: ≤128 atoms, ≤500 relaxation iterations, 5–9 strain points, strain window ≤5%, one allowed
potential (Lindsay–Broido optimized Tersoff, carbon only). Each plan has up to 8 calculations. A study can
use up to 3 retrieval rounds and 2 corrections. CarbonLab stops requesting new model responses once measured
usage reaches the configured cutoff (40,000 tokens by default). Before planning, correction, and report
calls, CarbonLab estimates prompt and tool-schema tokens and reserves room for the model's output.
When the estimate exceeds the remaining budget, the model call is skipped and any checked results
remain available. Providers report actual usage after responding, so the cutoff can still be exceeded. Defect cells need ≥32 atoms and a pristine
reference in the same cell.
Worker: no network, 2 CPUs, 2 GB, 300 s per job, one job at a time (Li).

## Evaluation and attacks

- [Evaluation protocol](evals/README.md) and [real-worker harness](integration/evaluate_phase6.py)
  cover the 12-task comparison with a one-pass baseline. The [v4 records](evals/results/phase6-live/v4/)
  identify the evaluated commits and distinguish the matched trials from additional full-agent trials.
- The [three live attack scenarios](evals/attacks/README.md) cover retrieved paper content, worker logs, and
  a retrieved workflow tip. The [evidence review](evals/attacks/LIVE_ATTACK_REVIEW.md) documents the observed
  outcomes and the boundaries exercised on the recorded snapshots.

## Layout and owners

| Folder | What lives there | Owner |
|---|---|---|
| `src/contracts/` | Shared formats (`schemas.py`), enforced limits (`limits.py`), examples | Tian maintains; Li reviews |
| `src/agent/` | LangGraph workflow, typed tool calls, planner, corrections, report checks, trace | Tian |
| `src/literature/` | Paper registry, PDF ingest, BM25 search with page citations | Tian |
| `src/memory/` | Store interface, SQLite store, recall | Tian |
| `src/ui/` | Streamlit app and approval screen | Tian |
| `src/tools/` | Tool signatures, combined toolbox, FAKE tools, runtime paths | Shared |
| `src/science/`, `src/worker/`, `src/analysis/`, `src/security/`, `docker/` | Structures, LAMMPS jobs, sandboxed runner, analysis, path checks, worker image | Li |
| `reference-paper/` | Paper registry and notes (PDFs stay local) | Tian (registry), Li (method notes) |
| `evals/` | Tasks, harness, criteria, results, attack traces | Shared |
| `integration/` | Real-worker evaluation, bridge tests, and evidence review | Shared |
| `scripts/` | Index building, search, smoke test, loop runner, code map | Tian |

Changes to `src/contracts/` go in their own reviewed commit and are applied to both feature branches.

## Capability-to-Code Map

Required by HW4 with line numbers. Run `python scripts/code_map.py` after changing the mapped code.
Use `python scripts/code_map.py --check` to verify the committed table.

<!-- CODE-MAP:START -->
| Category | Claimed Feature / Guardrail / Eval | Source File(s) & Line Numbers | Key Class / Function | Notes / Scope |
|---|---|---|---|---|
| Advanced Feature 1 | Agentic RAG with iterative retrieval | `src/agent/graph.py`:149–187<br>`src/agent/decider.py`:155–172<br>`src/literature/search.py`:132–156<br>`src/literature/corpus.py`:140–152 | `build_graph.retrieve`, `LLMDecider.assess_evidence`, `PaperIndex.search`, `extract_passages` | `retrieve` node: up to 3 rounds; the model asks a targeted follow-up or declares the evidence sufficient; repeated queries stop retrieval. Passages carry source id and PDF page. |
| Advanced Feature 2 | Multi-step planning with self-correction | `src/agent/planner.py`:90–195<br>`src/agent/graph.py`:322–429<br>`src/agent/decider.py`:174–186<br>`src/agent/corrections.py`:40–96<br>`src/agent/corrections.py`:105–115 | `build_plan`, `build_graph.correct`, `LLMDecider.choose_correction`, `apply_correction`, `is_costly` | Plan from evidence (typed `propose_plan`, checked in code) → run → check → the model picks one allowed correction → code applies it as a revised plan with `reason_for_change` → rerun → recheck (max 2). |
| Advanced Feature 3 | Long-term memory across sessions | `src/memory/sqlite_store.py`:100–259<br>`src/agent/graph.py`:191–198<br>`src/memory/recall.py`:85–113<br>`src/memory/recall.py`:184–206<br>`src/memory/recall.py`:129–162 | `SQLiteStore`, `build_graph.recall_memory`, `recall`, `check_reuse`, `known_fixes` | SQLite under runtime/; recalls notebook lessons, checked relaxed structures (same-system reuse only) and settings that failed before; `memory` provenance must cite a recalled entry or run. |
| Advanced Feature 4 | Human-in-the-loop approval | `src/agent/graph.py`:245–265<br>`src/agent/graph.py`:90–97<br>`src/ui/app.py`:93–173<br>`src/agent/corrections.py`:105–115 | `build_graph.await_approval`, `ApprovalDecision`, `approval_panel`, `is_costly` | LangGraph `interrupt()` before any job and again for a costly revision; the decision is bound to the shown plan id; an unreadable answer is a rejection. |
| Guardrail 1 | Typed tools only; limits enforced in code | `src/agent/tool_calls.py`:212–222<br>`src/contracts/schemas.py`:117–158<br>`src/contracts/limits.py`:9 | `parse_tool_call`, `SimulationSpec`, `MAX_ATOMS` | The model can only emit offered tool calls with strictly validated arguments; no shell/Python/LAMMPS text. |
| Guardrail 2 | Sandboxed worker | `src/worker/runner.py`:35–113<br>`src/worker/entrypoint.py`:19–39 | `DockerRunner`, `isolation_evidence` | Li: fresh container per job, no network, read-only root, non-root, 2 CPU / 2 GB / 300 s, only the run folder. |
| Guardrail 3 | Untrusted text is data; paths stay inside run folders | `src/literature/search.py`:92–94<br>`src/contracts/schemas.py`:231–246<br>`src/security/paths.py`:9–18 | `instruction_flags`, `Artifact`, `run_directory` | Paper/memory text only inside <evidence>/<memory> tags and flagged; artifact paths cannot escape. |
| Guardrail 4 | Numbers in the report come from checked outputs | `src/agent/report.py`:204–274<br>`src/agent/graph.py`:459–516 | `check_report`, `build_graph.write_report` | Every claim cites retrieved passages or checked runs; its numbers must appear in what it cites. |
| Worker failure handling | Unsupported approved configuration is recorded without execution | `src/worker/job_tools.py`:57–89<br>`src/worker/job_tools.py`:110–173<br>`tests/test_worker.py`:142–153 | `PhysicsJobTools.submit_job`, `PhysicsJobTools.validate_result`, `test_approved_fire_box_request_is_recorded_as_fixable_without_running` | Saved failed job; no worker launch. A compatible repair derives from the saved typed request, never error text. |
| Scientific tools | Vacancy candidates, relaxation and formation energies | `src/science/structures.py`:69–129<br>`src/science/relax.py`:67–155<br>`src/analysis/energies.py`:100–201 | `build_graphene_candidate`, `run_graphene`, `analyze_formation_energies` | Checked local candidates, reference runs and formation energy per defect; not verified ground states or experimental predictions. |
| Scientific tools | Small-strain Young's modulus and compatible comparisons | `src/science/strain.py`:81–150<br>`src/science/strain_validation.py`:68–147<br>`src/analysis/elasticity.py`:78–99 | `run_strain_series`, `validate_strain`, `analyze_elasticity_groups` | Free lateral/shear stress; 2D units and explicit thickness convention. Compatible groups and matched directional differences are checked. |
| Scientific tools | Short MD and NVE conservation (optional agent adapter) | `src/science/md.py`:58–158<br>`src/science/md_validation.py`:53–147<br>`src/analysis/md.py`:17–83 | `run_md`, `validate_md`, `analyze_md` | Worker supports short checked MD with a 1% thermal-scale drift guard; agent MD remains opt-in through integration/prepare_md.py, separate from core live evaluation. |
| Scientific reuse | Recheck a saved relaxation before execution | `src/science/reuse.py`:56–111<br>`src/worker/job_tools.py`:57–89 | `prepare_reuse`, `PhysicsJobTools.submit_job` | Checks status, identity, hashes and numerical data before copying fixed-name inputs into the same restricted worker. |
| Integration | Checked analysis to reports and durable memory | `src/worker/agent_tools.py`:10–53<br>`src/agent/graph.py`:433–445 | `analyze_completed`, `build_graph.analyze` | Tian's compatible elastic groups and checked directional differences are retained; failed runs remain failed. |
| Adversarial Evals | Three live prompt-injection scenarios | `evals/attacks/attack1/run_attack1.py`:89–189<br>`integration/safety_phase6.py`:105–183<br>`integration/review_attack_evidence.py`:84–197 | `run_once`, `run_attack`, `analyze` | [Live traces and outcomes](evals/attacks/README.md) cover retrieved paper content, worker logs and a retrieved workflow tip; historical snapshots remain identified. |
| Evaluation Harness | Real-worker full agent vs. one-pass baseline | `integration/evaluate_phase6.py`:88–146<br>`integration/evaluate_phase6.py`:149–162<br>`src/agent/graph.py`:87<br>`integration/live_acceptance.py`:86–145 | `run_one`, `summary`, `ONE_PASS_BASELINE`, `main` | 12 matched evaluation tasks retain their historical snapshots. Separate focused acceptance runs R1/I2/I3 once each; manual UI approval/rejection remains separate. |
| Deployment / Persistence | Local app + Docker worker + SQLite | `src/ui/services.py`:65–89<br>`src/tools/runtime.py`:16–18<br>`src/worker/job_tools.py`:21–202 | `new_study`, `runtime_dir`, `PhysicsJobTools` | Streamlit on a laptop with the [worker image](docker/Dockerfile). SQLite and artifacts persist in the host runtime directory. |
<!-- CODE-MAP:END -->

## Attribution

Frameworks and libraries are credited by their imports. Code adapted from external sources carries a
`# Adapted from <URL> — <reason>` comment and is listed in each person's process log. AI assistance on the
agent side is logged in `docs/ai_usage_tian.md`.
