# CarbonLab

A laptop-run research agent for graphene: it reads a small set of papers, plans and runs small LAMMPS calculations (relaxation, energies, forces, 0 K Young's modulus) in a sandboxed worker, checks results against references, corrects failed setups, and remembers experiments across sessions.

CSCI 599 Assignment 4 (Final Capstone). Team: **Tian** (agent side) and **Li** (simulation side).
Working plan: `PLAN_FINAL.md` (kept outside this repository for now).

> **Status on Li’s branch:** Phases 1-5 science tools and the H2 handoff are complete. **88 Li tests**, **205 combined offline tests** and **one separately enabled real Streamlit test** pass. Checked saved-structure reuse, SQLite restart, analysis/report artifacts and real numerical correction were exercised with scripted model/approval decisions. See [Phase 5 evidence and Tian’s next steps](docs/PHASE5_INTEGRATION.md), [Phase 4 elasticity](docs/PHASE4_RESULTS.md) and [Phase 3 formation results](docs/PHASE3_RESULTS.md). Tian’s review, live-model feature demonstrations and full evaluation remain open. Local candidates are not verified defect ground states or experimental predictions. `src/tools/fakes.py` contains example data only.

The selected carbon model is **Lindsay-Broido 2010 optimized Tersoff**, using the pinned carbon entry in [`potentials/BNC.tersoff`](potentials/BNC.tersoff). See [potential provenance and usage](potentials/README.md), [scientific method notes](reference-paper/carbon_method_notes.md), and [Li's properties roadmap](docs/PROPERTIES_ROADMAP.md). Energy/relaxation, formation analysis, stress-relaxed strain series and checked reuse are ready. The isolated integration patch connects Tian’s existing graph, store and UI; MD and optional DV variants 2-3 remain unsupported.

The current [properties implementation plan](docs/PROPERTIES_IMPLEMENTATION_PLAN.md) gives hour estimates, file/task ownership and Dec 6/7 handoffs, with combined testing on Dec 8 and a Dec 9 finish target.

## Layout and owners

| Folder | What lives there | Owner |
|---|---|---|
| `src/contracts/` | Shared formats (`schemas.py`), enforced limits (`limits.py`), valid and invalid examples | Tian maintains; Li reviews scientific fields |
| `src/agent/` | LangGraph workflow: retrieve, plan, approve, run, verify, revise | Tian |
| `src/literature/` | Paper search with source and page citations | Tian |
| `src/memory/` | Database interface (`store.py`) and the SQLite store | Tian |
| `src/ui/` | Streamlit app and approval screen | Tian |
| `src/tools/` | Tool signatures (`interfaces.py`) and fake responses (`fakes.py`) | Shared |
| `src/science/` | Structure building, relaxation, energies, strain-energy modulus | Li |
| `src/worker/` | Sandboxed job runner (Docker) | Li |
| `src/analysis/` | Formation energies, fits, plots | Li |
| `src/security/` | Path checks, limit enforcement in the runner | Li |
| `docker/` | Worker image | Li |
| `reference-paper/` | Paper list, passages and method notes (PDFs stay local) | Tian (papers), Li (method notes) |
| `evals/` | Task set, harness, attack traces | Shared |
| `tests/` | Contract and unit tests | Shared |

Changes to `src/contracts/` go in their own reviewed commit and are applied to both feature branches.

## Setup (local development)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-physics.txt
pytest -q
```

Copy `.env.example` to `.env` for API keys. **This repository is public: never commit `.env` or any key.**

For Li's numerical development reference (not an agent job):

```bash
pip install -r requirements-physics.txt
python -m src.science.pristine_reference --compare-lammps
```

The comparison requires `lmp_serial` or `lmp` on PATH; omit the flag for native ASE alone. JSON, CSV, structures, a plot and LAMMPS logs are saved under ignored `runtime/physics-reference/`.

For the actual restricted worker, follow [Docker setup and the real pilot](docker/README.md). The worker has no host-execution fallback.

## Branches

- `main`: starting skeleton; merged at the end after combined tests
- `feature/agent-workflow`: Tian
- `feature/physics-tools`: Li

## Capability-to-Code Map

Required by HW4, including line numbers. Fill in from the final code before submission.

| Category | Claimed Feature / Guardrail / Eval | Source File(s) & Line Numbers | Key Class / Function | Notes / Scope |
|---|---|---|---|---|
| Advanced Feature 1 | Agentic RAG with iterative retrieval | TODO | TODO | |
| Advanced Feature 2 | Multi-step planning with self-correction | TODO | TODO | |
| Advanced Feature 3 | Long-term memory across sessions | TODO | TODO | |
| Advanced Feature 4 | Human-in-the-loop approval | TODO | TODO | |
| Guardrail 1 | Typed tool inputs and limits | `src/contracts/schemas.py:117`, `src/contracts/limits.py:9` | `SimulationSpec` | Rejects raw commands, oversized jobs, unknown potentials |
| Guardrail 2 | Sandboxed worker | `src/worker/runner.py:68`, `src/worker/entrypoint.py:18` | `DockerRunner.command`, `isolation_evidence` | Real jobs verified; network off, non-root, read-only root, CPU/memory/time bounds |
| Guardrail 3 | Path checks / results only from files | `src/security/paths.py:9`, `src/science/validation.py:55` | `run_directory`, `output_file`, `validate_graphene` | Rejects escapes/symlinks; typed metadata, atom maps and numerical arrays determine validation |
| Scientific tools | Vacancy candidates, relaxation and formation energies | `src/science/structures.py:69`, `src/science/relax.py:63`, `src/analysis/energies.py:100` | `build_graphene_candidate`, `run_graphene`, `analyze_formation_energies` | Six-job real study; reference/hash/boundary checks. Supports agent features; not a separate menu feature |
| Scientific tools | Small-strain Young's modulus | `src/science/strain.py:81`, `src/science/strain_validation.py:68`, `src/analysis/elasticity.py:17` | `run_strain_series`, `validate_strain`, `analyze_elasticity` | Free transverse/shear stress; 2D/3D units; eight accepted series and retained failed/corrected trials |
| Scientific reuse | Saved relaxation checked again before new execution | `src/science/reuse.py:55`, `src/worker/job_tools.py:57` | `prepare_reuse`, `submit_job` | Status, identity, hashes, fresh checks; fixed-name copy into the existing sandbox |
| Integration handoff | Analysis → report/artifacts → durable notebook | `src/worker/agent_tools.py:10`, `integration/tian-phase5.patch` | `analyze_completed` | Tested against Tian `8b00db7` in an isolated copy; pending Tian review/live-model checks |
| Adversarial Evals | 3 prompt-injection tests | `evals/attacks/` | TODO | Traces and mitigations |
| Evaluation Harness | Custom task set, full agent vs. one-pass baseline | `evals/tasks.json`, TODO | TODO | Success rate, reference error, tokens, latency |
| Deployment / Persistence | Local app + Docker worker + SQLite | TODO | TODO | Survives app restart |

## Attribution

Frameworks and libraries are credited by their imports. Code adapted from external sources (e.g. LAMMPS examples) carries a `# Adapted from <URL> — <reason>` comment and is listed in each person's process log.

Li's [individual process-log draft](docs/individual/li/PROCESS_LOG.md) and [working progress record](docs/individual/li/PROGRESS_LOG.md) track completed contributions, AI assistance and verification. Update and personalize the draft before individual submission; Tian submits her own log.
