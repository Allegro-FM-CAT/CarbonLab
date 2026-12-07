"""Acceptance-runner boundaries; these unit stubs are not live-agent evidence."""

import json

from integration import live_acceptance as acceptance
from src.literature.corpus import Passage


def corpus(tmp_path):
    path = tmp_path / "passages.jsonl"
    path.write_text(Passage(passage_id="ev-fixture", source_id="fixture", page=1,
                            text="Graphene stiffness test passage.", file_sha256="a" * 64).model_dump_json() + "\n")
    return path


def test_missing_key_cannot_start_live_setup_or_jobs(tmp_path, monkeypatch):
    monkeypatch.setattr(acceptance, "load_env", lambda: None)
    monkeypatch.setenv("LLM_PROVIDER", "nim")
    monkeypatch.delenv("NVIDIA_API_KEY", raising=False)
    monkeypatch.setattr(acceptance, "worker_image", lambda _: "sha256:" + "a" * 64)
    monkeypatch.setattr(acceptance, "application_source", lambda: {})
    def forbidden(*args, **kwargs):
        raise AssertionError("No model setup or worker workflow is allowed without provider readiness")
    monkeypatch.setattr(acceptance, "prepare_memory", forbidden)
    monkeypatch.setattr(acceptance, "run_one", forbidden)
    output = tmp_path / "acceptance"
    assert acceptance.main(["--corpus", str(corpus(tmp_path)), "--output", str(output), "--run-live"]) == 2
    result = json.loads((output / "acceptance.json").read_text())
    assert result["live_cases_started"] == 0 and not result["ready_to_record"]
    assert result["status"] == "not_run_preflight_incomplete"
    assert all(c["status"] == "not_run" for c in result["cases"].values())


def test_one_case_each_retains_missing_feature_and_requires_manual_review(tmp_path, monkeypatch):
    monkeypatch.setenv("CARBONLAB_EVAL_IMAGE", "original-test-image")
    monkeypatch.setattr(acceptance, "load_env", lambda: None)
    monkeypatch.setattr(acceptance, "preflight", lambda *_: {"ready_for_live": True, "issues": [], "worker_image_id": "sha256:" + "a" * 64})
    monkeypatch.setattr(acceptance, "application_source", lambda: {})
    monkeypatch.setattr(acceptance, "prepare_memory", lambda *args: {})
    calls = []
    def run(task, system, repeat, *args):
        calls.append((task["id"], system, repeat))
        return {"decision_mode": "live", "success": True, "secondary": {
            "plan_cites_later_round_evidence": False, "correction_executed": True},
            "checks": {"reused_checked_structure": True}, "outcome": "passed", "tokens": {}}
    monkeypatch.setattr(acceptance, "run_one", run)
    output = tmp_path / "acceptance"
    original_protocol = acceptance.TASKS.read_bytes()
    assert acceptance.main(["--corpus", str(corpus(tmp_path)), "--output", str(output), "--run-live"]) == 1
    result = json.loads((output / "acceptance.json").read_text())
    assert calls == [(k, "full_agent", 0) for k in ("R1", "I2", "I3")]
    assert result["cases"]["R1"]["functional_passed"] and not result["cases"]["R1"]["feature_demonstrated"]
    assert not result["ready_to_record"] and result["manual_UI_approve_reject"] == "pending"
    assert acceptance.TASKS.read_bytes() == original_protocol


def test_scripted_decisions_cannot_be_labeled_completed_live(tmp_path, monkeypatch):
    monkeypatch.setenv("CARBONLAB_EVAL_IMAGE", "original-test-image")
    monkeypatch.setattr(acceptance, "load_env", lambda: None)
    monkeypatch.setattr(acceptance, "preflight", lambda *_: {"ready_for_live": True, "issues": [], "worker_image_id": "sha256:" + "a" * 64})
    monkeypatch.setattr(acceptance, "application_source", lambda: {})
    monkeypatch.setattr(acceptance, "prepare_memory", lambda *args: {})
    monkeypatch.setattr(acceptance, "run_one", lambda *args: {"decision_mode": "scripted"})
    output = tmp_path / "acceptance"
    assert acceptance.main(["--corpus", str(corpus(tmp_path)), "--output", str(output), "--run-live"]) == 1
    result = json.loads((output / "acceptance.json").read_text())
    assert result["cases"]["R1"] == {"status": "stopped_error", "error_type": "ValueError"}
    assert result["cases"]["I2"]["status"] == "not_run" and not result["ready_to_record"]
