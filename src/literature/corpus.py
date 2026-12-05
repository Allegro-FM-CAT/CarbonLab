"""Paper registry and PDF ingest into page-labeled passages (owner: Tian).

- `reference-paper/sources.json` lists each paper (source_id, citation, role, file). It holds
  metadata only and is committed; PDFs stay in `reference-paper/pdfs/` (gitignored, public repo).
- `build_corpus` extracts text page by page with pypdf, splits each page into short passages,
  and writes them to `runtime/literature/passages.jsonl` (also not committed: it contains
  copyrighted text). Every passage keeps its source_id and 1-based PDF page for citation.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Iterable, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from src.tools.runtime import runtime_dir

REPO_ROOT = Path(__file__).resolve().parents[2]
PAPER_DIR = REPO_ROOT / "reference-paper"
SOURCES_FILE = PAPER_DIR / "sources.json"
PDF_DIR = PAPER_DIR / "pdfs"

PASSAGE_TARGET_CHARS = 700
PASSAGE_MAX_CHARS = 1200
MIN_PASSAGE_CHARS = 80
OVERLAP_MAX_CHARS = 300


class Source(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str = Field(pattern=r"^[a-z0-9_\-]+$")
    citation: str
    role: Literal["related_work", "reference_values", "method", "potential", "background", "documentation"]
    file: str
    # Other ids for the same paper, e.g. Li's source pack (reference-paper/carbon_sources.json). Our ids are kept
    # because saved citations (evidence ids are derived from them) must keep resolving.
    aliases: list[str] = Field(default_factory=list)

    @property
    def path(self) -> Path:
        return PDF_DIR / self.file


class Passage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    passage_id: str
    source_id: str
    page: int = Field(ge=1)
    text: str
    file_sha256: str


def default_corpus_path() -> Path:
    return runtime_dir() / "literature" / "passages.jsonl"


def load_sources(path: Path = SOURCES_FILE) -> list[Source]:
    data = json.loads(Path(path).read_text())
    sources = [Source.model_validate(s) for s in data["sources"]]
    names = [n for s in sources for n in (s.source_id, *s.aliases)]
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        raise ValueError(f"source ids/aliases used twice: {sorted(dup)}")
    return sources


def resolve_source_id(any_id: str, sources: Optional[list[Source]] = None) -> Optional[str]:
    """Our source_id for an id or alias (e.g. Li's "lee2008_graphene" -> "lee2008"); None if unknown."""
    for s in sources if sources is not None else load_sources():
        if any_id == s.source_id or any_id in s.aliases:
            return s.source_id
    return None


# Symbol-font glyphs that pypdf cannot map emits as "/Hnnnnn" (seen in the ACS Nano PDF).
# Checked against the rendered page (banhart2011 PDF p.12, Table 1: "7.3/H110027.5" is 7.3–7.5).
_GLYPHS = {
    "/H11002": "–", "/H11546": "–", "/H11015": "≈", "/H11545": "+", "/H11001": "+",
    "/H11549": "=", "/H11011": "~", "/H9258": "θ",
}
_GLYPH_RE = re.compile("|".join(re.escape(k) for k in sorted(_GLYPHS, key=len, reverse=True)))


def _clean(text: str) -> str:
    text = _GLYPH_RE.sub(lambda m: _GLYPHS[m.group(0)], text)
    text = text.replace("­", "")                      # soft hyphen
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)           # de-hyphenate line breaks
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


_SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z(\[])")


def split_page(text: str) -> list[str]:
    """Split one page into passages of about PASSAGE_TARGET_CHARS on sentence breaks,
    with a one-sentence overlap between neighbouring passages."""
    paragraphs = [re.sub(r"\s*\n\s*", " ", p).strip() for p in re.split(r"\n\s*\n", _clean(text))]
    pieces: list[str] = []
    for para in paragraphs:
        pieces.extend(s.strip() for s in _SENTENCE_END.split(para) if s.strip())

    passages, buf, last = [], "", ""
    for piece in pieces:
        while len(piece) > PASSAGE_MAX_CHARS:           # a single overlong sentence or table row
            passages.append(piece[:PASSAGE_MAX_CHARS])
            piece = piece[PASSAGE_MAX_CHARS:]
        if buf and len(buf) + 1 + len(piece) > PASSAGE_TARGET_CHARS:
            passages.append(buf)
            # Overlap: start the next passage with the previous sentence, so a value and the
            # sentence that qualifies it (e.g. "340 N/m" and "thickness 0.335 nm") stay together.
            buf = f"{last} {piece}" if last and len(last) <= OVERLAP_MAX_CHARS else piece
        else:
            buf = f"{buf} {piece}".strip()
        last = piece
    if buf:
        passages.append(buf)
    # Merge a tiny tail into the previous passage so captions/footers do not stand alone.
    out: list[str] = []
    for p in passages:
        if out and len(p) < MIN_PASSAGE_CHARS:
            out[-1] = f"{out[-1]} {p}"
        else:
            out.append(p)
    return out


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def extract_passages(source: Source, pdf_path: Optional[Path] = None) -> list[Passage]:
    from pypdf import PdfReader

    path = pdf_path or source.path
    digest = _sha256(path)
    reader = PdfReader(str(path))
    out = []
    for page_no, page in enumerate(reader.pages, start=1):
        for i, text in enumerate(split_page(page.extract_text() or "")):
            pid = hashlib.sha1(f"{source.source_id}|{page_no}|{i}|{digest}".encode()).hexdigest()[:12]
            out.append(Passage(passage_id=f"ev-{pid}", source_id=source.source_id, page=page_no,
                               text=text, file_sha256=digest))
    return out


def build_corpus(
    sources: Iterable[Source], out_path: Optional[Path] = None, pdf_dir: Optional[Path] = None
) -> tuple[Path, dict[str, int], list[str]]:
    """Extract every available PDF. Returns (corpus path, passages per source, missing files)."""
    out_path = Path(out_path) if out_path is not None else default_corpus_path()
    pdf_dir = Path(pdf_dir) if pdf_dir is not None else PDF_DIR
    out_path.parent.mkdir(parents=True, exist_ok=True)
    counts, missing, all_passages = {}, [], []
    for src in sources:
        pdf = pdf_dir / src.file
        if not pdf.exists():
            missing.append(f"{src.source_id}: {pdf}")
            continue
        ps = extract_passages(src, pdf)
        counts[src.source_id] = len(ps)
        all_passages.extend(ps)
    tmp = out_path.with_suffix(".tmp")
    tmp.write_text("".join(p.model_dump_json() + "\n" for p in all_passages), encoding="utf-8")
    tmp.replace(out_path)
    return out_path, counts, missing


def load_corpus(path: Optional[Path] = None) -> list[Passage]:
    path = Path(path) if path is not None else default_corpus_path()
    if not path.exists():
        return []
    return [Passage.model_validate_json(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
