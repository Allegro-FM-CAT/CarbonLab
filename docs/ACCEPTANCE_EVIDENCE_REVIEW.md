# Acceptance evidence review — public summary

**December 6, 2026, Pacific.** Tian executed the live acceptance studies. Codex reviewed the original evidence locally under Li's instruction. This is an assisted review record, not either student's personal sign-off.

**Outcome:** the numerical and workflow evidence supports the focused acceptance cases and the affected F1/F2 rerun. The team may proceed with code integration. Apply the [reviewed wording](DEMO_REVIEWED_CLAIMS.md) to the slides, final report and narration before recording; those final artifacts remain separate deliverables.

## Verified behavior

| Check | Review result |
|---|---|
| Iterative retrieval, R1 | The plan uses evidence obtained after the first search; the evaluation harness rejects the plan and creates zero jobs, as intended |
| Executed correction, I2 | An actual ±5% strain calculation fails the cubic-term check, then an allowed ±1% revision executes and passes at 354.893 N/m |
| Durable reuse, I3 | A new session recalls an earlier checked relaxation and uses its byte-identical saved structure for an executed zigzag calculation, passing at 354.805 N/m |
| Explicit settings and notebook, F1 | The affected rerun preserves the prior notebook context and honors CG, 500 iterations and 0.001 eV/Å |
| Scientific notation, F2 | The original problematic forms now parse correctly; the affected rerun's generated report is accepted on its first submission |
| Approval and downloads | Approval precedes execution. Earlier manual Reject creates no jobs and an earlier browser download matches the checked artifact; those captures keep their earlier source label |

Independent checking reproduced four strain fits and the saved validation outcomes. Native ASE calculations agreed with worker outputs across 42 saved configurations within the documented comparison tolerances. This establishes same-potential implementation consistency, not universal physical or experimental accuracy. File inventories, checksums and included database integrity were checked privately; raw material is not distributed with this summary.

## Scientific wording corrections

1. **I2:** the ±5% calculation really ran and failed. Only the subsequent ±1% run supplies the accepted property. Preserve the failed attempt when explaining self-correction.
2. **I3:** Lee's quoted 1.0 ± 0.1 TPa refers to monolayer graphene using 0.335 nm effective thickness. The definite error is calling that value bulk graphite. The model's 1.059 TPa is above the central value 1.0 and within the quoted interval. The ordering itself is mathematically correct; no significant experimental disagreement is established by it.
3. **Relaxation:** omit the unrelated original-parameter phonon claim. The selected model is optimized Lindsay–Broido Tersoff, and the relaxation did not compute phonons. Tian's [reviewed relaxation excerpt](DEMO_RELAXATION_REPORT.md) already removes the claim; the original generated report retains it for honest failure analysis.

[Second-check clarification](ACCEPTANCE_RECHECK.md) explains the distinctions. Reviewed text is editorially corrected material, not an unedited autonomous report. Numerical checking does not guarantee semantic citation accuracy. Keep the historical 33/40 fully supported citation-audit result and its partial/unsupported findings unchanged.

## Tested versions and limits

- Earlier focused cases and manual Reject/download use `a19dd2a`. The affected fixed rerun used three application edits later published in `b58cc3e`; their source hashes match that published revision.
- Exact `b58cc3e` passed **290 combined tests, one opt-in Docker/UI skip**. The **38 focused tests** rerun during the second check are a subset, not an additional independent test count.
- No separate fixed-source Reject or browser download was captured. Full rejected report drafts/provider transcripts were not saved, and one earlier successful manual run lacks an isolated database backup. Its supplied numerical files, trace and matching download remain valid evidence. These are capture limits, not unreported numerical failures.
- No new provider call or worker job was used for this evidence review. A later post-merge check will be recorded separately, including whether model decisions are scripted.

## Remaining delivery work

Tian updates the slides/final report; Li uses the same reviewed narration and records after rehearsal. Each person checks their own process log and contribution/AI-use attribution. Complete final source/startup checks, media review and submission. Issue #2's [review update](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2#issuecomment-7471859653) requests the artifact corrections.

The original evidence, full traces, databases, reports, paper passages and local paths stay in private storage. Only reviewed findings and short corrected wording are published here.
