"""The CarbonLab agent loop as a LangGraph graph (owner: Tian).

retrieve (iterative, LLM decides) -> plan -> request_approval -> await_approval [interrupt]
  -> submit -> validate -> (all passed) analyze -> write_report -> finalize
                        -> (a check failed) correct: LLM picks one allowed correction,
                           code applies it as a revised PlanRevision with reason_for_change
                           -> (costly) request_approval   (PLAN_FINAL.md C10)
                           -> (not costly) submit          (rerun -> recheck)
                           -> (cap / not fixable / invalid choice) finalize
finalize saves a NotebookEntry (long-term memory) and the trace has one JSONL line per step.

Guardrails enforced here in code (not in prompts):
- jobs are submitted only for the plan the human approved (status + plan id checked);
- a correction must be in the verifier's `allowed_corrections` and is applied by code;
- corrections are capped at limits.MAX_CORRECTIONS, retrieval at limits.MAX_RETRIEVAL_ROUNDS;
- an unreadable approval answer counts as a rejection (fail closed).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Optional, Protocol, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from src.agent.corrections import SPEC_CORRECTIONS, CorrectionNotApplicable, apply_correction, is_costly
from src.agent.decider import Declined, ProposedPlan, Rejection, WrittenReport
from src.agent.report import RunFacts, render_checked_results, render_markdown, save_report
from src.agent.llm import TokenBudgetExceeded
from src.agent.planner import PLANNER_VERSION, estimate_minutes
from src.agent.tool_calls import ChooseCorrectionArgs, SearchEvidenceArgs
from src.agent.trace import Tracer
from src.contracts import limits
from src.literature.search import instruction_flags, tokenize
from src.memory.recall import MemoryContext, entry_ids_in_text, recall
from src.contracts.schemas import (
    Evidence,
    FailureClass,
    Job,
    NotebookEntry,
    PlanRevision,
    SimulationSpec,
    ValidationObservation,
)
from src.memory.store import ExperimentStore


class Toolbox(Protocol):
    is_fake: bool

    def search_evidence(self, query: str, study_id: Optional[str] = None, top_k: int = 5) -> list[Evidence]: ...
    def submit_job(self, spec: SimulationSpec) -> Job: ...
    def validate_result(self, run_id: str) -> ValidationObservation: ...


class Decider(Protocol):
    def assess_evidence(self, question: str, evidence: list[Evidence], rounds_left: int,
                        past_queries: Optional[list[str]] = None): ...
    def choose_correction(self, plan: PlanRevision, obs: ValidationObservation, allowed: list): ...
    def propose_plan(self, study_id: str, question: str, evidence: list[Evidence],
                     memory: Optional[MemoryContext] = None): ...


@dataclass(frozen=True)
class AgentConfig:
    """Loop settings. Can only LOWER the enforced limits (used for the one-pass evaluation baseline)."""

    name: str = "full_agent"
    max_retrieval_rounds: int = limits.MAX_RETRIEVAL_ROUNDS
    max_corrections: int = limits.MAX_CORRECTIONS

    def __post_init__(self) -> None:
        if not (1 <= self.max_retrieval_rounds <= limits.MAX_RETRIEVAL_ROUNDS):
            raise ValueError(f"max_retrieval_rounds must be 1..{limits.MAX_RETRIEVAL_ROUNDS}")
        if not (0 <= self.max_corrections <= limits.MAX_CORRECTIONS):
            raise ValueError(f"max_corrections must be 0..{limits.MAX_CORRECTIONS}")


FULL_AGENT = AgentConfig()
# PLAN_FINAL.md 8: retrieves and plans once, executes without feedback-driven revision.
ONE_PASS_BASELINE = AgentConfig(name="one_pass_baseline", max_retrieval_rounds=1, max_corrections=0)


class ApprovalDecision(BaseModel):
    """What the human (or the disclosed auto-approve policy) sends back to resume the graph."""

    model_config = ConfigDict(extra="forbid")
    approved: bool
    reviewer: str = Field(min_length=1, max_length=100)
    note: Optional[str] = Field(default=None, max_length=1000)
    plan_id: Optional[str] = Field(default=None, description="The plan the reviewer saw; the UI always sends it")


class AgentState(TypedDict, total=False):
    question: str
    study_id: str
    session_id: str
    evidence: list[dict]
    retrieval_round: int
    next_query: Optional[str]
    queries: list[str]
    retrieval_done: bool
    plan: dict
    plan_ids: list[str]
    costly_reason: Optional[str]
    approved_plan_id: Optional[str]
    run_ids: list[str]
    current_run_ids: list[str]
    validated_runs: dict[str, str]
    failed_obs: Optional[dict]
    corrections: list[str]
    lessons: list[str]
    outcome: Optional[str]
    notebook_entry_id: Optional[str]
    plan_rationale: Optional[str]
    memory: dict
    memory_used: dict
    report: Optional[dict]
    checked_results: dict
    flagged: dict[str, list[str]]
    tried_minimizers: dict[str, list[str]]
    purposes: dict[str, str]
    analysis: dict


def build_graph(
    store: ExperimentStore,
    tools: Toolbox,
    decider: Decider,
    tracer: Tracer,
    checkpointer: Any = None,
    config: AgentConfig = FULL_AGENT,
):
    fake = bool(getattr(tools, "is_fake", False))

    def _budget_stop(stage: str, e: Exception) -> dict:
        tracer.write("budget_stop", stage=stage, error=str(e),
                     refused_attempts=list(getattr(decider, "last_attempt_errors", [])))
        return {"outcome": "token_budget_exhausted", "retrieval_done": True}

    # -- retrieval -----------------------------------------------------------

    def retrieve(state: AgentState) -> dict:
        rnd = state.get("retrieval_round", 0) + 1
        query = state.get("next_query") or state["question"]
        found = tools.search_evidence(query, state["study_id"], top_k=5)
        evidence = {e["evidence_id"]: e for e in state.get("evidence", [])}
        for ev in found:
            store.save_evidence(ev)
            evidence[ev.evidence_id] = ev.model_dump(mode="json")
        flagged = {e.evidence_id: f for e in found if (f := instruction_flags(e.passage))}
        tracer.write("tool_call", tool="search_evidence", round=rnd, args={"query": query, "top_k": 5},
                     result=[{"evidence_id": e.evidence_id, "source_id": e.source_id, "page": e.page} for e in found],
                     instruction_like_passages=flagged)

        rounds_left = config.max_retrieval_rounds - rnd
        all_ev = [Evidence.model_validate(e) for e in evidence.values()]
        queries = list(state.get("queries", [])) + [query]
        update: dict = {"retrieval_round": rnd, "evidence": list(evidence.values()), "next_query": None,
                        "queries": queries, "flagged": {**state.get("flagged", {}), **flagged}}
        if rounds_left <= 0:
            tracer.write("retrieval_decision", round=rnd, decision="cap_reached",
                         max_rounds=config.max_retrieval_rounds)
            return {**update, "retrieval_done": True}

        try:
            d = decider.assess_evidence(state["question"], all_ev, rounds_left, queries)
        except TokenBudgetExceeded as e:
            return {**update, **_budget_stop("retrieval", e)}
        if isinstance(d, SearchEvidenceArgs) and _same_words(d.query, queries):
            # A follow-up with no new words returns the same passages: stop instead of wasting a round.
            tracer.write("retrieval_decision", round=rnd, decision="duplicate_query_stop", query=d.query)
            return {**update, "retrieval_done": True}
        if isinstance(d, SearchEvidenceArgs):
            tracer.write("retrieval_decision", round=rnd, decision="search_again", query=d.query)
            return {**update, "retrieval_done": False, "next_query": d.query}
        if isinstance(d, Rejection):
            tracer.write("retrieval_decision", round=rnd, decision="rejected_output_proceed", error=d.error)
        else:
            tracer.write("retrieval_decision", round=rnd, decision="sufficient", reason=d.reason)
        return {**update, "retrieval_done": True}

    # -- long-term memory -----------------------------------------------------------

    def recall_memory(state: AgentState) -> dict:
        memory = recall(store, state["question"])
        tracer.write("memory_recall",
                     entries=[{"entry_id": e["entry_id"], "study_id": e["study_id"], "lessons": len(e["lessons"])}
                              for e in memory.entries],
                     reusable_runs=[r.run_id for r in memory.runs],
                     instruction_like_entries={e["entry_id"]: e["flags"] for e in memory.entries if e["flags"]})
        return {"memory": memory.to_state()}

    # -- planning and approval ---------------------------------------------------

    def plan(state: AgentState) -> dict:
        evidence = [Evidence.model_validate(e) for e in state.get("evidence", [])]
        try:
            memory = MemoryContext.from_state(state.get("memory"))
            result = decider.propose_plan(state["study_id"], state["question"], evidence, memory)
        except TokenBudgetExceeded as e:
            return {"plan_ids": [], **_budget_stop("planning", e)}
        if isinstance(result, Declined):
            tracer.write("declined", reason=result.args.reason, suggestion=result.args.suggestion)
            return {"outcome": "out_of_scope", "plan_ids": [],
                    "lessons": [f"Declined as out of scope: {result.args.reason[:300]}"]}
        if not isinstance(result, ProposedPlan):
            err = result.error if isinstance(result, Rejection) else repr(result)
            tracer.write("plan_rejected", planner=PLANNER_VERSION, error=err,
                         refused_attempts=list(getattr(decider, "last_attempt_errors", [])))
            return {"outcome": "no_valid_plan", "plan_ids": [],
                    "lessons": [f"No valid plan could be made for this question: {err[:300]}"]}
        p = result.plan
        memory_used = {
            "cited_entries": entry_ids_in_text(result.proposal.rationale, memory),
            "reused_runs": {s.spec_id: s.input_structure_run_id for s in p.specs if s.input_structure_run_id},
            "settings": {s.setting: s.memory_ref for s in result.proposal.settings_sources if s.source == "memory"},
        }
        memory_used["cited_entries"] = sorted(set(memory_used["cited_entries"]) |
                                              (set(memory_used["settings"].values()) & memory.entry_ids))
        store.save_plan(p)
        tracer.write("plan", planner=PLANNER_VERSION, plan=p.model_dump(mode="json"),
                     rationale=result.proposal.rationale,
                     settings_sources=[s.model_dump() for s in result.proposal.settings_sources],
                     purposes=[c.purpose for c in result.proposal.calculations],
                     refused_attempts=list(getattr(decider, "last_attempt_errors", [])),
                     memory_used=memory_used)
        purposes = {s.spec_id: c.purpose for s, c in zip(p.specs, result.proposal.calculations)}
        return {"plan": p.model_dump(mode="json"), "plan_ids": [p.plan_id], "costly_reason": None,
                "plan_rationale": result.proposal.rationale, "purposes": purposes, "memory_used": memory_used}

    def request_approval(state: AgentState) -> dict:
        p = PlanRevision.model_validate(state["plan"]).model_copy(update={"status": "awaiting_approval"})
        store.save_plan(p)
        tracer.write("approval_requested", plan_id=p.plan_id, estimated_jobs=p.estimated_jobs,
                     estimated_minutes=p.estimated_minutes, costly_reason=state.get("costly_reason"))
        return {"plan": p.model_dump(mode="json")}

    def await_approval(state: AgentState) -> dict:
        # No side effects before interrupt(): this node re-runs from the top on resume.
        raw = interrupt(_approval_request(state))
        try:
            decision = ApprovalDecision.model_validate(raw)
        except ValidationError as e:
            decision = ApprovalDecision(approved=False, reviewer="invalid-resume-value",
                                        note=f"unreadable approval answer treated as rejection: {e.error_count()} errors")
        p = PlanRevision.model_validate(state["plan"])
        if decision.approved and decision.plan_id is not None and decision.plan_id != p.plan_id:
            # The decision was made on a different plan than the one waiting: do not run anything.
            decision = decision.model_copy(update={
                "approved": False,
                "note": f"approval was for plan {decision.plan_id}, but plan {p.plan_id} is waiting; treated as rejection",
            })
        p = p.model_copy(update={"status": "approved" if decision.approved else "rejected"})
        store.save_plan(p)
        tracer.write("approval", **{**decision.model_dump(), "plan_id": p.plan_id, "reviewed_plan_id": decision.plan_id})
        if decision.approved:
            return {"plan": p.model_dump(mode="json"), "approved_plan_id": p.plan_id}
        return {"plan": p.model_dump(mode="json"), "approved_plan_id": None, "outcome": "rejected"}

    # -- execution and checks ------------------------------------------------------

    def submit(state: AgentState) -> dict:
        p = PlanRevision.model_validate(state["plan"])
        if p.status != "approved" or state.get("approved_plan_id") != p.plan_id:
            raise PermissionError(f"plan {p.plan_id} is not approved; refusing to submit jobs")
        validated = state.get("validated_runs", {})
        run_ids = list(state.get("run_ids", []))
        current = []
        for spec in p.specs:
            if spec.spec_id in validated:
                continue
            job = tools.submit_job(spec)
            if job.plan_id != p.plan_id or job.spec_id != spec.spec_id:
                raise RuntimeError(f"job {job.run_id} does not match the submitted spec")
            store.save_job(job)
            tracer.write("tool_call", tool="submit_job", plan_id=p.plan_id, spec_id=spec.spec_id,
                         run_id=job.run_id, status=job.status)
            current.append(job.run_id)
            run_ids.append(job.run_id)
        return {"current_run_ids": current, "run_ids": run_ids}

    def validate(state: AgentState) -> dict:
        validated = dict(state.get("validated_runs", {}))
        for run_id in state.get("current_run_ids", []):
            obs = tools.validate_result(run_id)
            if obs.run_id != run_id:
                raise RuntimeError(f"validation for {obs.run_id} returned for run {run_id}")
            store.save_validation(obs)
            job = store.get_job(run_id)
            tracer.write("check", run_id=run_id, passed=obs.passed, values=dict(obs.values), units=dict(obs.units),
                         failed_checks=[c.model_dump(mode="json") for c in obs.checks if not c.passed],
                         allowed_corrections=[c.value for c in obs.allowed_corrections])
            validated[job.spec_id] = run_id
        # Include earlier failures for unchanged settings when deciding whether this plan has passed.
        failed_obs = None
        for spec in PlanRevision.model_validate(state["plan"]).specs:
            run_id = validated[spec.spec_id]
            obs = store.get_validation(run_id)
            if obs is None:
                raise RuntimeError(f"missing stored validation for run {run_id}")
            if not obs.passed:
                failed_obs = obs.model_dump(mode="json")
                break
        update: dict = {"validated_runs": validated, "failed_obs": failed_obs}
        if failed_obs is None:
            update["outcome"] = "passed_after_correction" if state.get("corrections") else "passed"
        return update

    # -- self-correction -------------------------------------------------------------

    def _stop(outcome: str, lesson: str, lessons: list[str], **trace_data) -> dict:
        tracer.write("correction_stop", outcome=outcome, **trace_data)
        return {"outcome": outcome, "lessons": lessons + [lesson]}

    def correct(state: AgentState) -> dict:
        old = PlanRevision.model_validate(state["plan"])
        obs = ValidationObservation.model_validate(state["failed_obs"])
        lessons = list(state.get("lessons", []))
        done = list(state.get("corrections", []))
        failed = [c for c in obs.checks if not c.passed]
        names = ", ".join(c.name for c in failed)
        detail = "; ".join(f"{c.name}: measured {c.measured} {c.unit or ''} vs tolerance {c.tolerance}" for c in failed)

        if any(c.failure_class == FailureClass.model_limitation for c in failed):
            return _stop("model_limitation", f"Run {obs.run_id}: {detail} is a model limitation; reported, not corrected.",
                         lessons, run_id=obs.run_id)
        if len(done) >= config.max_corrections:
            return _stop("correction_cap", f"Run {obs.run_id}: {detail} still failing after {len(done)} corrections "
                         f"({', '.join(done)}); stopped at the cap.", lessons,
                         run_id=obs.run_id, max_corrections=config.max_corrections)
        job = store.get_job(obs.run_id)
        failed_spec = next(s for s in old.specs if s.spec_id == job.spec_id)
        base_id = _RERUN_SUFFIX.sub("", failed_spec.spec_id)
        tried = set(state.get("tried_minimizers", {}).get(base_id, []))
        if failed_spec.relax:
            tried.add(failed_spec.relax.minimizer)

        def applicable(c):
            try:
                apply_correction(failed_spec, c, "probe", old.plan_id, frozenset(tried))
                return True
            except CorrectionNotApplicable:
                return False

        # Offer the model only corrections that would change something (and never a minimizer already tried).
        allowed = [c for c in obs.allowed_corrections if c in SPEC_CORRECTIONS and applicable(c)]
        if not allowed:
            return _stop("no_allowed_correction", f"Run {obs.run_id}: {detail}; verifier allowed no applicable correction.",
                         lessons, run_id=obs.run_id, verifier_allowed=[c.value for c in obs.allowed_corrections])

        try:
            choice = decider.choose_correction(old, obs, allowed)
        except TokenBudgetExceeded as e:
            return {**_budget_stop("correction", e),
                    "lessons": lessons + [f"Run {obs.run_id}: {detail}; stopped before choosing a correction "
                                          f"(token budget)."]}
        if isinstance(choice, Rejection) or not isinstance(choice, ChooseCorrectionArgs) or choice.correction not in allowed:
            err = choice.error if isinstance(choice, Rejection) else f"chose {getattr(choice, 'correction', choice)} not in {allowed}"
            tracer.write("correction_rejected", run_id=obs.run_id, error=err, allowed=[c.value for c in allowed])
            return {"outcome": "no_valid_correction",
                    "lessons": lessons + [f"Run {obs.run_id}: {detail}; the model gave no valid correction ({err})."]}

        job = store.get_job(obs.run_id)
        n = len(done) + 1
        new_plan_id = f"{old.study_id}-plan-{n}"
        new_specs = []
        try:
            for s in old.specs:
                if s.spec_id == job.spec_id:
                    new_specs.append(apply_correction(s, choice.correction, f"{s.spec_id}-r{n}", new_plan_id,
                                                      frozenset(tried)))
                else:
                    new_specs.append(SimulationSpec.model_validate({**s.model_dump(mode="json"), "plan_id": new_plan_id}))
        except CorrectionNotApplicable as e:
            tracer.write("correction_rejected", run_id=obs.run_id, correction=choice.correction.value, error=str(e))
            return {"outcome": "no_valid_correction",
                    "lessons": lessons + [f"Run {obs.run_id}: {choice.correction.value} not applicable ({e})."]}

        reason = (f"Check(s) {names} failed on run {obs.run_id} ({detail}). "
                  f"Chose {choice.correction.value}: {choice.reason}")
        validated = state.get("validated_runs", {})
        carried = {s.spec_id: validated[s.spec_id] for s in new_specs if s.spec_id in validated}
        pending = [s for s in new_specs if s.spec_id not in carried]
        new = PlanRevision.model_validate({
            **old.model_dump(mode="json"),
            "plan_id": new_plan_id,
            "parent_plan_id": old.plan_id,
            "specs": [s.model_dump(mode="json") for s in new_specs],
            "estimated_jobs": len(pending),
            "estimated_minutes": estimate_minutes(pending),
            "reason_for_change": reason,
            "status": "draft",
        })
        costly = is_costly(old, new)
        store.save_plan(old.model_copy(update={"status": "superseded"}))

        changed_old = next(s for s in old.specs if s.spec_id == job.spec_id)
        changed_new = next(s for s in new_specs if s.spec_id == f"{job.spec_id}-r{n}")
        diff = _settings_diff(changed_old, changed_new)
        tracer.write("correction", run_id=obs.run_id, correction=choice.correction.value, reason=choice.reason,
                     from_plan=old.plan_id, to_plan=new.plan_id, changed_settings=diff, costly_reason=costly,
                     carried_runs=carried)
        lessons.append(f"Run {obs.run_id}: {detail}. Tried {choice.correction.value} ({diff}).")

        purposes = dict(state.get("purposes", {}))
        purposes[changed_new.spec_id] = f"{purposes.get(job.spec_id, job.spec_id)} (revised: {choice.correction.value})"
        update = {"plan_ids": list(state.get("plan_ids", [])) + [new.plan_id], "corrections": done + [choice.correction.value],
                  "purposes": purposes,
                  "lessons": lessons, "failed_obs": None, "costly_reason": costly, "validated_runs": carried,
                  "tried_minimizers": {**state.get("tried_minimizers", {}),
                                       base_id: sorted(tried | ({changed_new.relax.minimizer} if changed_new.relax else set()))}}
        if costly:
            store.save_plan(new)
            tracer.write("plan", planner="correction", plan=new.model_dump(mode="json"))
            return {**update, "plan": new.model_dump(mode="json"), "approved_plan_id": None}
        # Within the approved cost: approved under the C10 rule, recorded as such.
        new = new.model_copy(update={"status": "approved"})
        store.save_plan(new)
        tracer.write("plan", planner="correction", plan=new.model_dump(mode="json"))
        tracer.write("approval", plan_id=new.plan_id, approved=True, reviewer="within-approved-scope",
                     note="revision adds no jobs, atoms or strain points (C10)")
        return {**update, "plan": new.model_dump(mode="json"), "approved_plan_id": new.plan_id}

    # -- checked scientific analysis -----------------------------------------------------

    def analyze(state: AgentState) -> dict:
        if not state.get("run_ids"):
            return {}  # rejected or declined before any run: nothing to analyze (no worker import needed)
        if fake or not callable(getattr(tools, "analyze_completed", None)):
            return {}  # Legacy fake-tool tests do not produce scientific artifacts.
        analysis = tools.analyze_completed(state.get("run_ids", []), store)
        tracer.write("analysis", **analysis)
        update = {"analysis": analysis}
        if analysis["errors"]:
            update["lessons"] = list(state.get("lessons", [])) + analysis["errors"]
            if state.get("outcome") in {"passed", "passed_after_correction"}:
                update["outcome"] = "analysis_incomplete"
        return update

    # -- final cited report ----------------------------------------------------------------

    def _run_facts(run_id: str) -> Optional[RunFacts]:
        obs = store.get_validation(run_id)
        job = store.get_job(run_id)
        plan = store.get_plan(job.plan_id) if job else None
        spec = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
        if obs is None or not obs.passed or spec is None:
            return None
        return RunFacts(run_id, spec.model_dump(mode="json", exclude={"spec_id", "plan_id"}), dict(obs.values),
                        dict(obs.units))

    def write_report(state: AgentState) -> dict:
        candidates = list(state.get("run_ids", []))
        candidates += list((state.get("memory_used") or {}).get("reused_runs", {}).values())
        runs = {rid: f for rid in dict.fromkeys(candidates) if (f := _run_facts(rid)) is not None}
        for rid, derived in state.get("analysis", {}).get("facts", {}).items():
            if rid in runs:
                runs[rid].values.update(derived["values"])
                runs[rid].units.update(derived["units"])
                runs[rid].spec["formation_reference_run_id"] = derived["reference_run_id"]
        for comparison in state.get("analysis", {}).get("directional_differences", []):
            armchair, zigzag = comparison["armchair_run_id"], comparison["zigzag_run_id"]
            if armchair in runs and zigzag in runs:
                runs[armchair].directional_difference = comparison
        checked_runs = [runs[rid] for rid in state.get("run_ids", []) if rid in runs]
        if not checked_runs:
            tracer.write("report_skipped", reason="no run of this study passed its checks")
            return {}
        evidence = {e["evidence_id"]: {"source_id": e["source_id"], "page": e["page"], "passage": e["passage"]}
                    for e in state.get("evidence", [])}
        cited = set((state.get("plan") or {}).get("evidence_ids", []))
        if cited & set(evidence):  # keep the prompt small: the passages the plan rests on
            evidence = {k: v for k, v in evidence.items() if k in cited}
        try:
            res = decider.write_report(state["question"], evidence, runs, state.get("outcome") or "unknown",
                                       list(state.get("lessons", [])))
        except TokenBudgetExceeded as e:
            tracer.write("budget_stop", stage="report", error=str(e),
                         refused_attempts=list(getattr(decider, "last_attempt_errors", [])))
            res = None
        else:
            if not isinstance(res, WrittenReport):
                tracer.write("report_rejected", error=getattr(res, "error", repr(res)),
                             refused_attempts=list(getattr(decider, "last_attempt_errors", [])))

        generated = isinstance(res, WrittenReport)
        study_id = state["study_id"]
        if generated:
            md = render_markdown(res.args, question=state["question"], evidence=evidence, fake=fake,
                                 study_id=study_id)
        else:
            md = render_checked_results(study_id=study_id, outcome=state.get("outcome") or "unknown",
                                        runs=checked_runs, fake=fake)
        analysis = state.get("analysis", {})
        if analysis.get("artifacts"):
            md += "\n\n## Saved data and plots\n\n" + "\n".join(
                f"- `{a['run_id']}/{a['path']}` (artifact `{a['artifact_id']}`)" for a in analysis["artifacts"])
        if analysis.get("errors"):
            md += "\n\n## Incomplete analysis\n\n" + "\n".join(analysis["errors"])
        path = save_report(md, study_id if generated else f"{study_id}-checked-results", fake,
                           report_dir=tracer.path.parent.parent / "reports")
        output = {"path": str(path), "markdown": md}
        if generated:
            claims = [c.model_dump() for c in res.args.claims]
            tracer.write("report", path=str(path), claims=claims,
                         refused_attempts=list(getattr(decider, "last_attempt_errors", [])))
            return {"report": {**output, "claims": len(claims)}}
        tracer.write("checked_results", path=str(path), run_ids=[r.run_id for r in checked_runs])
        return {"checked_results": output}

    # -- memory --------------------------------------------------------------------------

    def finalize(state: AgentState) -> dict:
        outcome = state.get("outcome") or "unknown"
        run_ids = state.get("run_ids", [])
        lessons = list(state.get("lessons", []))
        used = state.get("memory_used") or {}
        if used.get("cited_entries") or used.get("reused_runs"):
            lessons.append("Built on earlier work: notebook entries " + (", ".join(used.get("cited_entries", [])) or "none")
                           + "; reused relaxed structures " + (", ".join(sorted(set(used.get("reused_runs", {}).values()))) or "none") + ".")
        if outcome == "passed_after_correction":
            lessons.append(f"After correction(s) {', '.join(state['corrections'])}, all checks passed "
                           f"(run {run_ids[-1]}).")
        entry_id = None
        if run_ids:
            entry_id = f"{state['study_id']}-nb-{state['session_id']}"
            prefix = "[FAKE TOOLS - example data, not results] " if fake else ""
            report = state.get("report")
            checked_results = state.get("checked_results")
            entry = NotebookEntry(
                entry_id=entry_id,
                session_id=state["session_id"],
                study_id=state["study_id"],
                created_at=_now(),
                summary=f"{prefix}{state['question']} -> outcome: {outcome}; "
                        f"{len(run_ids)} run(s), {len(state.get('corrections', []))} correction(s)."
                        + (f" Report: {Path(report['path']).name}." if report else "")
                        + (f" Checked results: {Path(checked_results['path']).name}." if checked_results else ""),
                plan_ids=state.get("plan_ids", []),
                run_ids=run_ids,
                evidence_ids=[e["evidence_id"] for e in state.get("evidence", [])],
                artifact_ids=[a["artifact_id"] for a in state.get("analysis", {}).get("artifacts", [])],
                lessons=lessons,
            )
            store.save_notebook_entry(entry)
            tracer.write("notebook_saved", entry_id=entry_id, outcome=outcome, lessons=lessons)
        tracer.write("finish", outcome=outcome, runs=len(run_ids), corrections=state.get("corrections", []))
        return {"notebook_entry_id": entry_id, "lessons": lessons}

    # -- routing ---------------------------------------------------------------------------

    def after_retrieve(state: AgentState) -> str:
        if state.get("outcome"):
            return "finalize"
        return "recall_memory" if state.get("retrieval_done") else "retrieve"

    def after_plan(state: AgentState) -> str:
        return "finalize" if state.get("outcome") else "request_approval"

    def after_approval(state: AgentState) -> str:
        return "submit" if state.get("approved_plan_id") else "analyze"

    def after_validate(state: AgentState) -> str:
        return "correct" if state.get("failed_obs") else "analyze"

    def after_correct(state: AgentState) -> str:
        if state.get("outcome"):
            return "analyze"
        return "request_approval" if state.get("costly_reason") else "submit"

    g = StateGraph(AgentState)
    for name, fn in [("retrieve", retrieve), ("recall_memory", recall_memory), ("plan", plan), ("request_approval", request_approval),
                     ("await_approval", await_approval), ("submit", submit), ("validate", validate),
                     ("correct", correct), ("analyze", analyze), ("write_report", write_report), ("finalize", finalize)]:
        g.add_node(name, fn)
    g.add_edge(START, "retrieve")
    g.add_conditional_edges("retrieve", after_retrieve, ["retrieve", "recall_memory", "finalize"])
    g.add_edge("recall_memory", "plan")
    g.add_conditional_edges("plan", after_plan, ["request_approval", "finalize"])
    g.add_edge("request_approval", "await_approval")
    g.add_conditional_edges("await_approval", after_approval, ["submit", "analyze"])
    g.add_edge("submit", "validate")
    g.add_conditional_edges("validate", after_validate, ["correct", "analyze"])
    g.add_conditional_edges("correct", after_correct, ["request_approval", "submit", "analyze"])
    g.add_edge("analyze", "write_report")
    g.add_edge("write_report", "finalize")
    g.add_edge("finalize", END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())


def _approval_request(state: AgentState) -> dict:
    """Everything the reviewer needs to decide, built only from the graph state (what will run)."""
    plan = state["plan"]
    cited = set(plan.get("evidence_ids", []))
    evidence = [
        {k: e[k] for k in ("evidence_id", "source_id", "page", "passage")}
        for e in state.get("evidence", []) if e["evidence_id"] in cited
    ]
    return {
        "kind": "costly_revision" if state.get("costly_reason") else "study_plan",
        "plan": plan,
        "costly_reason": state.get("costly_reason"),
        "rationale": state.get("plan_rationale"),
        "purposes": state.get("purposes", {}),
        "carried_runs": dict(state.get("validated_runs", {})),
        "evidence": evidence,
        "memory": _memory_for_review(state),
        "flagged_passages": [
            {k: e[k] for k in ("evidence_id", "source_id", "page")} | {"patterns": state["flagged"][e["evidence_id"]]}
            for e in state.get("evidence", []) if e["evidence_id"] in state.get("flagged", {})
        ],
    }


def _memory_for_review(state: AgentState) -> dict:
    used = state.get("memory_used") or {}
    memory = MemoryContext.from_state(state.get("memory"))
    cited = [e for e in memory.entries if e["entry_id"] in set(used.get("cited_entries", []))]
    reused = [{"spec_id": sid, **memory.run(rid).summary()} for sid, rid in used.get("reused_runs", {}).items()
              if memory.run(rid) is not None]
    return {"cited_entries": cited, "reused_runs": reused, "settings": used.get("settings", {})}


_RERUN_SUFFIX = re.compile(r"(-r\d+)+$")  # corrected reruns: <spec_id>-r1, -r1-r2, ...


def _same_words(query: str, previous: list[str]) -> bool:
    """True if the query adds no word that an earlier query did not already have."""
    words = set(tokenize(query))
    return any(words <= set(tokenize(q)) for q in previous)


def _settings_diff(old: SimulationSpec, new: SimulationSpec) -> dict[str, list]:
    a, b = _flat(old.model_dump(mode="json", exclude={"spec_id", "plan_id"})), _flat(
        new.model_dump(mode="json", exclude={"spec_id", "plan_id"}))
    return {k: [a.get(k), b.get(k)] for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)}


def _flat(d: dict, prefix: str = "") -> dict:
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(_flat(v, f"{prefix}{k}."))
        else:
            out[f"{prefix}{k}"] = v
    return out


def _now() -> datetime:
    return datetime.now().replace(microsecond=0)
