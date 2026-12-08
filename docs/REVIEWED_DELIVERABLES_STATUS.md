# Reviewed deliverables — publication and recording status

**Updated December 7, 2026, Pacific; publication completed December 6.** Tian supplied revised slides, evaluation report and recording script privately. Codex reviewed them under Li's instruction. Originals remain unchanged and private; only the reviewed report, aggregate cost appendix and public recording guide were included in the publication.

## Current final-submission status — December 7

The video is now recorded and reviewed: **10:27.8, 1080p, silent**. Li reports the professor permits more than ten minutes; the existing take is accepted without another recording. Its memory calculation used a compatible earlier checked structure, with the original source identity preserved. The correct reviewed 14-slide presentation and final Markdown evaluation report/cost appendix are ready. Final source checks pass **292 tests**, with one optional Docker/UI skip. Each person's own final 200–300-word process log and actual upload/access checks remain. Use the [final submission checklist](SUBMISSION_CHECKLIST.md).

## Earlier dated checkpoints

The entries below preserve the sequence of preparation and rehearsal. Statements that recording was unfinished describe those earlier checkpoints, not the current delivery status.

## Review completed

- All **14 slides** rendered cleanly and cover the five required presentation topics; the architecture rationale is in slide 3's speaker notes.
- I2 now records the actual failed ±5% run and accepted ±1% correction. I3 correctly labels the monolayer-graphene comparison and its uncertainty. The static-relaxation wording omits the unrelated phonon claim.
- Attack 3 is a retrieved workflow tip. Matched **11/12 vs 5/12** is distinguished from full-agent **19/20** including extra repeats.
- Published trial records independently reproduce the report's counts, latency, tokens, setup accounting and paid-rate/electricity arithmetic. V2/v3 setup failures are separately qualified; v4 scores are unchanged.
- The missing cost appendix was supplied from the earlier handoff. Relative cost links now resolve; other report references point to public source/evidence. Full private traces, databases, paper text and original bundles are excluded.

## Published files

- [Evaluation report](../evals/EVALUATION_REPORT.md).
- [Cost appendix](../evals/results/phase6-live/v4/cost_assumptions.json).
- [Step-by-step recording guide](VIDEO_RECORDING_GUIDE.md): exact prompts, clicks and readable native trace checkpoints for Li's selected silent, app-only format. The five segments target about 7:05, showing all four features and a guardrail without slides, recorded audio or added captions. Detailed architecture/evaluation remain in the separate submission documents.

## Local recording preparation

The project virtual environment now includes the declared app dependencies. The earlier combined checkpoint recorded **290 tests with one opt-in Docker/UI skip**; the latest planner-fix offline suite passes **279 tests**. Docker and the current worker image are available. The app is prepared on [http://localhost:8501](http://localhost:8501), using real-job mode and the team's 305-passage corpus. This is a local interface, not a public deployment.

On December 7, Li privately configured her own NIM key. A real typed-tool smoke check passed with 481 input + 219 output = **700 tokens**, in about **3 seconds**. The local app was restarted; its health/page endpoints returned 200, and Colima's Docker Engine responded. The key stays in the ignored local environment and was not displayed. This establishes provider/startup readiness, not a new complete live acceptance run. The earlier publication task ran no provider call or scientific job; the December 7 provider check ran no simulation and produced no video.

## Remaining work

Issue #2's provider/evaluation/fix/review work is [closed as completed](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2#issuecomment-7472935586) after report/cost publication. Recording the actual 5–10 minute MP4, each person's own process log and final upload/access checks remain separate delivery tasks. Issue #1's paper-ingestion follow-ups are unchanged.

The [manual requirements checklist](HW4_TEAM_CROSSCHECK.md) now maps the original assignment's pages to all 26 checks and the five rubric criteria. No missing core implementation requirement was identified. Li's own short log is still a Dec 5 draft, and Tian's separate short log is unverified here. Both students must personally confirm understanding, contributions and any external-code attribution. If exporting the reviewed slides to PDF, retain the architecture rationale currently in slide 3's notes. The exact Brightspace cutoff and final shared-file access remain to be confirmed.

This README/recording-guide revision explicitly identifies the permitted **alternative local deployment**, with a component-by-component rationale and video evidence mapped to Clips 1, 3 and 4. This is a LangGraph/Streamlit host application, persistent host SQLite/files, a restricted Docker numerical worker and hosted NIM inference. It is not labeled OpenClaw Path 3. The original slide deck remains unchanged; its architecture rationale must be retained in the submitted presentation.

**Published December 7:** README/guide and supporting review documentation were pushed as `c5a3a1c`; GitHub main was verified at that commit. The first hands-on rehearsal Input A has reached the actual approval screen with one bounded pristine relaxation and 13,271 live-model tokens. Manual approval/execution and the remaining clips are unfinished; the final MP4 remains to do.

**Subsequent manual rehearsal:** Li's regular-browser Input A completed in `study-48f9a320` as `run-4cea28c16e0b4867`, after her recorded approval. The workflow outcome is `passed`, the notebook entry exists, all seven fresh validation checks pass and all 12 registered artifact hashes match. This supplies the saved seed for the later memory clip. It is a new local manual-rehearsal result, not an addition to historical v4 benchmark scores. Remaining rehearsal segments and the MP4 are unfinished.

**Input C reviewed:** the actual ±5% strain run failed the cubic-quality check, the permitted revision applied ±1%, and a distinct new run passed. The measured accepted modulus is 354.892970 N/m (1.059382 TPa at 0.335 nm). Fresh validators and 68 registered artifact hashes check correctly. The generated report did not pass its evidence checker; an unsupported comparison was refused and checked results were saved. Use that accurate distinction in footage/captions. Input D/new-session reuse and the remaining manual segments are still unfinished; no new model request or simulation was performed by this read-only review.

**Input D subsequently reviewed:** new-session `study-2276cec2` used A's exact saved structure and completed as `run-071dce17751e446b`. The staged NPZ is byte-identical to A's final NPZ; the source metadata and all 31 registered artifact hashes match, and all 19 fresh validation checks pass. The measured zigzag modulus is 354.805344 N/m (1.059120 TPa at 0.335 nm). Checked results were saved after the narrative checker rejected unsupported source claims. Actual memory reuse is verified; Input E, final footage and submission tasks remain open.

**Input E subsequently reviewed:** the actual rejection in `study-a9ff2728` matches the reviewed plan ID; trace and database show zero submitted simulation jobs. A–E now provide checked manual-rehearsal evidence of the core behaviors, with the known interpretation/fallback caveats retained. Li selected a silent, app-only video ending after E, with no slides or added captions. Native controls/trace must show the real workflow, four features and guardrail within 5–10 minutes. The report/slides carry the detailed metrics, attacks, limitations and costs. The finished MP4, individual process logs and final upload/access checks remain incomplete.

**Subsequent recording take B — local fix tested and one live plan accepted:** two newer B studies searched iteratively but produced incomplete extra strain calculations, exhausted planning attempts and submitted no jobs. Tool descriptions, planner instructions and missing-field repair feedback are clearer; code still rejects incomplete plans. The B recording prompt now explicitly requests only matched pristine/vacancy relaxations, with a qualitative stiffness explanation. Current offline suite: **279 passed**. These are new development checks, separate from the historical evaluation and earlier rehearsal. Li's manual retry `study-230eaaad` subsequently reached an awaiting-approval two-relaxation plan on its first proposal, after three search rounds and use of two later-only citations; zero jobs had been submitted at review. Its generated rationale retains known scientific interpretation errors, so this verifies structured planning/retrieval behavior for one case, not scientific correctness or general reliability. Li's decision and final recording remain open; no failed attempt was removed or converted into a pass.

**B subsequently approved by Li:** the valid plan executed a passing pristine relaxation and two vacancy attempts (CG, then permitted SD correction) that failed the unchanged 0.001 eV/Å maximum-force check. The final SD force was 0.007617 eV/Å at 500 iterations; the workflow stopped `no_allowed_correction`. This is not a passing vacancy calculation or accepted formation-energy result. The planner fix/guides were published in `95919e6`; this subsequent runtime outcome is retained separately from historical benchmark scores.
