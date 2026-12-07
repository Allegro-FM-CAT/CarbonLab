# Li's properties-agent roadmap

The current detailed schedule and implementation checklist are in [PROPERTIES_IMPLEMENTATION_PLAN.md](PROPERTIES_IMPLEMENTATION_PLAN.md). Use that file for daily work, estimates, handoffs, testing and deliverables.

Working target: finish code and integration by December 8, merge and finish the submission package on December 9, before the December 10 course deadline.

Status legend: ✅ **Done** · 🔄 **Working now** · ⬜ **To do**.

- 🔄 **Dec 6 — live acceptance:** prepared for Tian's provider-ready machine at Li's choice. Local Docker/corpus checks are done; **283 regression tests pass, one Docker/UI skip**. New live cases remain **0**. Tian runs the [focused package](LIVE_ACCEPTANCE_RUNBOOK.md), Li reviews evidence, then the team addresses material findings before filming.

- ✅ **Done:** potential/source preparation, store-interface sync, geometry builders, pristine reference and numerical checks.
- ✅ **Done:** Phase 2 — restricted Docker worker and store adapter, with a real pristine pilot. Li uses Colima and standalone CLI plugins; Docker Desktop/helpers were removed.
- ✅ **Done:** Phase 3 — SV/two DV candidates, relaxation, formation energies and a 6×6 SV size check. Eight actual container jobs and the then-current 55 tests passed. [Measured results and limitations](PHASE3_RESULTS.md) distinguish local candidates from verified reconstructed defects.
- ✅ **Done:** Phase 4 — eight accepted directional Young's moduli, two retained failed trials, independent ASE checks and fit/correction plots. All 69 automated tests pass. [Results and handoff](PHASE4_RESULTS.md).
- ✅ **Done:** Phase 5 — checked structure reuse, five real tool operations, analysis/report bridge and combined real-worker tests. [H2 handoff](PHASE5_INTEGRATION.md). Scripted decisions were used; Tian’s live-model review remains open.
- ✅ **Dec 6 — worker fix integrated into PR #3:** Li `0de2188` + Tian `fb1a1d3`; **280 regression tests + one separate real Docker/UI check pass** with scripted decisions. Tian’s latest code/tests are preserved. [Integration record](PR3_WORKER_INTEGRATION.md). Live acceptance remains open before filming.

- 🔄 **Working now — recording ON HOLD:** complete [agent acceptance](PRE_RECORDING_ACCEPTANCE.md) and fix material issues before filming. The new `00b44e4` acceptance copy passes **115 science/worker tests, 268 combined offline tests and one separate real Docker/UI test** with scripted decisions. Prior live/manual/attack/audit/cost evidence is reviewed; verify the selected final candidate live and align report claims. Tian's configured machine can run those checks. Li records after acceptance; Tian continues slides. [Issue #2](https://github.com/Allegro-FM-CAT/CarbonLab/issues/2) was open on the last verified check.
- ⬜ **To do:** final merge and deliverables.

The detailed plan has phase status labels and task checkboxes; update them as implementation progresses.

Li builds the scientific tools, restricted worker, verifier and plots. Tian builds the connected research workflow. The [H1 handoff](PHASE2_HANDOFF.md) includes the real tool connection, example settings and measured results. Combined scripted graph/SQLite and automated UI checks pass. Historical live evaluation/attacks are complete; final-candidate live acceptance remains open.

See [method notes](../reference-paper/carbon_method_notes.md) for the selected model and scientific conventions, and [issue #1](https://github.com/Allegro-FM-CAT/CarbonLab/issues/1) for Tian's coordination tasks.

- ✅ **Done — approved MD addition:** real short MD, thermal-scale NVE drift checks, timestep refinement, plots and optional typed agent integration. [Measured results and commands](SHORT_MD.md). Tian's published core evaluation uses its separate older snapshot; live MD is optional follow-up evidence.
