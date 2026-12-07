"""Reuse must fail before execution for stale records, tampered files and wrong systems."""

import hashlib
import json
from types import SimpleNamespace

import numpy as np
import pytest

from test_defects import fixture_run, spec
from src.contracts.schemas import CheckResult, PlanRevision, ValidationObservation
from src.science.reuse import load_reuse, prepare_reuse
from src.science.validation import validate_graphene
from src.worker.job_tools import PhysicsJobTools


def setup_reuse(tmp_path):
    old = spec()
    directory, store = fixture_run(tmp_path, old)
    # Production validation saves these as passed (the shared fixture leaves them unchecked).
    for artifact in store.list_artifacts(directory.name):
        store.save_artifact(artifact.model_copy(update={
            "check_status": "unchecked" if artifact.path == "initial.npz" else "passed"}))
    new = old.model_copy(update={"plan_id": "new-p", "spec_id": "new-s",
                                 "input_structure_run_id": directory.name})
    store.save_plan(PlanRevision(study_id="new-study", plan_id="new-p", question="Reuse geometry",
                                specs=[new], estimated_jobs=1, estimated_minutes=1, status="approved"))
    return directory, store, new


def test_reuse_captures_exact_geometry_and_historical_supersession_is_allowed(tmp_path):
    directory, store, new = setup_reuse(tmp_path)
    store.save_plan(store.get_plan("p").model_copy(update={"status": "superseded"}))
    bundle = prepare_reuse(new, store, tmp_path)
    target = tmp_path / "staged"; target.mkdir()
    bundle.write(target)
    atoms, manifest = load_reuse(new, target)
    with np.load(directory / "final.npz") as data:
        assert np.array_equal(atoms.positions, data["positions_A"])
        assert np.array_equal(atoms.cell.array, data["cell_A"])
    assert manifest.source_run_id == directory.name
    # The copy does not rely on a later read of the original path.
    (directory / "final.npz").unlink()
    assert load_reuse(new, target)[0] == atoms


@pytest.mark.parametrize("changed", [
    {"defect": "single_vacancy"}, {"cell_shape": "rectangular"}, {"supercell": (6, 6)},
    {"rules_version": "future"}, {"relax": {"max_iterations": 500, "force_tolerance_eV_per_A": .01,
                                            "relax_cell": True}},
])
def test_different_system_or_boundary_is_rejected_before_runner(tmp_path, changed):
    _, store, new = setup_reuse(tmp_path)
    new = type(new).model_validate({**new.model_dump(mode="json"), **changed})
    store.save_plan(store.get_plan("new-p").model_copy(update={"specs": [new]}))
    calls = []
    tools = PhysicsJobTools(store, SimpleNamespace(runtime_root=tmp_path, run=lambda *a, **k: calls.append(a)))
    with pytest.raises(ValueError):
        tools.submit_job(new)
    assert calls == [] and len(store.jobs) == 1


@pytest.mark.parametrize("damage", ["failed_job", "failed_validation", "missing_validation", "hash", "missing", "symlink", "unchecked", "wrong_potential"])
def test_stale_or_tampered_source_is_refused(tmp_path, damage):
    directory, store, new = setup_reuse(tmp_path)
    rid = directory.name
    if damage == "failed_job":
        store.save_job(store.get_job(rid).model_copy(update={"status": "failed"}))
    elif damage == "failed_validation":
        store.save_validation(ValidationObservation(run_id=rid, checks=[CheckResult(
            name="not checked", passed=False, failure_class="model_limitation")]))
    elif damage == "missing_validation":
        store.validations.clear()
    elif damage == "hash":
        with (directory / "final.npz").open("ab") as handle: handle.write(b"changed")
    elif damage == "missing":
        (directory / "final.npz").unlink()
    elif damage == "symlink":
        path = directory / "final.npz"; path.rename(directory / "other.npz"); path.symlink_to("other.npz")
    elif damage == "unchecked":
        a = next(a for a in store.list_artifacts(rid) if a.path == "final.npz")
        store.save_artifact(a.model_copy(update={"check_status": "unchecked"}))
    elif damage == "wrong_potential":
        p = directory / "result.json"; d = json.loads(p.read_text()); d["potential_sha256"] = "b" * 64
        p.write_text(json.dumps(d))
        a = next(a for a in store.list_artifacts(rid) if a.path == "result.json")
        store.save_artifact(a.model_copy(update={"sha256": hashlib.sha256(p.read_bytes()).hexdigest()}))
    with pytest.raises(ValueError):
        prepare_reuse(new, store, tmp_path)


def test_worker_refuses_changed_bundle_and_unrequested_source(tmp_path):
    directory, store, new = setup_reuse(tmp_path)
    bundle = prepare_reuse(new, store, tmp_path)
    target = tmp_path / "staged"; target.mkdir(); bundle.write(target)
    with pytest.raises(ValueError, match="approved source"):
        load_reuse(new.model_copy(update={"input_structure_run_id": "run-0000000000000000"}), target)
    with (target / "reuse_input.npz").open("ab") as handle: handle.write(b"tamper")
    with pytest.raises(ValueError, match="hash"):
        load_reuse(new, target)


def test_geometry_preview_is_not_a_reusable_checked_job(tmp_path):
    from src.memory.store import InMemoryStore
    store = InMemoryStore()
    tools = PhysicsJobTools(store, SimpleNamespace(runtime_root=tmp_path))
    artifact = tools.build_candidate("primitive", (4, 4), "single_vacancy", None, 42)
    assert artifact.kind == "structure" and artifact.check_status == "unchecked"
    assert store.get_job(artifact.run_id) is None
    with pytest.raises(ValueError):
        tools.build_candidate("primitive", (10, 10), "none", None, 42)


def test_validation_rejects_request_for_reuse_when_no_bundle_was_staged(tmp_path):
    directory, store, new = setup_reuse(tmp_path)
    meta = json.loads((directory / "result.json").read_text())
    meta["spec"] = new.model_dump(mode="json")
    (directory / "result.json").write_text(json.dumps(meta))
    assert not validate_graphene(directory.name, new, directory).passed


def test_artifact_download_refuses_edited_or_unregistered_files(tmp_path):
    directory, store, new = setup_reuse(tmp_path)
    tools = PhysicsJobTools(store, SimpleNamespace(runtime_root=tmp_path))
    artifact = next(a for a in store.list_artifacts(directory.name) if a.path == "final.npz")
    assert tools.read_artifact(artifact) == (directory / "final.npz").read_bytes()
    with pytest.raises(ValueError, match="saved checked"):
        tools.read_artifact(artifact.model_copy(update={"path": "../outside"}))
    (directory / "final.npz").write_bytes(b"edited")
    with pytest.raises(ValueError, match="changed"):
        tools.read_artifact(artifact)
