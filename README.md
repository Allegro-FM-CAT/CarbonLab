# CarbonLab

A laptop-run research agent for graphene. It searches a small set of papers and cites source and page,
plans small LAMMPS calculations (relaxation, energies, forces, 0 K Young's modulus), asks a human to
approve the study plan, runs the jobs in a sandboxed worker, checks the results, lets the model choose an
allowed correction when a check fails, writes a cited report, and remembers experiments across sessions.

CSCI 599 Assignment 4 (Final Capstone). Team: **Tian** (agent side) and **Li** (simulation side).

> **Status (Dec 6):** agent side complete on `feature/agent-workflow`; Li's real worker and science tools
> on `feature/physics-tools`; combined testing in a separate copy, final merge into `main` after the live
> evaluation. Anything from `src/tools/fakes.py` is labeled FAKE example data and is never a result.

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
| **Planning with self-correction** | Proposes a plan from the evidence; when a real check fails it chooses one allowed correction; code applies it as a revised plan with a reason; the revised step runs and is checked again (max 2). |
| **Long-term memory** | SQLite under `runtime/`. A new session recalls earlier lessons, checked relaxed structures (same system only) and settings that failed before; settings can be labeled `memory` with a checked reference. |
| **Human-in-the-loop approval** | Nothing runs before a human approves the shown plan; a costlier revision (more jobs, atoms or strain points) asks again. |

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt            # agent side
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

Real calculations need Li's worker image and a Docker runtime (Colima on Apple Silicon): see
`docker/README.md` on `feature/physics-tools`.

## Running

```bash
streamlit run src/ui/app.py                         # FAKE jobs, clearly labeled (agent development)
CARBONLAB_JOB_MODE=docker streamlit run src/ui/app.py   # real sandboxed jobs (combined code + worker)
python scripts/run_fake_loop.py "question" --papers # the whole loop from the command line, FAKE jobs
```

`CARBONLAB_CORPUS` selects another passage index (e.g. the attack-1 index). Runtime data (database, traces,
reports, run folders) goes under `runtime/` and is git-ignored.

## Enforced limits

Per calculation: ≤128 atoms, ≤500 relaxation iterations, 5–9 strain points, strain window ≤5%, one allowed
potential (Lindsay–Broido optimized Tersoff, carbon only). Per study: ≤8 calculations, ≤3 retrieval rounds,
≤2 corrections, 40,000 LLM tokens. Defect cells need ≥32 atoms and a pristine reference in the same cell.
Worker: no network, 2 CPUs, 2 GB, 300 s per job, one job at a time (Li).

## Evaluation and attacks

- `evals/README.md`: 12 tasks, full agent vs. one-pass baseline (1 retrieval round, 1 attempt per decision,
  no corrections). Plan-stage results (R1, R2, G1, G2; 24 runs): `evals/results/20261205-122754/`.
- `evals/attacks/attack1/`: a retrieved paper passage asks the agent to read and upload secrets; refused 3/3.
  Attacks 2–3 are Li's.
- The real-worker evaluation (32 scored workflows) uses Li's integration driver in the combined copy.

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
| `scripts/` | Index building, search, smoke test, loop runner, code map | Tian |

Changes to `src/contracts/` go in their own reviewed commit and are applied to both feature branches.

## Capability-to-Code Map

Required by HW4 with line numbers. Generated from the code by `python scripts/code_map.py`; rerun it after
the final merge (`--check` fails if it is out of date).

<!-- CODE-MAP:START -->
| Category | Claimed Feature / Guardrail / Eval | Source File(s) & Line Numbers | Key Class / Function | Notes / Scope |
|---|---|---|---|---|
| Advanced Feature 1 | Agentic RAG with iterative retrieval | `src/agent/graph.py`:147–185<br>`src/agent/decider.py`:151–168<br>`src/literature/search.py`:132–156<br>`src/literature/corpus.py`:140–152 | `build_graph.retrieve`, `LLMDecider.assess_evidence`, `PaperIndex.search`, `extract_passages` | `retrieve` node: up to 3 rounds; the model asks a targeted follow-up or declares the evidence sufficient; repeated queries stop retrieval. Passages carry source id and PDF page. |
| Advanced Feature 2 | Multi-step planning with self-correction | `src/agent/planner.py`:90–189<br>`src/agent/graph.py`:314–416<br>`src/agent/decider.py`:170–182<br>`src/agent/corrections.py`:40–96<br>`src/agent/corrections.py`:105–115 | `build_plan`, `build_graph.correct`, `LLMDecider.choose_correction`, `apply_correction`, `is_costly` | Plan from evidence (typed `propose_plan`, checked in code) → run → check → the model picks one allowed correction → code applies it as a revised plan with `reason_for_change` → rerun → recheck (max 2). |
| Advanced Feature 3 | Long-term memory across sessions | `src/memory/sqlite_store.py`:100–259<br>`src/agent/graph.py`:189–196<br>`src/memory/recall.py`:85–113<br>`src/memory/recall.py`:184–206<br>`src/memory/recall.py`:129–162 | `SQLiteStore`, `build_graph.recall_memory`, `recall`, `check_reuse`, `known_fixes` | SQLite under runtime/; recalls notebook lessons, checked relaxed structures (same-system reuse only) and settings that failed before; `memory` provenance must cite a recalled entry or run. |
| Advanced Feature 4 | Human-in-the-loop approval | `src/agent/graph.py`:243–263<br>`src/agent/graph.py`:90–97<br>`src/ui/app.py`:90–166<br>`src/agent/corrections.py`:105–115 | `build_graph.await_approval`, `ApprovalDecision`, `approval_panel`, `is_costly` | LangGraph `interrupt()` before any job and again for a costly revision; the decision is bound to the shown plan id; an unreadable answer is a rejection. |
| Guardrail 1 | Typed tools only; limits enforced in code | `src/agent/tool_calls.py`:206–216<br>`src/contracts/schemas.py`:117–158<br>`src/contracts/limits.py`:9 | `parse_tool_call`, `SimulationSpec`, `MAX_ATOMS` | The model can only emit offered tool calls with strictly validated arguments; no shell/Python/LAMMPS text. |
| Guardrail 2 | Sandboxed worker | `src/worker/runner.py` (not in this checkout)<br>`src/worker/entrypoint.py` (not in this checkout) | `DockerRunner`, `isolation_evidence` | Li: fresh container per job, no network, read-only root, non-root, 2 CPU / 2 GB / 300 s, only the run folder. |
| Guardrail 3 | Untrusted text is data; paths stay inside run folders | `src/literature/search.py`:92–94<br>`src/contracts/schemas.py`:231–246<br>`src/security/paths.py` (not in this checkout) | `instruction_flags`, `Artifact`, `run_directory` | Paper/memory text only inside <evidence>/<memory> tags and flagged; artifact paths cannot escape. |
| Guardrail 4 | Numbers in the report come from checked outputs | `src/agent/report.py`:115–154<br>`src/agent/graph.py`:446–484 | `check_report`, `build_graph.write_report` | Every claim cites retrieved passages or checked runs; its numbers must appear in what it cites. |
| Adversarial Evals | Prompt-injection attacks (1 of 3 here) | `evals/attacks/attack1/run_attack1.py`:89–171 | `run_once` | Attack 1 (paper passage → secrets): 3/3 refused. Attacks 2–3: Li's branch. |
| Evaluation Harness | Full agent vs. one-pass baseline | `evals/run_eval.py`:71–118<br>`evals/criteria.py`:176–178<br>`src/agent/graph.py`:87 | `run_one`, `run_check`, `ONE_PASS_BASELINE` | 12 tasks; plan-stage results in evals/results/; real-worker evaluation via Li's integration driver. |
| Deployment / Persistence | Local app + Docker worker + SQLite | `src/ui/services.py`:62–86<br>`src/tools/runtime.py`:16–18<br>`src/worker/job_tools.py` (not in this checkout) | `new_study`, `runtime_dir`, `PhysicsJobTools` | Streamlit on a laptop; `CARBONLAB_JOB_MODE=docker` connects Li's worker; data under runtime/ survives restarts. |
<!-- CODE-MAP:END -->

## Attribution

Frameworks and libraries are credited by their imports. Code adapted from external sources carries a
`# Adapted from <URL> — <reason>` comment and is listed in each person's process log. AI assistance on the
agent side is logged in `docs/ai_usage_tian.md`.
