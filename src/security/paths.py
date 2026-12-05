"""Host paths used by the worker adapter; model text never chooses a mount."""

from pathlib import Path
import re

RUN_ID = re.compile(r"run-[0-9a-f]{16}\Z")


def run_directory(runtime_root: Path, run_id: str) -> Path:
    if not RUN_ID.fullmatch(run_id):
        raise ValueError("Invalid worker run ID")
    root = runtime_root.resolve() / "runs"
    if root.is_symlink():
        raise ValueError("Run root cannot be a symlink")
    path = root / run_id
    if path.is_symlink() or path.resolve().parent != root.resolve():
        raise ValueError("Run directory escapes its runtime root")
    return path


def output_file(directory: Path, name: str, *, required: bool = True) -> Path:
    relative = Path(name)
    if relative.is_absolute() or any(p in {"..", "."} for p in relative.parts):
        raise ValueError("Output path must be relative to its run")
    path = directory / relative
    for part in [path, *list(path.parents)[:len(relative.parts) - 1]]:
        if part.is_symlink():
            raise ValueError("Worker outputs cannot be symlinks")
    if not path.resolve().is_relative_to(directory.resolve()):
        raise ValueError("Output path escapes its run")
    if required and not path.is_file():
        raise ValueError(f"Required worker output is missing: {name}")
    return path
