# Li's properties-agent roadmap

The current detailed schedule and implementation checklist are in [PROPERTIES_IMPLEMENTATION_PLAN.md](PROPERTIES_IMPLEMENTATION_PLAN.md). Use that file for daily work, estimates, handoffs, testing and deliverables.

Working target: finish code and integration by December 8, merge and finish the submission package on December 9, before the December 10 course deadline.

Status legend: ✅ **Done** · 🔄 **Working now** · ⬜ **To do**.

- ✅ **Done:** potential/source preparation, store-interface sync, geometry builders, pristine reference and numerical checks.
- ✅ **Done:** Phase 2 — Docker worker and store adapter; the actual restricted 32-atom relaxation passed all seven checks, and 36 automated tests pass. Li uses Colima's Docker Engine while Docker Desktop remains closed after its helper warning.
- ⬜ **Next:** Phase 3 — defect structures, relaxation and formation energies. Pristine relaxation and its saved numerical outputs are already implemented.
- ⬜ **To do:** elasticity, full verifier/analysis, combined testing, evaluation, merge and deliverables.

The detailed plan has phase status labels and task checkboxes; update them as implementation progresses.

Li builds the scientific tools, restricted worker, verifier and plots. Tian builds the connected research workflow. The [H1 handoff](PHASE2_HANDOFF.md) includes the real tool connection, example settings and measured results. Combined UI/agent testing remains a later checkpoint.

See [method notes](../reference-paper/carbon_method_notes.md) for the selected model and scientific conventions, and [issue #1](https://github.com/Allegro-FM-CAT/CarbonLab/issues/1) for Tian's coordination tasks.
