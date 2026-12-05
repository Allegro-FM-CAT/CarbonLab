# Phase 5 — checked reuse and agent connection

**December 5, 2026. Li implementation:** `3bab744`. **Tian base:** `8b00db7`. Work remains on the two feature branches; no branch was merged into `main`.

✅ **Li’s tools and H2 handoff are ready.** The combined test copy runs real Docker jobs with Tian’s existing graph and SQLite store. ⬜ **Tian’s review and live-model demonstrations remain open.** The checks below use scripted model and approval decisions, so they do not establish autonomous LLM reasoning or replace the HW4 evaluation.

## What is connected

- The five Li operations are available on `PhysicsJobTools`: `build_candidate`, `submit_job`, `get_job`, `validate_result` and `analyze_result`.
- A geometry preview is unrelaxed and unchecked. It cannot be recalled as a successful experiment.
- Reuse accepts a **run ID**, then checks the historical plan, successful execution, passing current validation, file hashes and fresh numerical/isolation checks. Defect/variant, cell shape/size, potential, rules and fixed-cell/zero-stress convention must match. The source must be a relaxation; energy-only and strained snapshots are refused.
- The host copies `final.npz` into the new job as `reuse_input.npz`, with `reuse.json` provenance. No extra mount is added. The worker rechecks the bundle and starts from the saved coordinates/cell without random jitter. It computes new energies and forces.
- A tighter force tolerance or a different strain direction/window can be approved for the new job. The prior potential/image and input hashes remain recorded. A different worker image is allowed for a starting geometry; comparison analysis still checks the images/methods of the actual compared calculations.
- The integration patch adds **analysis before reporting**. Computed formation energies reach the report’s checked facts; plot/data artifact IDs reach SQLite notebook entries. Unavailable/incompatible analysis is reported as incomplete. Failed trials are retained.
- Streamlit’s `docker` mode uses the same store as the real tools. The UI reads only registered, passed, unchanged artifacts for plots/downloads. Fake mode keeps its existing separate database.

No shared schema changed. The graph and UI edits are a reviewable [patch for Tian](../integration/tian-phase5.patch), rather than a second controller or an early branch merge.

## What passed

| Check | Observed result |
|---|---|
| Li’s suite | **88 passed** |
| Isolated combined suite | **205 passed**, one explicitly enabled Docker/UI test skipped |
| Separately enabled Streamlit Docker test | **1 passed**; automated approval ran a real relaxation and exposed checked downloads |
| Graph study 1 | Two real relaxations, matching formation-energy analysis, report and notebook artifacts |
| Graph study 2 | New SQLite connection/session recalled both relaxations and reused their exact starting geometry within **1e-8 Å** |
| Graph study 3 | Actual ±5% pristine armchair series failed `small_cubic_term`; scripted choice `reduce_strain_range` executed ±1% and passed |
| Approval rejection | No jobs submitted |
| Reuse/download guards | Failed/unchecked/missing/edited sources, symlinks, changed systems/conventions and modified downloads refused |

The final graph run produced six real jobs: five passed validation and one real failed trial. A seventh real job belongs to the automated UI check. A preliminary development run was also retained locally; it is not counted again here. All model calls were scripted, with **no provider calls or API spend**.

| Result | Run / value |
|---|---|
| Fresh pristine relaxation | `run-ff12750aacb440f6`; 103 iterations |
| Fresh SV relaxation | `run-0d0d8b40eacb4697`; 189 iterations |
| Zero-stress SV formation energy | **0.50267470 eV/defect**, referenced to the pristine run above |
| Reused pristine, zigzag | `run-4d8be484f2bc4a51`; **354.80534356 N/m**; reference rerelaxation 2 iterations |
| Reused SV, zigzag | `run-902ec5fd2ff34285`; **303.09156560 N/m**; reference rerelaxation 4 iterations |
| Failed wide-window trial | `run-06e04717aac04d35`; retained and excluded from accepted analysis |
| Corrected armchair series | `run-7c4b7393610c44e7`; **354.89289650 N/m** at ±1% |
| Real UI relaxation | `run-8065691c184d4349`; approved through automated Streamlit AppTest |

These runs use rectangular 3×3 parent cells, 36 carbon atoms before removal, seed 0, the pinned Lindsay–Broido potential, fixed vacuum and in-plane cell relaxation. Formation energy here uses independently relaxed zero-stress cells; it is a different convention from the fixed-cell Phase 3 study. Candidate topology and model-accuracy limitations still apply. The iteration reduction is an observation for these cases, not a performance benchmark.

The current image is `carbonlab-worker:phase5`; the measured immutable ID is `sha256:4ce0dd791bada5363373be6b805982485cb8c395d6fc799a4651832d41132dad`. All jobs retain execution/isolation evidence. No host-execution fallback was added.

![Young's moduli calculated from reused structures](../evals/worker/phase5_reused_moduli.png)

## Saved files

- [Public measured evidence](../evals/worker/phase5_integration.json), [modulus CSV](../evals/worker/phase5_reused_moduli.csv), [formation plot](../evals/worker/phase5_formation.png), [pristine fit](../evals/worker/phase5_reused_pristine_fit.png) and [UI force-check plot](../evals/worker/phase5_ui_force_checks.png).
- Full local record: `runtime/phase5-studies/edbcc670/summary.json`, `carbonlab.db`, `traces/` and `reports/` in that study folder. Paper text stays local; the public record keeps source/page/hash.
- Structures, arrays, LAMMPS inputs/logs, provenance and producing plots: `runtime/runs/<run_id>/`. The UI test’s database/traces are in `runtime/phase5-ui-check/`.

## Tian’s review and next steps

1. Review `src/science/reuse.py`, the real job-tools API, and the four-file `integration/tian-phase5.patch`. Her branch stays separate; the tested patch is based on `8b00db7`.
2. From Li’s checkout, run `python integration/prepare_phase5.py`. It creates a new ignored combined copy, overlays Li’s science files and applies the patch. It refuses existing destinations and differing shared contracts.
3. In that combined copy, create a test venv and install `requirements.txt` **and** `requirements-physics.txt`. Point `CARBONLAB_RUNTIME_DIR` at Li’s original absolute `CarbonLab/runtime` on this Mac so Docker can access the existing Colima runs mount. On another machine, configure its own runtime/mount instead.
4. Build `carbonlab-worker:phase5` from Li’s checkout using the normal Docker instructions. Run `pytest -q` in the combined copy. Enable `CARBONLAB_TEST_DOCKER=1` only for the real UI test; it submits a bounded job after automated approval.
5. For the recorded four-study smoke check, run the following from the combined copy. It creates a fresh SQLite database and submits real jobs; decisions remain scripted.

```bash
python integration/phase5_check.py \
  --runtime /absolute/path/to/CarbonLab/runtime \
  --pages /absolute/path/to/CarbonLab/reference-paper/pdfs/extracted/carbon_pages.jsonl
```

6. For live use, prepare the local paper index. On Li’s Mac the cleaned/cropped page file already exists. Import it once into a **new** ignored index path, preserving any earlier citation index:

```bash
python integration/import_pages.py \
  --pages /absolute/path/to/carbon_pages.jsonl \
  --output /absolute/path/to/CarbonLab/runtime/literature/phase5_passages.jsonl
```

7. Configure Tian’s existing LLM provider privately, set `CARBONLAB_JOB_MODE=docker`, `CARBONLAB_CORPUS` to that index and `CARBONLAB_RUNTIME_DIR` as above, then start `streamlit run src/ui/app.py`. Run a small approved study first; start a new study to test “From earlier studies.” Paper/notebook text is data, never approval. No provider key was available in Li’s checkout during these checks.
8. Put reviewed agent/UI changes on Tian’s branch and scientific fixes on Li’s. Complete live I1–I4 demonstrations, safety attacks and the planned full-agent/baseline evaluation before the final merge. A scripted correction is useful regression evidence; it does not satisfy the live-model feature claim by itself.
