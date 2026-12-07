# Agent acceptance before video recording

**Status: 🔄 NOT YET CLEARED TO RECORD.** Updated December 6, 2026, Pacific. Li explicitly requested that agent requirements be checked before filming. Storyboards and slide preparation may continue; preparing a recording environment does not establish full agent acceptance.

**Live acceptance started — preparation complete, execution pending:** Li selected Tian's provider-ready machine. ✅ Docker/image and the 305-passage reference corpus are available on Li's Mac; its provider key is absent. ✅ The [focused run package](LIVE_ACCEPTANCE_RUNBOOK.md) and its three boundary tests are prepared; **283 regression tests pass, one Docker/UI test skipped**. **No new live model case has started.** Tian runs R1/I2/I3 once each plus manual approve/reject; Li reviews returned numerical/reuse/correction evidence. [Readiness record](../evals/worker/live_acceptance_readiness.json). Recording stays on hold.

**Latest PR #3 checkpoint:** ✅ Li `0de2188` integrated with Tian `fb1a1d3`, preserving Tian’s latest code/tests. **280 regression tests pass** (one explicit Docker/UI skip), plus **one separately enabled real Docker/UI test** with scripted decisions. The Code Map is regenerated/checked. [Integration record](PR3_WORKER_INTEGRATION.md). The December 5 MD-enabled copy/counts below are historical; live acceptance remains open.

This checklist uses the original `Assignment_4_Description.pdf` (Sections 1–2, 4–8), the frozen team plan and actual code/evidence. The older top-level requirements audit contains historical V2 choices; those are not additional course requirements.

## 1. Required behavior and current evidence

| Requirement | Evidence checked | Status / remaining work |
|---|---|---|
| Original application, at least HW3 complexity, scope appropriate to two people | New graphene research app; Tian's retrieval/planning/UI/store plus Li's structures, restricted worker, verification, analysis and evaluation | Supported by implementation and integrated workflows. Final architecture/contribution explanation must match the code |
| At least three working advanced features; every claimed feature appears in the video | Team claims four: iterative RAG, planning/self-correction, cross-session memory and human approval | Previous live evidence exists for all four. Confirm the selected final candidate before filming |
| Iterative RAG with verified sources/citations | R1 live trace records follow-up searches and a later-round evidence ID used by the plan | Prior evidence verified. ⬜ Current-candidate live check must show the decision, new evidence and its use |
| Planning with measured verification and an executed revision | I2 live evidence: failed ±5% fit, agent-selected ±1% revision, real rerun and checked report | Prior evidence verified. ⬜ Repeat a representative current-candidate live workflow and retain the actual outcome |
| Persistent memory across sessions | SQLite; I3 earlier-run recall, checked saved structure and executed follow-up; restart/reuse guards tested | Prior evidence verified. ⬜ Complete a seed and reopen the app/store on the selected candidate, then verify actual recall/reuse |
| Reachable human approval before high-stakes execution | Web form; plan-bound approve/reject; Tian supplied one real approved run and a rejected zero-job study | Prior manual evidence verified. ⬜ Check the selected candidate's actual plan/decision/run linkage |
| Enforceable guardrails and sandboxed execution | Typed limits, approved-spec boundary, scoped paths, non-root/offline/bounded worker, checked artifact hashes; real Docker/UI checks | Implemented and tested. Keep defaults/limits and source claims consistent |
| Unsupported approved configuration fails safely | Found `check_supported` could raise before a failed job was saved; now a recorded failed job is returned without launching the worker | Fixed in this checkpoint. FIRE+box gets an allowed compatible minimizer repair only from its typed saved request; other unsupported combinations do not get a false repair |
| At least three real prompt-injection attacks with payload, trace, outcome and mitigation | Received/reviewed live attacks 1–3; 248 supplied checksums and 52 worker-artifact hashes verified | Evidence requirement supported. Preserve actual attack snapshots and honest limits; no file-cleanup rerun is needed |
| Quantitative evaluation, sample/date, significant failures and mitigations | v1–v4 scored results; v4 matched 11/12 vs 5/12, extra full-agent repeats 19/20 total; annotated citation audit | Evidence exists. Final report must retain denominators, failures and evaluated versions |
| Tokens/session and weekly deployment-cost analysis | Supplied v4 usage and 20-session/week worksheet; arithmetic checked | Draft exists. Keep actual free-endpoint usage separate from hypothetical paid/electricity assumptions |
| Appropriate documented deployment and durable storage | Local Streamlit + SQLite + Colima/Docker is technically suitable; original runtime stores outputs and completed experiments | Supported. Verify the final startup instructions and actual persistence on the chosen machine |
| README Capability-to-Code Map with source files and line numbers | Candidate map initially failed `scripts/code_map.py --check`; regenerated map passes in the current combined copy | Corrected candidate map. Regenerate/check the README again after the final source/merge changes |

**Evidence support is not the same as a new live test of the final source.** Historical live runs used the recorded earlier agent/physics snapshots. The historical December 5 acceptance copy is at `runtime/integration/acceptance-00b44e4/`, with Tian `00b44e4` plus Li's current science and worker-failure fix, including optional MD wiring. Neither feature branch has been merged into `main`.

**Historical December 5 regression checkpoint:** **115 science/worker tests pass; 268 combined offline tests pass** with the explicit Docker/UI test skipped. Enabling that test separately passes **one real Docker/Streamlit test in 3.59 s**. Its model/approval decisions are scripted. The candidate Code Map check passes after regeneration. These results support implementation checks; live acceptance below remains open.

[Machine-readable checkpoint](../evals/worker/pre_recording_acceptance.json) records source hashes and the distinction between completed regression checks and pending live acceptance. Li's tracked README now also fills the four agent-feature and deployment map entries from the verified combined source; its final map must retain the science, attack 2–3 and real-evaluation entries.

## 2. Work to finish before recording

| Task | Owner | Completion condition |
|---|---|---|
| Select and communicate the final combined candidate | Joint | One agreed set of source revisions/configuration for validation and the eventual recording; ordinary version records suffice |
| Check the selected candidate with a real provider | Tian/provider-ready machine, with Li reviewing science/guards; Li's Mac is an alternative after private configuration | Actual RAG decision/evidence use, numerical correction/rerun, fresh-session memory reuse, and manual approve/reject behavior are checked; preserve trace/run IDs and report any failures |
| Resolve material failures uncovered by those checks | Owning branch | Fix or explicitly narrow the affected claim; rerun the affected check. Keep unsuccessful attempts as evidence |
| Correct report/demo claims | Joint | Attack 3 is retrieved workflow content, not notebook memory; classical Tersoff is not DFT/first-principles; scientific/reference/cost claims are supported and qualified |
| Final source/startup/map check | Joint | Final source runs, checked data/plots are available, README map matches final file/line locations and the deployment instructions work |

The provider is already available on Tian's machine. Buying/configuring another provider on Li's Mac is **not** an extra HW4 requirement. Use the ready machine for acceptance, or configure Li's key privately if that is the selected validation/recording machine.

Once the relevant items above are checked and material failures/claims are addressed, mark **agent acceptance complete**, then rehearse and record. Do not use a passed offline suite or archived screenshots alone to mark the new candidate live-verified.

## 3. What does not need to become extra implementation work

- The course minimum is three working advanced features; our four-feature claim requires showing all four. Additional menu features are optional.
- The course requires measured evaluation and failure analysis, not a 100% task-success or citation-accuracy score. Keep the P2 activation miss and the 33/40 fully-supported citation result visible; correct the final report's claims without rewriting historical evaluation outcomes.
- Live approve/reject establishes the core HITL behavior. The costly-revision branch has scripted-test evidence; either label that scope or record a legitimate live case if claiming it. Do not manufacture a numerical failure or new costly workflow just for a clip.
- The 32-workflow schedule and optional MD are team choices. The current narrow worker-error fix needs its targeted regression and representative live acceptance, not an automatic repeat of every historical evaluation round.
- Local deployment is allowed when justified and demonstrated. A public cloud endpoint, A2A, extra MCP servers and recovery of unfinished jobs are not additional requirements for our selected feature claims.

## 4. Submission checks after agent acceptance

Full submission completion includes the video itself, so it cannot be a prerequisite for beginning the video. Keep these separate from functional acceptance:

- ⬜ Shared code/README, with final Capability-to-Code Map, setup/deployment and attribution.
- ⬜ One 5–10 minute MP4 showing the operating app, all claimed advanced features and at least one real guardrail engaging.
- 🔄 Tian's 10+ slide deck covering architecture/design, capabilities/limitations, safety/guards, evaluation/metrics and future improvements.
- 🔄 Shared PDF/Markdown evaluation report with quantitative results, three real attacks, failures/mitigations and token/weekly-cost analysis.
- ⬜ Separate 200–300 word personal process log from each partner, reflecting their actual understanding, contribution and AI-assisted work.

**Current conclusion:** much of the required implementation/evidence exists, and the latest worker/map issues have concrete fixes. Final combined live acceptance and report/source alignment remain open. Recording stays on hold; no claim of complete HW4 compliance or guaranteed grade is made yet.
