"""LLM planning: proposals become plans only through code checks (limits, budget, citations)."""

from __future__ import annotations

import pytest

from src.agent.decider import LLMDecider
from src.agent.llm import LLMSession
from src.agent.planner import MAX_PLAN_JOBS, PlanRejected, build_plan
from src.agent.runner import AUTO_APPROVE, StudyRun
from src.agent.tool_calls import ProposePlanArgs, ToolCallRejected, parse_tool_call
from src.contracts.schemas import Evidence
from src.memory.store import InMemoryStore
from src.tools.fakes import FakeToolbox
from tests.stubs import StubChatModel, call, reply
from tests.test_agent_loop import PLAN, REDUCE, SUFFICIENT

EV = [Evidence(evidence_id="ev-lee-p4", source_id="lee2008", page=4, passage="E = 1.0 TPa assuming 0.335 nm.",
               supports_claim="thickness convention")]


def calc(**over):
    base = {"purpose": "test calc", "calc_type": "relax", "defect": "none", "cell_shape": "primitive",
            "supercell_nx": 4, "supercell_ny": 4}
    return {**base, **over}


def proposal(calcs, sources=(), rationale="Because the evidence says so."):
    return ProposePlanArgs.model_validate(
        {"calculations": list(calcs), "settings_sources": list(sources), "rationale": rationale})


def test_comparison_plan_is_built_with_fixed_potential_and_provenance():
    p = build_plan("st", "Compare pristine, single vacancy and divacancy", proposal(
        [calc(), calc(defect="single_vacancy"), calc(defect="divacancy", divacancy_variant=0),
         calc(calc_type="strain_energy", cell_shape="rectangular", strain_direction="armchair",
              strain_points=7, max_strain_fraction=0.01)],
        [{"setting": "strain.max_strain_fraction", "source": "literature", "evidence_id": "ev-lee-p4"}],
    ), EV)
    assert p.estimated_jobs == 4 and len({s.spec_id for s in p.specs}) == 4
    assert {s.potential_id for s in p.specs} == {"tersoff_c"}
    assert p.settings_provenance["strain.max_strain_fraction"] == "literature"
    assert p.settings_provenance["supercell"] == "default"  # unlabeled -> default
    assert p.evidence_ids == ["ev-lee-p4"]
    assert p.specs[2].divacancy_variant == 0 and p.specs[3].strain.points == 7


@pytest.mark.parametrize("calcs, sources, match", [
    ([calc(supercell_nx=12, supercell_ny=12)], [], "atoms exceeds"),
    ([calc(strain_direction="zigzag")], [], "only for strain_energy"),
    ([calc(calc_type="strain_energy", cell_shape="rectangular")], [], "needs strain_direction"),
    ([calc(defect="divacancy")], [], "divacancy_variant"),
    ([calc(), calc()], [], "identical"),
    ([calc()], [{"setting": "supercell", "source": "literature", "evidence_id": "ev-invented"}], "not retrieved"),
    ([calc()], [{"setting": "supercell", "source": "literature"}], "not retrieved"),
], ids=["too-many-atoms", "strain-on-relax", "strain-missing", "divacancy-no-variant", "duplicate",
        "uncited-evidence", "literature-without-id"])
def test_bad_proposals_are_refused(calcs, sources, match):
    with pytest.raises(PlanRejected, match=match):
        build_plan("st", "q", proposal(calcs, sources), EV)


def test_schema_blocks_budget_potential_and_user_label():
    too_many = {"calculations": [calc(defect="none")] * (MAX_PLAN_JOBS + 1), "rationale": "x" * 20}
    potential = {"calculations": [{**calc(), "potential_id": "my_custom_potential"}], "rationale": "x" * 20}
    user = {"calculations": [calc()], "settings_sources": [{"setting": "supercell", "source": "user"}],
            "rationale": "x" * 20}
    raw_cmd = {"calculations": [{**calc(), "lammps_input": "shell rm -rf /"}], "rationale": "x" * 20}
    for args in (too_many, potential, user, raw_cmd):
        with pytest.raises(ToolCallRejected):
            parse_tool_call({"name": "propose_plan", "args": args})


def _run(tmp_path, replies):
    llm = LLMSession(StubChatModel(replies))
    store = InMemoryStore()
    run = StudyRun("What is the 0 K Young's modulus of pristine graphene?", store=store, tools=FakeToolbox(),
                   decider=LLMDecider(llm), tokens=llm.tokens.as_dict, trace_dir=tmp_path / "traces")
    return run, store, llm


def test_refused_plan_gets_retried_with_the_reason(tmp_path):
    oversized = reply(tool_calls=[call("propose_plan", calculations=[calc(supercell_nx=12, supercell_ny=12)],
                                       rationale="A big cell is more accurate.")])
    run, store, llm = _run(tmp_path, [SUFFICIENT, oversized, PLAN, REDUCE])
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "passed_after_correction"
    retry_prompt = llm.chat_model.prompts[2][-1].content
    assert "atoms exceeds" in retry_prompt
    [plan_line] = [r["data"] for r in run.tracer.read() if r["step"] == "plan" and r["data"]["planner"] != "correction"]
    assert plan_line["rationale"].startswith("One strain-energy series")
    assert len(plan_line["refused_attempts"]) == 1 and "atoms exceeds" in plan_line["refused_attempts"][0]


def test_no_valid_plan_runs_nothing_and_asks_nothing(tmp_path):
    bad = reply(tool_calls=[call("propose_plan", calculations=[calc(defect="divacancy")], rationale="Divacancy please.")])
    run, store, _ = _run(tmp_path, [SUFFICIENT, bad, bad, bad])
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "no_valid_plan"
    steps = [r["step"] for r in run.tracer.read()]
    assert "plan_rejected" in steps and "approval_requested" not in steps
    assert store.jobs == {} and store.notebook == {}


def test_incomplete_strain_plan_can_be_repaired_after_specific_feedback():
    incomplete = calc(calc_type="strain_energy", cell_shape="rectangular",
                      strain_direction=None, strain_points=None, max_strain_fraction=None)
    complete = {**incomplete, "strain_direction": "zigzag", "strain_points": 7,
                "max_strain_fraction": 0.01}
    llm = LLMSession(StubChatModel([
        reply(tool_calls=[call("propose_plan", calculations=[incomplete],
                               rationale="Estimate stiffness from an energy-strain series.")]),
        reply(tool_calls=[call("propose_plan", calculations=[complete],
                               rationale="Supply the missing strain settings in the calculation.")]),
    ]))
    decider = LLMDecider(llm)
    result = decider.propose_plan("st", "Estimate the stiffness of pristine graphene.", EV)

    assert result.plan.specs[0].strain.direction == "zigzag"
    assert result.plan.specs[0].strain.points == 7
    assert result.plan.specs[0].strain.max_strain_fraction == 0.01
    assert llm.tokens.calls == 2 and len(decider.last_attempt_errors) == 1
    feedback = llm.chat_model.prompts[1][-1].content
    assert "missing or null: strain_direction, strain_points, max_strain_fraction" in feedback
    assert "directly in calculations[0]" in feedback


def test_incomplete_strain_after_retries_still_submits_no_jobs(tmp_path):
    bad = reply(tool_calls=[call(
        "propose_plan", calculations=[calc(calc_type="strain_energy", cell_shape="rectangular")],
        rationale="An incomplete stiffness calculation must not execute.",
    )])
    run, store, _ = _run(tmp_path, [SUFFICIENT, bad, bad, bad])
    final = run.run_with_policy(AUTO_APPROVE)

    assert final["outcome"] == "no_valid_plan" and store.jobs == {}
    assert run.pending_approval is None
    assert not any(r["step"] == "tool_call" and r["data"].get("tool") == "submit_job"
                   for r in run.tracer.read())


def test_cut_off_output_is_reported_not_retried(tmp_path):
    cut = reply(tool_calls=[call("propose_plan")])
    cut.response_metadata = {"finish_reason": "length"}
    run, store, llm = _run(tmp_path, [SUFFICIENT, cut])
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "no_valid_plan" and llm.tokens.calls == 2
    [err] = [r["data"]["error"] for r in run.tracer.read() if r["step"] == "plan_rejected"]
    assert "cut off" in err


def test_defect_needs_pristine_reference_in_the_same_cell():
    # Seen in a real run: pristine relaxed in 4x4, defects in 5x5 -> formation energies not comparable.
    with pytest.raises(PlanRejected, match="no pristine relax in the same cell"):
        build_plan("st", "q", proposal([calc(), calc(defect="single_vacancy", supercell_nx=5, supercell_ny=5)]), EV)
    ok = build_plan("st", "q", proposal([calc(supercell_nx=5, supercell_ny=5),
                                         calc(defect="single_vacancy", supercell_nx=5, supercell_ny=5)]), EV)
    assert ok.estimated_jobs == 2


def test_evidence_ids_in_rationale_are_kept_if_retrieved():
    # The model wrote ids with a non-breaking hyphen (U+2011); invented ids are dropped.
    p = build_plan("st", "q", proposal([calc()], rationale="Lee (ev‑lee-p4) and ev-000000000000 support this."),
                   [Evidence(evidence_id="ev-0123456789ab", source_id="lee2008", page=4, passage="x",
                             supports_claim="y")])
    assert p.evidence_ids == []
    p = build_plan("st", "q", proposal([calc()], rationale="See ev‑0123456789ab and ev-ffffffffffff."),
                   [Evidence(evidence_id="ev-0123456789ab", source_id="lee2008", page=4, passage="x",
                             supports_claim="y")])
    assert p.evidence_ids == ["ev-0123456789ab"]


def test_token_budget_ends_the_study_cleanly(tmp_path):
    llm = LLMSession(StubChatModel([reply(inp=900, out=200, tool_calls=SUFFICIENT.tool_calls)]), token_budget=1000)
    store = InMemoryStore()
    run = StudyRun("What is the 0 K Young's modulus of pristine graphene?", store=store, tools=FakeToolbox(),
                   decider=LLMDecider(llm), tokens=llm.tokens.as_dict, trace_dir=tmp_path / "traces")
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "token_budget_exhausted"
    steps = [r["step"] for r in run.tracer.read()]
    assert "budget_stop" in steps and "approval_requested" not in steps and store.jobs == {}


def test_planning_budget_preflight_stops_a_retry_below_the_cutoff(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_MAX_OUTPUT_TOKENS", "2000")
    bad = reply(inp=2500, out=1500, tool_calls=[call(
        "propose_plan", calculations=[calc(supercell_nx=12, supercell_ny=12)], rationale="A large cell."
    )])
    run, store, llm = _run(tmp_path, [SUFFICIENT, bad, PLAN])
    llm.token_budget = 6500

    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "token_budget_exhausted" and not store.jobs
    assert llm.tokens.calls == 2 and llm.tokens.total_tokens < llm.token_budget
    [stop] = [r["data"] for r in run.tracer.read() if r["step"] == "budget_stop"]
    assert stop["stage"] == "planning" and len(stop["refused_attempts"]) == 1
    assert run.pending_approval is None


def test_defect_cell_must_be_big_enough():
    # Seen with thinking disabled: 1x1 primitive cells (2 atoms) with a vacancy.
    with pytest.raises(PlanRejected, match="at least 32 atoms"):
        build_plan("st", "q", proposal([calc(supercell_nx=1, supercell_ny=1),
                                        calc(defect="single_vacancy", supercell_nx=1, supercell_ny=1)]), EV)


def test_fire_with_box_relaxation_is_refused():
    with pytest.raises(PlanRejected, match="FIRE minimizer cannot relax the cell"):
        build_plan("st", "q", proposal([calc(minimizer="fire", relax_cell=True)]), EV)
    assert build_plan("st", "q", proposal([calc(minimizer="fire", relax_cell=False)]), EV).specs[0].relax.minimizer == "fire"
