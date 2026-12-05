# CarbonLab

A laptop-run research agent for graphene: it reads a small set of papers, plans and runs small LAMMPS calculations (relaxation, energies, forces, 0 K Young's modulus) in a sandboxed worker, checks results against references, corrects failed setups, and remembers experiments across sessions.

CSCI 599 Assignment 4 (Final Capstone). Team: **Tian** (agent side) and **Li** (simulation side).
Working plan: `PLAN_FINAL.md` (kept outside this repository for now).

> **Status on Li's branch:** Phases 1-2 are complete. The restricted Docker worker ran a real 32-atom pristine relaxation with all seven checks passing; 42 automated tests pass after syncing the shared `memory` provenance label. Li's Mac uses Docker Engine through Colima; macOS protections remain enabled. See the [H1 handoff and measured results](docs/PHASE2_HANDOFF.md) and [review of Tian's issue #1 fixes](docs/ISSUE1_REVIEW.md). Tian's agent/UI work is on `feature/agent-workflow`. Anything under `src/tools/fakes.py` is example data, never results.

The selected carbon model is **Lindsay-Broido 2010 optimized Tersoff**, using the pinned carbon entry in [`potentials/BNC.tersoff`](potentials/BNC.tersoff). See [potential provenance and usage](potentials/README.md), [scientific method notes](reference-paper/carbon_method_notes.md), and [Li's step-by-step properties roadmap](docs/PROPERTIES_ROADMAP.md). Pristine energy/relaxation tools are ready for Tian to connect. Defects, elasticity and the combined agent workflow come next.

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

## Setup (skeleton stage)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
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
| Guardrail 1 | Typed tool inputs and limits | `src/contracts/schemas.py`, `src/contracts/limits.py` (TODO lines) | `SimulationSpec` | Rejects raw commands, oversized jobs, unknown potentials |
| Guardrail 2 | Sandboxed worker | `src/worker/runner.py:68`, `src/worker/entrypoint.py:17` | `DockerRunner.command`, `isolation_evidence` | Real pristine pilot verified; network off, non-root, read-only root, CPU/memory/time bounds |
| Guardrail 3 | Path checks / results only from files | `src/security/paths.py:9`, `src/science/validation.py:46` | `run_directory`, `output_file`, `validate_pristine` | Rejects escapes/symlinks; typed metadata and numerical arrays determine validation |
| Adversarial Evals | 3 prompt-injection tests | `evals/attacks/` | TODO | Traces and mitigations |
| Evaluation Harness | Custom task set, full agent vs. one-pass baseline | `evals/tasks.json`, TODO | TODO | Success rate, reference error, tokens, latency |
| Deployment / Persistence | Local app + Docker worker + SQLite | TODO | TODO | Survives app restart |

## Attribution

Frameworks and libraries are credited by their imports. Code adapted from external sources (e.g. LAMMPS examples) carries a `# Adapted from <URL> — <reason>` comment and is listed in each person's process log.

Li's [individual process-log draft](docs/individual/li/PROCESS_LOG.md) and [working progress record](docs/individual/li/PROGRESS_LOG.md) track completed contributions, AI assistance and verification. Update and personalize the draft before individual submission; Tian submits her own log.
