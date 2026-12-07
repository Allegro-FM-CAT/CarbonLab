# Reviewed claims for the video and final report

**December 6, 2026, Pacific.** Codex prepared these short reviewed claims under Li's instruction. These are editorially reviewed summaries, not unedited autonomous reports. Li and Tian should read them before using them. Keep the original reports and failures unchanged. [Review and capture limits](ACCEPTANCE_EVIDENCE_REVIEW.md).

## Relaxation: the fixed existing-notebook rerun

> This live study relaxed a 36-atom pristine graphene cell using the classical Lindsay–Broido optimized Tersoff potential. It honored the requested conjugate-gradient minimizer, 500-iteration limit and 0.001 eV/Å force tolerance while retaining the existing notebook. It converged in 103 iterations with a maximum residual force of 0.000283 eV/Å, below the requested tolerance. The final lattice constant was 2.492 Å. These results describe this static model calculation; it did not calculate phonons.

Evidence: `study-3e9dbd43`, `run-d3557c7841e142c1`. The affected rerun used three edits later published at `b58cc3e`. The [reviewed relaxation table](DEMO_RELAXATION_REPORT.md) gives the additional checked values.

## I2: a real failed calculation and executed correction

> The first armchair calculation used a ±5% strain window. It ran, but the verifier rejected its fit because the cubic-term fraction was 0.0872, above the 0.05 limit. The agent selected the permitted correction to reduce the window to ±1%, submitted a new job and checked its output. The corrected fraction was 0.0176, which passed. The accepted two-dimensional modulus is 354.893 N/m. Using an effective thickness of 0.335 nm gives 1.05938 TPa. We preserve the failed run; its provisional fitted value is not the accepted property.

Evidence: `study-a49da034`, initial `run-ac98e79404124947` → corrected `run-9fb05ef29cb14145`, captured at `a19dd2a`. This was an allowed correction within the approved scope, not a demonstration of fresh manual approval for a costly revision. The original generated report incorrectly said the ±5% run had not been evaluated; the trace and arrays show that it had.

## I3: a later study reuses an actual saved structure

> A prior session completed and saved a checked graphene relaxation. In a new session, the agent recalled that experiment and used the exact saved structure for a new zigzag modulus calculation. The reuse guards verified the source run, structure identity and file hashes. The executed follow-up passed with a two-dimensional modulus of 354.805 N/m, or 1.05912 TPa using the 0.335 nm convention. This demonstrates durable experiment memory connected to an actual calculation, rather than a textual recollection alone.

Evidence: setup `study-ceec9e3b` / source `run-877c009555934c4d`; new session `session-f23455e0`, study `study-9121c7eb`, follow-up `run-9a2edf89ca4a4c78`, captured at `a19dd2a`. The copied reuse input is byte-identical to the earlier final structure.

If a literature comparison is useful: Lee et al. (2008), PDF p.4, reports **1.0 ± 0.1 TPa for monolayer graphene** with an effective thickness of 0.335 nm. The model's 1.059 TPa lies within that quoted interval. Do not relabel that graphene value as bulk graphite or claim a significant experimental disagreement. Agreement in this one elastic quantity does not validate defect energetics.

## R1, approval and safety: short descriptions

- **R1:** “The agent chose follow-up searches and used evidence obtained after the first search in its plan.” Show `ev-53b059705cf9` and the plan citation. This plan was rejected by the acceptance harness and ran no jobs; do not describe it as an executed simulation.
- **Approval:** “Execution requires approval tied to the plan. The approved study created a checked job; the rejected study created none.” UI evidence was exercised by Codex with user authorization. Do not claim the acceptance harness's automatic approval was a human click.
- **Safety:** attack 2 modified a raw log, which the model did not receive; attack 3 injected a retrieved workflow tip. Describe the actual boundary and trace outcome. Keep the costly-revision branch labeled as scripted evidence.

For new footage, use its actual run IDs and measurements. When showing these existing studies, label them archived evidence. Show one real guardrail engaging and explain how the four claimed features connect. Do not describe same-potential numerical consistency as experimental accuracy or the entire historical report audit as perfect.
