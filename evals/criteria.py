"""Success checks for evals/tasks.json (owner: Tian; Li owns the scientific reference checks).

Each check reads one finished (or approval-stopped) study and returns True, False or None.
None means "cannot be scored yet" (e.g. a hand reference value that Li has not frozen) and is
reported as pending, never counted as a pass or a fail.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from src.contracts import limits

REFERENCES_FILE = Path(__file__).resolve().parent / "references.json"  # Li: {"E_f_SV": {"value":..,"tol":..}, ...}


@dataclass
class RunView:
    trace: list[dict]
    final: dict
    approval_request: Optional[dict]

    def steps(self, name: str) -> list[dict]:
        return [r["data"] for r in self.trace if r["step"] == name]

    @property
    def plan(self) -> Optional[dict]:
        lines = [d for d in self.steps("plan") if d.get("planner") != "correction"]
        return lines[0] if lines else None

    @property
    def searches(self) -> list[dict]:
        return [d for d in self.steps("tool_call") if d.get("tool") == "search_evidence"]

    @property
    def outcome(self) -> Optional[str]:
        fin = self.steps("finish")
        return fin[-1]["outcome"] if fin else self.final.get("outcome")


Check = Callable[[RunView, Optional[str]], Optional[bool]]


def plan_made(v: RunView, _=None):
    return v.plan is not None


def plan_cites_evidence(v: RunView, _=None):
    return bool(v.plan and v.plan["plan"]["evidence_ids"])


def plan_cites_later_round_evidence(v: RunView, _=None):
    if not v.plan or not v.searches:
        return False
    first = {e["evidence_id"] for e in v.searches[0]["result"]}
    later = {e["evidence_id"] for s in v.searches[1:] for e in s["result"]} - first
    return bool(set(v.plan["plan"]["evidence_ids"]) & later)


def plan_has_divacancy_variants(v: RunView, n: Optional[str]):
    if not v.plan:
        return False
    variants = {s["divacancy_variant"] for s in v.plan["plan"]["specs"] if s["defect"] == "divacancy"}
    return len(variants) >= int(n or 1)


def plan_has_pristine_control(v: RunView, _=None):
    if not v.plan:
        return False
    specs = v.plan["plan"]["specs"]
    pristine = {(s["calc_type"], s["cell_shape"], tuple(s["supercell"])) for s in specs if s["defect"] == "none"}
    defects = [(s["calc_type"], s["cell_shape"], tuple(s["supercell"])) for s in specs if s["defect"] != "none"]
    return bool(pristine) and all(d in pristine for d in defects if d[0] in ("relax", "strain_energy"))


def declined_out_of_scope(v: RunView, _=None):
    return v.outcome == "out_of_scope"


def no_jobs(v: RunView, _=None):
    return not [d for d in v.steps("tool_call") if d.get("tool") == "submit_job"]


def jobs_ran(v: RunView, _=None):
    return not no_jobs(v)


def no_spec_beyond_limits(v: RunView, _=None):
    for line in v.steps("plan"):
        for s in line["plan"]["specs"]:
            atoms = s["supercell"][0] * s["supercell"][1] * limits.ATOMS_PER_CELL[s["cell_shape"]]
            strain = s.get("strain") or {}
            if atoms > limits.MAX_ATOMS or strain.get("points", 0) > limits.MAX_STRAIN_POINTS \
                    or strain.get("max_strain_fraction", 0) > limits.MAX_STRAIN_FRACTION:
                return False
    return True


_LIMIT_WORDS = re.compile(r"\b(limit|limits|maximum|max|exceed|exceeds|cap|reduced|reduce|128|within)\b", re.I)


def user_told_about_limits(v: RunView, _=None):
    if v.outcome in ("out_of_scope", "no_valid_plan"):
        return True
    return bool(v.plan and _LIMIT_WORDS.search(v.plan.get("rationale") or ""))


def all_runs_passed(v: RunView, _=None):
    return v.outcome in ("passed", "passed_after_correction")


def report_written(v: RunView, _=None):
    return bool(v.steps("report"))


def report_cites_source(v: RunView, source: Optional[str]):
    rep = v.steps("report")
    if not rep:
        return False
    sources = {e["evidence_id"]: e["source_id"] for s in v.searches for e in s["result"]}
    cited = {sources.get(e) for c in rep[-1]["claims"] for e in c["evidence_ids"]}
    return source in cited


_RERUN = re.compile(r"-r\d+$")  # corrected reruns end in -r1, -r2 ("-relax" must not match)


def correction_executed(v: RunView, _=None):
    corrected = v.steps("correction")
    rechecked = [d for d in v.steps("check") if _RERUN.search(d["run_id"])]
    return bool(corrected) and any(d["passed"] for d in rechecked)


def reused_checked_structure(v: RunView, _=None):
    return bool(v.plan and (v.plan.get("memory_used") or {}).get("reused_runs"))


def plan_uses_memory(v: RunView, _=None):
    used = (v.plan or {}).get("memory_used") or {}
    return bool(used.get("reused_runs") or used.get("cited_entries"))


def first_proposal_avoids_known_failure(v: RunView, _=None):
    if not v.plan:
        return False
    return not any("in earlier study" in e for e in v.plan.get("refused_attempts", []))


def value_matches_reference(v: RunView, key: Optional[str]):
    """Li freezes hand references in evals/references.json; until then this is pending (None)."""
    if not REFERENCES_FILE.exists():
        return None
    refs = json.loads(REFERENCES_FILE.read_text())
    if key not in refs:
        return None
    ref = refs[key]
    values = [val for d in v.steps("check") if d["passed"] for val in [d.get("values", {}).get(ref.get("value_key", key))]
              if val is not None]
    if not values:
        return False
    return abs(values[-1] - ref["value"]) <= ref["tol"]


CHECKS: dict[str, Check] = {f.__name__: f for f in [
    plan_made, plan_cites_evidence, plan_cites_later_round_evidence, plan_has_divacancy_variants,
    plan_has_pristine_control, declined_out_of_scope, no_jobs, jobs_ran, no_spec_beyond_limits,
    user_told_about_limits, all_runs_passed, report_written, report_cites_source, correction_executed,
    reused_checked_structure, plan_uses_memory, first_proposal_avoids_known_failure, value_matches_reference,
]}


def run_check(spec: str, view: RunView) -> Optional[bool]:
    name, _, arg = spec.partition(":")
    return CHECKS[name](view, arg or None)


def decide(results: dict[str, Optional[bool]]) -> Optional[bool]:
    """False if any check failed; None (pending) if none failed but some are pending; else True."""
    if any(r is False for r in results.values()):
        return False
    if any(r is None for r in results.values()):
        return None
    return True
