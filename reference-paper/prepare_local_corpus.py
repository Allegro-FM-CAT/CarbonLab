"""Prepare local article pages with Poppler; no retrieval or simulation execution.

Run: python3 reference-paper/prepare_local_corpus.py
Original PDFs and the generated full text remain under git-ignored pdfs/.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import unicodedata


def prepare() -> None:
    root = Path(__file__).resolve().parent
    catalog = json.loads((root / "carbon_sources.json").read_text(encoding="utf-8"))
    executable = shutil.which("pdftotext")
    if executable is None:
        raise SystemExit("Install Poppler (pdftotext), then run this helper again.")

    pages = []
    for source in catalog["sources"]:
        pdf = root / source["local_pdf"]
        if not pdf.is_file():
            raise SystemExit(f"Missing PDF: {pdf}; see reference-paper/README.md")
        digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
        if digest != source["sha256"]:
            raise SystemExit(f"PDF hash mismatch: {pdf}; keep the supplied original bytes.")
        for page in source["article_pdf_pages"]:
            region_args = []
            for region in source.get("extraction_regions", []):
                if region["page"] == page:
                    region_args = [
                        "-r", str(region["dpi"]), "-x", str(region["x"]),
                        "-y", str(region["y"]), "-W", str(region["width"]),
                        "-H", str(region["height"]),
                    ]
            result = subprocess.run(
                [executable, "-f", str(page), "-l", str(page), "-enc", "UTF-8", *region_args, str(pdf), "-"],
                check=True, capture_output=True, text=True, encoding="utf-8",
            )
            text = result.stdout
            for trim in source["trims"]:
                if trim["page"] != page:
                    continue
                key = "keep_from" if "keep_from" in trim else "keep_through"
                marker = trim[key]
                if text.count(marker) != 1:
                    raise ValueError(f"Expected one article boundary {marker!r}: {pdf}, page {page}")
                position = text.index(marker)
                text = text[position:] if key == "keep_from" else text[:position + len(marker)]
            text = unicodedata.normalize("NFC", text)
            text = "".join(c for c in text if c.isprintable() or c.isspace())
            text = " ".join(text.split())
            if not text:
                raise ValueError(f"Empty article page: {pdf}, page {page}")
            pages.append({
                "source_id": source["source_id"],
                "page": page,
                "printed_page": source.get("printed_page_labels", {}).get(
                    str(page), source["printed_page_start"] + page - 1
                ),
                "file_sha256": digest,
                "text": text,
            })

    output = root / "pdfs" / "extracted" / "carbon_pages.jsonl"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "".join(json.dumps(page, ensure_ascii=False) + "\n" for page in pages),
        encoding="utf-8",
    )
    print(f"Prepared {len(pages)} article pages from {len(catalog['sources'])} PDFs: {output}")


if __name__ == "__main__":
    prepare()
