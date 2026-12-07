"""Final cited report, checked in code (owner: Tian).

The model writes the report with the typed `write_report` tool. `check_report` refuses it,
with a message the model sees on retry, unless every claim:
- cites at least one source;
- cites only passages that were retrieved in this study and runs that passed their checks
  (this study's runs, or earlier runs it reused);
- states only numbers supported by its citations, including checked comparisons and
  explicitly labeled modulus conversions, or permitted question values and counts.

This puts PLAN_FINAL.md 6 "report computed numbers from real checked outputs" into code. It
cannot tell whether a number is *read correctly* (e.g. a table's "5-9" configuration label quoted
as an energy range): that still needs the citation audit.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from typing import Optional

from src.agent.tool_calls import ReportClaim, WriteReportArgs

# A number must stand alone: not glued to letters/digits on either side, so ids such as
# "study-fd6923eb" or "ev-113f34c67032" do not yield 923 or 113 (found in a real report, 2026-12-05).
_NUM = re.compile(r"(?<![\w.])[-−]?\d+(?:[.,]\d+)?(?:[eE][-+]?\d+)?(?![\w])")
_EXPONENT_DASH = re.compile(r"(?<=\d)([eE])[‐‑−](?=\d)")
_TIMES_TEN = re.compile(r"(?<=\d)\s*×\s*10(?:\s*\^\s*([+\-‐‑−]?\d+)|([⁺⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+))(?!\w)")
_EXPONENT_CHARS = str.maketrans("⁺⁻⁰¹²³⁴⁵⁶⁷⁸⁹‐‑−", "+-0123456789---")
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
    directional_difference: Optional[dict] = None

    def cited_difference(self, run_ids: set[str]) -> Optional[dict]:
        comparison = self.directional_difference
        if comparison and {self.run_id, comparison["zigzag_run_id"]} <= run_ids:
            return comparison
        return None

    def numbers(self) -> set[float]:
        nums = set(self.values.values()) | _numbers_in(str(self.spec))
        if any("TPa" in u for u in self.units.values()) or any("3D" in k for k in self.values):
            # Effective 3D moduli use the fixed 0.335 nm thickness convention (Li's analysis); a claim citing
            # the run may state it. Found in the live pilot: a correct claim was refused for "0.335 nm".
            nums |= {THICKNESS_NM, THICKNESS_NM * 10}
        return nums


def _normalize_numbers(text: str) -> str:
    """Write scientific notation as one numeric token before scanning text."""
    text = _EXPONENT_DASH.sub(r"\1-", text)
    text = _TIMES_TEN.sub(lambda m: "e" + (m[1] or m[2]).translate(_EXPONENT_CHARS), text)
    return text.replace("−", "-").replace("–", " ").replace("\u202f", " ").replace("\u00a0", " ")


def _numbers_in(text: str) -> set[float]:
    # pypdf renders lee2008's "0.335" as "0:335" (same fix as the search tokenizer).
    text = re.sub(r"(\d):(\d{3})\b", r"\1.\2", text)
    out = set()
    for m in _NUM.findall(_normalize_numbers(text)):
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



_DECIMAL = r"\d+(?:[.:]\d+)?"
_LITERATURE_MODULUS = re.compile(
    rf"\b(?:Young['’]s|elastic)\s+modulus\s+(?:of\s+)?(?:E\s*=\s*|(?:is|was)\s+)?"
    rf"(?P<value>{_DECIMAL})\s*(?:±\s*(?P<uncertainty>{_DECIMAL})\s*)?TPa\b", re.I,
)
_THICKNESS_CONVENTION = re.compile(
    rf"\b(?:assuming|using|with)\s+(?:(?:an?|the)\s+)?(?:effective\s+)?(?:monolayer\s+)?(?:graphene\s+)?"
    rf"thickness\s+(?:of\s+)?(?P<value>{_DECIMAL})\s*(?P<unit>nm|Å)\b", re.I,
)
_SURFACE_MODULUS = re.compile(
    rf"^\s*(?:±\s*{_DECIMAL}\s*)?N(?:\s*/\s*m|[\s·]+m\s*(?:\^?\s*-\s*1|⁻¹))(?![\w/^])",
)
_CONVERSION_WORDS = re.compile(r"\b(?:convert(?:ed|ing|s)?|conversion|equivalent|correspond(?:s|ing|ed)?)\b", re.I)
_DIRECTIONAL_DIFFERENCE = re.compile(
    r"\b(?:directional difference|moduli differ|difference between|"
    r"(?:percent(?:age)?|relative|absolute) difference|anisotrop\w*)\b", re.I,
)
_STRAIN_PERCENT = re.compile(r"^\s*(?:axial\s+)?strain\b", re.I)


def _with_rounding(value: float) -> set[float]:
    return {value, *(float(f"{value:.{digits}g}") for digits in (1, 2, 3))}



def literature_modulus_conversions(passage: str) -> list[dict[str, float]]:
    """Convert Young's modulus only when its sentence supplies the thickness convention."""
    conversions = []
    for sentence in re.split(r"(?<=[.!?])\s+", passage):
        moduli = list(_LITERATURE_MODULUS.finditer(sentence))
        thicknesses = list(_THICKNESS_CONVENTION.finditer(sentence))
        if len(moduli) != 1 or len(thicknesses) != 1:
            continue
        modulus, thickness = moduli[0], thicknesses[0]
        if thickness.start() < modulus.end():
            continue
        tpa = float(modulus["value"].replace(":", "."))
        nm = float(thickness["value"].replace(":", "."))
        if thickness["unit"].casefold() == "å":
            nm /= 10
        scaled = tpa * nm * 1000  # 1 TPa × 1 nm = 1000 N/m
        if not isfinite(scaled) or scaled <= 0:
            continue
        result = {"modulus_TPa": tpa, "thickness_nm": nm, "converted_modulus_N_per_m": scaled}
        if uncertainty := modulus["uncertainty"]:
            converted_uncertainty = float(uncertainty.replace(":", ".")) * nm * 1000
            if isfinite(converted_uncertainty):
                result["converted_uncertainty_N_per_m"] = converted_uncertainty
        conversions.append(result)
    return conversions


def _claim_numbers(text: str) -> list[tuple[float, list[float], bool, bool]]:
    """Extract values, allowed factors, N/m units, and percentages outside strain settings.

    Skip small whole-number counts. Factor 1 is always allowed; "N%" may also match N/100; a number followed by a
    unit in _UNIT_FACTORS may also match its value in the paired unit.

    Only a number written with "%" may match a fraction in the sources ("1%" <-> 0.01): converting
    every fraction let a 1% strain window "support" a claimed 1.0 TPa (found by test).
    """
    out = []
    norm = _normalize_numbers(text)
    for m in _NUM_PCT.finditer(norm):
        token, pct = m.group(0).rstrip("% \t"), bool(m.group(1))
        after = norm[m.end():]
        surface = not pct and bool(_SURFACE_MODULUS.match(after))
        if not pct and not surface and _COUNT.match(token):
            continue
        try:
            value = float(token.replace(",", ""))
        except ValueError:
            continue
        factors = [1.0] + ([0.01] if pct else [])
        factors += [f for pattern, f in _UNIT_FACTORS if pattern.match(after[:12])]
        strain = norm[:m.start()].rstrip().endswith("±") or bool(_STRAIN_PERCENT.match(after))
        out.append((value, factors, surface, pct and not strain))
    return out


def _claim_ok(n: float, factors: list[float], pool: set[float]) -> bool:
    return any(_supported(n * f, pool) for f in factors)


def _supported(n: float, pool: set[float]) -> bool:
    for p in pool:
        if p == n or (p != 0 and abs(p - n) / abs(p) <= 0.01) or abs(abs(p) - abs(n)) < 1e-9:
            return True
    return False


def _unsupported_numbers(text: str, pool: set[float], conversions: set[float],
                         directional_percentages: set[float]) -> list[float]:
    as_conversion = bool(conversions) and bool(_CONVERSION_WORDS.search(text))
    directional = bool(directional_percentages) and bool(_DIRECTIONAL_DIFFERENCE.search(text))
    unsupported = []
    for n, factors, surface, percent in _claim_numbers(text):
        if directional and percent:
            supported = _supported(n, directional_percentages)
        else:
            supported = _claim_ok(n, factors, pool) or (surface and as_conversion and _supported(n, conversions))
        if not supported:
            unsupported.append(n)
    return unsupported


def check_report(args: WriteReportArgs, *, question: str, evidence: dict[str, dict],
                 runs: dict[str, RunFacts]) -> WriteReportArgs:
    """`evidence`: evidence_id -> {source_id, page, passage}; `runs`: checked runs that may be cited."""
    q_nums = _numbers_in(question)
    literature_conversions = {
        key: {value for conversion in literature_modulus_conversions(ev["passage"])
              for field, value in conversion.items() if field.startswith("converted_")}
        for key, ev in evidence.items()
    }
    cited_comparison_numbers: set[float] = set()
    cited_directional_percentages: set[float] = set()
    cited_conversions: set[float] = set()
    claims = []
    for i, claim in enumerate(args.claims):
        # Providers sometimes place a known checked run ID in the paper-citation field.
        misplaced = [ref for ref in claim.evidence_ids if ref in runs and ref not in evidence]
        if misplaced:
            claim = ReportClaim.model_validate({
                **claim.model_dump(),
                "evidence_ids": [ref for ref in claim.evidence_ids if ref not in misplaced],
                "run_ids": list(dict.fromkeys([*claim.run_ids, *misplaced])),
            })
        claims.append(claim)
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
        conversions: set[float] = set()
        for e in claim.evidence_ids:
            pool |= _ev_numbers(evidence[e])
            conversions |= literature_conversions[e]
        cited_run_ids = set(claim.run_ids)
        directional_percentages: set[float] = set()
        for r in cited_run_ids:
            pool |= runs[r].numbers()
            if difference := runs[r].cited_difference(cited_run_ids):
                percentages = _with_rounding(difference["percent_difference"])
                paired = _with_rounding(difference["absolute_difference_N_per_m"]) | percentages
                pool |= paired
                cited_comparison_numbers |= paired
                directional_percentages |= percentages
        cited_directional_percentages |= directional_percentages
        unsupported = _unsupported_numbers(claim.statement, pool, conversions, directional_percentages)
        if conversions and _CONVERSION_WORDS.search(claim.statement):
            cited_conversions |= conversions
        if unsupported:
            raise ReportRejected(
                f"claim {i} (\"{claim.statement[:200]}\") states {sorted(set(unsupported))} but its cited sources "
                "do not contain these numbers; state only numbers from the cited passages or the cited runs' "
                "measured values"
            )
    # The summary and limitations have no per-sentence citations: their numbers must come from
    # something provided to the report (any passage or run). Found when a summary quoted values
    # that no claim had checked.
    pool_all = q_nums | cited_comparison_numbers
    for ev in evidence.values():
        pool_all |= _ev_numbers(ev)
    for r in runs.values():
        pool_all |= r.numbers()
    for part, text in (("summary", args.summary), ("limitations", args.limitations)):
        unsupported = _unsupported_numbers(text, pool_all, cited_conversions, cited_directional_percentages)
        if unsupported:
            raise ReportRejected(f"the {part} states {sorted(set(unsupported))}, which appear in none of the passages "
                                 "or runs provided; remove them or move them into a cited claim")
    return args.model_copy(update={"claims": claims})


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


def render_checked_results(*, study_id: str, outcome: str, runs: list[RunFacts], fake: bool) -> str:
    """Present recorded measurements when the generated report is unavailable."""
    lines = ["> **FAKE TOOLS — example data, not results. Do not use.**", ""] if fake else []
    lines += [
        f"# Checked results for {study_id}", "",
        f"**Study outcome:** {outcome.replace('_', ' ')}", "",
        "The generated report was unavailable. The measurements below come from runs that passed validation "
        "in this study.", "",
    ]
    for run in runs:
        lines += [f"## Run `{run.run_id}`", ""]
        for key, value in run.values.items():
            unit = run.units.get(key, "")
            lines.append(f"- `{key}`: {value:.8g}" + (f" {unit}" if unit else ""))
        if not run.values:
            lines.append("The run passed validation. Its artifacts contain the recorded results.")
        lines.append("")
    differences = [run.directional_difference for run in runs if run.directional_difference]
    if differences:
        lines += ["## Directional modulus differences", ""]
        for pair in differences:
            lines.append(
                f"- Armchair `{pair['armchair_run_id']}` and zigzag `{pair['zigzag_run_id']}`: "
                f"{pair['absolute_difference_N_per_m']:.4g} N/m "
                f"({pair['percent_difference']:.4g}% of their mean modulus)."
            )
        lines.append("")
    return "\n".join(lines)


def save_report(markdown: str, study_id: str, fake: bool, report_dir: Optional[Path] = None) -> Path:
    from src.tools.runtime import runtime_dir

    d = Path(report_dir) if report_dir else runtime_dir() / "reports"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{'FAKE-' if fake else ''}{study_id}.md"
    path.write_text(markdown, encoding="utf-8")
    return path
