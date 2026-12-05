"""One bounded Docker job at a time. No host-execution fallback exists."""

from __future__ import annotations

from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from src.contracts import limits
from src.contracts.schemas import SimulationSpec
from src.security.paths import run_directory

IMAGE_TAG = "carbonlab-worker:phase5"
REPO_ROOT = Path(__file__).resolve().parents[2]


def docker_executable() -> str:
    found = shutil.which("docker")
    candidates = [Path.home() / ".docker/bin/docker",
                  Path("/Applications/Docker.app/Contents/Resources/bin/docker")]
    if found:
        return found
    for path in candidates:
        if path.is_file():
            return str(path)
    raise RuntimeError("Docker CLI is unavailable; install/start a Docker runtime")


class DockerRunner:
    def __init__(self, runtime_root: Path | None = None, image: str = IMAGE_TAG) -> None:
        configured = Path(runtime_root) if runtime_root is not None else Path(
            os.environ.get("CARBONLAB_RUNTIME_DIR") or "runtime")
        self.runtime_root = (configured if configured.is_absolute() else REPO_ROOT / configured).resolve()
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:/@-]*", image):
            raise ValueError("Invalid trusted worker image reference")
        self.image = image

    @contextmanager
    def _single_job(self):
        self.runtime_root.mkdir(parents=True, exist_ok=True)
        lock_path = self.runtime_root / "worker.lock"
        if lock_path.is_symlink():
            raise ValueError("Worker lock cannot be a symlink")
        with lock_path.open("a+") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise RuntimeError("Another worker job is active") from None
            try:
                yield
            finally:
                fcntl.flock(lock, fcntl.LOCK_UN)

    def resolve_image(self, docker: str) -> str:
        result = subprocess.run([docker, "image", "inspect", self.image, "--format", "{{.Id}}"],
                                capture_output=True, text=True, timeout=20)
        image_id = result.stdout.strip()
        if result.returncode or not re.fullmatch(r"sha256:[a-f0-9]{64}", image_id):
            raise RuntimeError("Worker image is unavailable; build docker/Dockerfile first")
        return image_id

    def command(self, docker: str, image_id: str, run_id: str, directory: Path) -> list[str]:
        uid, gid = os.getuid(), os.getgid()
        if uid == 0:
            raise RuntimeError("Start the host app as a regular user, not root")
        return [docker, "run", "--rm", "--name", f"carbonlab-{run_id}",
                "--network", "none", "--cpus", str(limits.MAX_CPUS),
                "--memory", f"{limits.MAX_MEMORY_GB}g", "--memory-swap", f"{limits.MAX_MEMORY_GB}g",
                "--pids-limit", "64", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                "--read-only", "--tmpfs", "/tmp:rw,nosuid,nodev,size=128m",
                "--user", f"{uid}:{gid}", "--mount", f"type=bind,src={directory},dst=/job",
                "--workdir", "/job", image_id]

    def run(self, spec: SimulationSpec, run_id: str, *, reuse=None) -> Path:
        with self._single_job():
            directory = run_directory(self.runtime_root, run_id)
            directory.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            directory.mkdir(mode=0o700, exist_ok=False)
            (directory / "spec.json").write_text(spec.model_dump_json(indent=2) + "\n")
            if bool(spec.input_structure_run_id) != (reuse is not None):
                raise ValueError("A requested saved structure requires a checked input bundle")
            if reuse is not None:
                reuse.write(directory)
            docker = docker_executable()
            image_id = self.resolve_image(docker)
            command = self.command(docker, image_id, run_id, directory)
            record = {"image_id": image_id, "image_tag": self.image, "command": command,
                      "wall_limit_seconds": limits.MAX_WALL_SECONDS}
            (directory / "execution.json").write_text(json.dumps(record, indent=2) + "\n")
            started = time.perf_counter()
            try:
                result = subprocess.run(command, capture_output=True, text=True,
                                        timeout=limits.MAX_WALL_SECONDS)
            except subprocess.TimeoutExpired:
                subprocess.run([docker, "rm", "--force", f"carbonlab-{run_id}"],
                               capture_output=True, timeout=15)
                record.update(timed_out=True, wall_seconds=time.perf_counter() - started)
                (directory / "execution.json").write_text(json.dumps(record, indent=2) + "\n")
                raise RuntimeError("Worker exceeded the wall-time limit and was removed") from None
            (directory / "stdout.log").write_text(result.stdout)
            (directory / "stderr.log").write_text(result.stderr)
            record.update(exit_code=result.returncode, timed_out=False,
                          wall_seconds=time.perf_counter() - started)
            (directory / "execution.json").write_text(json.dumps(record, indent=2) + "\n")
            if result.returncode:
                raise RuntimeError(f"Worker exited with code {result.returncode}; inspect {directory / 'stderr.log'}")
            return directory
