# Evaluation

## Reviewed report and results

- **[Evaluation report](EVALUATION_REPORT.md):** methods, quantitative metrics, feature activation, three attacks, failures and cost analysis.
- **[Four-feature depth review](FEATURE_DEPTH_REVIEW.md):** per-feature metrics, counts derived from the existing v4 records, gaps and a rehearsal verification checklist. This is an offline review, not new live evaluation.
- **[Cost appendix](results/phase6-live/v4/cost_assumptions.json):** measured v4 usage, separately counted setup sessions and explicit paid-rate/electricity assumptions.
- **[V4 records](results/phase6-live/v4/):** the historical live-model comparison, including source revisions and configuration.
- **[Attack evidence](attacks/README.md):** exact sanitized payloads, actual responses/traces and mitigations for the three attack types.
- **[Post-merge check](../docs/POST_MERGE_CHECK.md):** later startup and complete real-worker workflow with scripted decisions; separate from live-model scores.

The final v4 matched comparison is **11/12 versus 5/12**. Eight additional full-agent repeats bring its all-trial total to **19/20**. Do not compare 19/20 directly against 5/12 as if the task mixes were matched. The report preserves historical failures, the 33/40 fully supported citation audit and the distinction between functional outcomes and feature activation.

## Systems and protocol

| System | Retrieval | Model decisions | Self-correction |
|---|---|---|---|
| `full_agent` | Up to three rounds | Refused proposals may be retried with the recorded reason | Up to two corrections |
| `one_pass_baseline` | One round | One attempt per decision | None |

The real-worker protocol defines 12 tasks. Each system runs one matched first trial per task, then the full agent runs two extra repetitions each for I2 and S1–S3: **32 attempted workflows per development round**. Dedicated memory setup is separate. A common completed seed is closed and cloned for each comparison, and setup usage is counted once. V4 contains no unscored setup failures; the report separately qualifies such historical attempts in v2/v3.

The recorded source/configuration, dates, model, corpus, worker image, scoring criteria and numeric reference tolerances are identified in each version's files. A passing task is not automatically proof that every optional feature activated or every sentence was semantically supported.

## Real-worker driver

Use the [focused acceptance runbook](../docs/LIVE_ACCEPTANCE_RUNBOOK.md) for a small acceptance check, or inspect the full driver before deliberately starting new evaluations:

```bash
python integration/evaluate_phase6.py --help
python integration/live_acceptance.py --help
```

Actual evaluations need a configured provider, prepared paper index, Docker-mounted runtime and the documented worker image. They consume model quota and may launch real calculations. Preserve existing scored runs; do not replace them with development-mode example data.

`evals/run_eval.py` and `evals/tasks.json` retain the earlier harness and plan-stage checks. The later `integration/evaluate_phase6.py` / `integration/evaluation/` packet supplies the recorded real-worker protocol. These versions should not be silently mixed.

## Privacy and interpretation

PDFs, extracted paper text, original private acceptance bundles, SQLite databases, credentials and personal paths remain local. Public artifacts are reviewed reports, aggregate metrics and the already sanitized attack/evaluation exports. Free-endpoint observations and paid/electricity scenarios are labeled separately; an estimate is not a measured infrastructure bill.
