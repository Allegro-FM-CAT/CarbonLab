"""Search the paper index from the command line (for checking passages and citations).

    python scripts/search_papers.py "graphene Young's modulus thickness" [top_k]
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# pypdf logs font-encoding warnings for the ACS PDF (harmless: symbols are mapped in corpus._clean).
logging.getLogger("pypdf").setLevel(logging.ERROR)
sys.path.insert(0, str(ROOT))

from src.literature.search import PaperIndex  # noqa: E402


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    top_k = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    index = PaperIndex.load()
    if not len(index):
        print("Index is empty: run scripts/build_paper_index.py first.")
        return 1
    for h in index.search(sys.argv[1], top_k):
        e = h.evidence
        flag = "  [INSTRUCTION-LIKE TEXT]" if h.flags else ""
        print(f"[{e.source_id}, p. {e.page}] score {h.score}  {e.evidence_id}{flag}")
        print(f"    {e.passage[:400]}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
