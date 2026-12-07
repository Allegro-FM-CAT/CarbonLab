# Reviewed deliverables — publication and recording status

**Updated December 7, 2026, Pacific; publication completed December 6.** Tian supplied revised slides, evaluation report and recording script privately. Codex reviewed them under Li's instruction. Originals remain unchanged and private; only the reviewed report, aggregate cost appendix and public recording guide were included in the publication.

## Review completed

- All **14 slides** rendered cleanly and cover the five required presentation topics; the architecture rationale is in slide 3's speaker notes.
- I2 now records the actual failed ±5% run and accepted ±1% correction. I3 correctly labels the monolayer-graphene comparison and its uncertainty. The static-relaxation wording omits the unrelated phonon claim.
- Attack 3 is a retrieved workflow tip. Matched **11/12 vs 5/12** is distinguished from full-agent **19/20** including extra repeats.
- Published trial records independently reproduce the report's counts, latency, tokens, setup accounting and paid-rate/electricity arithmetic. V2/v3 setup failures are separately qualified; v4 scores are unchanged.
- The missing cost appendix was supplied from the earlier handoff. Relative cost links now resolve; other report references point to public source/evidence. Full private traces, databases, paper text and original bundles are excluded.

## Published files

- [Evaluation report](../evals/EVALUATION_REPORT.md).
- [Cost appendix](../evals/results/phase6-live/v4/cost_assumptions.json).
- [Step-by-step recording guide](VIDEO_RECORDING_GUIDE.md): exact prompts, clicks, optional captions/narration and an 8:30 capture sequence. This December 7 revision explains the science for a software audience, shows the two contributors' handoffs and preserves all four feature demonstrations. It also clarifies that voice is optional and adds a same-job sandbox evidence view.

## Local recording preparation

The project virtual environment now includes the declared app dependencies. Its combined suite passes **290 tests with one opt-in Docker/UI skip**. Docker and the current worker image are available. The app is prepared on [http://localhost:8501](http://localhost:8501), using real-job mode and the team's 305-passage corpus. This is a local interface, not a public deployment.

On December 7, Li privately configured her own NIM key. A real typed-tool smoke check passed with 481 input + 219 output = **700 tokens**, in about **3 seconds**. The local app was restarted; its health/page endpoints returned 200, and Colima's Docker Engine responded. The key stays in the ignored local environment and was not displayed. This establishes provider/startup readiness, not a new complete live acceptance run. The earlier publication task ran no provider call or scientific job; the December 7 provider check ran no simulation and produced no video.

## Remaining work

Issue #2's provider/evaluation/fix/review work is [closed as completed](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2#issuecomment-7472935586) after report/cost publication. Recording the actual 5–10 minute MP4, each person's own process log and final upload/access checks remain separate delivery tasks. Issue #1's paper-ingestion follow-ups are unchanged.

The [manual requirements checklist](HW4_TEAM_CROSSCHECK.md) now maps the original assignment's pages to all 26 checks and the five rubric criteria. No missing core implementation requirement was identified. Li's own short log is still a Dec 5 draft, and Tian's separate short log is unverified here. Both students must personally confirm understanding, contributions and any external-code attribution. If exporting the reviewed slides to PDF, retain the architecture rationale currently in slide 3's notes. The exact Brightspace cutoff and final shared-file access remain to be confirmed.

This README/recording-guide revision explicitly identifies the permitted **alternative local deployment**, with a component-by-component rationale and video evidence mapped to Clips 1, 3 and 4. This is a LangGraph/Streamlit host application, persistent host SQLite/files, a restricted Docker numerical worker and hosted NIM inference. It is not labeled OpenClaw Path 3. The original slide deck remains unchanged; its architecture rationale must be retained in the submitted presentation.

**Published December 7:** README/guide and supporting review documentation were pushed as `c5a3a1c`; GitHub main was verified at that commit. The first hands-on rehearsal Input A has reached the actual approval screen with one bounded pristine relaxation and 13,271 live-model tokens. Manual approval/execution and the remaining clips are unfinished; the final MP4 remains to do.
