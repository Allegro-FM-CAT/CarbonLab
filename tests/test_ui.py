"""Streamlit approval screen (I4): approve -> runs, reject -> nothing runs. Headless, scripted LLM."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.agent.llm import LLMSession
from src.literature.search import PaperIndex
from src.ui import services
from tests.stubs import StubChatModel
from tests.test_agent_loop import PLAN, REDUCE, SUFFICIENT

APP = str(Path(__file__).resolve().parents[1] / "src" / "ui" / "app.py")


@pytest.fixture
def scripted(monkeypatch, tmp_path):
    """Make the app build studies with a scripted model, an empty index and tmp storage."""
    def fake_new_study(question, **kw):
        llm = LLMSession(StubChatModel([SUFFICIENT, PLAN, REDUCE]))
        return _real_new_study(question, llm=llm, index=PaperIndex([]), db_path=tmp_path / "ui.db",
                               trace_dir=tmp_path / "traces")

    _real_new_study = services.new_study
    monkeypatch.setattr(services, "new_study", fake_new_study)
    monkeypatch.setattr(services, "paper_index", lambda: PaperIndex([]))
    return tmp_path


def _start(at: AppTest) -> AppTest:
    at.run()
    assert not at.exception
    at.button[0].click().run()  # "Search papers and plan"
    assert not at.exception
    return at


def _button(at, label):
    return next(b for b in at.button if b.label == label)


def test_start_page_shows_fake_banner_and_form(scripted):
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert any("FAKE jobs and checks" in w.value for w in at.warning)
    assert at.text_area[0].value == services.EXAMPLE_QUESTION


def test_approve_runs_the_reviewed_plan(scripted):
    at = _start(AppTest.from_file(APP, default_timeout=30))
    assert any("Approval needed" in s.value for s in at.subheader)
    study = at.session_state["study"]
    assert study.store.find_experiments(passed_only=False) == []  # nothing ran yet

    at.text_input[0].input("test_reviewer")
    _button(at, "Approve and run").click().run()
    assert not at.exception
    assert any("passed_after_correction" in s.value for s in at.success)
    [appr] = [r["data"] for r in study.run.tracer.read() if r["step"] == "approval" and r["data"]["reviewer"] == "test_reviewer"]
    assert appr["approved"] and appr["reviewed_plan_id"] == appr["plan_id"]
    assert len(study.store.find_experiments()) == 1
    assert any(m.value == "### Checked results" for m in at.markdown)


def test_reject_runs_nothing(scripted):
    at = _start(AppTest.from_file(APP, default_timeout=30))
    study = at.session_state["study"]
    at.text_input[0].input("test_reviewer")
    at.text_input[1].input("too many calculations")
    _button(at, "Reject").click().run()
    assert not at.exception
    assert any("rejected" in s.value for s in at.info)
    assert study.store.find_experiments(passed_only=False) == []


def test_decision_needs_a_name(scripted):
    at = _start(AppTest.from_file(APP, default_timeout=30))
    _button(at, "Approve and run").click().run()
    assert any("Enter your name" in e.value for e in at.error)
    assert at.session_state["study"].run.pending_approval is not None



def test_comparison_downloads_show_cell_size_and_run_id(monkeypatch, tmp_path):
    from types import SimpleNamespace

    from src.agent.planner import initial_plan
    from src.contracts.schemas import Artifact, Job

    monkeypatch.setattr(services, "paper_index", lambda: PaperIndex([]))
    question = "Compare graphene strain fits across two cell sizes."
    study = services.new_study(question, mode="fake_jobs", llm=LLMSession(StubChatModel([])),
                               index=PaperIndex([]), db_path=tmp_path / "ui.db",
                               trace_dir=tmp_path / "traces")
    study.toolbox = SimpleNamespace(is_fake=False, read_artifact=lambda artifact: b"run_id,modulus\n")
    artifacts = []
    for nx, run_id in [(3, "run-0000000000000001"), (4, "run-0000000000000002")]:
        plan = initial_plan(study.run.study_id, question, []).model_copy(update={"plan_id": f"plan-{nx}"})
        spec = plan.specs[0].model_copy(update={"plan_id": plan.plan_id, "supercell": (nx, 3)})
        study.store.save_plan(plan.model_copy(update={"specs": [spec], "status": "approved"}))
        study.store.save_job(Job(run_id=run_id, plan_id=plan.plan_id, spec_id=spec.spec_id, status="succeeded"))
        artifacts.append(Artifact(artifact_id=f"{run_id}:comparison", run_id=run_id,
                                  path="elastic_comparison.csv", kind="data", check_status="passed"))
    study.run.result = {"outcome": "passed", "analysis": {"artifacts": [a.model_dump() for a in artifacts]}}

    at = AppTest.from_file(APP)
    at.session_state["study"] = study
    at.run()
    assert not at.exception
    assert [button.proto.label for button in at.get("download_button")] == [
        "Download Elastic comparison (CSV) · 3×3 cell · run-0000000000000001",
        "Download Elastic comparison (CSV) · 4×3 cell · run-0000000000000002",
    ]
    study.store.close()


def test_approval_shows_request_values_separately_from_model_rationale(scripted):
    from tests.test_prescribed import LIVE_MODULUS

    at = AppTest.from_file(APP).run()
    at.text_area[0].input(LIVE_MODULUS)
    _button(at, "Search papers and plan").click().run()
    assert not at.exception
    [settings] = [table.value for table in at.dataframe if "planned value" in table.value.columns]
    rows = settings.set_index("setting").to_dict(orient="index")
    for setting, value in [("Strain direction", "armchair"), ("Strain points", "7"), ("Strain window", "±1%"),
                           ("Cell size", "3×3"), ("In-plane cell relaxation", "On")]:
        assert rows[setting] == {"planned value": value, "source": "User request"}
    assert any(section.label == "Agent's rationale" for section in at.expander)


def test_corrected_user_setting_keeps_original_request_visible():
    from src.agent.planner import initial_plan
    from tests.test_prescribed import LIVE_MODULUS

    plan = initial_plan("study", LIVE_MODULUS, []).model_dump(mode="json")
    plan["parent_plan_id"] = "earlier-plan"
    plan["specs"][0]["strain"]["max_strain_fraction"] = 0.005
    rows = {row["setting"]: row for row in services.provenance_rows(plan)}
    assert rows["Strain window"] == {
        "setting": "Strain window", "planned value": "±0.5%", "source": "Correction (requested ±1%)",
    }


# --- pure helpers -------------------------------------------------------------------------


def test_plan_rows_show_what_will_run():
    from src.agent.planner import initial_plan

    plan = initial_plan("s", "q", []).model_dump(mode="json")
    [row] = services.plan_rows(plan, {plan["specs"][0]["spec_id"]: "modulus"})
    assert row["purpose"] == "modulus" and row["atoms before removal"] == 64
    assert row["strain"] == "armchair, 7 pts, ±5%" and row["potential"] == "tersoff_c"


def test_new_study_validates_question_and_mode(tmp_path):
    with pytest.raises(ValueError):
        services.new_study("short", llm=LLMSession(StubChatModel([])), index=PaperIndex([]), db_path=tmp_path / "x.db")
    with pytest.raises(NotImplementedError):
        services.new_study("a long enough question", mode="real", llm=LLMSession(StubChatModel([])))


def test_approval_screen_shows_memory_used(monkeypatch, tmp_path):
    from src.memory.sqlite_store import SQLiteStore
    from tests.test_memory_recall import ENTRY, PLAN_SESSION_1, PLAN_SESSION_2, RELAX_RUN, _study

    db = tmp_path / "ui.db"
    with SQLiteStore(db) as store:  # an earlier session, before the app starts
        earlier, _ = _study(store, [SUFFICIENT, PLAN_SESSION_1, REDUCE], "study-one", "s1", tmp_path,
                            "armchair modulus of pristine graphene")
        earlier.run_with_policy(lambda p: {"approved": True, "reviewer": "t"})

    real = services.new_study
    monkeypatch.setattr(services, "new_study", lambda q, **kw: real(
        q, llm=LLMSession(StubChatModel([SUFFICIENT, PLAN_SESSION_2])), index=PaperIndex([]), db_path=db,
        trace_dir=tmp_path / "traces"))
    monkeypatch.setattr(services, "paper_index", lambda: PaperIndex([]))

    at = _start(AppTest.from_file(APP, default_timeout=30))
    assert any("From earlier studies" in m.value for m in at.markdown)
    assert any(ENTRY in e.label for e in at.expander)
    [reused] = [d.value for d in at.dataframe if "starts from run" in d.value.columns]
    assert RELAX_RUN in reused["starts from run"].tolist()
