"""In a combined copy, import Li's locally extracted/cropped pages into Tian's search index.

No PDF text is committed. Example: python integration/import_pages.py --pages /path/carbon_pages.jsonl
"""

import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main():
    from src.literature.corpus import Passage, default_corpus_path, split_page

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or default_corpus_path()
    if output.exists():
        raise ValueError("Choose a new output path; existing citation indexes are preserved")
    passages = []
    for line in args.pages.read_text().splitlines():
        page = json.loads(line)
        for text in split_page(page["text"]):
            pid = "ev-" + hashlib.sha256(f"{page['source_id']}:{page['page']}:{text}".encode()).hexdigest()[:12]
            passages.append(Passage(passage_id=pid, source_id=page["source_id"], page=page["page"],
                                    text=text, file_sha256=page["file_sha256"]))
    if not passages:
        raise ValueError("No paper passages were found")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("".join(p.model_dump_json() + "\n" for p in passages))
    print(f"Imported {len(passages)} local passages: {output}")


if __name__ == "__main__":
    main()
