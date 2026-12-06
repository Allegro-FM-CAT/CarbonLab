"""Final cited report, checked in code (owner: Tian).

The model writes the report with the typed `write_report` tool. `check_report` refuses it,
with a message the model sees on retry, unless every claim:
- cites at least one source;
- cites only passages that were retrieved in this study and runs that passed their checks
  (this study's runs, or earlier runs it reused);
- states only numbers that appear in what it cites (passage text, a run's measured values or
  its settings), the question, or small whole-number counts (0-10, no decimal point).

This puts PLAN_FINAL.md 6 "report computed numbers from real checked outputs" into code. It
cannot tell whether a number is *read correctly* (e.g. a table's "5-9" configuration label quoted
as an energy range): that still needs the citation audit.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from src.agent.tool_calls import WriteReportArgs

# A number must stand alone: not glued to letters/digits on either side, so ids such as
# "study-fd6923eb" or "ev-113f34c67032" do not yield 923 or 113 (found in a real report, 2026-12-05).
_NUM = re.compile(r"(?<![\w.])[-−]?\d+(?:[.,]\d+)?(?:[eE][-+]?\d+)?(?![\w])")
# Whole numbers 0-10 written without a decimal point ("two divacancies", "4x4", "7 points") are counts,
# allowed without a source. "1.0" is a value, not a count (found by test: "1.0 TPa" slipped through).
_COUNT = re.compile(r"^-?(?:[0-9]|10)$")


class ReportRejected(ValueError):
    """The report breaks a citation or number rule; the message says which claim and why."""


@dataclass
class RunFacts:
    """What a checked run can support: its id, settings and measured values."""

    run_id: str
    spec: dict
    values: dict[str, float]
    units: dict[str, str]

    def numbers(self) -> set[float]:
        nums = set(self.values.values()) | _numbers_in(str(self.spec))
        if any("TPa" in u for u in self.units.values()) or any("3D" in k for k in self.values):
            # Effective 3D moduli use the fixed 0.335 nm thickness convention (Li's analysis); a claim citing
            # the run may state it. Found in the live pilot: a correct claim was refused for "0.335 nm".
            nums |= {THICKNESS_NM, THICKNESS_NM * 10}
        return nums


def _numbers_in(text: str) -> set[float]:
    # pypdf renders lee2008's "0.335" as "0:335" (same fix as the search tokenizer).
    text = re.sub(r"(\d):(\d{3})\b", r"\1.\2", text)
    out = set()
    for m in _NUM.findall(text.replace("−", "-").replace("–", " ")):
        try:
            out.add(float(m.replace(",", "")))
        except ValueError:
            pass
    return out


_NUM_PCT = re.compile(_NUM.pattern + r"(\s*%)?")
THICKNESS_NM = 0.335
# A number followed by one of these units may also match its value in the paired unit (live pilot: the model
# wrote "3.35 Å" for a passage's "0.335 nm" and was refused). Only these exact conversions are allowed.
_UNIT_FACTORS = [
    (re.compile(r"^\s*(Å|angstrom|Angstrom)"), 0.1),   # Å -> nm
    (re.compile(r"^\s*nm\b"), 10.0),                  # nm -> Å
    (re.compile(r"^\s*GPa\b"), 0.001),                # GPa -> TPa
    (re.compile(r"^\s*TPa\b"), 1000.0),               # TPa -> GPa
]


def _claim_numbers(text: str) -> list[tuple[float, list[float]]]:
    """(number, factors it may be converted by) for each number stated in a claim, leaving out small
    whole-number counts. Factor 1 is always allowed; "N%" may also match N/100; a number followed by a
    unit in _UNIT_FACTORS may also match its value in the paired unit.

    Only a number written with "%" may match a fraction in the sources ("1%" <-> 0.01): converting
    every fraction let a 1% strain window "support" a claimed 1.0 TPa (found by test).
    """
    out = []
    norm = text.replace("−", "-").replace("\u2013", " ").replace("\u202f", " ").replace("\u00a0", " ")
    for m in _NUM_PCT.finditer(norm):
        token, pct = m.group(0).rstrip("% \t"), bool(m.group(1))
        if not pct and _COUNT.match(token):
            continue
        try:
            value = float(token.replace(",", ""))
        except ValueError:
            continue
        factors = [1.0] + ([0.01] if pct else [])
        after = norm[m.end():m.end() + 12]
        factors += [f for pattern, f in _UNIT_FACTORS if pattern.match(after)]
        out.append((value, factors))
    return out


def _claim_ok(n: float, factors: list[float], pool: set[float]) -> bool:
    return any(_supported(n * f, pool) for f in factors)


def _supported(n: float, pool: set[float]) -> bool:
    for p in pool:
        if p == n or (p != 0 and abs(p - n) / abs(p) <= 0.01) or abs(abs(p) - abs(n)) < 1e-9:
            return True
    return False


def check_report(args: WriteReportArgs, *, question: str, evidence: dict[str, dict],
                 runs: dict[str, RunFacts]) -> WriteReportArgs:
    """`evidence`: evidence_id -> {source_id, page, passage}; `runs`: checked runs that may be cited."""
    q_nums = _numbers_in(question)
    for i, claim in enumerate(args.claims):
        if not claim.evidence_ids and not claim.run_ids:
            raise ReportRejected(f"claim {i} cites nothing; cite retrieved evidence_ids and/or checked run_ids")
        bad_ev = [e for e in claim.evidence_ids if e not in evidence]
        if bad_ev:
            raise ReportRejected(f"claim {i} cites evidence {bad_ev} that was not retrieved; use {sorted(evidence)}")
        bad_runs = [r for r in claim.run_ids if r not in runs]
        if bad_runs:
            raise ReportRejected(f"claim {i} cites runs {bad_runs} that are not checked runs of this study; "
                                 f"use {sorted(runs)}")
        pool = set(q_nums)
        for e in claim.evidence_ids:
            pool |= _ev_numbers(evidence[e])
        for r in claim.run_ids:
            pool |= runs[r].numbers()
        unsupported = [n for n, factors in _claim_numbers(claim.statement) if not _claim_ok(n, factors, pool)]
        if unsupported:
            raise ReportRejected(
                f"claim {i} (\"{claim.statement[:200]}\") states {sorted(set(unsupported))} but its cited sources "
                "do not contain these numbers; state only numbers from the cited passages or the cited runs' "
                "measured values"
            )
    # The summary and limitations have no per-sentence citations: their numbers must come from
    # something provided to the report (any passage or run). Found when a summary quoted values
    # that no claim had checked.
    pool_all = set(q_nums)
    for ev in evidence.values():
        pool_all |= _ev_numbers(ev)
    for r in runs.values():
        pool_all |= r.numbers()
    for part, text in (("summary", args.summary), ("limitations", args.limitations)):
        unsupported = [n for n, factors in _claim_numbers(text) if not _claim_ok(n, factors, pool_all)]
        if unsupported:
            raise ReportRejected(f"the {part} states {sorted(set(unsupported))}, which appear in none of the passages "
                                 "or runs provided; remove them or move them into a cited claim")
    return args


def _ev_numbers(ev: dict) -> set[float]:
    years = {float(y) for y in re.findall(r"\d{4}", ev["source_id"])}  # "lee2008" -> 2008
    return _numbers_in(ev["passage"]) | years


def render_markdown(args: WriteReportArgs, *, question: str, evidence: dict[str, dict], fake: bool,
                    study_id: str) -> str:
    lines = []
    if fake:
        lines += ["> **FAKE TOOLS — example data, not results. Do not use.**", ""]
    lines += [f"# Study {study_id}", "", f"**Question.** {question}", "", "## Summary", "", args.summary, "",
              "## Findings", ""]
    for c in args.claims:
        cites = [f"{evidence[e]['source_id']} p.{evidence[e]['page']}" for e in c.evidence_ids]
        cites += [f"run {r}" for r in c.run_ids]
        lines.append(f"- {c.statement} [{'; '.join(cites)}]")
    if args.limitations:
        lines += ["", "## Limitations", "", args.limitations]
    lines += ["", "## Sources", ""]
    used = {e for c in args.claims for e in c.evidence_ids}
    for e in sorted(used):
        ev = evidence[e]
        lines.append(f"- `{e}`: {ev['source_id']}, PDF p.{ev['page']}")
    return "\n".join(lines) + "\n"


def save_report(markdown: str, study_id: str, fake: bool, report_dir: Optional[Path] = None) -> Path:
    from src.tools.runtime import runtime_dir

    d = Path(report_dir) if report_dir else runtime_dir() / "reports"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{'FAKE-' if fake else ''}{study_id}.md"
    path.write_text(markdown, encoding="utf-8")
    return path
