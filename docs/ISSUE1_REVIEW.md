# Review of Tian's issue #1 updates

**Reviewed December 5, 2026.** Agent branch: `8b00db7`. Shared-format backport on Li's branch: `827ed1b` (Tian's original commit: `d71c534`).

**Result:** the main interface, provenance and registry changes are implemented and pass review tests. [Issue #1](https://github.com/Allegro-FM-CAT/CarbonLab/issues/1) is still open. Tian's [completion reply](https://github.com/Allegro-FM-CAT/CarbonLab/issues/1#issuecomment-7445466737) explicitly leaves erratum indexing incomplete and flags Lee PDF page cleanup.

## What is resolved

| Item | Review result | Evidence |
|---|---|---|
| Store interface sync | ✅ Both branches have the same `src/memory/store.py`; no duplicate change needed. | Existing Li commit `ca2d10c`; no current diff against Tian's branch. |
| Shared `memory` provenance label | ✅ Added alongside `literature`, `user` and `default`; older plans load and unknown labels fail. Synced to Li's branch. | Tian `d71c534`, Li `827ed1b`; six provenance test cases. |
| Agent handling of memory settings | ✅ `memory_ref` must identify a recalled entry/run; trace and approval display retain the reference. This does not replace execution approval or saved-structure checks. | Tian `28fd2c1`; planner/memory tests. |
| Paper ID alignment | ✅ Original citation IDs retained, with explicit aliases for Li's IDs and matching PDF filenames. | Tian `8b00db7`; registry tests and local re-index. |
| Selected potential paper | ✅ Lindsay-Broido main paper registered; prompts distinguish it from Tersoff 1988 background. A local re-index reproduced 56 main-paper passages and retrieved the source. | Tian `8b00db7`; Li's local PDF/index check. |
| App restart and memory display | ✅ Reported by Tian: restarted updated app, displayed four memory-derived settings and rejected the plan without running jobs. | Tian's issue reply; Li has not independently observed that remote app session. |

## Checks executed on Li's machine

- **Tian's branch:** 137 tests passed in an isolated checkout at `8b00db7`, with its declared dependencies. This includes the Streamlit test suite; it is separate from Tian's reported live app session.
- **Li's branch after the shared-format sync:** 42 tests passed. No full feature-branch merge was made.
- **Local carbon re-index:** 59 Lee, 157 Banhart, 39 Tersoff, 56 Lindsay-Broido and 2 erratum passages. The three original counts total 255, matching Tian's report. Local queries retrieved the selected paper and the erratum with source IDs and PDF page numbers.
- Full extracted text remains local. These checks are not the combined real-worker agent evaluation or evidence that Tian has indexed her missing erratum.

## Remaining follow-up

1. **Tian: add the erratum PDF to her local index.** The registry entry is ready. Li already has `reference-paper/pdfs/lindsay2010_erratum.pdf`; indexing it locally produced two searchable passages. Share the PDF privately if needed; keep it out of the public repository. Rebuild the index and check an erratum query on Tian's machine.
2. **Tian: exclude neighboring articles from Lee's PDF pages 1 and 4 before final literature evaluation.** The current ingester extracts whole pages. Li's `reference-paper/carbon_sources.json` and `prepare_local_corpus.py` contain the article-boundary/crop rules. Trimming can change passage positions/IDs; preserve the original source identity and handle affected saved citations when rebuilding rather than silently treating old passage positions as unchanged.
3. **Joint: connect the real worker to the agent and SQLite store.** Follow [H1](PHASE2_HANDOFF.md). Approval, real results/artifacts, restart persistence and later experiment reuse still need combined tests. These are ongoing integration work, not regressions introduced by Tian's fixes.

The review environment also emitted optional `fontTools` warnings during PDF extraction. Source/page spot-checks remain useful before evaluation; no font-related failure is claimed from those warnings alone.

Li can continue Phase 3 while Tian finishes the paper cleanup and connects the H1 tools.

**Follow-up posted at Li's request:** issue #1's checklist now separates six completed items from five open paper/worker tasks. A [handoff comment tagging @tians302](https://github.com/Allegro-FM-CAT/CarbonLab/issues/1#issuecomment-7446078941) links the H1 instructions, records the shared-format sync and test results, and asks for update commits, checks and any interface mismatches. The issue remains open; no remaining task is marked complete in advance.
