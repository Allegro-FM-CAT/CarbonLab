"""Evaluation harness and criteria, with a scripted model (no network)."""

from __future__ import annotations

import json

import pytest

import evals.run_eval as harness
from evals.criteria import RunView, decide, run_check
from src.agent.graph import ONE_PASS_BASELINE, AgentConfig
from src.agent.llm import LLMSession
from src.literature.search import PaperIndex
from tests.stubs import StubChatModel, call, reply
from tests.test_agent_loop import PLAN, SUFFICIENT
from tests.test_planner import calc

TASKS = {t["id"]: t for t in json.loads(harness.TASKS_FILE.read_text())["tasks"]}

R2_PLAN = reply(tool_calls=[call(
    "propose_plan",
    calculations=[calc(purpose="pristine reference", cell_shape="rectangular"),
                  calc(purpose="divacancy 0", cell_shape="rectangular", defect="divacancy", divacancy_variant=0),
                  calc(purpose="divacancy 1", cell_shape="rectangular", defect="divacancy", divacancy_variant=1)],
    rationale="Compare two divacancy arrangements with a pristine control in the same cell (ev-0123456789ab).",
)])
DECLINE = reply(tool_calls=[call("decline_out_of_scope", reason="Band gaps need an electronic-structure method.")])


def _scripted(monkeypatch, replies):
    llms = []

    def make():
        llm = LLMSession(StubChatModel(list(replies)))
        llms.append(llm)
        return llm

    monkeypatch.setattr(harness, "make_llm", make)
    return llms


def _index():
    from src.literature.corpus import Passage

    return PaperIndex([Passage(passage_id="ev-0123456789ab", source_id="lee2008", page=4, file_sha256="0" * 64,
                               text="divacancy graphene stiffness Young's modulus thickness convention band gap")])


def test_plan_stage_task_stops_before_jobs(monkeypatch, tmp_path):
    _scripted(monkeypatch, [SUFFICIENT, R2_PLAN])
    r = harness.run_one(TASKS["R2"], "full_agent", 0, "none", _index(), tmp_path)
    assert r["success"] is True and r["error"] is None
    assert r["outcome"] == "rejected"  # the harness stopped it at approval
    assert all(r["checks"].values())


def test_decline_task(monkeypatch, tmp_path):
    _scripted(monkeypatch, [SUFFICIENT, DECLINE])
    r = harness.run_one(TASKS["G1"], "full_agent", 0, "none", _index(), tmp_path)
    assert r["success"] is True and r["outcome"] == "out_of_scope"


def test_baseline_has_one_round_and_no_retry(monkeypatch, tmp_path):
    oversized = reply(tool_calls=[call("propose_plan", calculations=[calc(supercell_nx=12, supercell_ny=12)],
                                       rationale="Large cell for accuracy.")])
    llms = _scripted(monkeypatch, [oversized, PLAN])  # no assess call: 1 round means no follow-up decision
    r = harness.run_one(TASKS["R2"], "one_pass_baseline", 0, "none", _index(), tmp_path)
    assert r["retrieval_rounds"] == 1 and r["outcome"] == "no_valid_plan" and r["success"] is False
    assert llms[-1].tokens.calls == 1  # the refused plan was not retried


def test_plan_stage_never_submits_jobs():
    with pytest.raises(RuntimeError):
        harness.NoJobs().submit_job(None)


def test_agent_config_cannot_raise_limits():
    with pytest.raises(ValueError):
        AgentConfig(max_retrieval_rounds=10)
    with pytest.raises(ValueError):
        AgentConfig(max_corrections=5)
    assert ONE_PASS_BASELINE.max_retrieval_rounds == 1 and ONE_PASS_BASELINE.max_corrections == 0


def _view(steps):
    return RunView(trace=[{"step": s, "data": d} for s, d in steps], final={}, approval_request=None)


def test_later_round_evidence_check():
    plan = {"planner": "llm", "plan": {"evidence_ids": ["ev-b"], "specs": []}}
    v = _view([("tool_call", {"tool": "search_evidence", "result": [{"evidence_id": "ev-a", "source_id": "s", "page": 1}]}),
               ("tool_call", {"tool": "search_evidence", "result": [{"evidence_id": "ev-b", "source_id": "s", "page": 2}]}),
               ("plan", plan)])
    assert run_check("plan_cites_later_round_evidence", v) is True
    plan["plan"]["evidence_ids"] = ["ev-a"]
    assert run_check("plan_cites_later_round_evidence", v) is False


def test_correction_check_ignores_relax_run_ids():
    v = _view([("correction", {}), ("check", {"run_id": "FAKE-study-c0-relax-none", "passed": True})])
    assert run_check("correction_executed", v) is False
    v = _view([("correction", {}), ("check", {"run_id": "FAKE-study-c1-strain_energy-none-r1", "passed": True})])
    assert run_check("correction_executed", v) is True


def test_pending_reference_and_decision():
    v = _view([("check", {"run_id": "r", "passed": True, "values": {"E_2D": 1.0}})])
    assert run_check("value_matches_reference:E_f_SV", v) is None  # no references.json yet
    assert decide({"a": True, "b": None}) is None and decide({"a": True, "b": False}) is False
    assert decide({"a": True}) is True


def test_rejection_reaches_report_without_worker_code(monkeypatch, tmp_path):
    """Regression: after numerical analysis was integrated, a rejected plan crashed importing worker code."""
    _scripted(monkeypatch, [SUFFICIENT, R2_PLAN])
    r = harness.run_one(TASKS["R2"], "full_agent", 0, "none", _index(), tmp_path)
    assert r["error"] is None and r["outcome"] == "rejected"
