# Evaluation

## What is compared

| System | Retrieval | Model decisions | Self-correction |
|---|---|---|---|
| `full_agent` | up to 3 rounds (agent decides) | refused proposals retried with the reason (plan/report: 3 attempts) | up to 2 corrections |
| `one_pass_baseline` | 1 round | 1 attempt each | none |

Same model, paper index, memory at start (a fresh database per run), limits, guardrails and approval
policy. Set in `src/agent/graph.py` (`FULL_AGENT`, `ONE_PASS_BASELINE`; a config can only lower limits)
and `src/agent/decider.py` (`one_pass_decider`).

## Tasks

`tasks.json` (12 tasks, PLAN_FINAL.md 8). Each task lists `checks` (functions in `criteria.py`); a run
succeeds when all pass. A check can be *pending* (e.g. a hand reference value not frozen yet): pending runs
are reported separately, never as passes. `secondary` checks are reported but do not decide success.

- **stage `plan`** (R1, R2, G1, G2): the run stops at the approval request and the harness rejects, so no
  job runs. These can be scored before the real worker exists.
- **stage `full`** (I1–I3, S1–S3, P1, P2): need the real worker (Li). Memory tasks run `setup` sessions first
  in the same fresh database. S1–S3 tolerances and hand references are Li's (`references.json`, to add).

## Running

```bash
python evals/run_eval.py --tools none --tasks R1,R2,G1,G2 --repeats 3   # plan-stage tasks, reportable
python evals/run_eval.py --tools fake --tasks I2,I3,P2 --systems full_agent   # harness dry run only
python evals/run_eval.py --tools real                                     # after the worker is merged
```

Results: `evals/results/<timestamp>/` with `summary.md`, `summary.json`, `runs.jsonl` and one trace per run.
`--tools fake` writes to `runtime/eval-dryrun/` (gitignored): those numbers come from FAKE jobs and must
never be reported.

Tokens are per measured session (setup sessions are not counted). Latency is wall time of the measured
session including model calls; with real tools it will include job time.
