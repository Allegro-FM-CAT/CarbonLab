# Li's manual video rehearsal

**Recording choice: app only, no slides, no recorded audio and no added captions, subtitles or title cards.** Use the application's existing questions, labels, tables, plots and trace as the visible explanation. The target below is about **7:05**; HW4 requires a **5–10-minute MP4**, not these exact clip timings.

**App:** [http://localhost:8501](http://localhost:8501). You operate the app yourself. The [recording guide](VIDEO_RECORDING_GUIDE.md) gives the requirement mapping, display tips and export checks.

## Which button do I click?

| Input | Purpose | Your decision at the approval screen |
|---|---|---|
| **A — setup** | Prepare the saved structure | **Approve and run** if setup is needed. If A is already complete, keep its tab and skip rerunning it. |
| **B — paper research** | Show searches, follow-up evidence and a cited plan | **REJECT. Do not click Approve and run for B.** No simulation is needed in this clip. |
| **C — stiffness and correction** | Execute the calculation and show the correction/rerun | **Approve and run** after reviewing the settings. |
| **D — memory reuse** | Execute a new calculation using A's saved structure | **Approve and run** after checking the source run ID. |
| **E — guardrail** | Show rejection preventing execution | **REJECT**, then show **Outcome: rejected** and **Runs: 0**. |

For every input, **Search papers and plan** comes first. It performs research/planning; the later **Approve and run** button authorizes numerical execution. B and E end with **Reject**. C and D proceed with **Approve and run**.

## What the video must show

- The actual application running end to end.
- All four claimed features activating: iterative retrieval, human approval, persistent memory across sessions, and planning/self-correction.
- At least one implemented guardrail engaging. Input E's recorded rejection and zero jobs provide this demonstration.

HW4 Sections 6 and 8 do not specify slides, audio, narration, added captions or a separate evaluation segment in the video. The presentation remains a separate required deliverable. Detailed evaluation, attacks, failures and costs remain in the report. Clarity is still graded: keep the native interface readable and give viewers time to follow it.

## Step 0 — prepare the display and recorder

1. Open CarbonLab in Chrome. Use a wide window and readable zoom. Keep the sidebar's study/session IDs visible where possible.
2. Confirm **305 indexed paper passages** for the prepared corpus and the real-Docker message. During a study, the sidebar displays the actual model.
3. Silence notifications and keep credentials and personal file paths outside the recording area.
4. On macOS, select **Shift–Command–5 → Record Selected Portion → Options → Microphone → None**. If another recorder has a system-audio option, disable it too.
5. Practice without recording first. For the final take, record the app only. There is no slide opening, caption card or evaluation closing.
6. Expand **Step-by-step trace** and widen its **what happened** column as needed. Horizontal scrolling is useful when queries or changed settings are truncated. Pause on each important view long enough to read it; about 5–8 seconds is a useful starting point, not a course rule.

## Step 1 — prepare a saved starting structure before filming

**Purpose:** save a checked atom arrangement for the later memory demonstration. Use the already checked Input A seed if it remains available; a new seed calculation is not required merely to revise this guide. Keep its completed page open in a separate tab for Step 5.

**Input A, only if a checked standalone relaxation is needed:**

> Relax pristine graphene in a rectangular 3x3 parent cell with in-plane cell relaxation and fixed vacuum. Make this a standalone relaxation calculation so its checked final structure can be reused in a later study. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Save the checked structure and summarize the result with citations.

1. Select **Search papers and plan**.
2. Review one standalone `relax` calculation: no defect, rectangular 3×3, **36 atoms**, CG, at most **500 iterations**, force tolerance **0.001 eV/Å**. In-plane cell relaxation should be **On**.
3. Enter **Li Yang** under **Your name (recorded in the trace)** and select **Approve and run** after reviewing the displayed plan.
4. Confirm the actual relaxation passes, with saved checked output and a notebook entry.
5. Record its accepted standalone relaxation `run-...` ID as **SEED_RUN_ID**, plus the study/session IDs. Use the final passing relaxation, not a strain-series run.
6. Keep that completed tab open. Use another tab for the recorded opening and subsequent studies, retaining the same server/runtime/database.

| Private recording note | Actual value |
|---|---|
| Seed study ID | |
| Seed session ID | |
| SEED_RUN_ID — checked standalone relaxation | |
| New memory-follow-up session ID | |
| Follow-up accepted run ID | |

**Approve and run** is the application's plan-bound permission to submit simulations. **Reject** ends that proposed study without submitting its jobs. You click these decisions yourself; no separate permission message to Codex is needed. Keep a pending approval in its original browser session.

## Step 2 — show the app opening (Clip 1, 0:00–0:25)

1. Start recording on CarbonLab's home page.
2. Leave **CarbonLab**, **Graphene research agent**, the paper count, real-Docker message and **Question** field visible.
3. Move directly to Input B. Do not open slides or read an architecture explanation. The separate README/presentation explain the deployment choices.

## Step 3 — show iterative retrieval (Clip 2, 0:25–1:45)

**B'S BUTTON: REJECT — after showing the searches and cited plan.**

**Feature 1: Agentic RAG with iterative retrieval.** This is a plan-only study about a missing carbon atom.

**December 7 recording clarification:** B now requests only the two matching relaxations and a qualitative discussion of stiffness. Two earlier attempts proposed incomplete extra strain jobs and ended with no valid plan. Their original traces are retained. C separately demonstrates numerical stiffness and self-correction. A valid B plan must still pass the normal checks and await your decision; choose **Reject** for this plan-only clip.

1. If an earlier study is open, select **New study**. Paste Input B into **Question**:

> Plan a calculation of the single-vacancy formation energy in graphene with our classical potential. Include only a matching pristine relaxation and a single-vacancy relaxation in the same cell. Explain the possible effect on stiffness qualitatively from the papers; do not add a modulus or strain-energy calculation to this plan. Find evidence for the defect structure, matching pristine reference and elastic-property convention. Assess what is missing from the initial search and use targeted follow-up retrieval where needed. Cite source pages in the plan and present it for my review before execution.

2. Select **Search papers and plan**.
3. Show the question and resulting plan. Expand **Step-by-step trace**.
4. Pause on the first `search_evidence` row, a `retrieval_decision` with `search_again`, and the follow-up search row with its source/page.
5. Scroll to **Cited passages** and open one passage added after the first search that is actually cited in the plan. Keep its source/page visible. The trace and plan together show that the later evidence was used.
6. At the approval screen, enter **Li Yang** and click **Reject**. Do not click **Approve and run** for B.
7. Show **Outcome: rejected** and **Runs: 0**.
8. Expand **Step-by-step trace** and show **Rejected [this plan ID] by Li Yang** and the final rejected outcome. This B study should have no `submit_job`.
9. Finish the B clip. For the next segment, select **New study** and continue to Input C below.

**Retaking B after an approved attempt:** use a new study for the new Reject take. Keep the previous recording/results as history; do not delete the database or repeat the completed A setup. Rejecting a new plan does not undo jobs from an older study.

If the agent performs only one search, that take does not show iterative retrieval. Retain the result and inspect it. Source IDs alone also do not establish correct scientific interpretation: the reviewed B rehearsal contained scientific wording errors, documented in the report/review notes. Do not present the rationale as independently validated science.

## Step 4 — show approval, calculation and self-correction (Clip 3, 1:45–4:45)

**Features 2 and 4: human approval and planning/self-correction.**

**C'S BUTTON: APPROVE AND RUN — after reviewing the displayed settings.**

1. Select **New study**, then paste Input C:

> Compute the 0 K Young's modulus of pristine graphene along the armchair direction using a +/-5% strain window. Use rectangular 3x3 parent cells, seven strain points, in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Report the 2D modulus in N/m and any effective TPa value with its thickness convention.

2. Select **Search papers and plan**. Leave the question and **Approval needed: study plan** visible.
3. Show **Calculations that will run**, its plan ID and the initial **±5%** strain window. Check the requested rectangular 3×3, seven points, CG/500/0.001 settings.
4. Enter **Li Yang** and click **Approve and run** on camera.
5. After completion, show the actual outcome and **Corrections** count. Expand **Step-by-step trace** and slowly follow this sequence:
   - approval of the displayed plan;
   - original `submit_job` and its run ID;
   - `check` showing **FAILED small_cubic_term**;
   - `correction` showing **reduce_strain_range** and the actual changed setting;
   - a new `submit_job` with a different run ID;
   - the new run's passing `check`.
6. Show **Outcome: passed_after_correction** if that is the actual outcome. In the reviewed rehearsal the applied window changed **±5% → ±1%**; use the actual trace if a new take differs.
7. Show the checked N/m result, **Saved data and plots**, the fit plot and at least one output-download control.

The trace supplies the explanation without added text: failed check → changed setting → different job → passing check. Keep the IDs readable. A plan may include an extra relaxation or reuse A's seed; use the actual job sequence rather than expecting a fixed number of runs.

If the app displays **Checked results** after `report_rejected`, retain that real outcome in the recording. Numerical correction and generated-narrative acceptance are separate. The reviewed C rehearsal used this fallback; do not substitute a claim that its narrative passed. Within-scope corrections reuse approval; this take does not claim a second human decision for a costlier revision.

A terminal tour of sandbox metadata is not required in this selected app-only take. The real-Docker mode identifies the execution setup, Input E shows a guardrail engaging, and the source/report contain the sandbox implementation evidence.

## Step 5 — show saved-structure reuse in a new session (Clip 4, 4:45–6:20)

**Feature 3: long-term memory with cross-session persistence.**

**D'S BUTTON: APPROVE AND RUN — after confirming that the saved source is A's checked run.**

1. Switch briefly to the completed Input A tab. Pause on its question, passing standalone relaxation and accepted **SEED_RUN_ID**.
2. Open a fresh browser tab at the same app URL. Keep the same server/runtime/database. A fresh tab establishes a new Streamlit session; confirm the displayed session ID actually differs.
3. Replace `PASTE_SEED_RUN_ID` with A's accepted standalone relaxation ID, then paste Input D:

> In this new study, compute the zigzag Young's modulus of the same pristine graphene sheet from our earlier work. Reuse the checked standalone relaxation PASTE_SEED_RUN_ID as the starting structure. Use rectangular 3x3 parent cells, seven strain points, a +/-1% strain window, in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Explain which earlier experiment was recalled and used.

4. Select **Search papers and plan**.
5. Show the new study/session IDs. Pause on **From earlier studies (long-term memory)**, the recalled notebook entry, the **starts from run** row and the plan's **saved structure** field.
6. Keep A's same source ID readable in the new plan. This is a reused input; the new calculation ID is not the session ID.
7. Enter **Li Yang**, select **Approve and run**, then show the new completed job, passing check and result in the trace/output.

The visible continuity is **A's saved run → different session → same source in the plan → new completed job**. A notebook mention without execution does not show the full reuse. The app has no dedicated file-hash badge; do not invent one. Keep any report-rejection/checked-results fallback visible as the actual outcome.

## Step 6 — show rejection preventing execution, then finish (Clip 5, 6:20–7:05)

**E'S BUTTON: REJECT — then show the matching rejection trace and zero runs.**

1. Select **New study** and paste Input E:

> Plan a pristine graphene relaxation in a rectangular 3x3 parent cell with in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Present the study for my review before running it.

2. Select **Search papers and plan**. Pause on its plan ID and proposed calculations.
3. Enter **Li Yang** and click **Reject** on camera.
4. Show **Outcome: rejected** and **Runs: 0**.
5. Expand **Step-by-step trace**. Pause on the matching `Rejected [plan ID] by Li Yang` row and the final rejected outcome. There should be no `submit_job` for this study.
6. Finish the recording on that result. No closing slide, added caption, narration or evaluation tour is needed.

This is the video's guardrail engagement during normal use. The three real prompt-injection attacks remain documented separately in the evaluation report; they do not all need replaying in this video.

## Step 7 — export and review the actual video

1. Export **MP4**. Do not simply rename a MOV extension.
2. Watch the entire exported file with audio muted. Confirm it is **5–10 minutes**, silent, readable, and shows the actual sequence rather than only completed results.
3. Check that all four features and the rejection/zero-job guardrail can be followed through the native labels and trace.
4. Keep source/run IDs consistent through each clip. Trim idle waiting if useful, without hiding errors or mixing another study's result into a run. Preserve original footage and failed attempts privately.
5. Submit the video alongside the separate source, slide deck, evaluation report and each student's own process log. Those deliverables remain required even though they are not shown inside this video.

Recording instructions and completed rehearsal checks are not a finished video or submission.
