# Carbon paper method notes - Li

Prepared December 5, 2026 from the three supplied PDFs. These notes support the frozen team plan; they do not change its scope or choose final simulation settings. All numerical values below are literature values, not CarbonLab results. Page references give PDF page first, then the printed journal page.

## What each source supports

### `tersoff1988_carbon` - potential definition and limitations

- **PDF p. 1 / 2879:** the 1988 parameters were fitted primarily to carbon-polytype cohesive energies and diamond lattice constant/bulk modulus, with a diamond-vacancy constraint. This is not a fit specifically to our graphene elasticity task.
- **PDF p. 1 / 2879:** the short range excludes dihedral-angle and weak graphite interlayer forces. Use the model within its supported scope.
- **PDF p. 2 / 2880:** graphite shear stiffness is about 40% too high in this model; the paper attributes this to excessive bond-angle stiffness. Table I concerns diamond elastic moduli, not graphene Young's modulus.
- **PDF p. 2 / 2880, Table II:** graphite vacancy formation energy is 7.1 eV for the model. The defect calculations use 216-atom periodic cells. Our small monolayer calculation has different finite-size conditions.
- **PDF p. 3 / 2881:** the graphite bond length for this potential is 1.46 Å. This is a bond length, not the graphene lattice constant.

**Implementation consequence:** `tersoff_c` is only the shared API alias. Before using these as same-model references, choose and record the actual potential file, its source, version/hash and parameterization. A file named Tersoff may use a later parameter set. Do not generate an executable parameter file by copying OCR. Numerical tolerances will be chosen after checking the selected implementation.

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

Li's next step is to select/test the allowed potential and worker environment, then run one pristine graphene relaxation through the existing `SimulationSpec`/`Job`/`ValidationObservation` interfaces. Record versions and a real energy/force/bond-length result before adding defect and strain comparisons. Final force tolerances, strain settings and cell choices remain open for that pilot; the papers do not prescribe our defaults.
