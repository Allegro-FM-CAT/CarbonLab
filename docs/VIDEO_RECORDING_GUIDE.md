# Li's step-by-step video recording guide

**Owner:** Li records; voice narration is optional. **Updated:** December 7, 2026. **Target:** 8 minutes 30 seconds; HW4 allows 5–10 minutes in MP4. The extra explanation time introduces the science and makes the two-person integration visible. This guide uses the merged app and reviewed scientific wording. Tian's 14-slide deck, evaluation report and script have been reviewed; original evidence stays private.

**For hands-on practice:** use [Li's manual rehearsal](MANUAL_REHEARSAL.md). It lists what you type/click and check in order. You operate the app; “Approve and run” authorizes that displayed simulation plan as part of the application's human-in-the-loop feature.

**Requirement check:** HW4 Section 6 (pages 8–9) and Section 8 (page 12) require a 5–10-minute MP4 showing the operating app end-to-end, every claimed advanced feature triggering, and at least one implemented guardrail engaging. They do not explicitly require voice narration or audio. The rubric also assesses clear communication to a technical audience. For a silent recording, short captions or title cards are recommended to identify each feature and explain the visible result; they must accompany actual app behavior. The optional caption/voiceover text below can be shortened for readability.

## 0. Explain the task and the team integration first

Assume the grader understands software and agents but has not studied materials science. Lead with the question, the agent's decision and the visible evidence. Introduce scientific terms when they first appear; avoid reading all calculation settings aloud or showing a full glossary on screen.

**Main demonstration question:** “Can an agent estimate the stiffness of an atomically thin carbon sheet, detect an unsuitable calculation setting, fix it within limits, and use a saved experiment in a later study?”

### Plain-language meanings for the operator

| Term seen in the app | Short explanation for the grader |
|---|---|
| Graphene | A sheet of carbon atoms one atom thick. We simulate a small repeating piece. |
| Pristine / vacancy | An intact sheet / a sheet with an atom missing. The paper-search clip considers a missing atom; the main stiffness demo uses the intact sheet. |
| Formation energy | The calculated energy cost of introducing a defect, using a matching intact model and a stated reference for the removed atom. |
| Relaxation | Let the computer adjust atom positions and the in-plane cell until residual forces are small. This prepares a starting structure. |
| Young's modulus | A measure of stiffness: how strongly the sheet resists a small stretch. It is not the force needed to break the sheet. |
| Strain, ±5% or ±1% | The relative change in length. Positive is stretching; negative is compression. |
| Potential | The fixed mathematical model used to calculate atomic energies and forces. The LLM chooses permitted settings; LAMMPS computes the numbers. |
| Validation | Numerical quality checks on a run. Passing does not by itself establish experimental accuracy. |
| Armchair / zigzag | Two directions within the same carbon sheet. No crystallography background is needed to follow the reuse demonstration. |

Use **stiffness in N/m** as the main scientific output. If displaying an effective TPa value, keep its assumed **0.335 nm thickness** visible; that is a reporting convention. The main grading evidence is the operating workflow and its checks, not a claim of discovering a new material.

### Show connected contributions

Use a short title card or caption sequence in Clip 1:

> Tian: research planning, paper retrieval, approval interface and persistent memory.
>
> Li: simulation tools, restricted worker, numerical validation and analysis.
>
> Shared: interface contracts, integration through one experiment store, and joint evaluation.

Then show this flow, either on the architecture slide or as a simple caption sequence:

**Tian's agent → shared plan → human approval → Li's worker/checks → if a check fails, Tian's correction decision → Li's rerun/analysis → saved experiment → later study.**

The ownership labels describe development contributions, not two independent runtime agents. Do not label the project as A2A collaboration; that is not one of the four claimed features.

| Claimed advanced feature | Visible evidence | Two-person connection to make explicit |
|---|---|---|
| **1. Agentic RAG with iterative retrieval** — Clip 2 | Follow-up search adds evidence that is used in a cited plan | Tian's research workflow produces a plan using the shared scientific settings and supported tools. This clip is plan-only. |
| **2. Human-in-the-loop approval workflows** — Clips 3 and 5 | Reviewed plan runs after approval; rejected plan submits zero jobs | Tian's reachable approval form controls access to Li's execution tools. |
| **3. Long-term memory with cross-session persistence** — Clip 4 | New session → earlier checked run ID → saved structure in new plan → executed follow-up | Tian's recall supplies the source; Li's reuse guards verify it and the worker uses its actual structure. |
| **4. Multi-step planning with self-correction** — Clip 3 | Measured failed check → model-selected permitted revision → actual new job → passing recheck | Li's validation result changes Tian's next decision, which sends a revised request back to Li's worker. |

Feature numbers follow this claim list; clip numbers follow the demonstration order. All four features must be visible in the final video.

### Describe deployment and inference accurately

**HW4 deployment category:** **alternative local deployment topology**, under Section 4, pages 5–6. Path 3 is specifically OpenClaw-based; our controller is LangGraph/Streamlit. Use the alternative-topology provision and its actual justification. Keep the architecture rationale in both the [README](../README.md#deployment-choice-and-rationale) and submitted technical presentation; the reviewed deck's slide 3 notes already explain the choices. If exporting slides without notes, retain that explanation visibly in the presentation. No slide file is changed by this guide update.

**Recording setup:** local deployment with a single hosted NVIDIA NIM LLM, `nvidia/nemotron-3.5-lightning-30b-a3b`. The app makes multiple calls to the same configured model for research/planning, permitted corrections and reporting. Streamlit, retrieval, SQLite, analysis and the restricted numerical worker run locally. LAMMPS is a numerical simulator, not a second LLM.

The provider adapter can be manually configured for alternatives such as Gemini or Ollama, but the demonstrated/evaluated setup uses NIM. There is no intelligent cloud/local model router. LangGraph's workflow routing chooses the next step, such as another retrieval or a correction; it does not select a different inference provider. Do not count hybrid cloud-local inference as a fifth feature. HW4 Section 3, page 3 explicitly allows a single LLM when other menu features meet the minimum.

**Copy-ready deployment label:** “HW4 alternative deployment: local LangGraph/Streamlit + persistent SQLite + restricted Docker simulation worker + hosted NVIDIA NIM.”

Use these short explanations alongside the matching component of slide 3 or as editing overlays:

| Design choice | Why we chose it | Runtime evidence later in the video |
|---|---|---|
| Local app and CPU calculations | The tested laptop can handle our bounded, small-cell studies and provide an accessible approval interface. | Clip 3: the reviewed plan leads to an actual completed numerical job and displayed results. |
| Restricted Docker worker | Package the numerical environment and constrain its network, privileges, files and resource use. | Clip 3: show isolation metadata from that same run, rather than only the Docker caption. |
| Persistent host SQLite/files | Keep checked experiments after a worker exits and across user sessions. | Clip 4: a new session recalls Input A and executes a follow-up using its saved structure. |
| Hosted NVIDIA model | Avoid loading an LLM locally or needing a local model GPU. | Identify NIM in the architecture; when a study is active in Clip 3, the sidebar displays the actual model name. Do not film credentials. |

This explanation and evidence fit within the existing **8:30** plan: name/explain the topology in Clip 1, then show execution/isolation and persistence in Clips 3–4. The whole application is not inside Docker; only the numerical worker is. The new captions are recording overlays, not existing app controls.

### Demonstrate depth beyond one successful clip

The video is a concise runtime example. Explain that the feature behavior is enforced by connected code and supported by the recorded evaluation; the clip alone does not establish general reliability.

| Feature | Depth evidence available beyond the new recording |
|---|---|
| Iterative RAG | Model-selected follow-up decisions, bounded retrieval rounds, source/page citations and R1's later-round evidence use. A one-search run alone does not demonstrate this feature. |
| Human approval | Reachable review form, execution checks and recorded Approve/Reject outcomes. The costly-revision reapproval branch has separate scripted evidence; do not label it live. |
| Persistent memory | Reopened database/new-session checks, I3's executed saved-structure reuse, P1 recall and guards for identity, validation and unchanged files. |
| Self-correction | Measured failures and permitted revisions connected to actual reruns. Historical v4 records show executed correction in **3/3 I2 trials and 3/3 S3 trials**. These are recorded results, not new rehearsal scores. |

Use the [reviewed evaluation report](../evals/EVALUATION_REPORT.md#feature-activation) and [four-feature depth review](../evals/FEATURE_DEPTH_REVIEW.md) for evidence and limits. The latter derives feature-specific counts from the existing v4 records, including narrow retrieval/reuse samples and the known first-proposal memory miss; it is not a fresh live run. Keep the matched 12-task comparison, three actual injection scenarios, failed attempts and the **33/40** fully supported citation audit in context. Papa's rule supports concentrating on these four connected features; adding another provider or a routing feature is not needed to meet our chosen scope.

The video contains separate, labeled studies. Input B is paper search and planning; Input C is the main correction study; Input D reuses the completed **Input A** structure in a new session; Input E demonstrates rejection. Do not imply that all clips are one study, or that Input D reuses a structure from Input C.

## 1. Agent link and recording access

**Local app:** [http://localhost:8501](http://localhost:8501).

This address works on the computer running CarbonLab. It is not a public deployment and does not connect your computer to Tian's laptop. A public application URL is not required for HW4.

| Recording option | What you need |
|---|---|
| **Tian's configured app** — the existing team provider setup | Use her operating app through screen share/capture, or a shareable address she supplies. Add captions or optional narration. Use merged `main` and the reviewed settings. |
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
- [ ] Prepare the short science explanations and contribution captions. Treat them as video overlays/title cards, not existing buttons or labels in the app.
- [ ] Use a readable browser zoom, silence notifications and frame the app rather than credentials/terminal paths. For a silent recording, leave the microphone off and prepare short captions; enable the microphone only if choosing narration.
- [ ] Record the source commit with `git rev-parse HEAD` privately. Label any archived example with its actual source/version; do not present another session's IDs as a fresh run.

### Input A — complete a saved relaxation before filming

**Plain-language purpose:** prepare and save the atom arrangement once, so a later session can use the same checked starting material. In Clip 4, show its saved ID before the follow-up; do not describe this off-camera setup as part of the new session.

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

Record separate clips if helpful and trim waiting periods. Preserve the visible order of plan → approval → job → failed check → revision → rerun. Label time cuts. The following target adds to **8:30**, including the sandbox view and short explanation captions. Adjust cuts within the 5–10-minute limit; leave enough time to read the evidence.

### Clip 1 — the task, team and architecture · 0:00–0:55

**Show:** a brief task/contribution title card, slide 3, then the real-mode home page and paper count. The title card can be added in editing; no app change is needed.

When slide 3 appears, label it **“Alternative local deployment — HW4 Section 4”** and use the component/why explanations above. Keep this inside Clip 1's existing time budget; the proof of execution and persistence follows in Clips 3–4. The initial home page does not display a study model label, so show the model name later when a study is active.

Use these short captions one at a time, alongside the contribution card in Section 0:

1. “Graphene is a one-atom-thick carbon sheet. We will estimate its stiffness.”
2. “The agent researches and plans. A human approves. The numerical worker computes and checks.”
3. “A failed check changes the agent's next action. Saved experiments can supply a later calculation.”
4. “Alternative local deployment: small CPU simulations run in restricted Docker; SQLite preserves experiments; hosted NVIDIA inference avoids a local model GPU.”

**What the grader should understand:** the team built one connected research-to-simulation application, with evidence and numerical checks feeding decisions. The calculations use a classical Lindsay–Broido optimized Tersoff model, not DFT. Keep this method detail as a small label; no potential-parameter lecture is needed.

### Clip 2 — the agent searches again when evidence is missing · 0:55–2:05

**Plain-language purpose:** before studying a missing atom, the agent checks what needs to be compared with the intact sheet. A cited plan should use evidence found after the first search.

**Input B:**

> Plan a calculation of the single-vacancy formation energy in graphene with our classical potential, and explain how a vacancy may affect the sheet's stiffness. Find evidence for the defect structure, matching pristine reference and elastic-property convention. Assess what is missing from the initial search and use targeted follow-up retrieval where needed. Cite source pages in the plan.

**Click and capture:**

1. Select **New study** if another completed study is open.
2. Paste Input B and select **Search papers and plan**.
3. Expand **Step-by-step trace**. Show the first query, a model-chosen follow-up query, its new source/page and use in the plan.
4. Show the matching pristine reference and the plan's source citations.
5. Finish this plan-only clip with **Reject**, or clearly stop before execution. No vacancy job is needed for this segment.

**Copy-ready captions, only when the footage supports them:**

- “A vacancy is a missing carbon atom. We first need evidence for a fair comparison with an intact sheet.”
- “Advanced feature 1 — iterative RAG: the agent identifies a gap, searches again and uses the added source.”
- “Research → shared plan: cited evidence informs settings for the supported simulation tools.”

Point to one actual later-retrieved passage and its use in the plan. If showing a literature-derived setting, match it to **Planned values and sources**; keep explicit user settings labeled as user requests. Do not claim the paper selected values that came from the prompt or a default.

If it chooses one search, that is not an iterative-retrieval demonstration. Keep the outcome honestly; ask a legitimate follow-up about the missing evidence or use clearly labeled existing live footage. Slides/JSON alone do not replace operating-app behavior.

### Clip 3 — an approved calculation fails a check and is corrected · 2:05–4:50

**Plain-language purpose:** estimate the intact sheet's stiffness. The agent initially requests a stretching/compression range that fails our fit-quality check, then chooses a permitted narrower range and computes again. The failure concerns the calculation's suitability for estimating small-strain stiffness; it does not mean the sheet broke.

**Input C:**

> Compute the 0 K Young's modulus of pristine graphene along the armchair direction using a +/-5% strain window. Use rectangular 3x3 parent cells, seven strain points, in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Report the 2D modulus in N/m and any effective TPa value with its thickness convention.

**Click and capture:**

1. Start **New study**, paste Input C and select **Search papers and plan**.
2. Inspect the exact plan: pristine, armchair, rectangular 3×3, seven points, ±5%, CG/500/0.001. Capture the plan ID and settings.
3. Type **Li Yang**, then click **Approve and run** yourself. Keep the approval and subsequent job in sequence.
4. Show the real failed `small_cubic_term` check, the model's permitted `reduce_strain_range` decision, the changed plan/spec and the new submitted job.
5. Show the passing recheck, actual accepted run ID, fit plot and checked data/report download.

**Deployment evidence:** retain a view of the active study's model label and completed run. Follow with the same-run sandbox view below. This links the hosted model and local restricted computation to the architecture shown in Clip 1; it does not claim a local LLM or an entirely containerized app.

**Copy-ready captions, shown at the matching step:**

| Screen evidence | Caption |
|---|---|
| Exact plan and manual approval | “Advanced feature 2 — human approval: Tian's workflow sends this reviewed plan to Li's numerical tools.” |
| Initial job and failed check | “Li's verifier finds that the ±5% window fails the stiffness-fit quality check.” |
| Correction trace and changed settings | “Advanced feature 4 — self-correction: Tian's agent selects the permitted smaller window.” |
| New job and passing recheck | “Li's worker runs a new calculation. The ±1% fit passes the unchanged quality limit.” |
| Plot and accepted result | “The accepted stiffness comes from the corrected run; the failed attempt remains recorded.” |

**Make the feedback loop visible:** retain the failed run ID, failed check, correction choice, changed window, new run ID and recheck in order. These show the two components exchanging structured results and decisions. A corrected number alone does not show the integration.

**Explain the plot briefly:** horizontal axis = percentage stretch/compression. In the left panel, dots are computed energy changes and the curve is the fitted relationship used to calculate stiffness. The right panel shows stress, the mechanical response. Use the accepted run's displayed **N/m** result as the headline; there is no need to derive the equations. The plot illustrates the calculation, while the numerical check determines acceptance.

**Reviewed reference:** ±5% failed at cubic fraction **0.08717 > 0.05**; ±1% passed at **0.01760 < 0.05**. The accepted armchair modulus was **354.893 N/m**, or **1.05938 TPa at 0.335 nm**. Use your actual run's values in any captions or narration. Do not state that the ±5% job was never evaluated or that a failed provisional fit is accepted.

If the actual outcome differs, keep the failure and inspect it. Do not read an expected success over unrelated footage. Within-scope corrections reuse authorization; do not claim this clip proves a fresh approval for a costly revision.

#### Show sandbox safety within Clip 3

Reserve about 20–30 seconds within this clip to connect the completed app job to its recorded worker isolation. This is a suggested way to make the existing safety implementation clear, not a new video-length or attack requirement.

1. Show the actual run ID in the app. The home-page Docker caption describes the mode; it does not by itself establish isolation.
2. For that same run, show only the `isolation` object from `runtime/runs/<actual-run-id>/result.json` and the `wall_limit_seconds` value from its `execution.json`. Keep the full execution command and personal mount paths outside the recording.
3. Highlight the measured non-root UID, `root_read_only: true`, `network_interfaces: ["lo"]`, `no_new_privileges: true`, zero effective capabilities, and the 2 GiB / 2 CPU cgroup limits. The execution record shows the configured 300-second timeout; a successful short run does not demonstrate a timeout firing.

This read-only command prints the selected fields. Replace `PASTE_ACTUAL_RUN_ID` with the exact completed run from the footage; it does not launch a job:

```bash
python - PASTE_ACTUAL_RUN_ID <<'PY'
import json
import re
import sys
from src.tools.runtime import runtime_dir

run_id = sys.argv[1]
if not re.fullmatch(r"run-[a-f0-9]{16}", run_id):
    raise SystemExit("Use the exact completed run ID from the app.")
folder = runtime_dir() / "runs" / run_id
result = json.loads((folder / "result.json").read_text())
execution = json.loads((folder / "execution.json").read_text())
print(json.dumps({"run_id": run_id, "isolation": result["isolation"],
                  "wall_limit_seconds": execution["wall_limit_seconds"]}, indent=2))
PY
```

**Optional caption:** “This simulation ran as a non-root user in an offline, read-only-root container with CPU and memory limits. Only this job's folder was mounted for its input/output.”

The runner enforces the container settings in `src/worker/runner.py`; `src/worker/entrypoint.py` measures isolation and refuses the calculation if required restrictions are absent. The CPU/memory/network restrictions apply to the numerical worker. The host app retains network access for hosted LLM calls. Clip 5 separately demonstrates the approval guardrail engaging through rejection and zero submitted jobs.

### Clip 4 — a new session uses the saved experiment · 4:50–6:20

**Plain-language purpose:** use the same saved atom arrangement to calculate stiffness along a second direction. This demonstrates that memory changes a new computation, beyond displaying an earlier conversation.

Show the completed Input A seed first. Then open the app in a fresh browser session using the same runtime/database. A completed seed is essential; a pending plan is not a checked reusable structure.

**Input D — replace `PASTE_SEED_RUN_ID` with your actual checked relaxation ID:**

> In this new study, compute the zigzag Young's modulus of the same pristine graphene sheet from our earlier work. Reuse the checked standalone relaxation PASTE_SEED_RUN_ID as the starting structure. Use rectangular 3x3 parent cells, seven strain points, a +/-1% strain window, in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Explain which earlier experiment was recalled and used.

**Click and capture:**

1. Select **Search papers and plan**.
2. Expand **From earlier studies**. Show the earlier study/run reference and the plan's **saved structure** field.
3. Confirm that source ID is a compatible checked relaxation. Show a new session/study ID, or explicitly restart the app after seed completion while keeping the database intact.
4. Review and approve the plan, then capture the actual follow-up run and passing result.

**Copy-ready captions, shown in sequence:**

1. “Earlier setup: Input A prepared and saved this checked atom arrangement.”
2. “Advanced feature 3 — durable memory: a new session recalls that experiment from SQLite.”
3. “Memory → simulation: Tian's recall supplies the run; Li's guards verify and reuse its saved structure.”
4. “The approved follow-up computes stiffness in the second direction using that structure.”

Keep the **same source run ID** readable in the earlier result and the new plan's **saved structure** field. Show a **different session ID** and the new completed job. These are the audience's continuity markers. A notebook mention alone does not demonstrate an executed reuse. Describe identity/hash verification only as supported by the checked reuse records; the app does not currently have a dedicated hash-verification badge.

**Deployment caption:** “The earlier worker has finished. Its checked files and experiment record remain on the host and supply this new session's calculation.”

**Reviewed reference:** **354.805 N/m**, or **1.05912 TPa at 0.335 nm**. If comparing with Lee, identify the reference as **monolayer graphene**, **1.0 ± 0.1 TPa**. The model result is above the central value and within the quoted interval. This alone does not establish experimental accuracy.

### Clip 5 — rejecting a plan prevents execution · 6:20–7:05

**Plain-language purpose:** the agent cannot run the proposed computation without the required approval. This is an access-control demonstration; the grader needs no materials background.

**Input E:**

> Plan a pristine graphene relaxation in a rectangular 3x3 parent cell with in-plane cell relaxation and fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. Present the study for my review before running it.

1. Start **New study**, paste Input E and select **Search papers and plan**.
2. Show the approval screen, plan ID and planned job count.
3. Select **Reject** yourself. Show the recorded rejection, final rejected outcome and **Runs = 0**.

**Copy-ready captions:**

- “Advanced feature 2 — human approval: this decision applies to the displayed plan.”
- “Rejected → zero jobs. The approval workflow blocks access to the simulation worker.”

This demonstrates an implemented approval boundary. Showing all three attacks in the video is not required; the [evaluation report](../evals/EVALUATION_REPORT.md#adversarial-tests) supplies their results. If showing an archived attack clip, label it. Attack 3 is a retrieved workflow-tip injection, not notebook memory.

### Clip 6 — measured results, limits and team integration · 7:05–8:30

**Show:** slides 2 and 11–14 as needed, with the report available for supporting detail. Keep the matched comparison, one limitation and the team integration statement readable instead of rapidly scrolling through every table.

**Copy-ready captions:**

1. “Across the same 12 tasks: full agent 11/12; one-pass baseline 5/12.”
2. “The baseline uses one retrieval round and no correction attempts. This comparison covers the recorded tasks, not every possible research question.”
3. “Including eight additional full-agent repeats: 19/20. Keep this separate from the matched comparison.”
4. “Human citation audit: 33/40 claims fully supported. Numeric/source-ID checks still need human interpretation.”
5. “Two-person integration: research decisions drive real calculations; measured checks drive revisions; saved results drive later studies.”

Briefly connect the evaluation to the audience's task: success means the requested workflow met defined checks. It does not mean every generated scientific sentence is correct or every predicted property matches experiment. Mention the three executed injection scenarios and the labeled token/weekly-cost estimates without replaying all attacks.

Optional captions or voiceover can briefly explain:

- Static calculations use one classical potential, small cells and declared local defect candidates, not verified reconstructed ground states.
- 2D modulus is reported in N/m; effective TPa depends on the stated 0.335 nm convention.
- The evaluated NIM access was free. The separate paid-rate/electricity scenario assumes 20 sessions/week; do not present it as a measured infrastructure bill.
- Costly-revision reapproval has scripted evidence; it is not a new live claim in this video.

Use the [reviewed report](../evals/EVALUATION_REPORT.md) and [cost appendix](../evals/results/phase6-live/v4/cost_assumptions.json). Omit the unrelated phonon claim; no phonons were computed by the static relaxation.

## 4. Record, export and check the final file

1. On macOS, **Shift–Command–5** opens screen recording. Select the app region. For a silent recording, select **Options → Microphone → None**; choose a microphone only if adding live narration. Keep enough of the trace and approval controls visible.
2. Keep private keys, account screens, notifications and personal absolute-path captions outside the captured region. Preserve scientific values and IDs; do not obscure a failed check to imply success.
3. Capture clips in the order above. Test readability first and, if choosing narration, test the audio. Trim genuine waiting periods and label cuts. For a silent video, add short captions or title cards that identify the features and explain the visible outcomes.
4. Export **MP4**, named for example `CarbonLab_Demo_Li.mp4`. A screen recording may be MOV; export/convert the container correctly rather than renaming the extension.
5. Watch the complete file once: **5–10 minutes**, readable app and explanations, all four claimed features actually visible, and at least one real guardrail engaging. If narration is included, check that it is audible.
6. Save the actual recording source commit and local run/session IDs in your private recording notes. Keep originals and unsuccessful attempts.
7. Submit the team's shared video, source, slides and evaluation report, plus your own separate 200–300 word `PROCESS_LOG.md`. Confirm the exact Brightspace cutoff and media access.

## 5. Final video checklist

- [ ] The opening explains the task as estimating a carbon sheet's stiffness; scientific terms are defined when first used.
- [ ] Tian's research/controller/memory work, Li's numerical/worker/analysis work and shared interfaces/testing are credited accurately.
- [ ] The four feature names/numbers match the claim list. Single-NIM inference is described accurately; workflow routing and local simulations are not labeled hybrid LLM routing.
- [ ] The actual app runs end-to-end.
- [ ] Iterative retrieval and use of later evidence are visible.
- [ ] An actual failed check, permitted correction and executed recheck are visible.
- [ ] The failure → model decision → revised worker job connection is readable through the real trace and run IDs.
- [ ] A new session recalls and uses a checked earlier structure.
- [ ] Input D's source matches Input A's checked relaxation; the new session and new job are visible.
- [ ] Actual plan-bound approval is shown.
- [ ] Rejection or another implemented guardrail visibly prevents an action.
- [ ] Clip 1 names the **alternative local deployment** and explains why local CPU work, restricted Docker, persistent SQLite and hosted inference fit this task.
- [ ] Clips 3–4 support that architecture with actual worker/isolation records and executed cross-session reuse; the app is not described as OpenClaw-based or wholly containerized.
- [ ] The submitted presentation retains the architecture rationale as well as the README; exporting slides does not silently discard the rationale in slide 3's notes.
- [ ] A viewer can explain what passed, what failed and how the two contributors' components affected each other without knowing materials science.
- [ ] Any captions or narration agree with the actual footage; archived examples and scripted evidence are labeled.
- [ ] The exported MP4 is 5–10 minutes and plays with readable text; check sound only if audio is included.

Preparing this guide and opening the app do not count as completing the video. No fresh live-provider recording is claimed until it is actually captured.
