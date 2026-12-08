"""Combined Phase 6 checks. Copied into tests/ by prepare_phase6.py."""

import json
from pathlib import Path

from integration.evaluate_phase6 import prepare_memory, run_one
from integration.evaluation.criteria import RunView, correction_executed, decide, reused_checked_structure, value_matches_reference
from integration.phase5_check import ScriptedModel
from src.agent.llm import LLMSession
from src.literature.corpus import Passage
from src.literature.search import PaperIndex


def view(events, final=None):
    return RunView(trace=[{"step": step, "data": data} for step, data in events], final=final or {}, approval_request=None)


def test_real_hex_run_id_is_scored_by_executed_revision_link():
    initial, revised = "run-0000000000000001", "run-0000000000000002"
    events = [
        ("plan", {"plan": {"plan_id": "p0", "specs": [{"spec_id": "s0"}]}}),
        ("tool_call", {"tool": "submit_job", "run_id": initial, "spec_id": "s0", "plan_id": "p0"}),
        ("check", {"run_id": initial, "passed": False}),
        ("correction", {"run_id": initial, "to_plan": "p1", "changed_settings": {"strain.max_strain_fraction": [.05, .01]}}),
        ("plan", {"plan": {"plan_id": "p1", "specs": [{"spec_id": "s0-r1"}]}}),
        ("tool_call", {"tool": "submit_job", "run_id": revised, "spec_id": "s0-r1", "plan_id": "p1"}),
        ("check", {"run_id": revised, "passed": True}),
    ]
    assert correction_executed(view(events))
    # A successful unrelated run cannot stand in for execution of the correction.
    events[-2][1]["spec_id"] = "some-other-calculation"
    assert not correction_executed(view(events))


def test_reuse_intent_without_checked_execution_does_not_pass():
    assert not reused_checked_structure(view([("plan", {"memory_used": {"reused_runs": {"s": "old"}}})]))


def test_science_reference_uses_pristine_spec_not_last_value():
    from integration.evaluation import criteria
    ref = json.loads(criteria.REFERENCES_FILE.read_text())["E_2D_pristine"]
    events = [("plan", {"plan": {"plan_id": "p", "specs": [
        {"spec_id": "pristine", **ref["spec_matches"]},
        {"spec_id": "vacancy", **ref["spec_matches"], "defect": "single_vacancy"}]}})]
    for sid, rid, value in [("pristine", "r1", ref["value"]), ("vacancy", "r2", 300.)]:
        events += [("tool_call", {"tool": "submit_job", "run_id": rid, "plan_id": "p", "spec_id": sid}),
                   ("check", {"run_id": rid, "passed": True, "values": {"Y_2D_N_per_m": value}})]
    assert value_matches_reference(view(events), "E_2D_pristine")
    events[2][1]["values"]["Y_2D_N_per_m"] = 300.
    assert not value_matches_reference(view(events), "E_2D_pristine")


def test_matched_systems_start_from_identical_closed_sqlite(tmp_path, monkeypatch):
    monkeypatch.setenv("CARBONLAB_RUNTIME_DIR", str(tmp_path / "runtime"))
    index = PaperIndex([Passage(passage_id="ev-test", source_id="fixture", page=1,
                               text="Graphene elasticity test passage.", file_sha256="a" * 64)])
    calc = dict(purpose="plan a bounded graphene study", calc_type="relax", cell_shape="rectangular",
                supercell_nx=3, supercell_ny=3)
    def llm():
        return LLMSession(ScriptedModel([calc], "A bounded graphene study."))
    task = dict(id="REGRESSION", stage="plan", prompt="Plan a pristine graphene relaxation.", checks=["plan_made"])
    seed = prepare_memory(task, index, tmp_path / "seed", llm_factory=llm)
    a = run_one(task, "full_agent", 0, index, tmp_path / "a", seed, llm_factory=llm)
    b = run_one(task, "one_pass_baseline", 0, index, tmp_path / "b", seed, llm_factory=llm)
    assert a["success"] and b["success"]
    assert a["starting_memory_sha256"] == b["starting_memory_sha256"] == seed["sha256"]
    assert a["store_reopened"] and b["store_reopened"]
    assert a["decision_mode"] == b["decision_mode"] == "scripted"
    assert a["jobs"] == b["jobs"] == 0


def test_first_pass_success_does_not_require_feature_activation():
    assert decide({"all_runs_passed": True, "value_matches_reference": True}) is True
    assert decide({"reference": None}) is None


def test_modified_seed_stops_before_model_or_jobs(tmp_path, monkeypatch):
    import pytest
    monkeypatch.setenv("CARBONLAB_RUNTIME_DIR", str(tmp_path / "runtime"))
    index = PaperIndex([])
    task = dict(id="seed-guard", stage="plan", prompt="Plan graphene", checks=[])
    seed = prepare_memory(task, index, tmp_path / "seed")
    with Path(seed["database"]).open("ab") as handle:
        handle.write(b"changed after sealing")
    def forbidden_model():
        raise AssertionError("Model must not be called after a seed mismatch")
    with pytest.raises(ValueError, match="Starting memory"):
        run_one(task, "full_agent", 0, index, tmp_path / "trial", seed, llm_factory=forbidden_model)


def test_real_phase5_trace_correction_regression():
    """Committed measured evidence, not a newly invented successful trial."""
    evidence = Path(__file__).resolve().parents[1] / "evals/worker/phase5_integration.json"
    if not evidence.is_file():
        # prepare_phase5 doesn't copy historical evidence; locate the original numerical checkout.
        evidence = Path(__file__).resolve().parents[4] / "evals/worker/phase5_integration.json"
    if not evidence.is_file():
        import pytest
        pytest.skip("Historical evidence is optional in a portable combined checkout")
    data = json.loads(evidence.read_text())
    study = next(s for s in data["studies"] if s["label"] == "real numerical failure and scripted correction")
    # The public extract omits plan events; reconstruct the actual stored specs/results.
    events = list(study["trace_events"])
    for run in data["runs"]:
        if run["job"]["run_id"] in study["run_ids"]:
            spec = run["result"]["spec"]
            events.append({"step": "plan", "data": {"plan": {"plan_id": spec["plan_id"], "specs": [spec]}}})
            events.append({"step": "tool_call", "data": {"tool": "submit_job", "plan_id": spec["plan_id"],
                           "spec_id": spec["spec_id"], "run_id": run["job"]["run_id"]}})
    assert correction_executed(RunView(events, {}, None))
    from integration.evaluate_phase6 import accepted_measurements, numerical_spread
    accepted = accepted_measurements(RunView(events, {}, None))
    assert len(accepted) == 1 and accepted[0]["values"]["Y_2D_N_per_m"] > 300
    assert numerical_spread([{"task": "I2", "system": "regression", "accepted_values": accepted}])[0]["n"] == 1
