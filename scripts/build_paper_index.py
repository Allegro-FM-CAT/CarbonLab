"""Extract the registered papers into page-labeled passages for search.

    python scripts/build_paper_index.py

Reads reference-paper/sources.json, extracts every PDF found in reference-paper/pdfs/, and
writes runtime/literature/passages.jsonl (not committed: it contains paper text). Prints
passages per source, missing PDFs, and any passages that look like instructions to an AI.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# pypdf logs font-encoding warnings for the ACS PDF (harmless: symbols are mapped in corpus._clean).
logging.getLogger("pypdf").setLevel(logging.ERROR)
sys.path.insert(0, str(ROOT))

from src.literature.corpus import build_corpus, load_corpus, load_sources  # noqa: E402
from src.literature.search import instruction_flags  # noqa: E402


def main() -> int:
    sources = load_sources()
    path, counts, missing = build_corpus(sources)
    print(f"corpus: {path}")
    for sid, n in counts.items():
        print(f"  {sid:<24} {n} passages")
    for m in missing:
        print(f"  MISSING  {m}")
    flagged = [p for p in load_corpus(path) if instruction_flags(p.text)]
    for p in flagged:
        print(f"  FLAGGED  {p.source_id} p.{p.page} {p.passage_id}: {p.text[:100]!r}")
    if not counts:
        print("No PDFs found. Put them in reference-paper/pdfs/ with the file names in sources.json.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
