# Carbon paper method notes - Li

Updated December 5, 2026. Li and Tian's project uses **Lindsay-Broido 2010 optimized Tersoff** for all core carbon calculations. The source summaries below report literature values. CarbonLab's measured Phase 2-4 results are recorded separately in the handoff/results links. Page references use the locally saved PDF edition.

## Selected potential

| Item | Decision |
|---|---|
| Shared API alias | `tersoff_c` (unchanged) |
| Parameter source | `lindsay2010_tersoff`, PRB 81, 205441 (2010) |
| Local source edition | arXiv:1003.2236v1, 20 manuscript pages; the publisher PDF required access |
| Potential file | [`../potentials/BNC.tersoff`](../potentials/BNC.tersoff), unchanged from the pinned LAMMPS source |
| Elements used | Carbon only; select `C` in LAMMPS. The B/N entries do not expand our project scope |
| Execution | LAMMPS in the restricted Docker worker; ASE builds structures and analyzes outputs. Native ASE Tersoff provides an independent development check with the same parameters |
| Units | LAMMPS `metal`: energy eV, length Å, time ps |
| Provenance | Exact upstream revision and SHA-256 in [`../potentials/provenance.json`](../potentials/provenance.json) |

The worker loads this file and records its hash, backend version and image ID for each run. Pristine/SV/two-DV energy/relaxation, formation analysis, stress-relaxed small-strain moduli, checked reuse and short MD/NVE are implemented. Live-model integration/evaluation remains open with Tian. See [the properties roadmap](../docs/PROPERTIES_ROADMAP.md).

## What each source supports

### `lindsay2010_tersoff` - the parameters we selected

- **Manuscript PDF p. 8:** the fit gives greatest weight to graphene phonon frequencies and zone-center acoustic velocities. Cohesive energies and lattice constants have lower weight. This is a useful reason to select it for our graphene-focused small-strain work; it is not evidence of a fit to vacancy energies or Lee's measured Young's modulus.
- **Manuscript PDF p. 10, Table 3:** optimized Tersoff has **h = -0.930** and **B = 430.0 eV**; the other parameters remain from the original set. These match the `C C C` entry of our saved potential file. The paper also describes an optimized Brenner model; we are using its Tersoff model.
- **Manuscript PDF p. 14, Table 4:** the optimized-Tersoff column gives an in-plane graphite lattice constant **a = 2.492 Å** and cohesive energy **-7.978 eV/atom**, using the paper's negative-energy convention. These are useful approximate same-model pilot comparisons, not final tolerances or measured CarbonLab results.
- **Manuscript PDF p. 15:** the improved lattice-dynamics fit comes with a worse graphite cohesive-energy fit. The parameterization is a tradeoff, not a general accuracy guarantee for carbon structures.
- **`lindsay2010_erratum`, PDF p. 1 / 209903-1:** corrects the experimental phonon-data references in Figures 1 and 2. It does not give revised potential parameters.

**Implementation consequence:** use the same pinned carbon parameters for pristine, single-vacancy and divacancy calculations. Compare implementation checks with independently checked calculations using this potential. Keep experimental and mixed-method review values as context. The equilibrium lattice constant, force consistency and strain response have been tested; see `docs/PHASE3_RESULTS.md`, `docs/PHASE4_RESULTS.md` and `docs/ACCEPTANCE_EVIDENCE_REVIEW.md`. These checks establish implementation consistency for the stated model and configurations, not universal physical accuracy.

### `tersoff1988_carbon` - original model background, not our selected parameters

- **PDF p. 1 / 2879:** the 1988 parameters were fitted primarily to carbon-polytype cohesive energies and diamond lattice constant/bulk modulus, with a diamond-vacancy constraint. This is not a fit specifically to our graphene elasticity task.
- **PDF p. 1 / 2879:** the short range excludes dihedral-angle and weak graphite interlayer forces. Use the model within its supported scope.
- **PDF p. 2 / 2880:** graphite shear stiffness is about 40% too high in this model; the paper attributes this to excessive bond-angle stiffness. Table I concerns diamond elastic moduli, not graphene Young's modulus.
- **PDF p. 2 / 2880, Table II:** graphite vacancy formation energy is 7.1 eV for the model. The defect calculations use 216-atom periodic cells. Our small monolayer calculation has different finite-size conditions.
- **PDF p. 3 / 2881:** the graphite bond length for this potential is 1.46 Å. This is a bond length, not the graphene lattice constant.

**Implementation consequence:** the original 1988 bond length and defect energy above are historical comparisons, not same-model checks for Lindsay-Broido 2010. Do not use the 1988 values as the selected model's targets. Keep the published functional-form background and its short-range limitations, and cite Lindsay-Broido for the parameters actually used.

### `banhart2011_defects` - defect definitions and theoretical context

- **PDF p. 3 / 28:** the reconstructed single vacancy is V1(5-9), with one dangling bond remaining.
- **PDF p. 4 / 29:** two neighboring missing atoms can reconstruct into V2(5-8-5). Bond rotation can produce V2(555-777); the review describes its formation energy as about 1 eV lower than V2(5-8-5).
- **PDF p. 12 / 37, Table 1:** theoretical formation energies collected from different works are 7.3-7.5 eV for V1(5-9), 7.2-7.9 eV for V2(5-8-5), and 6.4-7.5 eV for V2(555-777). These are total energies per defect, not per missing atom.
- **PDF p. 13 / 38, Mechanical Properties:** the discussion is literature context for defect effects, not a universal rule that every defective cell must have a smaller modulus.

**Implementation consequence:** record removed atom indices and the relaxed geometry. Start by calling structures single-vacancy/divacancy *candidates*. Assign ring labels only after checking the relaxed topology. A minimizer may remain in a local minimum; it need not discover every reconstruction or cross bond-rotation barriers. The review's energy ranges mix original methods and are not strict acceptance intervals for our Tersoff model.

### `lee2008_graphene` - experimental elasticity and thickness

- **PDF p. 1 / 385:** the experiment uses AFM indentation of freestanding monolayer membranes. It is a different method from our periodic 0 K small-strain calculation.
- **PDF p. 2 / 386:** sheet strain energy is normalized by area; 2D elastic constants have units of force per length. Effective 3D quantities use graphite interlayer spacing **h = 0.335 nm = 3.35 Å**. The derived 3D quantities are not intrinsic sheet properties.
- **PDF p. 3 / 387:** the final reported 2D stiffness is **340 ± 50 N/m**. The same page also reports a dataset mean of 342 N/m and standard deviation of 30 N/m across 67 fitted values; these describe a different uncertainty summary.
- **PDF p. 4 / 388:** effective Young's modulus is **1.0 ± 0.1 TPa**, assuming 0.335 nm thickness.

**Implementation consequence:** save and report the 2D modulus first. Any effective 3D value must include the thickness convention. A difference from the experiment is not automatically a failed calculation or a reason to tune the potential.

## Analysis conventions for our tools

The following are analysis definitions/guidance for implementation, not settings claimed to come from these papers.

- For a pristine reference with N atoms, use the same potential and compatible periodic-cell/relaxation conditions for each defect comparison. With n atoms removed, define `mu_C = E_pristine / N` and `E_form = E_defect - (N - n) * mu_C`. Save the energies, atom counts and reference run ID. Report eV per defect; per-removed-atom values must be separately labeled.
- For small uniaxial strain, fit saved energy/strain data about the relaxed reference. If transverse stress is relaxed to zero, `Y_2D = (1 / A0) * d²U/dε²`. Holding transverse strain fixed instead measures a constrained elastic response; do not silently call that Young's modulus. Decide and record the boundary conditions during implementation.
- `1 eV/Å² = 16.02176634 N/m`. For an effective 3D comparison, `Y_3D = Y_2D / h`; with h in meters the result is in Pa. Never use the simulation vacuum height as the physical thickness.
- Residual force/stress and fit-quality checks use actual output data. A setup failure can support an allowed correction. A literature mismatch after setup checks pass should be reported with method/model/size limitations; it does not justify changing the model to hit a target.

## Handoff and next implementation step

Tian can use `carbon_evidence.json` immediately as starter source evidence and extend retrieval using the local page corpus. This does not implement iterative retrieval or count as a completed feature demonstration.

Phase 2 is complete: the actual restricted worker relaxed 32 pristine atoms in 54 iterations, with a final maximum force of 0.002343 eV/Å against a requested 0.01 eV/Å. The measured lattice constant is 2.49205074 Å and energy is -7.97770183 eV/atom. These are CarbonLab results, not paper values. Native ASE independently reproduced the container geometry's energy/forces to within 3e-13 in the corresponding units. Full settings, versions and checks are in [the H1 handoff](../docs/PHASE2_HANDOFF.md).

The pilot starts at lattice constant 2.46 Å with seeded 0.02 Å coordinate perturbations and fixed 20 Å cell height. These are implementation defaults, not settings attributed to a paper. Its residual-stress criterion is a provisional 0.05 N/m. Review/freeze the numerical tolerances before evaluation. The detailed order and responsibilities are in [the roadmap](../docs/PROPERTIES_ROADMAP.md).

**Phase 3 update:** the [vacancy study](../docs/PHASE3_RESULTS.md) is complete. Fixed-cell comparisons use the recorded numerical lattice minimum 2.49204894 Å and compatible pristine references. SV formation energies are 0.593620 eV (4×4) and 0.545223 eV (6×6). The two DV starting candidates give 0.885572 and 10.886207 eV. The unseeded candidates retain three/four two-coordinate atoms; no reconstructed ring labels are assigned. These are local candidate states, not replacements for Banhart's reconstructed-defect values. Independent ASE reproduces LAMMPS energies/forces, but physical defect-energy accuracy remains unestablished. Do not adjust the potential or numerical criteria to force agreement with review ranges.

**Phase 4 update:** [eight accepted directional elastic responses](../docs/PHASE4_RESULTS.md) are recorded for rectangular 3×3 parents (36 atoms before removal), using a zero-stress reference and free transverse/shear stress at fixed axial strain. Pristine values are **354.805 / 354.893 N/m**, or effective **1.05912 / 1.05938 TPa** at 0.335 nm. Independent native ASE gives 354.869 / 354.870 N/m. The defect candidate results, nonlinearity/convergence checks and two retained compression-sensitive failed trials are in the results file. DV1/armchair uses a smaller pre-buckling fit window; neither acceptance criteria nor potential parameters were changed to match experiment. This is 0 K finite-cell modeling, distinct from Lee's indentation experiment. Reuse and combined agent testing remain next.


## Phase 5 — checked structure reuse and integration

Saved starting geometry now comes only from a successful, checked relaxation with matching carbon/defect/variant, parent-cell size/shape, potential hash, rules and fixed-cell/zero-stress convention. The source arrays and metadata must still match their stored hashes and pass fresh numerical/isolation checks. The new worker receives a fixed-name copy and records the source run/hash/image; it uses no new jitter and recomputes energies/forces. This is a starting-geometry reuse, not reuse of an old property as a new result. Energy-only or strained-point snapshots are not accepted.

The combined Phase 5 test used rectangular 3×3 parent cells and independent in-plane zero-stress relaxation. Its SV formation energy, 0.50267470 eV/defect, therefore has a different boundary convention from Phase 3’s fixed-cell values. Reused zigzag moduli were 354.80534356 N/m for pristine and 303.09156560 N/m for SV. A real ±5% armchair fit failed the cubic-term check; the scripted graph policy reduced it to ±1%, executed a new series and passed. Model/approval choices were scripted. These integration checks do not establish autonomous reasoning, ground-state defect topology or physical model accuracy. See [Phase 5 evidence and handoff](../docs/PHASE5_INTEGRATION.md).


## Short MD update

The approved short-MD extension uses the same pinned potential and a checked saved relaxation. The cell is fixed, including any small in-plane tilt. Recorded seeded three-dimensional velocities have zero initial center-of-mass motion. Fixed-cell NVT startup is removed before unthermostatted NVE. The nominal example uses a 300 K startup target, 0.25 fs, 100 NVT steps and 300 NVE steps; it is a short numerical demonstration, not an equilibrated 300 K property calculation.

NVE peak total-energy deviation is normalized by `0.5*(3N-3)*kB*Ttarget`, with a pre-pilot 1% guard. Cohesive energy is not the denominator; thermostat-induced energy change is excluded. Peak/endpoint changes per atom and the fitted short-window drift slope are also reported. The final nominal deviation was 0.04738%; equal-duration timestep halving reduced it by about fourfold. The separate 2 fs probe failed and was retained. Static minimization-force or decreasing-potential-energy checks are not applied to MD.

See [MD methods, sources, results and commands](../docs/SHORT_MD.md) for the primary LAMMPS references, explicit limitations, independent backend checks and optional scripted-agent correction evidence. This adds temperature/energy histories and a numerical conservation check; it does not add thermal conductivity, diffusion, melting or tensile-strength calculations.
