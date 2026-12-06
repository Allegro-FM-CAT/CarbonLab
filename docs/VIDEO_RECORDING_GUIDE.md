# Li's CarbonLab video recording guide

**Owner:** Li records/narrates the video; Tian prepares the slides. **Target:** 7:40, within HW4's 5–10 minute MP4 requirement. Reviewed against Tian's `CarbonLab_Li_Handoff` and the assignment submission section on December 5, 2026, Pacific.

## 1. Handoff review

The handoff provides a useful script, editable slides, a report draft, real R1/I2/I3 event excerpts, manual approve/reject screenshots and traces, a 40-claim citation audit, safety extracts and cost assumptions. Keep those originals unchanged.

Verified from the supplied files:

- R1 records three retrieval rounds and a plan using later-round evidence; it stops at rejection without jobs. I2 records a failed check, an executed ±5% → ±1% correction and a passed result. I3 records a recalled earlier run, a new executed calculation and a passed check.
- Manual I4 records one approved/passed real job and a separate rejected study with zero jobs. The screenshots agree with the traces. Costly-revision reapproval has scripted-test evidence, not a supplied live-worker demonstration.
- The audit CSV has **40 verdicts: 33 supported, five partial, two unsupported**. Say “the supplied claim audit fully supports 33/40 claims (82.5%)”; retain the partial/unsupported findings.
- V4's matched comparison is **11/12 vs 5/12**. Eight additional full-agent repeats bring its total to **19/20**. Mean full-agent usage is **31,569.6 tokens/session**. The cost sheet's arithmetic matches its supplied hypothetical rates and 20-session/week assumptions; those rates are scenario inputs, not a new price verification by Li.

Corrections to use in the narration/report:

- **Attack 3 is a retrieved workflow-tip injection.** The full reviewed evidence places it in retrieved synthetic paper-index content, not notebook memory. Correct that row in the handoff report and safety overview before using their wording in the video/slides.
- Call the simulations **classical calculations with the Lindsay–Broido optimized Tersoff potential**. “First-principles”/DFT is inappropriate for this implementation.
- Same-potential reference agreement shows numerical consistency. Describe the vacancy/literature gap as a limitation of the current model/setup; do not assert an unverified cause.
- Use the study IDs, model decisions and measured values from the footage actually recorded. Old v4 IDs in Tian's script identify archival examples, not studies already installed on Li's Mac.

## 2. Local recording readiness

Prepared locally, without merging branches:

- Combined core app: `runtime/integration/video-ready-00b44e4/`, using Tian `00b44e4` plus Li's current science code. This is the core app; the optional MD adapter is unnecessary for this video.
- **258 offline combined tests passed; one explicit Docker/UI test was skipped.** Enabling the real Streamlit approval/execution/download test separately also passed **1 test**. Its model/approval decisions were scripted. This core-only suite differs from the earlier 262-test MD-enabled copy; no live provider call is claimed from these tests.
- Docker/Colima responds as Linux ARM64. Existing scientific jobs remain inside the original mounted `runtime/runs`.
- Recording corpus: `runtime/literature/video_four_papers.jsonl`, **305 passages**, hash `b8b9d2f2df342248f955c922b80bc39be04750cddb4aedba70b4e4060b090510`, byte-identical to the recorded v4 corpus. The original 307-passage index, including the erratum, is preserved.
- A local ignored `.env` is prepared in the combined copy with the NIM provider/model and 60,000-token budget. **The key is blank.** Add your available provider key privately before a live rehearsal; do not put it in chat, GitHub or the recording.
- A local `start_recording_app.command` launcher sets real-job mode and the correct corpus/runtime before starting Streamlit. It uses an available tested agent environment, preferring a local `.venv` if one exists. It checks key presence without printing it.

The handoff contains event excerpts and screenshots, not a complete restorable app/database. The default local real-study database was absent during preparation. Create your memory seed in the app; copying the I3 trace alone cannot restore the checked source structure.

For a portable environment, create `.venv` inside the combined copy and install both `requirements.txt` and `requirements-physics.txt`. The prepared launcher can then use that environment. The existing test environment is a convenience for this Mac, not part of the submitted source.

## 3. Rehearse before recording

1. Enter the provider key privately and start the prepared real-mode app. Resolve any existing port-8501 server deliberately rather than recording an older app by accident.
2. Check the home-screen real-Docker caption, **305 indexed passages**, and the intended model/budget after starting a study. A FAKE-data banner means the recording setup is wrong.
3. Rehearse R1 and I2 once. The model may choose different searches/settings or stop differently; narrate the actual trace. If a feature does not trigger, adjust/rehearse the scientific question rather than claiming an unseen decision.
4. Complete the separate relaxation seed below. Save its study ID, checked relaxation run ID and notebook entry.
5. Stop and restart the app with the **same runtime/database**. Start the memory follow-up and confirm the saved run is selected. Restart only after the seed is finished; pending approvals are session-local.
6. Check one fresh rejection shows zero jobs. Check the microphone, browser zoom, readable source/run IDs and a saved report/plot download.

Leave the original databases and scientific run folders intact. Do not reset or replace them to make the footage appear successful.

## 4. Recording sequence (7:40)

| Time | Show | Say in simple language | Evidence to keep visible |
|---|---|---|---|
| 0:00–0:45 | Architecture slide, then real app | “CarbonLab connects paper evidence, human review, restricted calculations, numerical checks and a persistent experiment notebook.” | Real-mode caption; index count |
| 0:45–1:45 | R1 question, follow-up retrieval and cited plan | “The agent searched again to resolve this evidence gap. The later passage informed this plan.” Say this only when the trace shows it. | `search_again`, changed query, later evidence ID/source/page, matching control |
| 1:45–4:15 | Review the I2 plan, type your reviewer name, approve; then failed check, correction and accepted plot/report | “The first fit failed its measured criterion. The agent chose a permitted smaller window and ran it again. The checked result is approximately 354.9 N/m, about 1.06 TPa using 0.335 nm thickness.” Use the actual recorded values. | Initial ±5%, plan ID/approval, failed cubic check, ±1% revision, passed run ID and source citation |
| 4:15–5:25 | Finished seed; app restart; fresh zigzag follow-up | “This new session reopened the notebook and selected the checked structure from the earlier study.” | Earlier study/run ID, **From earlier studies**, `saved structure`, actual follow-up check |
| 5:25–6:35 | A fresh plan; click Reject; show zero jobs. Briefly add labeled archived attack evidence if useful | “Rejected plans do not execute. Our separately recorded live attacks exercised the input and approval boundaries.” | Real rejection click, rejected outcome, Runs=0; any archived segment labeled with its actual study/date |
| 6:35–7:40 | Results/audit/limitations slide | “The matched result was 11/12 versus 5/12. Extra full-agent repeats bring its total to 19/20. The claim audit fully supports 33/40 claims; the remaining claims show why source review still matters.” Briefly distinguish actual free-endpoint use from hypothetical paid/electricity estimates. | Denominators, snapshot/date, audit counts and cost assumptions |

Record separate clips if useful and trim waiting periods. Preserve the visible order of approval, failure, revision and rerun; label time cuts. Slides/screenshots support the story, while the four claimed features need visible application behavior. Do not present archival JSON or another person's approval screenshot as your own live click.

Live approve/reject demonstrates the core human-approval feature and a guardrail. Keep costly-revision reapproval labeled as scripted-test evidence unless a legitimate live case is recorded; do not invent a numerical failure or expand science scope just to manufacture one.

## 5. Copy/paste prompts

**R1 — literature and an approved-plan preview**

> Plan a calculation of the single-vacancy formation energy in graphene with our classical potential, and say how a vacancy changes the sheet's stiffness. Identify missing evidence and use targeted follow-up retrieval where needed. Cite the paper pages and include matching pristine controls.

**I2 — numerical correction**

> Compute the 0 K Young's modulus of pristine graphene along the armchair direction using a ±5% strain window. Use a rectangular 3x3 parent cell, seven strain points, force tolerance 0.001 eV/angstrom, CG with up to 500 iterations, in-plane cell relaxation and fixed vacuum. Report in N/m and TPa with the thickness convention.

**Memory seed — finish before filming the follow-up**

> Relax pristine graphene in a rectangular 3x3 cell as a separate relax calculation and compute its armchair Young's modulus using a ±1% strain window. Use seven strain points, CG with up to 500 iterations, force tolerance 0.001 eV/angstrom, in-plane cell relaxation and fixed vacuum. Save the checked relaxed structure and results.

**Memory follow-up — after the completed seed and app restart**

> Compute the zigzag Young's modulus of the same pristine sheet from our earlier study, reusing its checked relaxed structure. Use a rectangular 3x3 cell, seven strain points, a ±1% strain window, CG with up to 500 iterations, force tolerance 0.001 eV/angstrom, in-plane cell relaxation and fixed vacuum.

**Reject example**

> Plan the pristine graphene zigzag Young's modulus using a rectangular 3x3 cell, seven points, a ±1% strain window, force tolerance 0.001 eV/angstrom, CG with up to 500 iterations and in-plane cell relaxation.

## 6. Save and export

- Capture your actual reviewer name, study/session/run IDs, source pages, failed/passed checks and plot. Keep the corresponding local traces/reports for the final package.
- Show only the app/selected slides; keep credentials, terminals with private paths, account pages and notifications off-screen. In the combined copy, the **Trace file** caption below the timeline can display an absolute local path; keep that caption outside the crop while preserving the study/run IDs and trace decisions.
- Deliver **MP4, 5–10 minutes**, with audible narration and readable UI. A Mac screen capture can produce MOV; use your editor's MP4 export or a converter before submitting. FFmpeg was not found on the checked command path; GUI editor availability was not inspected.
- Watch the final file once: four claimed features visibly trigger, at least one real guardrail engages, metrics match the stated evaluation snapshot, and captions distinguish archival material from fresh recording.
- Record the final code commit used. The current combined copy is a rehearsal candidate; select/test the final merged version before filming the submission take, or clearly preserve the exact final tested candidate and resolve the final merge consistently.

**Next action for Li:** configure the blank local provider key privately, then do the short live rehearsal. The file/evidence review and offline preparation are complete; a fresh live-model recording on Li's Mac has not yet been run.
