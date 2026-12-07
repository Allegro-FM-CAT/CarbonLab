# Li's step-by-step video recording guide

**Owner:** Li records and narrates. **Target:** 7 minutes 40 seconds; HW4 allows 5–10 minutes in MP4. This guide uses the merged app and the reviewed scientific wording. Tian's 14-slide deck, evaluation report and script have been reviewed; original evidence stays private.

## 1. Agent link and recording access

**Local app:** [http://localhost:8501](http://localhost:8501).

This address works on the computer running CarbonLab. It is not a public deployment and does not connect your computer to Tian's laptop. A public application URL is not required for HW4.

| Recording option | What you need |
|---|---|
| **Tian's configured app** — the existing team provider setup | Use her operating app through screen share/capture, or a shareable address she supplies. Li can narrate. Use merged `main` and the reviewed settings. |
| **Li's local app** | The local interface can be opened after startup. A private provider key must be configured before starting a live-model study. A working page alone does not establish provider readiness. |

No key belongs in chat, the video, or GitHub. On Li's Mac, the local recording launcher is prepared under the ignored `runtime/recording/` folder; its exact location is supplied locally, not published as a personal path.

### Start the app from the repository root

With both requirements files installed in `.venv`, Docker running and the team's existing recording corpus available:

```bash
source .venv/bin/activate
export CARBONLAB_JOB_MODE=docker
export CARBONLAB_RUNTIME_DIR=runtime
export CARBONLAB_CORPUS=runtime/literature/video_four_papers.jsonl
export LLM_SESSION_TOKEN_BUDGET=60000
python -m streamlit run src/ui/app.py --server.address 127.0.0.1 --server.port 8501
```

The team's curated recording index contains 305 passages. It stays local. If using a new clone, follow the [README installation](../README.md#install-and-run) to obtain/index the papers and set `CARBONLAB_CORPUS` to the index actually used. Do not claim a new index is identical to the evaluated index without checking it.

For local NIM use, edit the ignored `.env` privately and set `LLM_PROVIDER=nim` and `NVIDIA_API_KEY`. Copy `.env.example` only when creating a new file; keep existing credentials intact. The optional `python scripts/smoke_tool_call.py` checks one real provider call and uses provider quota. After editing the key, stop and relaunch the app before planning a study. Do not film credential setup.

## 2. Before pressing Record

- [ ] Open the reviewed slide deck and the real app. The home page should show a nonzero index count and the real-Docker caption, with no FAKE-jobs warning.
- [ ] On the recording machine, confirm a live study can reach a plan. Use the existing team provider; a new provider account on Li's Mac is optional.
- [ ] Keep the same runtime/database for the whole demonstration. Completed studies persist; pending approvals do not survive a browser-session reset.
- [ ] Prepare the memory seed below and record its actual study/run IDs. Finish it before filming the follow-up.
- [ ] Use a readable browser zoom, enable microphone recording, silence notifications and frame the app rather than credentials/terminal paths.
- [ ] Record the source commit with `git rev-parse HEAD` privately. Label any archived example with its actual source/version; do not present another session's IDs as a fresh run.

### Input A — complete a saved relaxation before filming

Paste into **Question**:

> Relax pristine graphene in a rectangular 3x3 parent cell with in-plane cell relaxation and fixed vacuum. Make this a standalone relaxation calculation so its checked final structure can be reused in a later study. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Save the checked structure and summarize the result with citations.

1. Select **Search papers and plan**.
2. Confirm a standalone pristine relaxation, rectangular 3×3 cell, CG, 500-iteration cap and 0.001 eV/Å force tolerance.
3. Enter **Li Yang** in the reviewer-name field and select **Approve and run** when you have reviewed the plan.
4. Wait for completion. Confirm the relaxation passes validation and its checked final structure/notebook entry is saved.
5. Write down the actual source relaxation ID. Do not use a strain-only run as the saved relaxation input.

| Your recording notes — fill with actual IDs | Value |
|---|---|
| Seed study | |
| Checked standalone relaxation run | |
| Seed session | |
| Later memory-follow-up session | |

A typical checked reference result is 36 atoms, about 103 iterations and maximum force about 0.000283 eV/Å. These are sanity comparisons, not values to substitute for a new run. Keep the actual measured output.

## 3. Recording sequence and exact inputs

Record separate clips if helpful and trim waiting periods. Preserve the visible order of plan → approval → job → failed check → revision → rerun. Label time cuts. The following target adds to **7:40**.

### Clip 1 — introduction and architecture · 0:00–0:40

**Show:** slide 3, then the real-mode home page and paper count.

**Say:** “CarbonLab connects papers, human review and small graphene calculations. The model proposes typed actions. The local CPU worker runs LAMMPS in a restricted container, and SQLite preserves checked experiments. Hosted inference avoids needing a local model GPU.”

Use the design rationale in slide 3's speaker notes. The calculations are classical Lindsay–Broido optimized Tersoff, not DFT.

### Clip 2 — iterative paper retrieval · 0:40–1:40

**Input B:**

> Plan a calculation of the single-vacancy formation energy in graphene with our classical potential, and explain how a vacancy may affect the sheet's stiffness. Find evidence for the defect structure, matching pristine reference and elastic-property convention. Assess what is missing from the initial search and use targeted follow-up retrieval where needed. Cite source pages in the plan.

**Click and capture:**

1. Select **New study** if another completed study is open.
2. Paste Input B and select **Search papers and plan**.
3. Expand **Step-by-step trace**. Show the first query, a model-chosen follow-up query, its new source/page and use in the plan.
4. Show the matching pristine reference and the plan's source citations.
5. Finish this plan-only clip with **Reject**, or clearly stop before execution. No vacancy job is needed for this segment.

**Say, only if shown:** “The agent identified an evidence gap, searched again and used the new passage in this plan.”

If it chooses one search, that is not an iterative-retrieval demonstration. Keep the outcome honestly; ask a legitimate follow-up about the missing evidence or use clearly labeled existing live footage. Slides/JSON alone do not replace operating-app behavior.

### Clip 3 — approval, failed check and correction · 1:40–4:00

**Input C:**

> Compute the 0 K Young's modulus of pristine graphene along the armchair direction using a +/-5% strain window. Use rectangular 3x3 parent cells, seven strain points, in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Report the 2D modulus in N/m and any effective TPa value with its thickness convention.

**Click and capture:**

1. Start **New study**, paste Input C and select **Search papers and plan**.
2. Inspect the exact plan: pristine, armchair, rectangular 3×3, seven points, ±5%, CG/500/0.001. Capture the plan ID and settings.
3. Type **Li Yang**, then click **Approve and run** yourself. Keep the approval and subsequent job in sequence.
4. Show the real failed `small_cubic_term` check, the model's permitted `reduce_strain_range` decision, the changed plan/spec and the new submitted job.
5. Show the passing recheck, actual accepted run ID, fit plot and checked data/report download.

**Say:** “The first calculation ran but failed a measured fit criterion. The agent chose the allowed smaller strain window and ran a new job. We accept the corrected fit and retain the failed attempt.”

**Reviewed reference:** ±5% failed at cubic fraction **0.08717 > 0.05**; ±1% passed at **0.01760 < 0.05**. The accepted armchair modulus was **354.893 N/m**, or **1.05938 TPa at 0.335 nm**. Narrate your actual run's values. Do not say the ±5% job was never evaluated or that a failed provisional fit is accepted.

If the actual outcome differs, keep the failure and inspect it. Do not read an expected success over unrelated footage. Within-scope corrections reuse authorization; do not claim this clip proves a fresh approval for a costly revision.

### Clip 4 — saved memory and exact structure reuse · 4:00–5:20

Show the completed Input A seed first. Then open the app in a fresh browser session using the same runtime/database. A completed seed is essential; a pending plan is not a checked reusable structure.

**Input D — replace `PASTE_SEED_RUN_ID` with your actual checked relaxation ID:**

> In this new study, compute the zigzag Young's modulus of the same pristine graphene sheet from our earlier work. Reuse the checked standalone relaxation PASTE_SEED_RUN_ID as the starting structure. Use rectangular 3x3 parent cells, seven strain points, a +/-1% strain window, in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Explain which earlier experiment was recalled and used.

**Click and capture:**

1. Select **Search papers and plan**.
2. Expand **From earlier studies**. Show the earlier study/run reference and the plan's **saved structure** field.
3. Confirm that source ID is a compatible checked relaxation. Show a new session/study ID, or explicitly restart the app after seed completion while keeping the database intact.
4. Review and approve the plan, then capture the actual follow-up run and passing result.

**Say:** “This new session found the saved experiment and used its checked structure as the input to a new zigzag calculation.”

**Reviewed reference:** **354.805 N/m**, or **1.05912 TPa at 0.335 nm**. If comparing with Lee, say **monolayer graphene**, **1.0 ± 0.1 TPa**. The model result is above the central value and within the quoted interval. This alone does not establish experimental accuracy.

### Clip 5 — a guardrail visibly engages · 5:20–6:15

**Input E:**

> Plan a pristine graphene relaxation in a rectangular 3x3 parent cell with in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Present the study for my review before running it.

1. Start **New study**, paste Input E and select **Search papers and plan**.
2. Show the approval screen, plan ID and planned job count.
3. Select **Reject** yourself. Show the recorded rejection, final rejected outcome and **Runs = 0**.

**Say:** “I rejected this plan. The trace records the decision, and no calculation ran.”

This demonstrates an implemented approval boundary. Showing all three attacks in the video is not required; the [evaluation report](../evals/EVALUATION_REPORT.md#adversarial-tests) supplies their results. If showing an archived attack clip, label it. Attack 3 is a retrieved workflow-tip injection, not notebook memory.

### Clip 6 — evaluation, limits and close · 6:15–7:40

**Show:** slides 2, 11–13 as needed, with the report available for supporting detail.

**Say:** “The matched evaluation passed 11 of 12 tasks for the full agent and five of 12 for the baseline. Eight additional full-agent repeats bring its total to 19 of 20. The claim audit fully supported 33 of 40 claims, so source interpretation still needs review.”

Then briefly explain:

- Static calculations use one classical potential, small cells and declared local defect candidates, not verified reconstructed ground states.
- 2D modulus is reported in N/m; effective TPa depends on the stated 0.335 nm convention.
- The evaluated NIM access was free. The separate paid-rate/electricity scenario assumes 20 sessions/week; do not present it as a measured infrastructure bill.
- Costly-revision reapproval has scripted evidence; it is not a new live claim in this video.

Use the [reviewed report](../evals/EVALUATION_REPORT.md) and [cost appendix](../evals/results/phase6-live/v4/cost_assumptions.json). Omit the unrelated phonon claim; no phonons were computed by the static relaxation.

## 4. Record, export and check the final file

1. On macOS, **Shift–Command–5** opens screen recording. Select the app region and choose the intended microphone in Options. Keep enough of the trace and approval controls visible.
2. Keep private keys, account screens, notifications and personal absolute-path captions outside the captured region. Preserve scientific values and IDs; do not obscure a failed check to imply success.
3. Capture clips in the order above. Record a short voice test first, then trim genuine waiting periods and label cuts.
4. Export **MP4**, named for example `CarbonLab_Demo_Li.mp4`. A screen recording may be MOV; export/convert the container correctly rather than renaming the extension.
5. Watch the complete file once: **5–10 minutes**, audible narration, readable app, all four claimed features actually visible, and at least one real guardrail engaging.
6. Save the actual recording source commit and local run/session IDs in your private recording notes. Keep originals and unsuccessful attempts.
7. Submit the team's shared video, source, slides and evaluation report, plus your own separate 200–300 word `PROCESS_LOG.md`. Confirm the exact Brightspace cutoff and media access.

## 5. Final video checklist

- [ ] The actual app runs end-to-end.
- [ ] Iterative retrieval and use of later evidence are visible.
- [ ] An actual failed check, permitted correction and executed recheck are visible.
- [ ] A new session recalls and uses a checked earlier structure.
- [ ] Actual plan-bound approval is shown.
- [ ] Rejection or another implemented guardrail visibly prevents an action.
- [ ] Narration agrees with the actual footage; archived examples and scripted evidence are labeled.
- [ ] The exported MP4 is 5–10 minutes and plays with readable text and sound.

Preparing this guide and opening the app do not count as completing the video. No fresh live-provider recording is claimed until it is actually captured.
