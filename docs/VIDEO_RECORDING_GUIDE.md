# Li's silent, app-only video recording guide

**Owner:** Li. **Updated:** December 7, 2026, Pacific. **Selected format:** screen recording of CarbonLab, **no slides, no recorded audio and no added captions, subtitles or title cards**. Target about **7:05**; HW4 permits a **5–10-minute MP4**.

Use the [manual rehearsal](MANUAL_REHEARSAL.md) for the detailed click-by-click sequence. This guide maps the required evidence, gives the same exact inputs and explains the display/export choices. No application code changes are needed for this format.

**Button reminder:** A setup → **Approve and run** if needed; B research → **REJECT**; C correction → **Approve and run**; D memory reuse → **Approve and run**; E guardrail → **REJECT**. If A is already complete, keep the checked seed. B is a plan-only clip, so do not approve its proposed vacancy calculations. Use the manual's [decision table](MANUAL_REHEARSAL.md#which-button-do-i-click) while filming.

## 0. Requirements and visible evidence

HW4 Section 6, pages 8–9, and Section 8, page 12, require the video to show the operating app end-to-end, all claimed advanced features triggering and at least one implemented guardrail engaging. The description does not specify slides, narration, audio or added captions in the video. Presentation clarity still matters, so the selected format uses readable native questions, controls, tables, plots and traces.

| Claimed feature / requirement | What to leave visible in the app |
|---|---|
| **1. Agentic RAG with iterative retrieval** | Input B: initial search → `search_again` decision → follow-up search/source → later evidence cited in the plan. |
| **2. Human-in-the-loop approval** | Input C/D: exact plan ID/settings → Li's **Approve and run** → submitted numerical job. Input E shows the rejection path. |
| **3. Long-term memory across sessions** | Input A's checked source run → different session → **From earlier studies**, matching **starts from run / saved structure** → actual new completed Input D job. |
| **4. Multi-step planning with self-correction** | Input C: failed `small_cubic_term` → permitted `reduce_strain_range` → changed setting → different job → passing recheck. |
| **End-to-end operation** | A question leads through research, planning, approval, real calculation, checks and displayed saved outputs. |
| **Guardrail engaging** | Input E: recorded rejection of the displayed plan → **Outcome: rejected**, **Runs: 0**, no job submission. |

**Separate deliverables:** the 10+ slide presentation still covers architecture/design, capabilities/limitations, safety, results and future work. The evaluation report still contains quantitative results with sample size/date, three actual attacks with traces and mitigations, failure analysis and token/weekly-cost analysis. Each member submits an individual process log. There is no need to repeat these documents in the video. Source code corroborates implementation; it does not replace the operating-app demonstration or measured report evidence.

### Make the silent interface understandable

- Start each study with its actual question visible. This explains the requested task without an added title card.
- Use a wide window and readable zoom. Widen the trace's **what happened** column or scroll horizontally so a key query, changed setting or source ID is not cut off.
- Move slowly between the plan, trace and result. Pause on important rows for roughly 5–8 seconds as a practical starting point; longer text needs longer. This is a viewing suggestion, not an assignment timing rule.
- Leave the native **Approval needed**, **Corrections**, **Outcome**, **From earlier studies**, **Cited passages** and **Runs** labels visible with their associated evidence.
- For correction, show the failed and passing run IDs with the intervening revision. For reuse, show the same source run ID and a different session/new job.
- Keep the actual failure and fallback outcomes. A clean recording means an understandable sequence, not hiding unsuccessful attempts.

### Operator background, not text to add to the video

Graphene is a one-atom-thick carbon sheet. Relaxation prepares its atom arrangement; Young's modulus measures stiffness; strain is relative stretching/compression. Use the actual plot's labels and units. N/m is the principal sheet-stiffness unit; an effective TPa value depends on the stated 0.335 nm thickness convention.

The connected workflow shows team scope through behavior: Tian's research/approval/memory workflow calls Li's numerical worker and validation; a measured failure changes the agent's next action; a saved experiment supplies a later calculation. A separate team-credit clip is not required. Individual contributions remain documented in the process logs and repository.

**Deployment remains accurately described in the README and presentation:** an HW4 alternative local topology, with host Streamlit/LangGraph, persistent SQLite/files, restricted Docker numerical execution and a single hosted NVIDIA NIM model. This is not OpenClaw Path 3, a wholly containerized app, hybrid model routing or multi-agent A2A. The app sidebar shows the real model during an active study and identifies real-Docker mode; computation and executed cross-session reuse provide runtime support for the described deployment. No slide or spoken architecture tour is needed inside this video.

## 1. Agent link and recording access

**Local app:** [http://localhost:8501](http://localhost:8501). It works on the machine running CarbonLab. A public application URL is not required.

Use the already configured local app for rehearsal. If a restart is needed, start it from the repository root with the declared dependencies installed, Docker available and the team corpus present:

```bash
source .venv/bin/activate
export CARBONLAB_JOB_MODE=docker
export CARBONLAB_RUNTIME_DIR=runtime
export CARBONLAB_CORPUS=runtime/literature/video_four_papers.jsonl
export LLM_SESSION_TOKEN_BUDGET=60000
python -m streamlit run src/ui/app.py --server.address 127.0.0.1 --server.port 8501
```

The prepared recording index has 305 passages. A new clone follows the [README installation instructions](../README.md#install-and-run) and uses its actual indexed corpus. NIM credentials belong only in the ignored local `.env`; do not display that file. Do not restart a session with a pending approval. Completed studies/files persist in the runtime/database.

## 2. Prepare before recording

1. Confirm real-Docker mode and the expected paper count. During a study, confirm the actual model label.
2. Keep a checked standalone Input A relaxation as the memory seed. If A is already complete, use it rather than rerunning solely for these documentation changes.
3. Keep A's completed tab open and privately note its actual study/session/run IDs. Use another browser tab for the filmed sequence.
4. Frame the app, silence notifications and set a readable zoom. Do not show keys, account screens or personal filesystem paths.
5. Set **Shift–Command–5 → Options → Microphone → None**. Disable system-audio capture too if your chosen recorder offers it.
6. Record the source commit privately. This guide does not operate the app, approve work or run simulations on Li's behalf.

### Input A — checked memory seed, prepared before the filmed sequence

> Relax pristine graphene in a rectangular 3x3 parent cell with in-plane cell relaxation and fixed vacuum. Make this a standalone relaxation calculation so its checked final structure can be reused in a later study. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Save the checked structure and summarize the result with citations.

Review the standalone pristine `relax` plan: rectangular 3×3, 36 atoms, CG/500/0.001, in-plane relaxation on, fixed vacuum. Enter **Li Yang** and manually select **Approve and run**. Save the final passing standalone relaxation ID as **SEED_RUN_ID**, not a strain-series ID. Keep the passing result/notebook and original tab available.

The previous checked rehearsal produced about 103 iterations and a final maximum force of 0.000283 eV/Å. These are comparisons only; use the actual result, not substituted expected numbers.

## 3. Recording sequence and exact inputs

| Segment | Target time | App content |
|---|---|---|
| 1. Open the app | 0:00–0:25 | Native CarbonLab title, paper count, real-job mode and question field. |
| 2. Input B | 0:25–1:45 | Iterative retrieval and later cited evidence; reject the plan-only study. |
| 3. Input C | 1:45–4:45 | Plan → approval → calculation → failed check → correction → passing rerun → plot/output. |
| 4. Input D | 4:45–6:20 | Show A's checked source, then a different session that actually reuses it. |
| 5. Input E | 6:20–7:05 | Reject a displayed plan, show its rejection trace and zero jobs, then stop. |

These are editing targets, not mandatory durations. Keep the final video within 5–10 minutes. Trim idle waits if useful while preserving the actual evidence and its order; no added text or transition cards are needed.

### Clip 1 — the app opening · 0:00–0:25

Start on the real home page. Leave **CarbonLab**, **Graphene research agent**, **Indexed paper passages**, the real-Docker message and **Question** readable. Continue to B. Do not open a slide deck or add an introduction card.

### Clip 2 — iterative retrieval · 0:25–1:45

**B'S BUTTON: REJECT.** Show the searches and cited plan first; do not click **Approve and run** in this clip.

**December 7 recording clarification:** B now requests only the two matching relaxations and a qualitative discussion of stiffness. Two earlier attempts proposed incomplete extra strain jobs and ended with no valid plan. Their original traces are retained. C separately demonstrates numerical stiffness and self-correction. A valid B plan must still pass the normal checks and await your decision; choose **Reject** for this plan-only clip.

**Input B:**

> Plan a calculation of the single-vacancy formation energy in graphene with our classical potential. Include only a matching pristine relaxation and a single-vacancy relaxation in the same cell. Explain the possible effect on stiffness qualitatively from the papers; do not add a modulus or strain-energy calculation to this plan. Find evidence for the defect structure, matching pristine reference and elastic-property convention. Assess what is missing from the initial search and use targeted follow-up retrieval where needed. Cite source pages in the plan and present it for my review before execution.

1. Select **New study** if an earlier study is open, paste Input B, then select **Search papers and plan**.
2. Show the resulting plan and open **Step-by-step trace**.
3. Pause on the initial search, a model-selected `search_again` query, and the follow-up search's source/page.
4. Show that later source actually cited in the plan and open its **Cited passages** entry. User settings remain user settings; do not imply a paper selected them.
5. Enter **Li Yang** and click **Reject**. Show **Outcome: rejected**, **Runs: 0**, and the matching rejection row in the trace, with no `submit_job` for this B study.
6. End the B clip, then select **New study** for C. If this is a retake after an approved B, preserve the earlier results and use a new study; A does not need to be repeated.

A one-search result does not show iterative retrieval. The reviewed B rehearsal had three search rounds and later-evidence use, but also source-interpretation errors; the report/review notes preserve those limitations. Do not present retrieved text or generated rationale as automatically verified science.

### Clip 3 — approval, execution and correction · 1:45–4:45

**C'S BUTTON: APPROVE AND RUN**, after reviewing the exact plan/settings.

**Input C:**

> Compute the 0 K Young's modulus of pristine graphene along the armchair direction using a +/-5% strain window. Use rectangular 3x3 parent cells, seven strain points, in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Report the 2D modulus in N/m and any effective TPa value with its thickness convention.

1. Start **New study**, search/plan, and show **Approval needed: study plan**, its plan ID and the exact **±5%** starting window.
2. Review the requested rectangular 3×3, seven-point, CG/500/0.001 settings. Show the actual scheduled rows, including any extra standalone relaxation or selected saved source.
3. Enter **Li Yang** and click **Approve and run** on camera.
4. After completion, slowly show the trace rows: `approval` → original `submit_job` → **FAILED small_cubic_term** → `correction: reduce_strain_range` and changed setting → different `submit_job` → passing `check`.
5. Show the actual outcome, **Corrections** count, checked N/m result, fit plot and saved-output controls.

**Reviewed numerical reference:** the applied window narrowed from ±5% to ±1%, and the accepted armchair stiffness was 354.893 N/m (1.05938 TPa at 0.335 nm). Preserve the actual values/outcome of the take. Passing checks establish defined numerical conditions, not experimental accuracy.

The C rehearsal retained an extra relaxation, one failed strain run and a passing corrected strain run. Do not force a fixed job count in a new take. Its generated narrative was rejected and **Checked results** were saved; keep that distinction visible if it occurs again. The within-scope revision reused authorization; it does not demonstrate a new approval for a costlier change.

#### Show sandbox safety within Clip 3

**No terminal or metadata tour is needed in this selected app-only video.** Keep the actual real-Docker mode and numerical execution visible. Input E provides the explicit guardrail-engagement demonstration. Sandboxing itself remains required for this code-execution system and is corroborated by the runner/worker implementation and recorded isolation evidence in the submitted source/report.

The worker has no outbound network, a read-only root, non-root execution, scoped input/output and CPU/memory/time limits. These apply to numerical execution, not the host app's LLM connection. A successful short job does not demonstrate a timeout firing. The UI's mode message alone is not proof of every isolation setting.

### Clip 4 — new-session saved-structure reuse · 4:45–6:20

**D'S BUTTON: APPROVE AND RUN**, after checking A's saved source ID.

Show A's completed standalone relaxation and its accepted **SEED_RUN_ID** in the retained seed tab. Open a fresh app tab using the same server/runtime/database.

**Input D — replace the placeholder with A's actual accepted relaxation ID:**

> In this new study, compute the zigzag Young's modulus of the same pristine graphene sheet from our earlier work. Reuse the checked standalone relaxation PASTE_SEED_RUN_ID as the starting structure. Use rectangular 3x3 parent cells, seven strain points, a +/-1% strain window, in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Explain which earlier experiment was recalled and used.

1. Select **Search papers and plan**. Show the new study and different session IDs.
2. Pause on **From earlier studies (long-term memory)**, its recalled notebook entry, **starts from run** row and the plan's **saved structure** field.
3. Keep the source run ID readable so it can be matched to A. The calculation ID and session ID are different identifiers.
4. Enter **Li Yang** and approve the actual plan. Show its new job/run ID, passing check and checked result.

A notebook mention alone is insufficient to demonstrate executed reuse. The same saved source must supply an actual new job. The app has no dedicated hash-verification badge. If the report checker uses a checked-results fallback, retain it rather than implying the generated narrative passed.

**Reviewed numerical reference:** zigzag stiffness 354.805 N/m (1.05912 TPa at 0.335 nm). Use actual take values.

### Clip 5 — rejection blocks execution · 6:20–7:05

**E'S BUTTON: REJECT**, then show its recorded rejection and zero runs.

**Input E:**

> Plan a pristine graphene relaxation in a rectangular 3x3 parent cell with in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Present the study for my review before running it.

1. Start **New study**, select **Search papers and plan** and show its plan ID and proposed jobs.
2. Enter **Li Yang** and select **Reject** on camera.
3. Show **Outcome: rejected** and **Runs: 0**.
4. Expand **Step-by-step trace** and pause on **Rejected [matching plan ID] by Li Yang** and the final rejected outcome. This study must have no `submit_job`.
5. Stop on the result. There is no Clip 6, slide tour, evaluation closing, added caption or narration in this chosen format.

This normal-use approval test demonstrates a guardrail engaging. The three actual prompt-injection attacks are documented separately in the [evaluation report](../evals/EVALUATION_REPORT.md#adversarial-tests); replaying all of them is not a video requirement.

## 4. Record, export and check the final file

1. Use **Shift–Command–5**, choose the app recording region and set **Options → Microphone → None**. Disable system-audio capture if the recorder offers it.
2. Record the app interactions above without slides or added captions. The existing interface supplies the written questions and trace descriptions.
3. Preserve the real plan/approval/job/check/correction order and the matching source/new-session evidence. Do not splice an unrelated run into a result. Keep original footage and failed attempts privately.
4. Export a valid **MP4**, for example `CarbonLab_Demo_Li.mp4`. Convert a MOV correctly rather than renaming its extension.
5. Watch the complete exported file with audio muted. Confirm 5–10-minute duration, readable native text and all required behavior. Do not pad a short video with blank screens; allow time to read real evidence.
6. Privately save the actual source commit and run/session IDs from the recording.
7. Submit the shared source, MP4, separate slide deck and evaluation report, plus each student's individual process log. Check the exact Brightspace cutoff and media access.

## 5. Final video checklist

- [ ] The selected format is app only, no slide footage, no recorded audio and no added captions/subtitles/title cards.
- [ ] The exported file is a playable 5–10-minute MP4.
- [ ] Questions, controls, relevant settings, IDs and trace rows are readable without narration.
- [ ] B shows the initial search, a follow-up decision/search and later evidence used in the plan.
- [ ] C shows the displayed plan, Li's approval and a real numerical job.
- [ ] C shows a failed check, a permitted revision, a different job and its passing recheck.
- [ ] The final checked numerical result, plot and saved-output controls are visible.
- [ ] A's checked source ID, D's different session and matching source field are visible.
- [ ] D actually executes a new calculation using that saved source.
- [ ] E shows the matching rejection trace, rejected outcome and zero submitted jobs.
- [ ] The visible outcomes are honest, including any narrative rejection/checked-results fallback.
- [ ] No keys, account screens or personal filesystem paths appear.
- [ ] Separate slides/report retain their required topics and detailed evidence; neither is removed from the submission.
- [ ] The final file was personally watched end to end; recording instructions/rehearsal evidence are not marked as a finished submission.
