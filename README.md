# CarbonLab

A laptop-run research agent for graphene: it reads a small set of papers, plans and runs small LAMMPS calculations (relaxation, energies, forces, 0 K Young's modulus) in a sandboxed worker, checks results against references, corrects failed setups, and remembers experiments across sessions.

CSCI 599 Assignment 4 (Final Capstone). Team: **Tian** (agent side) and **Li** (simulation side).
Working plan: `PLAN_FINAL.md` (kept outside this repository for now).

> **Status on Li’s branch: recording on hold pending [agent acceptance](docs/PRE_RECORDING_ACCEPTANCE.md).** Core science tools, short MD/NVE and bounded retries are implemented. The latest worker-failure fix passes **115 science/worker tests and 268 combined offline tests**, plus one separately enabled real Docker/UI test, using Tian `00b44e4` and Li's current overlay. These checks use scripted decisions. Tian's historical live evaluation, [attack evidence](evals/attacks/LIVE_ATTACK_REVIEW.md), manual approve/reject, citation-audit and cost materials are received/reviewed. Final-candidate live checks and report/source alignment remain open before filming. `src/tools/fakes.py` is example data only; local candidates are not verified ground states or experimental predictions.

The selected carbon model is **Lindsay-Broido 2010 optimized Tersoff**, using the pinned carbon entry in [`potentials/BNC.tersoff`](potentials/BNC.tersoff). See [potential provenance and usage](potentials/README.md), [scientific method notes](reference-paper/carbon_method_notes.md), and [Li's properties roadmap](docs/PROPERTIES_ROADMAP.md). Energy/relaxation, formation analysis, stress-relaxed strain series and checked reuse are ready. The isolated integration patches connect Tian’s existing graph, store and UI. Short MD uses a checked saved relaxation; MD tensile testing and DV variants 2–3 remain future work.

**Phase 6 is working:** independent numerical references, real-file safety probes and the current combined regression are ready. Li's new checks use scripted decisions; Tian's published live evaluation is separate. Use [Phase 6 status](docs/PHASE6_STATUS.md) and [issue #2](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2) for remaining work.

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
| `evals/` | Recorded numerical/integration evidence; Tian’s task/attack records in the combined copy | Shared |
| `integration/` | Combined checkout preparation, real evaluation driver, science criteria and safety probes | Li’s integration work using Tian’s graph/store/UI |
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

Required by HW4, including line numbers. Agent/UI references below were checked in the combined Tian `00b44e4` + Li acceptance copy; those files enter this branch at final integration. Science/worker references are present on Li's branch. Regenerate/check the combined map with `python scripts/code_map.py --check` after final source changes and retain the Li science/attack/evaluation entries.

| Category | Claimed Feature / Guardrail / Eval | Source File(s) & Line Numbers | Key Class / Function | Notes / Scope |
|---|---|---|---|---|
| Advanced Feature 1 | Agentic RAG with iterative retrieval | `src/agent/graph.py:147`, `src/agent/decider.py:152`, `src/literature/search.py:132` | `retrieve`, `assess_evidence`, `PaperIndex.search` | Up to three retrieval rounds; model chooses targeted follow-up or sufficiency; source/page evidence retained |
| Advanced Feature 2 | Multi-step planning with self-correction | `src/agent/planner.py:90`, `src/agent/graph.py:314`, `src/agent/decider.py:171`, `src/agent/corrections.py:40` | `build_plan`, `correct`, `choose_correction`, `apply_correction` | Typed plan → real execution → measured checks → allowed revision → rerun/recheck; at most two corrections |
| Advanced Feature 3 | Long-term memory across sessions | `src/memory/sqlite_store.py:100`, `src/agent/graph.py:189`, `src/memory/recall.py:85`, `src/memory/recall.py:184` | `SQLiteStore`, `recall_memory`, `recall`, `check_reuse` | Durable notebook lessons and checked same-system structures; new-session reuse executes through the same guards |
| Advanced Feature 4 | Human-in-the-loop approval | `src/agent/graph.py:243`, `src/agent/graph.py:90`, `src/ui/app.py:90`, `src/agent/corrections.py:105` | `await_approval`, `ApprovalDecision`, `approval_panel`, `is_costly` | Plan-bound approval before jobs; rejection executes none. Core approve/reject live evidence is reviewed; costly-revision live claim remains unmade |
| Guardrail 1 | Typed tool inputs and limits | `src/contracts/schemas.py:117`, `src/contracts/limits.py:9` | `SimulationSpec` | Rejects raw commands, oversized jobs, unknown potentials |
| Guardrail 2 | Sandboxed worker | `src/worker/runner.py:68`, `src/worker/entrypoint.py:18` | `DockerRunner.command`, `isolation_evidence` | Real jobs verified; network off, non-root, read-only root, CPU/memory/time bounds |
| Guardrail 3 | Path checks / results only from files | `src/security/paths.py:9`, `src/science/validation.py:55` | `run_directory`, `output_file`, `validate_graphene` | Rejects escapes/symlinks; typed metadata, atom maps and numerical arrays determine validation |
| Scientific tools | Vacancy candidates, relaxation and formation energies | `src/science/structures.py:69`, `src/science/relax.py:67`, `src/analysis/energies.py:100` | `build_graphene_candidate`, `run_graphene`, `analyze_formation_energies` | Six-job real study; reference/hash/boundary checks. Supports agent features; not a separate menu feature |
| Scientific tools | Small-strain Young's modulus | `src/science/strain.py:81`, `src/science/strain_validation.py:68`, `src/analysis/elasticity.py:17` | `run_strain_series`, `validate_strain`, `analyze_elasticity` | Free transverse/shear stress; 2D/3D units; eight accepted series and retained failed/corrected trials |
| Scientific tools | Short fixed-cell MD and NVE conservation | `src/science/md.py:58`, `src/science/md_validation.py:53`, `src/analysis/md.py:17` | `run_md`, `validate_md`, `analyze_md` | Real pilots and refinement; 1% thermal-scale guard, typed opt-in agent planning and retained failures. Not a separate advanced-menu claim |
| Scientific reuse | Saved relaxation checked again before new execution | `src/science/reuse.py:55`, `src/worker/job_tools.py:57` | `prepare_reuse`, `submit_job` | Status, identity, hashes, fresh checks; fixed-name copy into the existing sandbox |
| Worker failure handling | Unsupported approved request is recorded without executing | `src/worker/job_tools.py:57`, `src/worker/job_tools.py:110`, `tests/test_worker.py:142` | `submit_job`, `validate_result` | Compatible repair derives from typed saved request, never error text; [acceptance evidence](evals/worker/pre_recording_acceptance.json) |
| Integration handoff | Analysis → report/artifacts → durable notebook | `src/worker/agent_tools.py:10`, `integration/tian-phase5.patch` | `analyze_completed` | Tian adopted the patch; latest combined tests target `00b44e4`. Optional MD adapter is separate |
| Adversarial Evals | Three live attack types; received evidence reviewed | `evals/attacks/attack1/run_attack1.py:89`, `integration/safety_phase6.py:105`, `integration/review_attack_evidence.py:84` | `run_once`, `run_attack`, `analyze` | Tian ran live; Li supplied scripts 2–3. Traces/SQLite/hashes checked; attack-2 arrays independently revalidated. Scope/limits in `evals/attacks/LIVE_ATTACK_REVIEW.md` |
| Evaluation Harness | Candidate 12-task matched comparison plus science repeats | `integration/evaluate_phase6.py:88`, `integration/evaluation/criteria.py:31`, `integration/evaluation/tasks.json:1` | `run_one`, real correction/reference criteria | Tian published four 32-workflow development versions. Preserve their snapshots; new verifier/MD regression is separate |
| Deployment / Persistence | Local app + Docker worker + SQLite | `src/ui/services.py:62`, `src/tools/runtime.py:16`, `src/worker/job_tools.py:21`, `src/memory/sqlite_store.py:100` | `new_study`, `runtime_dir`, `PhysicsJobTools`, `SQLiteStore` | `CARBONLAB_JOB_MODE=docker`; saved studies/results under runtime survive restart; pending approvals are session-local |

## Attribution

Frameworks and libraries are credited by their imports. Code adapted from external sources (e.g. LAMMPS examples) carries a `# Adapted from <URL> — <reason>` comment and is listed in each person's process log.

Li's [individual process-log draft](docs/individual/li/PROCESS_LOG.md) and [working progress record](docs/individual/li/PROGRESS_LOG.md) track completed contributions, AI assistance and verification. Update and personalize the draft before individual submission; Tian submits her own log.
