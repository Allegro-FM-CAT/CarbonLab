# Tian update review and iteration correction

**Reviewed December 5, 2026, Pacific.** Agent snapshot: `6b23458` (agent code `553dcae`, followed by published evaluation summaries). Li base: `71a109f`, plus the verifier and preparation changes in this checkpoint. Both feature branches and `main` remain separate.

## Review outcome

- ✅ Tian adopted Li's Phase 5 patch in `8830744`: checked analysis, artifacts, SQLite notebook links and the real UI/tool connection are present. The rejection path now avoids importing worker analysis when no job ran.
- ✅ Box relaxation changes CG ↔ SD and refuses FIRE before approval. Failed minimizers are not revisited, and corrections that change no setting are removed before a model call. Li's worker still enforces its own compatibility checks.
- ✅ Explicit user settings are applied before strict spec validation and labeled `user`. Memory references must still name recalled data; a recalled study ID is now accepted. Literal-list parsing uses `ast.literal_eval`, followed by the typed checks. These changes do not grant approval or executable commands.
- ✅ Shared `schemas.py`, `limits.py` and `ExperimentStore` are byte-identical on the two reviewed snapshots. No shared-format change is required for this fix.
- ✅ Provider setup is documented on Tian's evaluation machine. Her published v1–v4 result rows reproduce their summary counts. Task/reference hashes match Li's protocol; v4's 12 paired first runs have matching starting-memory hashes.
- 🔄 Report number/unit checks remain a screening step. The claim-by-claim semantic citation audit, manual feature evidence and final cost analysis still need joint completion.

## Published live evaluation: keep versions separate

| Version | Full agent | Baseline |
|---|---:|---:|
| v1 | 15/20 | 6/12 |
| v2 | 18/20 | 7/12 |
| v3 | 17/20 | 4/12 |
| v4 | 19/20 | 5/12 |

These are successive development versions, not 128 independent repetitions of one frozen system. In v4, the directly matched first-run comparison is **11/12 versus 5/12**; eight extra full-agent repeats account for the 19/20 total. The remaining full-agent P2 failure is the memory-activation criterion (`first_proposal_avoids_known_failure`), even though its numerical workflow completed. Keep that failure in the report.

The published v4 snapshot is agent `553dcae` + physics `23159b8`, using NIM `nvidia/nemotron-3.5-lightning-30b-a3b`, a disclosed 60,000-token evaluation budget and Tian's recorded Phase 5 image. It does not evaluate the new verifier or optional MD. Li checked the sanitized rows, aggregates and hashes; the full live runtime traces remain on Tian's machine. I1's workflow passed, but its later-round-evidence flag is false: a functional pass alone does not establish that iterative retrieval triggered. Select actual feature traces for the final demonstration.

Source: [Tian's published v4 packet](https://github.com/Allegro-FM-CAT/CarbonLab/tree/6b23458/evals/results/phase6-live/v4).

## Verifier change

`increase_iterations` was offered only when the minimizer used every requested iteration. It is now also available when a minimization performed at least one iteration and its checked endpoint maximum force is lower than its starting force, but remains above the approved tolerance.

An increase additionally requires:

- A requested budget **below 500**, with unchanged shared resource limits.
- Valid structured output, worker isolation, geometry and fixed-cell/vacuum checks, and nonincreasing energy. Failed isolation or structural corruption cannot gain this retry permission.
- Tian's existing correction implementation, which computes `min(2 × old_budget, 500)` and refuses a no-op at the cap. Force tolerance, potential and minimizer are preserved.

This permits a bounded rerun; it does not declare convergence or promise that an early solver stop will be cured. LAMMPS can stop on criteria other than the iteration budget, including a failed line search or the force-evaluation budget; see its [minimize documentation](https://docs.lammps.org/minimize.html). The current worker reruns the approved initial geometry, rather than continuing an unchecked failed snapshot. The two-correction cap, approval rules and scientific pass tolerances stay unchanged. No log text supplies the numerical permission.

## Verification completed

| Check | Result |
|---|---|
| Li science/worker suite | **111 passed** |
| Current combined suite, including optional MD adapter | **262 passed, 1 skipped** (explicit Docker/UI test) |
| Separately enabled real Docker/Streamlit approval and checked-download test | **1 passed** |
| New measured-output retry cases | Progress before budget exhaustion, exhausted budget, convergence, no progress, zero iterations, energy increase, broken geometry, failed isolation and the 500 cap |
| Actual Tian correction implementation | **200 → 400**, **300 → 500**; no increase at 500; all other calculation settings unchanged |
| Real graph + SQLite + restricted worker | **40 → 80 → 160**, then passed at unchanged 0.001 eV/Å tolerance |
| Retained shorter-budget trial | **20 → 40 → 80**, still unconverged; correctly stopped at the two-correction cap |

The successful workflow ended at **103 actual iterations** and retained its two earlier failed checks. The two workflows contain six real jobs: one validated result and five retained numerical failures. The separate UI test adds one validated real job. Model and approval decisions for these new checks were scripted; no new live-provider score is claimed.

The first smoke harness included a `seed` field not offered by Tian's planning tool. Typed validation refused the plan before approval or any job. The test harness was corrected; the guard was not weakened. Its original zero-job trace remains under `runtime/iteration-check/6134b31c/`.

[Public evidence and run IDs](../evals/worker/iteration_review.json). Full workflow records are local at `runtime/iteration-check/d05d9107/summary.json` (retained cap stop) and `runtime/iteration-check/2e829583/summary.json` (passed correction). The numerical worker image was reused unchanged; the new host verifier hash is recorded separately.

## Reproduce the current combined test

From Li's checkout:

```bash
python integration/prepare_md.py --agent-ref 6b23458 --destination runtime/integration/review-latest
```

The preparation scripts now accept an explicit agent ref, verify the three shared interfaces, record the source snapshot, and skip reapplying the Phase 5 patch when Tian already adopted it. Their historical default remains `8b00db7` for older experiment reproduction.

In that new copy, use an environment with both requirements files installed:

```bash
python -m pytest -q
python integration/iteration_check.py --runtime /absolute/path/to/Docker-mounted/runtime
```

The first command is offline. The second submits bounded real Docker jobs with scripted model/approval decisions. To reproduce the cap-stop case, add `--initial-iterations 20 --expected-outcome correction_cap`. The separately enabled UI test is `tests/test_phase5_bridge.py::test_streamlit_approval_runs_real_job_and_exposes_checked_downloads` with `CARBONLAB_TEST_DOCKER=1` and the mounted runtime configured.

## Remaining before the final merge

- ✅ Tian completed live attacks 1–3; attack 1 Phase B records at `00b44e4` have been reviewed. [Live attack confirmation](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2#issuecomment-7451330215). These runs used agent `85ed18d` + physics `23159b8`.
- ✅ Received the provided attack bundle, preserved all originals, prepared the organized sanitized export and reviewed traces, SQLite and hashes. The saved attack-2 arrays independently reproduce the failed/passed checks. [Evidence and analysis](../evals/attacks/LIVE_ATTACK_REVIEW.md).
- ⬜ Finish manual approval/rejection/costly-action and integrated feature demonstrations, the semantic citation audit, cost analysis and delivery materials.
- ⬜ Tian reviews this science fix and any new candidate result. Preserve her v4 scores as results of their original snapshot; do not relabel this scripted regression as a live evaluation.
- ⬜ Test the final selected branch heads together, then merge the two PRs and run a startup/full-workflow check on `main`.

**Issue #2 remains open:** provider setup, evaluation and attack execution are complete; attack evidence review is complete; manual checks, semantic citation audit, cost analysis and final-snapshot review are still pending.

Codex performed this review, generated the verifier/preparation/test changes and ran the new checks under Li's instruction. Tian authored the agent updates and published live-evaluation packet; Li's personal review/learning remains for her own process log.
