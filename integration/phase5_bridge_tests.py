"""Additional tests copied into the isolated combined checkout by prepare_phase5.py."""

from pathlib import Path
import os

import pytest

from integration.phase5_check import ScriptedModel
from src.agent.llm import LLMSession
from src.literature.corpus import Passage
from src.literature.search import PaperIndex
from src.ui import services


def index():
    # Explicit test passage. The numerical integration harness uses actual local paper text.
    return PaperIndex([Passage(passage_id="ev-test", source_id="fixture", page=1,
                              text="Graphene elasticity computational test fixture.", file_sha256="a" * 64)])


def calculations():
    return [dict(purpose="relax a pristine test sheet", calc_type="relax", cell_shape="rectangular",
                 supercell_nx=3, supercell_ny=3, force_tolerance_eV_per_A=.001)]


def test_docker_mode_uses_same_durable_store_as_real_tools(tmp_path, monkeypatch):
    monkeypatch.setenv("CARBONLAB_RUNTIME_DIR", str(tmp_path))
    study = services.new_study("Relax a pristine graphene sheet", mode="docker", index=index(),
                               llm=LLMSession(ScriptedModel(calculations(), "A bounded graphene relaxation.")))
    assert not study.toolbox.is_fake
    assert study.toolbox._jobs.store is study.store
    assert Path(study.store.path).name != "carbonlab_FAKE.db"
    study.run.start()
    assert study.run.pending_approval and not study.run.result.get("run_ids")
    study.run.resume({"approved": False, "reviewer": "integration test"})
    assert study.run.result["outcome"] == "rejected"
    study.store.close()


def test_docker_mode_refuses_an_empty_paper_index(tmp_path):
    with pytest.raises(ValueError, match="paper index"):
        services.new_study("Relax a pristine graphene sheet", mode="docker", index=PaperIndex([]),
                           db_path=tmp_path / "x.db", llm=LLMSession(ScriptedModel([], "test")))


@pytest.mark.skipif(os.environ.get("CARBONLAB_TEST_DOCKER") != "1", reason="Explicit real Docker integration test")
def test_streamlit_approval_runs_real_job_and_exposes_checked_downloads(tmp_path, monkeypatch):
    from streamlit.testing.v1 import AppTest

    monkeypatch.setenv("CARBONLAB_JOB_MODE", "docker")
    original = services.new_study
    opened = []

    def new_study(question, **kwargs):
        study = original(question, mode="docker", index=index(), db_path=tmp_path / "real-ui.db",
                         trace_dir=tmp_path / "traces", llm=LLMSession(ScriptedModel(
                             calculations(), "The test requests a bounded pristine graphene relaxation.")))
        opened.append(study)
        return study

    monkeypatch.setattr(services, "new_study", new_study)
    app = AppTest.from_file(str(Path(services.__file__).parent / "app.py"), default_timeout=45).run()
    assert not app.exception
    assert not any("FAKE jobs" in w.value for w in app.warning)
    next(b for b in app.button if b.label == "Search papers and plan").click().run()
    assert not app.exception and opened[0].run.pending_approval
    next(t for t in app.text_input if t.label.startswith("Your name")).set_value("SCRIPTED UI integration check")
    next(b for b in app.button if b.label == "Approve and run").click().run()
    assert not app.exception
    result = opened[0].run.result
    assert result["outcome"] == "passed" and result.get("analysis", {}).get("artifacts")
    assert len(app.get("imgs")) or len(app.get("download_button"))
    assert all(opened[0].store.get_job(r).status == "succeeded" for r in result["run_ids"])
    opened[0].store.close()
