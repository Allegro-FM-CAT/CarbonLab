# Final submission checklist

Updated December 7, 2026, Pacific. This is the current delivery status; earlier dated implementation and rehearsal notes remain historical records.

**Submission arrangement:** Li and Tian will submit separately using identical copies of the four shared deliverables. Each person will finish and attach their own process log. The local `CarbonLab_Shared_Submission` folder groups only the four shared deliverable types and a file guide; it does not supply a final personal log for either member.

## Four shared deliverables

| Deliverable | Status | What to submit |
|---|---|---|
| Source repository or ZIP | Ready | [GitHub repository](https://github.com/Allegro-FM-CAT/CarbonLab) or the matching `CarbonLab_Source_Submission.zip`. [README](../README.md) covers setup, deployment and the Capability-to-Code Map. The local submission manifest records the exact commit and ZIP hash. |
| Demo video | Recorded and reviewed | `CarbonLab-agent-video.mp4`, 1920×1080, silent, 10:27.8. Li reports the professor permits more than ten minutes. Keep this accepted take; no retake or trimming is assigned. |
| Technical presentation | Reviewed | **`CarbonLab Capstone Presentation Reviewed.pptx`**, 14 slides, from the reviewed deliverables package. Use this version rather than the older handoff deck. Keep slide 3's architecture rationale in the speaker notes if changing format. |
| Evaluation report | Ready | [EVALUATION_REPORT.md](../evals/EVALUATION_REPORT.md) plus its linked [cost appendix](../evals/results/phase6-live/v4/cost_assumptions.json) and sanitized evidence. A Markdown report is an allowed format. Repository-relative supporting links should remain accessible. |

The recorded app shows iterative retrieval followed by rejection with no jobs, approval and an executed failed-check/correction/passed-recheck cycle, persistent memory with a completed new-session reuse calculation, and a final rejected plan with zero jobs. The memory calculation used a compatible earlier checked structure, not this take's newest setup structure; its original source identity is preserved. The four claimed features and an implemented approval guardrail are visible. Detailed metrics, attacks, costs, limitations and contribution credit remain in the separate report/presentation; extra slide footage, narration or captions are not assigned.

## Individual work still to finish

- [ ] **Li:** personally update and finalize the separate 200–300-word [PROCESS_LOG.md](individual/li/PROCESS_LOG.md). It is currently a December 5 draft with historical counts and unfinished personal verification/learning. Use the [progress record](individual/li/PROGRESS_LOG.md) for facts, then confirm what you reviewed and learned yourself.
- [ ] **Tian:** provide and submit her own 200–300-word `PROCESS_LOG.md`. The shared checkout has her longer [AI-usage notes](ai_usage_tian.md); a final short personal log was not found here. An existing private final copy can be used.
- [ ] **Each person:** confirm their own contribution, understanding and external-code attribution. Keep the required AI-use and AI-generated-code disclosures. Do not sign off on the other person's behalf.

These logs are individual submissions. The assignment deducts ten percentage points from the student missing their log. No additional feature implementation or video recording is identified as necessary by this review.

## Final checks when submitting

- [ ] Confirm the exact Brightspace deadline/time and required upload fields.
- [ ] Each person submits the same four shared deliverables and their own process log as instructed. Do not use a draft development log from the source repository as a finalized personal submission.
- [ ] Confirm the grader can open the repository or ZIP, video, correct presentation, report and supporting evidence. A repository link replaces the source ZIP only; it does not replace the other deliverables.
- [ ] Record the submitted commit/file versions. Keep private API keys, full original evidence bundles, local databases, paper PDFs and temporary runtime files outside the source submission.

## Final source checks

- **292 passed, 1 skipped** in the combined offline suite. The skip is the separately enabled real Docker/UI integration test; prior real-worker/video evidence remains separately labeled. This audit did not run another live-model call or simulation.
- Installed dependencies pass `pip check`; the README code map is current. Declared host dependencies are pinned to the installed versions used in this check.
- Tool schemas are unchanged. Calculation logic, validation thresholds and workflow limits are unchanged. Source comments and test reviewer labels were cleaned; legitimate team credit, licenses, paper citations and required AI-use disclosures remain.
- Personal host prefixes were redacted in five published development-summary JSON files. [The redaction manifest](../evals/worker/PRIVACY_NOTES.md) preserves before/after hashes; numerical values, decisions and run/artifact identities are unchanged. Original copies remain private.

This checklist records available evidence and delivery status. Personal sign-offs and actual uploads remain for the team to complete.
