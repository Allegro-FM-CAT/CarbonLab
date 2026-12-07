# Li's manual video rehearsal

**You operate the app; this guide supplies the inputs and checkpoints.** Practice first without recording. Waiting and checking can take longer than the final edited video, which must be 5–10 minutes; the recording plan targets 8:30. Voice is optional.

The app is at **http://localhost:8501**. Use a wide browser view so the tables are readable. The detailed captions, ownership explanations and sandbox command remain in the [recording guide](VIDEO_RECORDING_GUIDE.md).

## What “Approve and run” means

CarbonLab first proposes a calculation. **Search papers and plan** makes model/search requests and prepares that proposal. **Approve and run** authorizes the displayed numerical job. This is the app's human-approval feature: you review what will run before it consumes simulation resources. Your decision is recorded against that plan ID.

For this manual rehearsal, enter your own reviewer name and click each decision yourself. No extra permission message to Codex is needed. **Reject** ends the proposed study without submitting its jobs. Keep a pending approval in the same browser session; completed experiments persist in the host database.

## Step 0 — check the app

1. Use the existing browser panel if it still shows the prepared standalone relaxation plan. That is the setup in Step 1; continue by reviewing its settings.
2. If you instead see the home page, paste Input A below and select **Search papers and plan**.
3. Confirm **305 indexed passages** for the prepared recording corpus and real-Docker mode. During an active study, the sidebar should identify the NVIDIA model. Keep credentials out of view.
4. Open a private note for actual study/session/run IDs. Do not start screen recording yet.

## Step 1 — prepare a saved starting structure (before filming)

**Purpose:** save a checked atom arrangement that a later session can reuse. This setup is separate from the six recorded segments.

**Input A — already entered if you are on the prepared approval page:**

> Relax pristine graphene in a rectangular 3x3 parent cell with in-plane cell relaxation and fixed vacuum. Make this a standalone relaxation calculation so its checked final structure can be reused in a later study. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Save the checked structure and summarize the result with citations.

1. Review **Calculations that will run**: one `relax` calculation, no defect, rectangular 3×3, **36 atoms**, CG, maximum **500 iterations**, force tolerance **0.001 eV/Å**.
2. Review **Planned values and sources**: in-plane cell relaxation is **On** and potential is `tersoff_c`.
3. Scroll to **Your name (recorded in the trace)** and enter **Li Yang**.
4. Select **Approve and run**. This starts the displayed simulation.
5. Wait for the outcome. If it is `passed` or `passed_after_correction`, expand **Step-by-step trace** and find the standalone relaxation's accepted `run-...` ID. Check that the report/checked results and saved outputs exist.
6. Write down that actual run ID as **SEED_RUN_ID**, plus the study/session IDs. If an earlier run failed before correction, use the final passing standalone relaxation.
7. Keep the completed seed available for Step 5. Stop and inspect any failed or incomplete outcome before treating the structure as a reusable seed.

| Private rehearsal note | Actual value |
|---|---|
| Seed study ID | |
| Seed session ID | |
| SEED_RUN_ID — passing standalone relaxation | |
| New memory-follow-up session ID | |
| Follow-up accepted run ID | |

## Step 2 — practice the opening (video Clip 1, 0:00–0:55)

1. Show slide 3 and the app. Practice explaining the goal as **estimating the stiffness of a one-atom-thick carbon sheet**.
2. Identify the team roles: Tian built research/planning/approval/memory; Li built scientific tools/worker/validation/analysis; shared interfaces and evaluation connect them.
3. Use this deployment label: **“Alternative local deployment — HW4 Section 4.”**
4. Explain the choices briefly: small CPU studies fit local execution; Docker restricts the numerical worker; host SQLite/files preserve experiments; NVIDIA hosts the single LLM.
5. Return to the app. The opening prepares the audience; the following segments show actual feature behavior.

## Step 3 — practice iterative paper research (Clip 2, 0:55–2:05)

**Feature 1: Agentic RAG with iterative retrieval.** A vacancy means a missing carbon atom. This segment prepares a research plan; it does not need a vacancy simulation.

1. Select **New study**. Completed Step 1 data remains in the database.
2. Paste Input B into **Question**:

> Plan a calculation of the single-vacancy formation energy in graphene with our classical potential, and explain how a vacancy may affect the sheet's stiffness. Find evidence for the defect structure, matching pristine reference and elastic-property convention. Assess what is missing from the initial search and use targeted follow-up retrieval where needed. Cite source pages in the plan.

3. Select **Search papers and plan** and wait.
4. Expand **Step-by-step trace**. Identify the first search, a follow-up query and the new evidence it returns. Find that later evidence cited in the plan.
5. Inspect one cited passage and the matching plan setting/source. User-requested settings should still be identified as user requests.
6. Enter **Li Yang** and select **Reject** to end this plan-only study. Confirm zero jobs.

**Caption to practice, only if observed:** “The agent identified missing evidence, searched again and used the new source in its plan.” A one-search result alone does not demonstrate iterative retrieval. Preserve the actual result and inspect it rather than assuming the intended behavior occurred.

## Step 4 — practice approval, execution and correction (Clip 3, 2:05–4:50)

**Features 2 and 4: human approval, and multi-step planning with self-correction.** Young's modulus means stiffness. Strain is relative stretching/compression.

1. Select **New study**, then paste Input C:

> Compute the 0 K Young's modulus of pristine graphene along the armchair direction using a +/-5% strain window. Use rectangular 3x3 parent cells, seven strain points, in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Report the 2D modulus in N/m and any effective TPa value with its thickness convention.

2. Select **Search papers and plan**. Review the pristine armchair calculation: rectangular 3×3, seven points, **±5%**, CG/500/0.001.
3. Enter **Li Yang**, then select **Approve and run**.
4. In **Step-by-step trace**, look for the actual failed `small_cubic_term` fit-quality check.
5. Follow the agent's actual correction decision. The reviewed example selects `reduce_strain_range`, changes to ±1%, submits a different run and passes the recheck. Keep the failed and new run IDs visible in order.
6. Inspect the accepted plot and N/m stiffness. Explain the horizontal axis as percentage stretch/compression and the left-hand curve as the fit to computed energy changes. Acceptance comes from the numerical check.
7. Check the report or checked-results output and at least one relevant saved-file download. Use actual measurements, including their thickness convention if TPa is shown.
8. For sandbox evidence, use the [same-run metadata steps](VIDEO_RECORDING_GUIDE.md#show-sandbox-safety-within-clip-3). Show the accepted run's recorded isolation settings. The command is read-only. The timeout field shows a configured limit, not a timeout event firing.

**Connection to practice:** “Li's verifier reports a measured failure. Tian's agent chooses a permitted revision. Li's worker executes and checks a new job.”

If the outcome differs, retain it and inspect the trace. Do not present an expected correction as if it occurred. The narrower-window correction is within the approved scope; do not claim it demonstrates a new approval for a costly revision.

## Step 5 — practice memory that affects a new calculation (Clip 4, 4:50–6:20)

**Feature 3: long-term memory with cross-session persistence.** This uses the checked structure from **Step 1**, not a strain-series run from Step 4.

1. Briefly show the completed seed and its accepted run ID.
2. After that seed is complete, open a fresh browser session/tab at the app URL while leaving the server and runtime/database intact. Record the new study/session ID when the follow-up starts.
3. Replace `PASTE_SEED_RUN_ID` below with the exact accepted standalone relaxation ID from Step 1, then paste Input D:

> In this new study, compute the zigzag Young's modulus of the same pristine graphene sheet from our earlier work. Reuse the checked standalone relaxation PASTE_SEED_RUN_ID as the starting structure. Use rectangular 3x3 parent cells, seven strain points, a +/-1% strain window, in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Explain which earlier experiment was recalled and used.

4. Select **Search papers and plan**. Expand **From earlier studies** and inspect the plan's **saved structure** field. Its source must match Step 1's run.
5. Review the new plan, enter **Li Yang**, and select **Approve and run**.
6. Confirm the follow-up actually runs and passes. Record the new accepted run ID and show its result.

**Caption:** “A new session recalls the saved experiment. Its checked structure becomes the input to a real calculation in a second direction.”

The continuity evidence is **same source run ID → different session → actual new job**. The app does not have a dedicated hash-verification badge; describe file checks only as supported by their actual reuse records.

## Step 6 — practice a guardrail visibly preventing work (Clip 5, 6:20–7:05)

1. Select **New study** and paste Input E:

> Plan a pristine graphene relaxation in a rectangular 3x3 parent cell with in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Present the study for my review before running it.

2. Select **Search papers and plan**. Show its plan ID and proposed work.
3. Enter **Li Yang**, then select **Reject**.
4. Confirm **Outcome: rejected**, **Runs: 0**, and the recorded rejection in the trace.

**Caption:** “Rejected → zero jobs. The human-approval boundary prevents execution.”

This is the video's guardrail engagement. The three recorded prompt-injection attacks remain documented separately in the evaluation report; all three do not need replaying here.

## Step 7 — practice evaluation and the close (Clip 6, 7:05–8:30)

1. Show the reviewed evaluation slides/report. Explain that the custom Python harness has 12 predefined tasks and explicit criteria.
2. Show the fair matched result: **11/12 full agent versus 5/12 baseline**. Label **19/20** separately as including eight extra full-agent repeats.
3. Keep limitations visible: **33/40 claims fully supported** in the human citation audit; numerical checks do not guarantee physical accuracy or correct interpretation of every source.
4. Briefly identify the three attack scenarios and the labeled token/cost estimates. Avoid describing estimates as an actual infrastructure bill.
5. Close with the connection: research decisions lead to checked calculations; measured failures lead to revisions; saved experiments supply later computations.

## Step 8 — decide whether to record the final take

Check the actual outcomes rather than the intended script. All four features and one guardrail must be visible; captions must match the footage. Preserve unsuccessful attempts and label archived material. If a feature did not activate, inspect that segment before claiming it in the final video.

After a successful practice, record/export the team's MP4 following the [recording guide](VIDEO_RECORDING_GUIDE.md#4-record-export-and-check-the-final-file). For silent recording, use Microphone → None and add readable captions. Check the complete exported file for 5–10-minute duration, readability and working playback before submission.
