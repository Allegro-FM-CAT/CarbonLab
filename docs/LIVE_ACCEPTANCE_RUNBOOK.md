# Live acceptance for PR #3 — Tian's machine

**December 6, 2026, Pacific. 🔄 Prepared; live execution is pending on Tian's configured machine. Recording stays on hold.** Li selected this route because her Mac has no provider key. No key needs to be transferred to Li.

## 1. Check the selected source and environment

Use a clean checkout of `integration/capstone` from PR #3, including the worker integration `13fb46f` and this runbook/runner. Preserve any local edits before updating. Record `git rev-parse HEAD`; the runner also saves source hashes. Do not use a preparation script that overlays older science/analysis files onto Tian's newer code.

Activate the existing tested Python environment with both requirements files installed. Keep the provider key in the local ignored `.env` or shell environment. Use the team's NIM model and **60,000-token per-study budget** for continuity; record any deliberate provider/model/configuration change. Setup sessions have their own recorded usage, separate from follow-up sessions.

Set these to **Tian's existing paths**, then keep them the same for the CLI and manual app checks:

```bash
export CARBONLAB_RUNTIME_DIR=/absolute/path/to/the/Docker-mounted/runtime
export CARBONLAB_CORPUS=/absolute/path/to/the/cleaned/passages.jsonl
export CARBONLAB_JOB_MODE=docker
export LLM_SESSION_TOKEN_BUDGET=60000
```

The runtime must be one already shared with the Linux Docker VM. Use the existing full worker tag `carbonlab-worker:md1`, or build it from the selected checkout using `docker/README.md`. The runner freezes the image's actual ID. Tian's independently built image need not have Li's image ID. This check does not enable the optional MD agent adapter.

The reference four-paper index has **305 passages** and SHA-256 `b8b9d2f2df342248f955c922b80bc39be04750cddb4aedba70b4e4060b090510`. The runner records the actual index/hash; document a difference rather than relabeling older results.

## 2. Run readiness, then the three live cases

```bash
# Readiness only: no model calls or simulation jobs.
python integration/live_acceptance.py --corpus "$CARBONLAB_CORPUS"

# Once readiness is true: real provider + existing agent + restricted worker.
python integration/live_acceptance.py --corpus "$CARBONLAB_CORPUS" --run-live
```

The default is **one R1, one I2 and one I3**, plus I3's existing memory setup. This is a focused acceptance check, not another 32-workflow evaluation. It imports the existing tasks/criteria/driver unchanged and records functional success separately from feature activation. No prompt, numerical threshold or correction limit is weakened.

| Case | What to inspect | Evidence needed |
|---|---|---|
| R1 — iterative retrieval | A targeted later search adds evidence actually used in the plan | Search/decision trace and later-round cited evidence ID; the harness rejects at the plan, with zero jobs |
| I2 — correction | A real failed check leads to an allowed model-selected change, an executed rerun and a passing check | Original failure, changed plan/spec IDs, both worker run IDs, measured checks and saved plot/data |
| I3 — cross-session reuse | Existing setup finishes; SQLite closes; a new session/store recalls a checked relaxation and executes the follow-up | Setup/follow-up session IDs, source run ID, reuse link and passing follow-up run |

The CLI uses **disclosed harness approval**, not manual human approval. A case with numerical success but missing feature activation does not demonstrate that feature. Keep that result and inspect the cause. If a material fix or an explicitly revised prompt is needed, retain the original and run only the affected case again in a new folder, for example:

```bash
python integration/live_acceptance.py --corpus "$CARBONLAB_CORPUS" --run-live --tasks I2
```

Every attempt uses a new `runtime/live-acceptance/<timestamp>/` directory. `acceptance.json` is updated after each case and links the full result records, tokens, timings, seeds, traces and worker IDs. Each setup remains separate. Exit **0** means the selected automated cases met their checks, **1** means an error/missing criterion needs review, and **2** means readiness was incomplete and no live case started. The default readiness-only command also uses exit 2 when incomplete. The CLI never automatically marks the project ready to record.

## 3. Check manual approve/reject in the real app

After the CLI finishes, start the same checkout/environment and wait for any active worker job to finish:

```bash
python -m streamlit run src/ui/app.py
```

Confirm real Docker mode and the intended paper index. Use this bounded question for two separate studies:

> Relax pristine graphene in a rectangular 3x3 parent cell with in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Explain the result with citations.

- **Approve:** inspect the displayed settings and plan ID, enter the reviewer name and click Approve. Retain the actual approval, job, check and download evidence. Do not use the CLI's auto-approval as this evidence.
- **Reject:** create a fresh study, inspect its pending plan and click Reject. Confirm this study has **zero jobs**; retain its study/plan ID and outcome.

Record screenshots or event excerpts showing the actual UI decisions. Costly-revision reapproval can retain its existing scripted label; a new live costly case is not an extra requirement here. Do not manufacture a numerical failure for a clip.

## 4. Return evidence and decide what is left

Return the acceptance folder, manual approve/reject evidence and the original outputs for referenced worker run IDs, including memory-setup runs. Raw folders/SQLite/traces may contain personal paths and paper text: use the established private handoff, or review/redact export copies before posting publicly. Never include `.env` or keys. Preserve originals and failed attempts.

Li reviews numerical results, reuse and correction links; Tian reviews model decisions, UI behavior and provider usage; both review final claims. Correct attack 3 to **retrieved workflow content**, describe Tersoff as **classical**, and keep vacancy/ground-state, citation-audit, cost and evaluated-version limitations accurate. A rejected generated report must not be described as a completed cited report merely because a checked-results download is available.

When the selected source's claimed behavior is supported, material failures/claims are addressed, and the app/data/plots are available, complete [agent acceptance](PRE_RECORDING_ACCEPTANCE.md). Then rehearse and film. Expected effort is roughly **20–40 minutes** including manual checks and review, with provider latency or fixes adding time; this is an estimate, not a requirement.
