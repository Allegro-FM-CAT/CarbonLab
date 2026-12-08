# CarbonLab - HW4 team cross-check

**Updated December 7, 2026, Pacific. Current status: implementation, evidence review, final video and source checks complete. Individual process logs and actual submission/access checks remain. Personal review columns are unchanged.**

This is a standalone checklist to share with Tian. It covers HW4 requirements, grading and Papa's rules. The current assessments include Tian’s private original acceptance package and Codex-assisted scientific review under Li’s instruction. See the [evidence review](ACCEPTANCE_EVIDENCE_REVIEW.md) and [reviewed claims](DEMO_REVIEWED_CLAIMS.md). The reviewed report/cost appendix and 14-slide presentation are ready; the video is now reviewed; personal logs and submission checks remain unfinished. See the [final submission checklist](SUBMISSION_CHECKLIST.md). Personal review columns remain yours to fill.

**How to use:** each person fills their own review column. Use **✅ checked**, **🔄 reviewing / action open**, **⬜ to check**, or **❓ evidence needed**. Record findings in Section 4 using the item number. The blank personal-review columns do not mean implementation is missing, and neither person's review has been completed on their behalf. These columns are a team coordination aid, not extra course requirements.

The **current status** column describes the work: ✅ supported by available evidence, 🔄 unfinished or needing a correction, ⬜ not completed, ❓ unverified. Prior live evidence and unit tests remain distinct from acceptance of the selected final app.

## 0. Reading order for Li's manual review

Read the original HW4 description alongside this checklist. Page numbers below are the printed PDF pages. The assignment is the authority; this checklist does not add requirements.

| Read | Manually check | Checklist IDs |
|---|---|---|
| Sections 1–2, pages 1–2 | Original app, complexity floor, two-person scope and the exact definitions of the claimed features | 01–08 |
| Section 3, pages 2–4 | Appropriate provider/framework and one legitimate evaluation path; NIM and a custom harness are allowed | 09, 14–17 |
| Section 4, pages 4–6 | Why local Streamlit + hosted inference + Docker worker + durable SQLite fits this application | 07, 10, 18–19 |
| Section 5, pages 6–7 | Enforceable sandbox/permission boundaries, three actually executed injections, real outcomes and failure mitigations | 11–17 |
| Section 6, pages 7–9 | Four shared deliverables; README code map; exact video, slide, report and individual-log requirements | 18–25 |
| Section 7, pages 9–10 | Each person's own contribution, AI disclosure, understanding and external-code attribution; no cross-team sharing | 03, 23–26 |
| Section 8, pages 10–13 | All five rubric criteria and the evidence supporting each claim | All |

**Current review limit:** no missing core implementation requirement was identified in this assisted review. That is not a grade guarantee or a completed submission. The final MP4 has been reviewed; Li reports the professor permits its 10:27.8 duration. Neither student's personal sign-off is inferred, and the exact Brightspace cutoff is still to be checked.

## 1. Requirement-by-requirement cross-check

| ID | Requirement / evidence to check | Current status | Lead | Li review | Tian review |
|---|---|---|---|---|---|
| 01 | Original application built from scratch; not a continuation of the HW3 personal assistant | ✅ New graphene research/simulation application supported | Both | ⬜ | ⬜ |
| 02 | Complexity at least equal to HW3; connected workflow rather than feature labels | ✅ Research, execution, verification, revision, analysis and reuse implemented | Both | ⬜ | ⬜ |
| 03 | At most two team members; scope appropriate to two people; explain individual contributions and subsystem integration | ✅ Scope supported; the guide shows connected correction/reuse behavior; individual logs document each contribution without requiring a video roll call | Both | ⬜ | ⬜ |
| 04 | At least three advanced menu features work end-to-end; video shows every claimed feature | ✅ Four features have operating evidence; ⬜ final MP4 must show all four | Both | ⬜ | ⬜ |
| 05 | Iterative RAG: model assesses evidence, chooses a follow-up search and uses verified source/page citations | ✅ R1 uses later-round evidence; source/version and zero-job harness rejection recorded | Tian; Li reviews evidence | ⬜ | ⬜ |
| 06 | Planning/self-correction: measured failure, model-selected permitted revision, executed rerun and recheck | ✅ I2 actually executes ±5% failure → ±1% correction → passing recheck; reviewed final wording is corrected | Tian runs; Li reviews numbers | ⬜ | ⬜ |
| 07 | Durable memory survives a session/restart boundary and affects a new study | ✅ I3 seed/session boundary, exact saved structure and executed follow-up verified | Tian runs; Li reviews reuse | ⬜ | ⬜ |
| 08 | Reachable human approval before execution; plan-bound approval runs a job, rejection runs none | ✅ Fixed approved job and earlier zero-job manual Reject reviewed; source labels/capture limits retained | Tian | ⬜ | ⬜ |
| 09 | Model/framework choices fit the app and course; document actual model/settings | ✅ One hosted NIM model with local app/simulation tools is documented and allowed. No hybrid inference routing is claimed. Li's Dec 7 tool-call check remains distinct from the earlier full live evaluation | Tian; Li handles local rehearsal | ⬜ | ⬜ |
| 10 | Deployment is appropriate; alternative local topology is technically justified in README AND presentation | ✅ README and slide 3 notes contain the rationale; retain it when exporting the separate slides. The app-only video supplies operating evidence through real jobs and cross-session reuse | Both | ⬜ | ⬜ |
| 11 | Enforceable input/resource/permission/output boundaries and sandboxed execution | ✅ Implemented; source/report retain sandbox evidence. The selected app-only video shows approval rejection in Clip 5; no terminal metadata tour is required | Li; Tian reviews UI/model boundary | ⬜ | ⬜ |
| 12 | At least three real prompt-injection attack types against the operating system, not simulated attack outcomes | ✅ Three types have reviewed live evidence | Both | ⬜ | ⬜ |
| 13 | Final report gives each attack's exact text, injection location, actual trace/outcome and mitigation or justified deferral | ✅ Report links all three sanitized attack records, exact payloads/traces and mitigations; Attack 3 label corrected | Tian; Li cross-checks | ⬜ | ⬜ |
| 14 | Custom evaluation or allowed benchmark/platform: defined tasks, criteria and measured quantitative results | ✅ Defined tasks, primary/secondary criteria, measured results and reviewed report are available | Tian; Li checks science criteria | ⬜ | ⬜ |
| 15 | Metrics include sample size/date and fair interpretation; keep matched trials and extra repeats distinct | ✅ Matched trials, extra repeats, dates and historical unscored setup attempts are distinguished | Tian | ⬜ | ⬜ |
| 16 | Significant failures name trigger, outcome, mitigation or reason for deferral | ✅ Failures retained; original report wording/capture limits added in the acceptance review | Both | ⬜ | ⬜ |
| 17 | Report measured tokens/session and deployment cost/week; disclose reasonable estimates and assumptions | ✅ Reviewed report/cost appendix give token means, separate setup usage and explicit paid/electricity scenarios | Tian; Li checks compute assumptions | ⬜ | ⬜ |
| 18 | Complete source and README explain setup, running and deployment; instructions match implemented behavior | ✅ Method notes corrected; both branches merged and startup/complete workflow checked | Both; Li handles method notes | ⬜ | ⬜ |
| 19 | README Capability-to-Code Map covers features, guards, evaluation and deployment/persistence, with source locations/line numbers/functions | ✅ Source map checked on merged main; recheck after future source edits | Both | ⬜ | ⬜ |
| 20 | One 5-10 minute MP4 or accessible hosted video: actual end-to-end app, all four claimed features and one real guardrail | ✅ Final silent 10:27.8 video reviewed: all four features, completed jobs and rejection/zero-job guardrail visible. Li reports professor permission to exceed ten minutes. D uses an older compatible checked source; identities preserved. | Li; Tian checks technical accuracy | ⬜ | ⬜ |
| 21 | One 10+ slide technical presentation covers architecture/design, capabilities/limits, safety, evaluation and future improvements | ✅ Received 14-slide deck reviewed/rendered; five topics covered. Final shared submission/access remains | Tian; Li checks science | ⬜ | ⬜ |
| 22 | One final PDF/Markdown evaluation report includes metrics, three attacks, failures/mitigations and cost | ✅ Reviewed Markdown report and cost appendix published; quantitative/reference checks pass | Tian; joint review | ⬜ | ⬜ |
| 23 | Each member submits a separate 200-300 word PROCESS_LOG.md with contribution, AI use, attribution, verification and learning | 🔄 Li's 253-word narrative is still a Dec 5 draft with old counts and pending personal review/learning; Tian's separate short log unverified here | Each person | ⬜ | ⬜ |
| 24 | AI assistance is disclosed and personally understood; externally copied/adapted code is credited in comments AND personal log | 🔄 AI disclosure and potential provenance exist. Each person confirms understanding and whether any external code was adapted; import statements suffice for ordinary library use | Each person | ⬜ | ⬜ |
| 25 | Submit four shared deliverables plus each person's own log through Brightspace; confirm exact cutoff and accessible files | ⬜ Final submission check | Both; each submits own log | ⬜ | ⬜ |
| 26 | No cross-team code sharing beyond framework boilerplate; sharing within this two-person team is allowed | ❓ Each person confirms own provenance/accountability; no cross-team sharing reported | Each person | ⬜ | ⬜ |

## 2. Concrete corrections and tasks

These current statuses include the private evidence review. Final draft corrections are still open unless the corrected artifact has actually been checked.

| Task | Action | Lead | Status / evidence to add |
|---|---|---|---|
| A1 | Run/review current live retrieval, correction and cross-session reuse checks; preserve actual traces, run IDs, setup usage and failed attempts | Tian runs; Li reviews | ✅ Original package reviewed: hashes, raw arrays, correction, reuse, setup and failed attempts; capture limits recorded |
| A2 | Check current real-mode UI: manual Approve leads to actual job/check/download; fresh Reject leads to zero jobs | Tian | ✅ Fixed approval/run/report reviewed; earlier Reject and byte-matching download retain their source labels; no separate fixed-source capture claimed |
| A3 | Correct attack 3 in report, safety summary and slide 8: **retrieved workflow content**, not notebook memory | Tian; Li checks | ✅ Corrected in received slide 8, report and script; original evidence preserved |
| A4 | Explain WHY the topology suits bounded CPU simulations, hosted inference, execution isolation and durable experiment storage | Both | ✅ README and separate presentation supply rationale; selected video shows real execution and reuse without slide footage or captions. Retain slide 3's rationale in the submitted deck; no PPTX edit is claimed |
| A5 | Lead with the matched **11/12 vs 5/12** comparison; label **19/20** as including extra full-agent repeats; keep development versions separate | Tian | ✅ Reviewed slides/report distinguish 11/12 vs 5/12 from 19/20 including extra repeats |
| A6 | Preserve the **33/40 fully supported** citation-audit outcome and significant failures; review material claims in the submitted artifacts | Both | ✅ Reviewed final wording and retained the historical 33/40 result and limitations in the report/slides; repeating them in video is optional |
| A7 | Keep classical Tersoff, local defect candidates, thickness convention and physical-accuracy limitations accurate; distinguish checked-results downloads from completed generated reports | Both | ✅ Received revised wording checked; Li uses the same accurate scope/units in actual footage |
| A8 | Replace obsolete method/provenance wording such as runtime potential loading/checking being "not implemented yet" | Li | ✅ Runtime-loading and completed reference-check wording updated in potential/method notes |
| A9 | Finish the final report with exact attack payload/trace references, measured metrics and clearly labeled cost estimates | Tian; joint review | ✅ Reviewed report and cost appendix published; evidence links and math checked |
| A10 | Personally finalize Li's own 200-300 word log; update contribution/verification/learning without inventing personal work | Li | 🔄 253-word draft exists; replace stale pending work/test-count wording with accurately dated history and actual personal verification/learning, then recount |
| A11 | Supply/confirm Tian's own 200-300 word log; long development notes do not replace it | Tian | ❓ Not confirmed in shared files |
| A12 | After agent acceptance, record the actual 5-10 minute demo and review the completed file | Li; joint review | ⬜ A–E rehearsal reviewed; use the silent, app-only five-segment guide (~7:05), with readable native trace/IDs, all four features and E's zero-job rejection; no slides, audio or added captions |
| A13 | Check final source instructions/map, slide/report evidence references, media accessibility, submission cutoff and both personal logs | Both | ✅ Merge/startup/workflow done; 🔄 final media/report/log/submission checks open |

## 3. Papa's rules and grading

**Depth over breadth:** show how evidence changes a plan, approval controls the actual job, measured validation constrains revisions, and checked results feed a later study. Three deep features beat seven shallow ones. Four disconnected screenshots do not explain the same integration.

The four claims, in the agreed recording/README numbering, are **1. iterative RAG; 2. human approval; 3. cross-session persistent memory; 4. planning/self-correction**. The code-map generator uses the same order. The local deployment uses a single hosted NIM LLM across multiple calls; local numerical computation is not local LLM inference. Section 3, page 3 permits this setup. The recording guide links each feature to connected implementation and recorded evaluation evidence, including repeated historical correction trials; no new feature or live run is claimed by this wording update.

**Safety is built evidence:** use enforceable boundaries and real attack traces, outcomes and mitigations. Attack 2 demonstrates that malicious raw log text was excluded from model input; it is not evidence of the model refusing unseen text. Keep test limits honest.

| Rubric criterion | Weight | Current evidence and remaining check |
|---|---:|---|
| Technical Implementation | 40% | Four connected features have operating evidence. Final video must visibly trigger every claimed feature. |
| Originality and Design | 20% | New scientific workflow integrates citations, typed plans, approval, measured validation/correction, plots and checked cross-session reuse. Shared contracts/store and joint evaluation support two-person depth. Each person confirms originality/provenance. |
| Evaluation and Results | 15% | Reviewed quantitative report, matched baseline, sample sizes/dates, tokens/cost, failures and three attack scenarios are available. Retain historical versions and honest limits. |
| Presentation Clarity and Demo | 15% | Reviewed 14-slide deck covers five topics; actual 5–10-minute MP4 remains. Li's selected silent, app-only format uses readable questions, native labels, trace rows, IDs and plots to communicate the actual behavior. |
| Safety, Ethics or Alignment | 10% | Enforced worker/tool/approval/path/output boundaries and real attack evidence exist. Show one real guardrail engaging in the video. |

Important consequences in the assignment:

- HW3 personal-assistant continuation: Originality and Design capped at **10/20**.
- Fewer than three real injection attacks with traces and mitigations: Evaluation and Results capped at **7.5/15**.
- Presentation minimum requires **10+ slides and all five topics**; the listed presentation hard cap is **7.5/15** when that minimum is not met.
- Missing individual process log: **10 percentage points deducted from that student's capstone score**.
- Prompt-only instructions do not qualify as enforceable guardrails. No additional numerical safety cap is invented here.
- Two-person scope is assessed mainly under Originality and Design; it does not raise the three-feature minimum.

Extra menu features, a public application endpoint, a particular MCP count, hybrid inference, A2A, a named public benchmark, more MD properties, a new live costly-revision example, and perfect task/citation scores are not additional requirements for our chosen scope. Keep costly-revision evidence labeled scripted unless actually demonstrated live.

Slides, voice/audio and added captions are not specified video requirements. Li selected a silent, app-only recording using readable native controls and traces. No separate architecture slide tour, sandbox terminal view or evaluation closing is needed in that format. The operating workflow, all four claimed features and one guardrail must remain visible; the separate report/presentation still carry their required content.

## 4. Findings from each reviewer

Add one entry per issue or confirmation. Use a shareable evidence filename, slide/report location or study/run ID. Avoid keys, private absolute paths and unnecessary paper text.

| Item/task ID | Reviewer | Date | Finding or confirmation | Evidence / location | Action owner | Status |
|---|---|---|---|---|---|---|
| 05–08, A1/A2/A6–A8 | Codex under Li instruction | Dec 6 | Original numerical/workflow evidence reviewed; corrected narration prepared; capture limits retained | ACCEPTANCE_EVIDENCE_REVIEW.md; DEMO_REVIEWED_CLAIMS.md | Both use corrections in final artifacts | ✅ Assisted review; personal sign-off blank |
| 01–26, A4/A10/A12/A13 | Codex under Li instruction | Dec 7 | Re-read all 13 HW4 pages, code map, reviewed deck/report and current submission gaps. Code map check passes; 14-slide content and report/cost references rechecked. Voice is optional; logs/video/submission remain open | README.md; VIDEO_RECORDING_GUIDE.md; reviewed deck; EVALUATION_REPORT.md | Li and Tian perform their own review | ✅ Assisted audit; personal sign-off blank |
| | Li | | | | | ⬜ |
| | Tian | | | | | ⬜ |

If newer evidence resolves an item, record it here and update the current status. Keep failed attempts as history. If an item is only unverified, request the evidence rather than label the feature missing.

## 5. Before filming versus final submission

**Agent acceptance before filming** - complete the relevant checks and address material problems; final submission artifacts need not all be finished before recording can begin:

- [x] Actual retrieval/evidence use, executed correction and cross-session reuse are supported; versions recorded.
- [x] Actual approval/rejection and the execution boundary are checked, with earlier/fixed source labels.
- [x] Observed F1/F2 fixed and affected live rerun reviewed; original failures retained.
- [x] Received slide/report/script corrections reviewed; original reports remain unchanged.
- [x] Merged-source startup and complete real-worker workflow pass; checked results/plots/downloads available.
- [x] Review the actual app-only recording and final artifacts against saved traces; preserve accepted/rejected reports and actual source identities.
- [x] Selected source, evidence versions and capture/report limitations are recorded.

Evidence review is complete. Read/use the prepared corrected claims and rehearse the recording environment; final submission artifacts need not be finished before filming. This is assisted review, not an automatic personal student sign-off.

**Local rehearsal readiness, December 7:** Li's privately configured NIM key passed one real typed-tool call (700 tokens, about 3 seconds); the app was restarted and its HTTP endpoints returned 200, and Colima responded. This is provider/startup readiness, not a new complete live acceptance run or finished rehearsal. No key is included in this checklist.

**Final submission** - finish after/alongside the accepted agent; recording itself is not a prerequisite for beginning recording:

- [x] Both branches merged; README/map and startup/workflow checked. Final submission still needs the agreed source snapshot.
- [x] Shared MP4 reviewed: all four features and one guardrail; 10:27.8 under Li's reported professor duration permission.
- [x] Reviewed 14-slide deck covers all five topics; retain the actual PPTX for shared submission.
- [x] Reviewed Markdown evaluation report with metrics, attacks, failures and included cost appendix; publication/access verified on GitHub; issue #2 closed for the resolved evaluation scope.
- [ ] Li's personal 200-300 word PROCESS_LOG.md, personally checked and submitted.
- [ ] Tian's personal 200-300 word PROCESS_LOG.md, personally checked and submitted.
- [ ] Brightspace cutoff, uploaded files and access checked.

**Review outcome to fill in:** Li: ______  Tian: ______  Date: ______

**Remaining actions / evidence:** ________________________________________

Authority: the original HW4 assignment description, especially Sections 1-2 and 4-8; the capstone discussion lecture supports the same expectations. This checklist is a coordination aid and does not add grading requirements.
