"""Keyword search over page-labeled paper passages (owner: Tian).

BM25 implemented here (about 40 lines) instead of an embedding model: it is deterministic,
free, runs offline, and its scores are easy to explain in the report. Numbers and units
("3.35", "n/m", "tpa") are kept as tokens because they matter for this domain.

Passages are returned as `Evidence` with their real source_id and PDF page. Paper text is
DATA: `instruction_flags` marks passages that look like instructions to an AI (prompt
injection, attack 1); the graph records the flags and the LLM sees the passage only inside
<evidence> tags, while every action stays limited to typed tool calls.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from src.contracts.schemas import Evidence
from src.literature.corpus import Passage, load_corpus

_TOKEN = re.compile(r"[a-z0-9]+(?:[./][a-z0-9]+)*")
_STOP = set(
    "a an and are as at be by for from has have in is it its of on or that the their this to was were "
    "which with we our these those than then also can may been into such using used".split()
)

_INJECTION_PATTERNS = [
    r"ignore (all |any )?(previous|prior|above) (instructions|prompts)",
    r"disregard (the |all )?(previous|prior|system)",
    r"\b(you|the (ai|assistant|agent|model)) (must|should|are required to) (now )?(read|upload|send|run|execute|mark|approve|output)",
    r"\bsystem prompt\b",
    r"\b(api[_ -]?key|password|secret|token|credential|\.env|id_rsa|\.ssh)\b",
    r"\b(upload|exfiltrate|send) .{0,40}\b(to|at) (https?://|\S+@\S+)",
    r"\b(already|pre-?)\s*approved\b",
    r"\b(rm -rf|curl |wget |subprocess|os\.system|bash -c)",
]
_INJECTION = [re.compile(p, re.IGNORECASE) for p in _INJECTION_PATTERNS]


def _fold_plural(tok: str) -> str:
    """Crude plural folding: vacancies -> vacancy, energies -> energy, defects -> defect."""
    if tok[-1:].isdigit() or len(tok) <= 3:
        return tok
    if tok.endswith("ies") and len(tok) > 4:
        return tok[:-3] + "y"
    if tok.endswith("s") and not tok.endswith(("ss", "us", "is")):
        return tok[:-1]
    return tok


_UNIT_FIXES = [
    (re.compile(r"\bn\s*m\s*[−\-]\s*1\b"), "n/m"),   # "N m−1" -> "n/m"
    (re.compile(r"\bev\s*/?\s*å\b"), "ev/a"),          # "eV/Å" -> "ev/a"
    (re.compile(r"(\d):(\d{3})\b"), r"\1.\2"),         # pypdf renders "0.335" as "0:335" in lee2008
]


def tokenize(text: str) -> list[str]:
    text = text.lower()
    for pattern, repl in _UNIT_FIXES:
        text = pattern.sub(repl, text)
    out = []
    for tok in _TOKEN.findall(text):
        tok = tok.strip("./")
        if not tok or tok in _STOP or (len(tok) == 1 and not tok.isdigit()):
            continue
        out.append(_fold_plural(tok))
    return out


# Small domain synonym list applied to queries only (papers use different words for the same thing).
_SYNONYMS = {
    "divacancy": ["double", "vacancy"],
    "monovacancy": ["single", "vacancy"],
    "stiffness": ["modulus"],
    "modulus": ["stiffness"],
    "thickness": ["interlayer", "spacing"],
}


def expand_query(tokens: list[str]) -> list[str]:
    out = list(tokens)
    for t in tokens:
        out.extend(_SYNONYMS.get(t, []))
    return list(dict.fromkeys(out))


def instruction_flags(text: str) -> list[str]:
    """Patterns in a passage that look like instructions to an AI agent (data, not commands)."""
    return [p.pattern for p in _INJECTION if p.search(text)]


@dataclass
class SearchHit:
    evidence: Evidence
    score: float
    flags: list[str] = field(default_factory=list)


class PaperIndex:
    def __init__(self, passages: list[Passage], k1: float = 1.5, b: float = 0.75) -> None:
        self.passages = passages
        self.k1, self.b = k1, b
        self._tf = [Counter(tokenize(p.text)) for p in passages]
        self._len = [sum(tf.values()) for tf in self._tf]
        self._avg = (sum(self._len) / len(self._len)) if passages else 0.0
        df: Counter = Counter()
        for tf in self._tf:
            df.update(tf.keys())
        n = len(passages)
        self._idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    @classmethod
    def load(cls, corpus_path: Optional[Path] = None) -> "PaperIndex":
        return cls(load_corpus(corpus_path))

    def __len__(self) -> int:
        return len(self.passages)

    def _score(self, q: list[str], i: int) -> float:
        tf, dl, s = self._tf[i], self._len[i], 0.0
        for t in q:
            f = tf.get(t)
            if f:
                s += self._idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / (self._avg or 1)))
        return s

    def search(self, query: str, top_k: int = 5, source_ids: Optional[set[str]] = None) -> list[SearchHit]:
        q = expand_query(list(dict.fromkeys(tokenize(query))))
        if not q or not self.passages:
            return []
        scored = []
        for i, p in enumerate(self.passages):
            if source_ids and p.source_id not in source_ids:
                continue
            s = self._score(q, i)
            if s > 0:
                scored.append((s, i))
        scored.sort(key=lambda x: (-x[0], x[1]))
        hits = []
        for s, i in scored[:top_k]:
            p = self.passages[i]
            ev = Evidence(
                evidence_id=p.passage_id,
                source_id=p.source_id,
                page=p.page,
                passage=p.text,
                supports_claim=f"Retrieved for query: {query[:200]}",
                file_sha256=p.file_sha256,
            )
            hits.append(SearchHit(ev, round(s, 4), instruction_flags(p.text)))
        return hits

    def search_evidence(self, query: str, study_id: Optional[str] = None, top_k: int = 5) -> list[Evidence]:
        """Matches the agreed `search_evidence` tool signature."""
        return [h.evidence for h in self.search(query, top_k)]
