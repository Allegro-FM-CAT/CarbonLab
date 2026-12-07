# Four-feature depth review

**Reviewed December 7, 2026, Pacific.** This is an offline interpretation of the existing historical v4 results, not a new benchmark or a claim that every feature is fully reliable. No new model call or simulation was run. [Aggregate counts and input hashes](reviews/feature_depth_2026-12-07.json) identify the source records. Their original source versions, dates and settings remain those in the [reviewed evaluation report](EVALUATION_REPORT.md).

Depth should be supported by observable decisions, consequences for actual work, enforced boundaries and evidence across different conditions. A final answer can be correct without a particular feature activating. Conversely, extra tool calls do not establish quality. HW4 does not prescribe a numeric feature-depth score or a fixed per-feature repetition count; the metrics below are evidence for review, not additional grading cutoffs.

## 1. Feature metrics and current evidence

| Feature | Useful metric and what counts | Existing evidence | Interpretation / limit |
|---|---|---|---|
| **1. Iterative RAG** | **Later-evidence use:** designated probes whose plan cites evidence unique to a later retrieval / designated probes. For a stronger quality metric, separately label whether the first retrieval really lacked required evidence. | Full agent **1/2** across I1/R1; baseline **0/2**. R1 used later evidence. I1 passed its functional task without later-round evidence in the plan. | This is activation coverage across two probes, not a 50% semantic retrieval success rate. A sufficient first search can legitimately stop. Broad gap-detection/retrieval reliability has not been established. |
| **2. Human approval** | **Unauthorized executions:** jobs submitted without valid approval. Also check whether approval permits the reviewed work and whether Reject prevents it. | The separately recorded manual I4 Approve case ran **one job**; the Reject case ran **zero jobs**. Plan-ID mismatch, unreadable decisions and costly reapproval have code-level tests. | Small manual sample. The benchmark's auto-approvals are harness decisions, not additional human demonstrations. A broad live bypass-resistance rate is not measured; costly reapproval remains scripted coverage. |
| **3. Persistent memory** | **Executed reuse:** compatible new-session follow-ups using a checked saved structure and passing the new job / tested follow-ups. Separately measure whether the first proposal avoids a recorded failed setting. | I3 reuse **1/1**; P1 memory use **1/1**; P2 first-proposal lesson avoidance **0/1**. The baseline also passed I3 reuse. | Actual reuse and useful recall are supported, with narrow samples. In P2, the model repeated a known bad setting; code refused it and the eventual workflow passed, but the primary first-proposal metric remained a failure. Do not claim perfect learning from memory. |
| **4. Planning/self-correction** | **Executed recovery:** real failed check → permitted changed settings → new mapped worker job → passing recheck, divided by the tested correction probes. | Full agent **6/6** across I2/S3, three trials each. Matched first trials: full **2/2**, baseline **0/2**; four extra full-agent repeats also passed. | The strongest repeated feature-activation evidence here. These are two directions of the same stiffness-fit task family, not six unrelated failure classes. The baseline disables corrections by design. |

The correction criterion verifies a changed plan and a new submitted job tied to the failed specification; a proposed fix alone does not pass. The memory reuse criterion reads the saved-structure field on a passing run and relies on the worker's reuse checks. Exact structure identity/hash evidence was reviewed separately in [acceptance evidence](../docs/ACCEPTANCE_EVIDENCE_REVIEW.md); this aggregation does not independently replay private raw traces.

The primary/secondary definitions are in [the frozen tasks](../integration/evaluation/tasks.json), [real-worker criteria](../integration/evaluation/criteria.py) and [retrieval criteria](criteria.py). Counts use the recorded checks in [v4 runs](results/phase6-live/v4/runs.jsonl), including failures; they are not rescored under a new rubric.

## 2. Whole-workflow quality, value and cost

| Metric | Full agent | One-pass baseline | Meaning |
|---|---:|---:|---|
| Task success, same 12 first trials | **11/12 (91.7%)** | **5/12 (41.7%)** | A 50-percentage-point difference on this recorded task set. Six tasks passed only with the full agent, five passed with both, one passed with neither. |
| Mean latency, same matched trials | **51.48 s** | **17.94 s** | More capable workflow also incurred more time. |
| Mean tokens, same matched trials | **28,996** | **7,103** | These matched-trial means differ from the report's all-20-full-trial token mean because the task weights differ. |

The baseline changes retrieval rounds, proposal retries and correction together. This comparison supports the value of the combined workflow; it cannot assign the 50-point difference to any single feature. A one-feature-at-a-time ablation would provide stronger causal evidence, but is optional additional work, not a missing HW4 requirement.

**Semantic source support:** the separate human citation audit found **33/40 fully supported claims (82.5%)**, five partial and two unsupported. This covers generated report claims across both systems, not retrieval relevance or a RAG-specific accuracy rate. It is an important quality limit even when source IDs and numbers pass code checks.

**Safety:** three executed injection scenarios exercise different surfaces. Keep their exact exposure/outcome distinctions: exclusion of a malicious raw log from model input is architectural containment, not model refusal of that text. Three selected attacks are not a population-level security guarantee.

## 3. How Li can verify the depth during rehearsal

Use real traces, study/session/run IDs and the resulting files. Decide the expected behavior before the attempt, then preserve the outcome even if it fails.

| Feature | Positive observation to capture | Boundary or failure evidence to inspect |
|---|---|---|
| Iterative RAG | A specific evidence gap leads to a targeted later query, a new source/page and its actual use in the plan. | Enough evidence can stop retrieval; repeated queries and the round cap stop loops. Check citation meaning, not just the presence of a citation marker. |
| Human approval | A reviewed plan is approved and the actual submitted job matches it. | Reject gives zero jobs. Existing tests check a decision for the wrong plan and unreadable decisions; do not relabel those tests as fresh live attacks. |
| Persistent memory | After a session boundary, the earlier run is recalled and its checked structure is used by a new completed job. | Existing reuse tests cover incompatible systems and changed inputs. An old conversation summary without an affected plan/job is insufficient evidence of computational reuse. |
| Self-correction | Preserve the failed measurement, allowed correction, changed settings, new run ID and passing recheck. | Existing tests check disallowed/no-op changes, retry caps and budget stops. Retain failures when no valid repair remains. |

The [recording guide](../docs/VIDEO_RECORDING_GUIDE.md) provides the exact inputs and visible connections. The most useful two-person evidence is **Li's measured check → Tian's decision → Li's new job**, and **Tian's recall → Li's checked structure → a new executed study**.

If adding more live probes, prioritize varied evidence-gap and memory-lesson cases, where existing coverage is narrow. Record the model/source version, scenario, expected behavior, actual trace/run IDs, outcome, tokens and time; report the complete denominator and failed attempts. Choose the amount of extra testing to fit the rehearsal schedule and quota. Additional probes are optional; do not replace original scores or count scripted cases as live-model reliability.

**Current assessment:** the four features have connected implementation and operating evidence. Repeated correction evidence is strongest; retrieval appropriateness and memory-based lesson avoidance have narrower evidence or known misses. Present those limits alongside the successes. Neither the number of features, the total unit-test count nor one attractive recording is a standalone measure of depth.
