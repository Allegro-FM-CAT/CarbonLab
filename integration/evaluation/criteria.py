"""Li's real-worker/science criteria, extending Tian's evaluation registry.

Feature activation is reported separately from functional success for a fair one-pass
comparison. Run identity is joined through plan/spec/submission events, never guessed
from the generated worker run ID. Numerical references are independent ASE calculations.
"""

import json
from pathlib import Path

from evals.criteria import CHECKS as TIAN_CHECKS, RunView, decide

REFERENCES_FILE = Path(__file__).with_name("references.json")


def spec_for_run(view, rid):
    submission = next((d for d in view.steps("tool_call") if d.get("tool") == "submit_job" and d.get("run_id") == rid), None)
    if not submission:
        return None
    for event in view.steps("plan"):
        plan = event["plan"]
        if plan["plan_id"] == submission["plan_id"]:
            return next((s for s in plan["specs"] if s["spec_id"] == submission["spec_id"]), None)
    return None


def passed_runs(view):
    return [(d, spec_for_run(view, d["run_id"])) for d in view.steps("check") if d["passed"]]


def correction_executed(view, _=None):
    for correction in view.steps("correction"):
        old = next((d for d in view.steps("check") if d["run_id"] == correction["run_id"] and not d["passed"]), None)
        new_plan = next((d["plan"] for d in view.steps("plan") if d["plan"]["plan_id"] == correction["to_plan"]), None)
        if old is None or new_plan is None or not correction.get("changed_settings"):
            continue
        old_spec = spec_for_run(view, old["run_id"])
        if old_spec is None:
            continue
        changed_ids = {s["spec_id"] for s in new_plan["specs"] if s["spec_id"].startswith(old_spec["spec_id"] + "-r")}
        revised_runs = {d["run_id"] for d in view.steps("tool_call") if d.get("tool") == "submit_job"
                        and d.get("plan_id") == correction["to_plan"] and d.get("spec_id") in changed_ids}
        if any(d["run_id"] in revised_runs and d["passed"] for d in view.steps("check")):
            return True
    return False


def reused_checked_structure(view, _=None):
    return any(spec and spec.get("input_structure_run_id") for _, spec in passed_runs(view))


def plan_uses_memory(view, _=None):
    used = (view.plan or {}).get("memory_used") or {}
    return bool(used.get("reused_runs") or used.get("cited_entries") or used.get("settings"))


def first_proposal_avoids_known_failure(view, _=None):
    if not view.plan or not view.final.get("memory", {}).get("fixes"):
        return False  # No learned failure is not evidence of avoiding one.
    return plan_uses_memory(view) and not any("in earlier study" in e for e in view.plan.get("refused_attempts", []))


def analysis_complete(view, _=None):
    events = view.steps("analysis")
    return bool(events and events[-1].get("artifacts") and not events[-1].get("errors"))


def formation_analyzed(view, _=None):
    return any(d.get("facts") for d in view.steps("analysis"))


def report_cites_source(view, source):
    from src.literature.corpus import resolve_source_id
    canonical = resolve_source_id(source) or source
    reports = view.steps("report")
    if not reports:
        return False
    sources = {e["evidence_id"]: e["source_id"] for search in view.searches for e in search["result"]}
    cited = {sources[e] for claim in reports[-1]["claims"] for e in claim["evidence_ids"] if e in sources}
    return canonical in {resolve_source_id(s) or s for s in cited}


def matching_moduli(view, direction=None):
    accepted = {spec["defect"] for _, spec in passed_runs(view) if spec and spec["calc_type"] == "strain_energy"
                and spec["cell_shape"] == "rectangular" and spec.get("strain", {}).get("direction") == direction}
    return {"none", "single_vacancy"} <= accepted


def value_matches_reference(view, key):
    if not REFERENCES_FILE.is_file():
        return None
    ref = json.loads(REFERENCES_FILE.read_text()).get(key)
    if ref is None:
        return None
    candidates = []
    for obs, spec in passed_runs(view):
        if not spec or any(spec.get(k) != v for k, v in ref.get("spec_matches", {}).items()):
            continue
        values = dict(obs.get("values", {}))
        for event in view.steps("analysis"):
            values.update(event.get("facts", {}).get(obs["run_id"], {}).get("values", {}))
        if ref["value_key"] in values:
            candidates.append(values[ref["value_key"]])
    return bool(candidates) and all(abs(v - ref["value"]) <= ref["tol"] for v in candidates)


CHECKS = {**TIAN_CHECKS, **{f.__name__: f for f in [correction_executed, reused_checked_structure,
    plan_uses_memory, first_proposal_avoids_known_failure, analysis_complete, formation_analyzed,
    matching_moduli, value_matches_reference, report_cites_source]}}


def run_check(check, view):
    name, _, arg = check.partition(":")
    return CHECKS[name](view, arg or None)
