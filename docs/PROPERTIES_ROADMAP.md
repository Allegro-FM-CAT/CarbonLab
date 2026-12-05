# Li's properties-agent roadmap

The current detailed schedule and implementation checklist are in [PROPERTIES_IMPLEMENTATION_PLAN.md](PROPERTIES_IMPLEMENTATION_PLAN.md). Use that file for daily work, estimates, handoffs, testing and deliverables.

Working target: finish code and integration by December 8, merge and finish the submission package on December 9, before the December 10 course deadline.

Status legend: ✅ **Done** · 🔄 **Working now** · ⬜ **To do**.

- ✅ **Done:** potential/source preparation, store-interface sync, geometry builders, pristine reference and numerical checks.
- ✅ **Done:** Phase 2 — restricted Docker worker and store adapter, with a real pristine pilot. Li uses Colima and standalone CLI plugins; Docker Desktop/helpers were removed.
- ✅ **Done:** Phase 3 — SV/two DV candidates, relaxation, formation energies and a 6×6 SV size check. Eight actual container jobs and 55 automated tests pass. [Measured results and limitations](PHASE3_RESULTS.md) distinguish local candidates from verified reconstructed defects.
- ⬜ **Next:** Phase 4 — small-strain elasticity.
- ⬜ **To do:** remaining verifier/reuse/analysis integration, combined testing, evaluation, merge and deliverables.

The detailed plan has phase status labels and task checkboxes; update them as implementation progresses.

Li builds the scientific tools, restricted worker, verifier and plots. Tian builds the connected research workflow. The [H1 handoff](PHASE2_HANDOFF.md) includes the real tool connection, example settings and measured results. Combined UI/agent testing remains a later checkpoint.

See [method notes](../reference-paper/carbon_method_notes.md) for the selected model and scientific conventions, and [issue #1](https://github.com/Allegro-FM-CAT/CarbonLab/issues/1) for Tian's coordination tasks.
