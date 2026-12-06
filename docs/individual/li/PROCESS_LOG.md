# Li Yang - Individual Process Log (Draft)

**Project:** CarbonLab, CSCI 599 HW4. **Updated:** December 5, 2026.

> AI-assisted draft for Li to review and personalize before submission.

## Contribution and development

I am responsible for CarbonLab’s scientific tools, restricted worker, checks and analysis. My branch contains the pinned Lindsay–Broido potential, vacancy builders, relaxation, formation energies, Young’s modulus, checked reuse and short MD/NVE. I prepared shared-interface notes and a patch connecting Tian’s existing graph, SQLite and Streamlit to the real tools while keeping our branches separate.

## AI tools and attribution

I used OpenAI Codex to review requirements, organize implementation, generate substantial Python, Docker configuration, tests and documentation, and troubleshoot execution. Codex also ran the recorded checks and drafted this log. Tian authored the underlying agent, retrieval, provider adapter, database and UI. The potential comes from LAMMPS with its provenance and license; it is not my parameterization.

## Verification and learning

Checks include force finite differences, native ASE/LAMMPS comparisons and 99 automated science/worker tests. Phase 4 retained two failed strain trials alongside eight accepted results. Independent pristine moduli agreed within 0.02%; effective 3D values use 0.335 nm thickness.

Combined graph, SQLite and safety checks passed 228 tests. The MD extension saved temperature/energy histories and checked NVE conservation against a thermal-energy scale. Equal-duration timestep refinement reduced error, and a saved-vacancy workflow retained two failed trials before a smaller timestep passed. The short startup does not establish equilibrium properties. Model/approval decisions were scripted; Tian’s live-provider evaluation remains open.

These checks illustrate why numerical consistency, restricted execution and physical accuracy need separate evidence. Defects remain local candidates without verified ground-state identities. I still need to review the generated code personally, record my own learning, complete joint live-model evaluation and update this account for submission.
