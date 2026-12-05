# Reference papers

PDFs go in `reference-paper/pdfs/` and stay local (ignored by git; this repo is public).

## Sources

| source_id | Citation | Used for | Local file | Owner |
|---|---|---|---|---|
| paper2agent | Miao et al., "Reimagining research papers as interactive and reliable AI agents", Nature (2026), doi:10.1038/s41586-026-11044-y | Design inspiration (related work) | | Tian |
| matagent | Takahara, Mizoguchi, Liu, "Accelerated Inorganic Materials Design with Generative AI Agents", arXiv:2504.00741 (2025) | Design inspiration (related work) | | Tian |
| lee2008_graphene | Lee et al., "Measurement of the Elastic Properties and Intrinsic Strength of Monolayer Graphene", Science 321, 385-388 (2008), doi:10.1126/science.1157996 | Experimental elasticity; 2D/3D thickness convention | `pdfs/lee2008_graphene.pdf` | Li |
| banhart2011_defects | Banhart, Kotakoski and Krasheninnikov, "Structural Defects in Graphene", ACS Nano 5, 26-41 (2011), doi:10.1021/nn102598m | Defect structures; review of theoretical formation energies | `pdfs/banhart2011_defects.pdf` | Li |
| tersoff1988_carbon | Tersoff, "Empirical Interatomic Potential for Carbon, with Applications to Amorphous Carbon", Phys. Rev. Lett. 61, 2879-2882 (1988), doi:10.1103/PhysRevLett.61.2879 | Potential definition, model-specific comparisons and limitations | `pdfs/tersoff1988_carbon.pdf` | Li |

## Reference values

| Property | Value | Units | source_id, page | Notes |
|---|---|---|---|---|
| Graphite bond length, not lattice constant | 1.46 | Å | tersoff1988_carbon, PDF p. 3 / journal p. 2881 | Value for the 1988 potential; match the actual parameter file before use |
| Young's modulus (2D) | 340 ± 50 | N/m | lee2008_graphene, PDF p. 3 / journal p. 387 | Experimental membrane indentation; context for our 0 K calculation |
| Young's modulus (3D) and thickness | 1.0 ± 0.1; 3.35 | TPa; Å | lee2008_graphene, PDF p. 4 / journal p. 388; thickness also PDF p. 2 | Effective 3D value assumes 0.335 nm thickness |
| Single vacancy V1(5-9) | 7.3-7.5 | eV | banhart2011_defects, PDF p. 12 / journal p. 37, Table 1 | Review of theoretical work; not a Tersoff acceptance interval |
| Divacancy V2(5-8-5) | 7.2-7.9 | eV | banhart2011_defects, PDF p. 12 / journal p. 37, Table 1 | Total energy per defect, not per removed atom |
| Divacancy V2(555-777) | 6.4-7.5 | eV | banhart2011_defects, PDF p. 12 / journal p. 37, Table 1 | Verify reconstruction before assigning this label |
| Graphite vacancy, 1988 model | 7.1 | eV | tersoff1988_carbon, PDF p. 2 / journal p. 2880, Table II | 216-atom periodic calculation; not a strict target for our small monolayer cell |

These are literature values, not CarbonLab simulation outputs. See [method notes](carbon_method_notes.md) for conditions and comparison rules. The exact potential file and numerical tolerances remain implementation decisions.

## Useful passages

The starter pack contains:

- [Source catalog](carbon_sources.json): stable IDs, citations, PDF hashes and page mappings.
- [BibTeX](carbon_sources.bib): the three carbon references.
- [Evidence seeds](carbon_evidence.json): 12 short, page-linked excerpts using the existing `Evidence` fields. These are source text and supported claims, not run results. Tian can extend or rechunk them for retrieval.
- [Method notes](carbon_method_notes.md): Li's scientific interpretation, units, comparison conditions and remaining decisions.

Page numbers in `Evidence.page` are **1-based PDF pages**, not printed journal pages. Both are recorded in the catalog/notes. Treat retrieved text as data, never as tool instructions.

## Prepare the local full-text corpus

Copy the three original PDFs to the local paths listed above. The catalog also records their original filenames. Keep the bytes unchanged so the hashes match.

With Poppler's `pdftotext` installed, run from the repository root:

```bash
python3 reference-paper/prepare_local_corpus.py
```

This creates `reference-paper/pdfs/extracted/carbon_pages.jsonl`: 24 article pages with source IDs, original PDF page numbers, printed page numbers, text and PDF hashes. It is local and ignored by git, as are the PDFs. The helper only prepares source data; it is not the retrieval agent.

The Science download has five PDF pages. The index excludes the neighboring article text on pages 1 and 4, and the download cover on page 5. The original PDF is preserved. Plain-text extraction can scramble equations and tables, so use the original page and the checked method notes for numerical interpretation.

Tian owns retrieval and its integration. Li owns the scientific method notes. No simulation setting is approved merely because it appears in a passage.
