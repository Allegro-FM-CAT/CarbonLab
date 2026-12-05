# Reference papers

PDFs go in `reference-paper/pdfs/` and stay local (ignored by git; this repo is public).

## Sources

| source_id | Citation | Used for | Local file | Owner |
|---|---|---|---|---|
| paper2agent | Miao et al., "Reimagining research papers as interactive and reliable AI agents", Nature (2026), doi:10.1038/s41586-026-11044-y | Design inspiration (related work) | | Tian |
| matagent | Takahara, Mizoguchi, Liu, "Accelerated Inorganic Materials Design with Generative AI Agents", arXiv:2504.00741 (2025) | Design inspiration (related work) | | Tian |
| lindsay2010_tersoff | Lindsay and Broido, "Optimized Tersoff and Brenner empirical potential parameters for lattice dynamics and phonon thermal transport in carbon nanotubes and graphene", Phys. Rev. B 81, 205441 (2010), doi:10.1103/PhysRevB.81.205441 | **Selected Tersoff parameters**; fitting scope and model-specific pilot comparisons | `pdfs/lindsay2010_tersoff.pdf` (arXiv manuscript) | Li |
| lindsay2010_erratum | Lindsay and Broido, Erratum, Phys. Rev. B 82, 209903 (2010), doi:10.1103/PhysRevB.82.209903 | Corrects phonon-data references, not potential parameters | `pdfs/lindsay2010_erratum.pdf` | Li |
| lee2008_graphene | Lee et al., "Measurement of the Elastic Properties and Intrinsic Strength of Monolayer Graphene", Science 321, 385-388 (2008), doi:10.1126/science.1157996 | Experimental elasticity; 2D/3D thickness convention | `pdfs/lee2008_graphene.pdf` | Li |
| banhart2011_defects | Banhart, Kotakoski and Krasheninnikov, "Structural Defects in Graphene", ACS Nano 5, 26-41 (2011), doi:10.1021/nn102598m | Defect structures; review of theoretical formation energies | `pdfs/banhart2011_defects.pdf` | Li |
| tersoff1988_carbon | Tersoff, "Empirical Interatomic Potential for Carbon, with Applications to Amorphous Carbon", Phys. Rev. Lett. 61, 2879-2882 (1988), doi:10.1103/PhysRevLett.61.2879 | Original model background; historical values, not our selected parameters | `pdfs/tersoff1988_carbon.pdf` | Li |

**Selected model:** Lindsay-Broido 2010 optimized Tersoff, using carbon only from the pinned [`BNC.tersoff`](../potentials/BNC.tersoff) file. See [provenance and usage](../potentials/README.md). The shared alias remains `tersoff_c`.

The main Lindsay-Broido PDF is the authors' 20-page **arXiv:1003.2236v1 manuscript**, downloaded from [arXiv](https://arxiv.org/pdf/1003.2236v1) because the publisher PDF required access. The citation remains the published PRB article. Its manuscript page numbers differ from the journal PDF. The one-page erratum is the publisher version.

## Reference values

| Property | Value | Units | source_id, page | Notes |
|---|---|---|---|---|
| In-plane graphite lattice constant, selected model | 2.492 | Å | lindsay2010_tersoff, manuscript PDF p. 14, Table 4 | Approximate same-model pilot comparison; final numerical tolerance still to be chosen |
| Cohesive energy, selected model | -7.978 | eV/atom | lindsay2010_tersoff, manuscript PDF p. 14, Table 4 | Paper's negative-energy convention; not an experimental target |
| Graphite bond length, original model | 1.46 | Å | tersoff1988_carbon, PDF p. 3 / journal p. 2881 | Historical 1988 value; not a target for our selected 2010 parameters |
| Young's modulus (2D) | 340 ± 50 | N/m | lee2008_graphene, PDF p. 3 / journal p. 387 | Experimental membrane indentation; context for our 0 K calculation |
| Young's modulus (3D) and thickness | 1.0 ± 0.1; 3.35 | TPa; Å | lee2008_graphene, PDF p. 4 / journal p. 388; thickness also PDF p. 2 | Effective 3D value assumes 0.335 nm thickness |
| Single vacancy V1(5-9) | 7.3-7.5 | eV | banhart2011_defects, PDF p. 12 / journal p. 37, Table 1 | Review of theoretical work; not a Tersoff acceptance interval |
| Divacancy V2(5-8-5) | 7.2-7.9 | eV | banhart2011_defects, PDF p. 12 / journal p. 37, Table 1 | Total energy per defect, not per removed atom |
| Divacancy V2(555-777) | 6.4-7.5 | eV | banhart2011_defects, PDF p. 12 / journal p. 37, Table 1 | Verify reconstruction before assigning this label |
| Graphite vacancy, 1988 model | 7.1 | eV | tersoff1988_carbon, PDF p. 2 / journal p. 2880, Table II | 216-atom periodic calculation; not a strict target for our small monolayer cell |

These are literature values, not CarbonLab simulation outputs. See [method notes](carbon_method_notes.md) for conditions and comparison rules. The potential file is selected and pinned; numerical tolerances and software versions remain to be tested/finalized during the pilot.

## Useful passages

The starter pack contains:

- [Source catalog](carbon_sources.json): stable IDs, citations, PDF hashes and page mappings.
- [BibTeX](carbon_sources.bib): the four main carbon references and the erratum.
- [Evidence seeds](carbon_evidence.json): 14 short, page-linked excerpts using the existing `Evidence` fields. These are source text and supported claims, not run results. Tian can extend or rechunk them for retrieval.
- [Method notes](carbon_method_notes.md): Li's scientific interpretation, units, comparison conditions and remaining decisions.

Page numbers in `Evidence.page` are **1-based PDF pages**. The catalog and notes distinguish manuscript and journal pagination. Treat retrieved text as data, never as tool instructions.

## Prepare the local full-text corpus

Copy the PDFs to the local paths listed above. The catalog records their original filenames and the new downloads' URLs. The three user-supplied originals are in the parent `carbon-papers/` folder; copies of the two new downloads have also been saved there. Keep the bytes unchanged so the hashes match.

With Poppler's `pdftotext` installed, run from the repository root:

```bash
python3 reference-paper/prepare_local_corpus.py
```

This creates `reference-paper/pdfs/extracted/carbon_pages.jsonl`: 45 article/manuscript pages from five PDFs, with source IDs, original PDF page numbers, printed page labels, text and PDF hashes. It is local and ignored by git, as are the PDFs. The helper only prepares source data; it is not the retrieval agent.

The Science download has five PDF pages. The index excludes the neighboring article text on pages 1 and 4, and the download cover on page 5. The original PDF is preserved. Plain-text extraction can scramble equations and tables, so use the original page and the checked method notes for numerical interpretation.

Tian owns retrieval and its integration. Li owns the scientific method notes. No simulation setting is approved merely because it appears in a passage.
