# Post-merge startup and complete workflow check

**December 6, 2026, Pacific — passed.** PR #3 was merged into `main` at `fd5a03660f911e1018f2f23867141d32967da851`. Both `feature/agent-workflow` and `feature/physics-tools` are included. The merged tree exactly matches the audited PR head `8960abf901340e42ceb5465b74568adf749c59f9`.

Codex performed these checks under Li's explicit instruction. The workflow uses **scripted model decisions and scripted UI approval with a real restricted Docker job**. There were **zero live provider calls**. This verifies merged-source integration, not new autonomous reasoning or a new live-model score; Tian's reviewed live acceptance retains that role.

## Results

| Check | Result |
|---|---|
| Combined regressions immediately before merge | **290 passed, one opt-in Docker/UI skip**; no application-code change between that source and the merge |
| Streamlit CLI startup | Temporary loopback server returned HTTP 200 for health (`ok`) and application page; server stopped after the check |
| Actual app initialization | No app exception; 305 real paper passages loaded; Docker mode, no fake-job banner |
| Paper search and study plan | Actual local corpus used; requested CG, 500 iterations, 0.001 eV/Å and rectangular 3×3 cell preserved |
| Approval boundary | App paused before execution; no run before approval; the UI decision approved the displayed plan |
| Restricted execution | One actual Docker job; offline, read-only, dropped capabilities and bounded worker; successful exit |
| Scientific validation | Passed; **36 atoms, 103 iterations, maximum force 0.0002831156 eV/Å < 0.001 eV/Å** |
| Structural results | Lattice constant **2.4920492 Å**; area **96.8091396 Å²**; residual 2D stress **0.00005510516 N/m** |
| Analysis/report/plot | Generated successfully; checked plot available in the app |
| Downloads | **Nine** checked artifacts read through the real toolbox and verified against their saved hashes; download controls present |
| Persistence | Job, validation and completed notebook entry survived closing/reopening SQLite |

[Machine-readable summary](../evals/worker/post_merge_check.json). Raw traces, database, server log and numerical files stay in ignored local storage; no private original acceptance material is included here. The check created one new local worker job, separate from Tian's earlier evidence.

## Repeating the core UI regression

From the configured checkout, with Docker available, both requirements files installed, and `CARBONLAB_RUNTIME_DIR` pointing to a Docker-mounted runtime:

```bash
CARBONLAB_TEST_DOCKER=1 PYTHONPATH=.:tests pytest -q integration/phase5_bridge_tests.py::test_streamlit_approval_runs_real_job_and_exposes_checked_downloads
python scripts/code_map.py --check
```

That existing regression uses a labeled paper fixture. The recorded post-merge check above additionally used the actual 305-passage local corpus and separately verified HTTP startup and SQLite reopen. Both use scripted decisions; neither is a fresh live-provider evaluation.

## Remaining work

- Tian applies the reviewed scientific wording to the slides and final evaluation report; Li uses the same wording for narration.
- Rehearse and record the actual app, showing every claimed feature and a real guardrail; keep archived examples labeled.
- Finish final media/report checks, both personal process logs and submission. Personal student sign-offs remain yours to complete.

No new numerical-worker blocker was found. This merge and verification do not complete the video or close issue #2.
