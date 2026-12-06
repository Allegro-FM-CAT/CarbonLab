"""Container-only entry point: fixed /job/spec.json -> structured numerical output."""

from __future__ import annotations

from importlib.metadata import version
import json
import os
from pathlib import Path
import sys
import time

from src.contracts.schemas import CalcType, SimulationSpec
from src.science.relax import run_graphene
from src.science.strain import run_strain_series
from src.science.md import run_md
from src.worker.results import IsolationEvidence, WorkerResult


def isolation_evidence() -> IsolationEvidence:
    status = {}
    for line in Path("/proc/self/status").read_text().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            status[key] = value.strip()
    mount = next(line.split() for line in Path("/proc/mounts").read_text().splitlines()
                 if line.split()[1] == "/")
    memory = Path("/sys/fs/cgroup/memory.max")
    cpu = Path("/sys/fs/cgroup/cpu.max")
    memory_text = memory.read_text().strip() if memory.exists() else "max"
    cpu_parts = cpu.read_text().split() if cpu.exists() else ["max", "100000"]
    return IsolationEvidence(
        uid=os.getuid(), gid=os.getgid(), root_read_only="ro" in mount[3].split(","),
        network_interfaces=sorted(p.name for p in Path("/sys/class/net").iterdir()),
        no_new_privileges=status.get("NoNewPrivs") == "1",
        effective_capabilities=status.get("CapEff", "unknown"),
        memory_limit_bytes=int(memory_text) if memory_text.isdigit() else None,
        cpu_quota_us=int(cpu_parts[0]) if cpu_parts[0].isdigit() else None,
        cpu_period_us=int(cpu_parts[1]),
    )


def main() -> int:
    directory = Path("/job")
    started = time.perf_counter()
    try:
        isolation = isolation_evidence()
        if not isolation.is_restricted():
            raise RuntimeError("Worker isolation requirements are not active; calculation refused")
        spec_path = directory / "spec.json"
        if spec_path.is_symlink() or spec_path.stat().st_size > 65536:
            raise ValueError("Invalid worker request file")
        spec = SimulationSpec.model_validate_json(spec_path.read_text())
        if spec.calc_type == CalcType.md:
            details = run_md(spec, directory)
        elif spec.calc_type == CalcType.strain_energy:
            details = run_strain_series(spec, directory)
        else:
            details = run_graphene(spec, directory)
        result = WorkerResult(spec=spec, isolation=isolation, **details,
                              versions={n: version(n) for n in ["ase", "numpy", "scipy", "pydantic"]},
                              wall_seconds=time.perf_counter() - started)
        (directory / "result.json").write_text(result.model_dump_json(indent=2) + "\n")
        return 0
    except Exception as error:
        # This error is data. Numerical success is never inferred from logs/error text.
        (directory / "worker_error.json").write_text(json.dumps({"error_type": type(error).__name__,
                                                                  "message": str(error)}) + "\n")
        print(f"Worker failed: {type(error).__name__}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
