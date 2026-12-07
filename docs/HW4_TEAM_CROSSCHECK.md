# CarbonLab - HW4 team cross-check

**Prepared December 6, 2026, Pacific. Reviewers: Li and Tian. Recording status: ON HOLD pending agent acceptance.**

This is a standalone checklist to share with Tian. It covers HW4 requirements, grading and Papa's rules. The starting assessments come from the currently shared implementation, evidence and draft deliverables. Tian may have newer material; add that evidence before changing a status.

**How to use:** each person fills their own review column. Use **✅ checked**, **🔄 reviewing / action open**, **⬜ to check**, or **❓ evidence needed**. Record findings in Section 4 using the item number. The blank personal-review columns do not mean implementation is missing, and neither person's review has been completed on their behalf. These columns are a team coordination aid, not extra course requirements.

The **current status** column describes the work: ✅ supported by available evidence, 🔄 unfinished or needing a correction, ⬜ not completed, ❓ unverified. Prior live evidence and unit tests remain distinct from acceptance of the selected final app.

## 1. Requirement-by-requirement cross-check

| ID | Requirement / evidence to check | Current status | Lead | Li review | Tian review |
|---|---|---|---|---|---|
| 01 | Original application built from scratch; not a continuation of the HW3 personal assistant | ✅ New graphene research/simulation application supported | Both | ⬜ | ⬜ |
| 02 | Complexity at least equal to HW3; connected workflow rather than feature labels | ✅ Research, execution, verification, revision, analysis and reuse implemented | Both | ⬜ | ⬜ |
| 03 | At most two team members; scope appropriate to two people; explain individual contributions and subsystem integration | ✅ Scope supported; explain dependencies clearly in presentation | Both | ⬜ | ⬜ |
| 04 | At least three advanced menu features work end-to-end; video shows every claimed feature | 🔄 Four are claimed; final operating/video evidence remains | Both | ⬜ | ⬜ |
| 05 | Iterative RAG: model assesses evidence, chooses a follow-up search and uses verified source/page citations | 🔄 Earlier live evidence exists; selected-app live check pending | Tian; Li reviews evidence | ⬜ | ⬜ |
| 06 | Planning/self-correction: measured failure, model-selected permitted revision, executed rerun and recheck | 🔄 Earlier live evidence exists; selected-app live check pending | Tian runs; Li reviews numbers | ⬜ | ⬜ |
| 07 | Durable memory survives a session/restart boundary and affects a new study | 🔄 SQLite/reuse implemented; selected-app live check pending | Tian runs; Li reviews reuse | ⬜ | ⬜ |
| 08 | Reachable human approval before execution; plan-bound approval runs a job, rejection runs none | 🔄 Prior manual evidence exists; selected-app manual checks pending | Tian | ⬜ | ⬜ |
| 09 | Model/framework choices fit the app and course; document actual model/settings | ✅ NIM/LangGraph are allowed; confirm actual execution configuration | Tian | ⬜ | ⬜ |
| 10 | Deployment is appropriate; alternative local topology is technically justified in README AND presentation | 🔄 Add explicit WHY rationale for local app, hosted model, isolated worker and durable SQLite | Both | ⬜ | ⬜ |
| 11 | Enforceable input/resource/permission/output boundaries and sandboxed execution | ✅ Implemented; video must show at least one real guard engaging | Li; Tian reviews UI/model boundary | ⬜ | ⬜ |
| 12 | At least three real prompt-injection attack types against the operating system, not simulated attack outcomes | ✅ Three types have reviewed live evidence | Both | ⬜ | ⬜ |
| 13 | Final report gives each attack's exact text, injection location, actual trace/outcome and mitigation or justified deferral | 🔄 Evidence exists; package clear references and correct attack 3's surface | Tian; Li cross-checks | ⬜ | ⬜ |
| 14 | Custom evaluation or allowed benchmark/platform: defined tasks, criteria and measured quantitative results | ✅ Custom evaluation exists; final report packaging remains | Tian; Li checks science criteria | ⬜ | ⬜ |
| 15 | Metrics include sample size/date and fair interpretation; keep matched trials and extra repeats distinct | 🔄 Draft has figures; clarify slide labels and final comparisons | Tian | ⬜ | ⬜ |
| 16 | Significant failures name trigger, outcome, mitigation or reason for deferral | ✅ Recorded; add any material final-acceptance findings | Both | ⬜ | ⬜ |
| 17 | Report measured tokens/session and deployment cost/week; disclose reasonable estimates and assumptions | ✅ Draft/worksheet exist; confirm final labels and setup accounting | Tian; Li checks compute assumptions | ⬜ | ⬜ |
| 18 | Complete source and README explain setup, running and deployment; instructions match implemented behavior | 🔄 Present; remove stale statements that completed functions are unfinished | Both; Li handles method notes | ⬜ | ⬜ |
| 19 | README Capability-to-Code Map covers features, guards, evaluation and deployment/persistence, with source locations/line numbers/functions | ✅ Present/checkable; verify after final edits | Both | ⬜ | ⬜ |
| 20 | One 5-10 minute MP4 or accessible hosted video: actual end-to-end app, all four claimed features and one real guardrail | ⬜ Record after agent acceptance | Li; Tian checks technical accuracy | ⬜ | ⬜ |
| 21 | One 10+ slide technical presentation covers architecture/design, capabilities/limits, safety, evaluation and future improvements | 🔄 Shared draft has 14 slides; corrections/depth review remain | Tian; Li checks science | ⬜ | ⬜ |
| 22 | One final PDF/Markdown evaluation report includes metrics, three attacks, failures/mitigations and cost | 🔄 Substantial draft; finalize corrections and evidence references | Tian; joint review | ⬜ | ⬜ |
| 23 | Each member submits a separate 200-300 word PROCESS_LOG.md with contribution, AI use, attribution, verification and learning | 🔄 Li draft is within range; Tian's separate short log unverified here | Each person | ⬜ | ⬜ |
| 24 | AI assistance is disclosed and personally understood; externally copied/adapted code is credited in comments AND personal log | 🔄 Each person checks own understanding and provenance; imports suffice for ordinary library use | Each person | ⬜ | ⬜ |
| 25 | Submit four shared deliverables plus each person's own log through Brightspace; confirm exact cutoff and accessible files | ⬜ Final submission check | Both; each submits own log | ⬜ | ⬜ |
| 26 | No cross-team code sharing beyond framework boilerplate; sharing within this two-person team is allowed | ❓ Each person confirms own provenance/accountability; no cross-team sharing reported | Each person | ⬜ | ⬜ |

## 2. Concrete corrections and tasks

These starting statuses reflect the shared drafts, not a claim about work Tian may have completed privately.

| Task | Action | Lead | Status / evidence to add |
|---|---|---|---|
| A1 | Run/review current live retrieval, correction and cross-session reuse checks; preserve actual traces, run IDs, setup usage and failed attempts | Tian runs; Li reviews | 🔄 Package prepared; new live cases not yet received |
| A2 | Check current real-mode UI: manual Approve leads to actual job/check/download; fresh Reject leads to zero jobs | Tian | 🔄 Current-app evidence pending; harness auto-approval is separate |
| A3 | Correct attack 3 in report, safety summary and slide 8: **retrieved workflow content**, not notebook memory | Tian; Li checks | 🔄 Correction needed in supplied drafts |
| A4 | Explain WHY the topology suits bounded CPU simulations, hosted inference, execution isolation and durable experiment storage | Both | 🔄 Add short rationale to README and slides |
| A5 | Lead with the matched **11/12 vs 5/12** comparison; label **19/20** as including extra full-agent repeats; keep development versions separate | Tian | 🔄 Clarify final report/slide labels |
| A6 | Preserve the **33/40 fully supported** citation-audit outcome and significant failures; review material claims used in final narration | Both | 🔄 No requirement to turn the historical audit into 100% |
| A7 | Keep classical Tersoff, local defect candidates, thickness convention and physical-accuracy limitations accurate; distinguish checked-results downloads from completed generated reports | Both | 🔄 Final claim consistency check |
| A8 | Replace obsolete method/provenance wording such as runtime potential loading/checking being "not implemented yet" | Li | 🔄 Documentation cleanup; the numerical capability exists |
| A9 | Finish the final report with exact attack payload/trace references, measured metrics and clearly labeled cost estimates | Tian; joint review | 🔄 Draft exists |
| A10 | Personally finalize Li's own 200-300 word log; update contribution/verification/learning without inventing personal work | Li | 🔄 Draft exists; 253 narrative words in reviewed copy |
| A11 | Supply/confirm Tian's own 200-300 word log; long development notes do not replace it | Tian | ❓ Not confirmed in shared files |
| A12 | After agent acceptance, record the actual 5-10 minute demo and review the completed file | Li; joint review | ⬜ To do |
| A13 | Check final source instructions/map, slide/report evidence references, media accessibility, submission cutoff and both personal logs | Both | ⬜ Final delivery |

## 3. Papa's rules and grading

**Depth over breadth:** show how evidence changes a plan, approval controls the actual job, measured validation constrains revisions, and checked results feed a later study. Three deep features beat seven shallow ones. Four disconnected screenshots do not explain the same integration.

**Safety is built evidence:** use enforceable boundaries and real attack traces, outcomes and mitigations. Attack 2 demonstrates that malicious raw log text was excluded from model input; it is not evidence of the model refusing unseen text. Keep test limits honest.

| Rubric criterion | Weight |
|---|---:|
| Technical Implementation | 40% |
| Originality and Design | 20% |
| Evaluation and Results | 15% |
| Presentation Clarity and Demo | 15% |
| Safety, Ethics or Alignment | 10% |

Important consequences in the assignment:

- HW3 personal-assistant continuation: Originality and Design capped at **10/20**.
- Fewer than three real injection attacks with traces and mitigations: Evaluation and Results capped at **7.5/15**.
- Presentation minimum requires **10+ slides and all five topics**; the listed presentation hard cap is **7.5/15** when that minimum is not met.
- Missing individual process log: **10 percentage points deducted from that student's capstone score**.
- Prompt-only instructions do not qualify as enforceable guardrails. No additional numerical safety cap is invented here.
- Two-person scope is assessed mainly under Originality and Design; it does not raise the three-feature minimum.

Extra menu features, a public application endpoint, a particular MCP count, hybrid inference, A2A, a named public benchmark, more MD properties, a new live costly-revision example, and perfect task/citation scores are not additional requirements for our chosen scope. Keep costly-revision evidence labeled scripted unless actually demonstrated live.

## 4. Findings from each reviewer

Add one entry per issue or confirmation. Use a shareable evidence filename, slide/report location or study/run ID. Avoid keys, private absolute paths and unnecessary paper text.

| Item/task ID | Reviewer | Date | Finding or confirmation | Evidence / location | Action owner | Status |
|---|---|---|---|---|---|---|
| | Li | | | | | ⬜ |
| | Tian | | | | | ⬜ |

If newer evidence resolves an item, record it here and update the current status. Keep failed attempts as history. If an item is only unverified, request the evidence rather than label the feature missing.

## 5. Before filming versus final submission

**Agent acceptance before filming** - complete the relevant checks and address material problems; final submission artifacts need not all be finished before recording can begin:

- [ ] Actual retrieval/evidence use, executed correction and cross-session reuse are supported on the selected app.
- [ ] Actual manual approval/rejection and the execution boundary are checked.
- [ ] Material findings are fixed or the affected claim is narrowed; any affected check is repeated and failures retained.
- [ ] App startup and checked results/plots are available; planned narration agrees with the evidence and scientific limits.
- [ ] The selected app/version and remaining limitations are recorded for the eventual video.

**Final submission** - finish after/alongside the accepted agent; recording itself is not a prerequisite for beginning recording:

- [ ] Shared source package with accurate setup/run/deployment README and Capability-to-Code Map.
- [ ] Shared 5-10 minute MP4 or accessible hosted video showing all four claimed features and one guardrail.
- [ ] Shared 10+ slide deck with all five mandatory topics and corrections completed.
- [ ] Shared PDF/Markdown evaluation report with metrics, attacks, failures and cost.
- [ ] Li's personal 200-300 word PROCESS_LOG.md, personally checked and submitted.
- [ ] Tian's personal 200-300 word PROCESS_LOG.md, personally checked and submitted.
- [ ] Brightspace cutoff, uploaded files and access checked.

**Review outcome to fill in:** Li: ______  Tian: ______  Date: ______

**Remaining actions / evidence:** ________________________________________

Authority: the original HW4 assignment description, especially Sections 1-2 and 4-8; the capstone discussion lecture supports the same expectations. This checklist is a coordination aid and does not add grading requirements.
