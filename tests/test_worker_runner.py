"""Worker lifecycle guard tests; no Docker daemon is used by these tests."""

import subprocess
from types import SimpleNamespace

import pytest

from src.contracts.schemas import SimulationSpec
from src.worker.runner import DockerRunner


def energy_spec():
    return SimulationSpec(spec_id="s", plan_id="p", calc_type="energy",
                          potential_id="tersoff_c", supercell=(4, 4))


def test_timeout_removes_container_and_records_failed_execution(tmp_path, monkeypatch):
    import src.worker.runner as module

    calls = []
    monkeypatch.setattr(module, "docker_executable", lambda: "docker")
    monkeypatch.setattr(DockerRunner, "resolve_image", lambda *args: "sha256:" + "a" * 64)

    def execute(command, **kwargs):
        calls.append(command)
        if command[1] == "run":
            assert kwargs["timeout"] == 300
            raise subprocess.TimeoutExpired(command, 300)
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(module.subprocess, "run", execute)
    runner = DockerRunner(tmp_path)
    with pytest.raises(RuntimeError, match="wall-time"):
        runner.run(energy_spec(), "run-0123456789abcdef")
    assert calls[-1] == ["docker", "rm", "--force", "carbonlab-run-0123456789abcdef"]
    import json
    record = json.loads((tmp_path / "runs/run-0123456789abcdef/execution.json").read_text())
    assert record["timed_out"]


def test_one_active_run_is_enforced_across_runner_instances(tmp_path):
    first, second = DockerRunner(tmp_path), DockerRunner(tmp_path)
    with first._single_job():
        with pytest.raises(RuntimeError, match="Another worker job"):
            with second._single_job():
                pytest.fail("A second job acquired the active worker lock")


def test_mutable_tag_is_resolved_to_an_immutable_image_id(tmp_path, monkeypatch):
    import src.worker.runner as module

    monkeypatch.setattr(module.subprocess, "run", lambda *a, **k: SimpleNamespace(
        returncode=0, stdout="sha256:" + "b" * 64 + "\n", stderr=""))
    assert DockerRunner(tmp_path).resolve_image("docker") == "sha256:" + "b" * 64
    monkeypatch.setattr(module.subprocess, "run", lambda *a, **k: SimpleNamespace(
        returncode=0, stdout="not an image ID", stderr=""))
    with pytest.raises(RuntimeError, match="unavailable"):
        DockerRunner(tmp_path).resolve_image("docker")


def test_runtime_directory_follows_controller_convention(tmp_path, monkeypatch):
    from src.worker.runner import REPO_ROOT

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CARBONLAB_RUNTIME_DIR", "runtime/real")
    assert DockerRunner().runtime_root == REPO_ROOT / "runtime/real"
    monkeypatch.setenv("CARBONLAB_RUNTIME_DIR", str(tmp_path / "outputs"))
    assert DockerRunner().runtime_root == tmp_path / "outputs"
