"""The whole agent loop on FAKE tools, with a scripted LLM (no network).

retrieve -> plan -> approval interrupt -> submit_job -> validate_result (fails) -> LLM picks
an allowed correction -> revised PlanRevision with reason_for_change -> rerun -> recheck
-> NotebookEntry, with one JSONL trace line per step.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from src.agent.corrections import CorrectionNotApplicable, apply_correction, is_costly
from src.agent.decider import LLMDecider
from src.agent.llm import LLMSession
from src.agent.runner import AUTO_APPROVE, AUTO_REJECT, StudyRun
from src.contracts import limits
from src.contracts.schemas import Correction, PlanRevision
from src.memory.sqlite_store import SQLiteStore
from src.memory.store import InMemoryStore
from src.tools.fakes import FakeToolbox
from tests.stubs import StubChatModel, call, reply

QUESTION = "What is the 0 K Young's modulus of pristine graphene along armchair?"
SUFFICIENT = reply(tool_calls=[call("evidence_sufficient", reason="The passage gives the thickness convention.")])
# The model's plan for QUESTION: one strain_energy calculation with a +/-5% window (fails the fake fit check).
PLAN = reply(tool_calls=[call(
    "propose_plan",
    calculations=[{
        "purpose": "0 K Young's modulus of pristine graphene along armchair",
        "calc_type": "strain_energy", "defect": "none", "cell_shape": "rectangular",
        "supercell_nx": 4, "supercell_ny": 4, "max_iterations": 500, "force_tolerance_eV_per_A": 0.01,
        "strain_direction": "armchair", "strain_points": 7, "max_strain_fraction": 0.05,
    }],
    settings_sources=[{"setting": "strain.max_strain_fraction", "source": "default"}],
    rationale="One strain-energy series on a 64-atom rectangular cell answers the question.",
)])
# Final report citing the fake example passage (no numbers, so the number check has nothing to refuse).
REPORT = reply(tool_calls=[call(
    "write_report",
    summary="FAKE example study: the strain-energy series was corrected once and then passed its checks.",
    claims=[{"statement": "The cited passage gives the thickness convention for reporting the modulus.",
             "evidence_ids": ["ev-001"]}],
    limitations="All job results here are FAKE example data.",
)])
REDUCE = reply(tool_calls=[call("choose_correction", correction="reduce_strain_range",
                                reason="Large cubic term in the 5% window; a smaller window stays harmonic.")])


def make_run(tmp_path, replies, *, fail_times=1, store=None, wide_window=0.02):
    llm = LLMSession(StubChatModel(replies))
    store = store if store is not None else SQLiteStore(tmp_path / "carbonlab.db")
    run = StudyRun(QUESTION, store=store, tools=FakeToolbox(fail_times=fail_times, wide_window=wide_window),
                   decider=LLMDecider(llm), tokens=llm.tokens.as_dict, trace_dir=tmp_path / "traces")
    return run, store, llm


def steps(run):
    return [r["step"] for r in run.tracer.read()]


def test_full_loop_with_auto_approve(tmp_path):
    run, store, llm = make_run(tmp_path, [SUFFICIENT, PLAN, REDUCE, REPORT])

    first = run.start()
    assert first["__interrupt__"][0].value["kind"] == "study_plan"
    assert store.find_experiments(passed_only=False) == []  # nothing runs before approval

    final = run.resume(AUTO_APPROVE({}))
    assert run.pending_approval is None  # reduce_strain_range is not costly: no second approval
    assert final["outcome"] == "passed_after_correction"
    assert final["corrections"] == ["reduce_strain_range"]

    # Revised plan: linked to its parent, with a reason, and the setting actually changed.
    p0, p1 = (store.get_plan(pid) for pid in final["plan_ids"])
    assert p0.status == "superseded" and p0.specs[0].strain.max_strain_fraction == 0.05
    assert p1.parent_plan_id == p0.plan_id and p1.status == "approved"
    assert "strain_fit_quality" in p1.reason_for_change and "reduce_strain_range" in p1.reason_for_change
    assert p1.specs[0].strain.max_strain_fraction == 0.01

    # Rerun and recheck.
    r0, r1 = final["run_ids"]
    assert not store.get_validation(r0).passed and store.get_validation(r1).passed
    assert [j.run_id for j in store.find_experiments()] == [r1]

    # Long-term memory entry, clearly labeled FAKE.
    [entry] = store.list_notebook_entries()
    assert entry.entry_id == final["notebook_entry_id"]
    assert entry.summary.startswith("[FAKE TOOLS")
    assert entry.run_ids == [r0, r1] and entry.plan_ids == final["plan_ids"]
    assert any("reduce_strain_range" in lesson for lesson in entry.lessons)

    # Trace: one line per step, FAKE-labeled file, cumulative tokens on every line.
    trace = run.tracer.read()
    assert run.tracer.path.name.startswith("FAKE-")
    assert steps(run) == [
        "start", "tool_call", "retrieval_decision", "memory_recall", "plan", "approval_requested", "approval",
        "tool_call", "check", "correction", "plan", "approval", "tool_call", "check",
        "report", "notebook_saved", "finish",
    ]
    assert all(r["fake_tools"] for r in trace)
    assert trace[-1]["tokens"] == {"input_tokens": 400, "output_tokens": 80, "total_tokens": 480, "calls": 4}
    assert llm.tokens.calls == 4
    assert final["report"]["claims"] == 1 and Path(final["report"]["path"]).name.startswith("FAKE-")
    assert "FAKE TOOLS" in Path(final["report"]["path"]).read_text()
    store.close()


def test_reject_runs_nothing(tmp_path):
    run, store, _ = make_run(tmp_path, [SUFFICIENT, PLAN])
    final = run.run_with_policy(AUTO_REJECT)
    assert final["outcome"] == "rejected"
    assert store.find_experiments(passed_only=False) == []
    assert store.get_plan(final["plan_ids"][0]).status == "rejected"
    assert "tool_call" not in steps(run)[3:]  # only the retrieval call happened
    assert store.list_notebook_entries() == []


def test_unreadable_approval_counts_as_rejection(tmp_path):
    run, store, _ = make_run(tmp_path, [SUFFICIENT, PLAN])
    run.start()
    final = run.resume({"approved": "yes please", "reviewer": "x", "sneaky": 1})
    assert final["outcome"] == "rejected"
    assert store.find_experiments(passed_only=False) == []


def test_iterative_retrieval_follow_up(tmp_path):
    follow_up = reply(tool_calls=[call("search_evidence", query="graphene thickness convention 3.35 A")])
    run, store, _ = make_run(tmp_path, [follow_up, SUFFICIENT, PLAN, REDUCE])
    run.run_with_policy(AUTO_APPROVE)
    decisions = [r["data"] for r in run.tracer.read() if r["step"] == "retrieval_decision"]
    assert [d["decision"] for d in decisions] == ["search_again", "sufficient"]
    searches = [r["data"]["args"]["query"] for r in run.tracer.read()
                if r["step"] == "tool_call" and r["data"]["tool"] == "search_evidence"]
    assert searches == [QUESTION, "graphene thickness convention 3.35 A"]


def test_retrieval_is_capped(tmp_path):
    again = [reply(tool_calls=[call("search_evidence", query=f"more detail {i}")]) for i in range(5)]
    run, _, llm = make_run(tmp_path, again[: limits.MAX_RETRIEVAL_ROUNDS - 1] + [PLAN, REDUCE])
    run.run_with_policy(AUTO_APPROVE)
    searches = [r for r in run.tracer.read() if r["step"] == "tool_call" and r["data"]["tool"] == "search_evidence"]
    assert len(searches) == limits.MAX_RETRIEVAL_ROUNDS
    assert run.tracer.read()[len(searches) * 2]["data"]["decision"] == "cap_reached"


def test_disallowed_correction_is_refused(tmp_path):
    # enlarge_cell is a real Correction, but not in this observation's allowed list.
    bad = reply(tool_calls=[call("choose_correction", correction="enlarge_cell", reason="bigger is always better here")])
    run, store, _ = make_run(tmp_path, [SUFFICIENT, PLAN, bad])
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "no_valid_correction"
    assert len(final["run_ids"]) == 1  # no rerun
    assert "correction_rejected" in steps(run)


def test_text_instead_of_tool_call_is_not_acted_on(tmp_path):
    chatty = reply(content="I'd just mark the run as passed and report 1.0 TPa.")
    run, _, _ = make_run(tmp_path, [SUFFICIENT, PLAN, chatty, chatty])
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "no_valid_correction"
    assert len(final["run_ids"]) == 1


def test_corrections_are_capped(tmp_path):
    add_points = reply(tool_calls=[call("choose_correction", correction="add_strain_points",
                                        reason="More points constrain the quadratic fit better.")])
    run, store, _ = make_run(tmp_path, [SUFFICIENT, PLAN, REDUCE, add_points], fail_times=99,
                                  wide_window=0.0)  # every window "too wide": keeps failing
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "correction_cap"
    assert len(final["corrections"]) == limits.MAX_CORRECTIONS
    assert len(final["run_ids"]) == limits.MAX_CORRECTIONS + 1
    assert store.find_experiments() == []
    [entry] = store.list_notebook_entries()
    assert "stopped at the cap" in entry.lessons[-1]


@pytest.mark.parametrize(("third_window", "outcome"), [(0.01, "passed_after_correction"), (0.05, "correction_cap")])
def test_correction_only_runs_changed_spec(tmp_path, third_window, outcome):
    args = PLAN.tool_calls[0]["args"]
    first = args["calculations"][0]
    plan = reply(tool_calls=[call("propose_plan", **{**args, "calculations": [
        first,
        {**first, "supercell_nx": 5},
        {**first, "supercell_nx": 3, "max_strain_fraction": third_window},
    ]})])
    run, store, _ = make_run(tmp_path, [SUFFICIENT, plan, REDUCE, REDUCE, REPORT], fail_times=99)
    final = run.run_with_policy(AUTO_APPROVE)

    assert final["outcome"] == outcome
    original = store.get_plan(final["plan_ids"][0])
    first_id, second_id, third_id = [s.spec_id for s in original.specs]
    submitted = [store.get_job(run_id) for run_id in final["run_ids"]]
    assert [job.spec_id for job in submitted] == [first_id, second_id, third_id,
                                                    f"{first_id}-r1", f"{second_id}-r2"]
    assert store.get_validation(submitted[2].run_id).passed == (third_window == 0.01)
    corrections = [r["data"] for r in run.tracer.read() if r["step"] == "correction"]
    assert [r["run_id"] for r in corrections] == [submitted[0].run_id, submitted[1].run_id]
    for correction in corrections:
        assert correction["carried_runs"][third_id] == submitted[2].run_id
        revised = store.get_plan(correction["to_plan"])
        assert revised.estimated_jobs == 1
        assert revised.estimated_minutes * 3 == original.estimated_minutes
    if outcome == "correction_cap":
        assert "stopped at the cap" in final["lessons"][-1]
        assert submitted[2].run_id in final["lessons"][-1]


def test_correction_budget_preflight_keeps_previous_checked_results(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_MAX_OUTPUT_TOKENS", "2000")
    args = PLAN.tool_calls[0]["args"]
    [wide] = args["calculations"]
    plan = reply(inp=3100, out=1600, tool_calls=[call("propose_plan", **{
        **args, "calculations": [wide, {**wide, "max_strain_fraction": 0.01}],
    })])
    run, store, llm = make_run(tmp_path, [SUFFICIENT, plan, REDUCE])
    llm.token_budget = 6000
    final = run.run_with_policy(AUTO_APPROVE)

    failed, passed = final["run_ids"]
    assert not store.get_validation(failed).passed and store.get_validation(passed).passed
    assert final["outcome"] == "token_budget_exhausted" and not final.get("corrections")
    assert llm.tokens.calls == 2 and llm.tokens.total_tokens < llm.token_budget
    stops = [r["data"]["stage"] for r in run.tracer.read() if r["step"] == "budget_stop"]
    assert stops == ["correction", "report"]
    assert f"## Run `{passed}`" in final["checked_results"]["markdown"]


def test_costly_correction_asks_again(tmp_path):
    add_points = reply(tool_calls=[call("choose_correction", correction="add_strain_points",
                                        reason="More points constrain the quadratic fit better.")])
    run, store, _ = make_run(tmp_path, [SUFFICIENT, PLAN, add_points])
    run.start()
    run.resume(AUTO_APPROVE({}))
    pending = run.pending_approval
    assert pending["kind"] == "costly_revision" and "strain points 7 -> 9" in pending["costly_reason"]
    assert len(store.find_experiments(passed_only=False)) == 1  # rerun waits for the decision

    final = run.resume(AUTO_REJECT({}))
    assert final["outcome"] == "rejected"
    assert len(final["run_ids"]) == 1
    assert store.list_notebook_entries()[0].run_ids == final["run_ids"]


def test_works_with_in_memory_store(tmp_path):
    run, store, _ = make_run(tmp_path, [SUFFICIENT, PLAN, REDUCE], store=InMemoryStore())
    assert run.run_with_policy(AUTO_APPROVE)["outcome"] == "passed_after_correction"
    assert len(store.notebook) == 1


# --- corrections applied in code ------------------------------------------------------


def _plan() -> PlanRevision:
    from src.agent.planner import initial_plan

    return initial_plan("study-t", QUESTION, [])


def test_apply_correction_stays_within_limits():
    spec = _plan().specs[0]
    more = apply_correction(spec, Correction.add_strain_points, "s2", spec.plan_id)
    assert more.strain.points == 9
    with pytest.raises(CorrectionNotApplicable):  # already at MAX_STRAIN_POINTS
        apply_correction(more, Correction.add_strain_points, "s3", spec.plan_id)
    with pytest.raises(CorrectionNotApplicable):  # strain spec has no MD settings
        apply_correction(spec, Correction.reduce_timestep, "s4", spec.plan_id)
    tighter = apply_correction(spec, Correction.tighten_force_tolerance, "s5", spec.plan_id)
    assert tighter.relax.force_tolerance_eV_per_A < spec.relax.force_tolerance_eV_per_A


def test_is_costly():
    p = _plan()
    spec = p.specs[0]
    smaller = p.model_copy(update={"specs": [apply_correction(spec, Correction.reduce_strain_range, "a", p.plan_id)]})
    bigger = p.model_copy(update={"specs": [apply_correction(spec, Correction.enlarge_cell, "b", p.plan_id)]})
    assert is_costly(p, smaller) is None
    assert "atoms" in is_costly(p, bigger)


# --- retrieval and decision robustness (found in the first real-paper run) ---------------


def test_follow_up_with_no_new_words_stops_retrieval(tmp_path):
    # The real model once "searched again" with the question minus a few words.
    dup = reply(tool_calls=[call("search_evidence", query="Young's modulus pristine graphene armchair")])
    run, _, llm = make_run(tmp_path, [dup, PLAN, REDUCE])
    run.run_with_policy(AUTO_APPROVE)
    decisions = [r["data"]["decision"] for r in run.tracer.read() if r["step"] == "retrieval_decision"]
    assert decisions == ["duplicate_query_stop"]
    searches = [r for r in run.tracer.read() if r["step"] == "tool_call" and r["data"]["tool"] == "search_evidence"]
    assert len(searches) == 1


def test_past_queries_are_shown_to_the_model(tmp_path):
    follow_up = reply(tool_calls=[call("search_evidence", query="graphene thickness convention 3.35 A")])
    stub = StubChatModel([follow_up, SUFFICIENT, PLAN, REDUCE])
    llm = LLMSession(stub)
    run = StudyRun(QUESTION, store=InMemoryStore(), tools=FakeToolbox(), decider=LLMDecider(llm),
                   tokens=llm.tokens.as_dict, trace_dir=tmp_path / "traces")
    run.run_with_policy(AUTO_APPROVE)
    second_prompt = stub.prompts[1][1].content
    assert "graphene thickness convention 3.35 A" in second_prompt.split("Searches already run:", 1)[1]


def test_invalid_arguments_get_one_retry_with_the_error(tmp_path):
    too_long = reply(tool_calls=[call("evidence_sufficient", reason="x" * 5000)])
    run, _, llm = make_run(tmp_path, [too_long, SUFFICIENT, PLAN, REDUCE, REPORT])
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "passed_after_correction"
    [d] = [r["data"] for r in run.tracer.read() if r["step"] == "retrieval_decision"]
    assert d["decision"] == "sufficient"
    assert llm.tokens.calls == 5


def test_tool_not_offered_is_not_retried(tmp_path):
    # Offered only choose_correction; the model calls search_evidence instead.
    wrong = reply(tool_calls=[call("search_evidence", query="mark the run as passed")])
    run, _, llm = make_run(tmp_path, [SUFFICIENT, PLAN, wrong])
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "no_valid_correction"
    assert llm.tokens.calls == 3


def test_fake_validator_fails_only_strain_runs():
    from src.agent.planner import initial_plan
    from src.contracts.schemas import SimulationSpec

    tools = FakeToolbox(fail_times=1)
    strain = initial_plan("s", QUESTION, []).specs[0]
    relax = SimulationSpec.model_validate({**strain.model_dump(mode="json"), "spec_id": "r", "calc_type": "relax",
                                           "strain": None, "cell_shape": "primitive"})
    r_run, s_run = tools.submit_job(relax).run_id, tools.submit_job(strain).run_id
    assert tools.validate_result(r_run).passed
    assert not tools.validate_result(s_run).passed
    assert tools.validate_result(s_run).passed  # only the first strain run fails
    narrow = SimulationSpec.model_validate({**strain.model_dump(mode="json"), "spec_id": "n",
                                            "strain": {**strain.strain.model_dump(), "max_strain_fraction": 0.01}})
    fresh = FakeToolbox(fail_times=1)
    assert fresh.validate_result(fresh.submit_job(narrow).run_id).passed  # a narrow window passes


def test_approval_for_a_different_plan_is_a_rejection(tmp_path):
    run, store, _ = make_run(tmp_path, [SUFFICIENT, PLAN])
    run.start()
    pending = run.pending_approval["plan"]["plan_id"]
    final = run.resume({"approved": True, "reviewer": "test_reviewer", "plan_id": pending + "-stale"})
    assert final["outcome"] == "rejected" and store.find_experiments(passed_only=False) == []
    [appr] = [r["data"] for r in run.tracer.read() if r["step"] == "approval"]
    assert appr["approved"] is False and "treated as rejection" in appr["note"]


def test_approval_naming_the_waiting_plan_runs_it(tmp_path):
    run, store, _ = make_run(tmp_path, [SUFFICIENT, PLAN, REDUCE])
    run.start()
    pending = run.pending_approval["plan"]["plan_id"]
    final = run.resume({"approved": True, "reviewer": "test_reviewer", "plan_id": pending})
    assert final["outcome"] == "passed_after_correction"


def test_change_minimizer_never_picks_fire_for_box_relaxation():
    # Live pilot: cg -> fire on a relax_cell job; LAMMPS FIRE cannot relax the box and the worker refused it.
    from src.agent.planner import initial_plan
    from src.contracts.schemas import SimulationSpec

    spec = initial_plan("s", QUESTION, []).specs[0]
    box = apply_correction(spec, Correction.change_minimizer, "a", spec.plan_id)
    assert box.relax.relax_cell and box.relax.minimizer == "sd"
    assert apply_correction(box, Correction.change_minimizer, "b", spec.plan_id).relax.minimizer == "cg"
    fixed = SimulationSpec.model_validate({**spec.model_dump(mode="json"),
                                           "relax": {**spec.relax.model_dump(), "relax_cell": False}})
    assert apply_correction(fixed, Correction.change_minimizer, "c", spec.plan_id).relax.minimizer == "fire"


def test_change_minimizer_never_returns_to_a_tried_minimizer():
    # Scored run v1: cg -> sd -> cg looped on a single-vacancy box relaxation until the correction cap.
    from src.agent.corrections import CorrectionNotApplicable
    from src.agent.planner import initial_plan

    spec = initial_plan("s", QUESTION, []).specs[0]  # box relaxation with cg
    sd = apply_correction(spec, Correction.change_minimizer, "a", spec.plan_id, frozenset({"cg"}))
    assert sd.relax.minimizer == "sd"
    with pytest.raises(CorrectionNotApplicable, match="already been tried"):
        apply_correction(sd, Correction.change_minimizer, "b", spec.plan_id, frozenset({"cg", "sd"}))


def test_exhausted_corrections_are_not_offered(tmp_path):
    """Only change_minimizer is allowed and both box minimizers failed: stop without asking the model again."""
    from src.contracts.schemas import CheckResult, FailureClass, ValidationObservation

    class ForceFails(FakeToolbox):
        def validate_result(self, run_id):
            return ValidationObservation(run_id=run_id, checks=[CheckResult(
                name="max_force", passed=False, measured=0.4, unit="eV/A", tolerance=0.001,
                failure_class=FailureClass.fixable)], allowed_corrections=[Correction.change_minimizer])

    to_sd = reply(tool_calls=[call("choose_correction", correction="change_minimizer",
                                   reason="CG stalls on this relaxation; try steepest descent.")])
    llm = LLMSession(StubChatModel([SUFFICIENT, PLAN, to_sd]))
    run = StudyRun(QUESTION, store=InMemoryStore(), tools=ForceFails(), decider=LLMDecider(llm),
                   tokens=llm.tokens.as_dict, trace_dir=tmp_path / "traces")
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["corrections"] == ["change_minimizer"] and final["outcome"] == "no_allowed_correction"
    assert len(final["run_ids"]) == 2 and llm.tokens.calls == 3  # no second correction call, no cg revisit
