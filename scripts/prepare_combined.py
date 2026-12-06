"""Make a combined test copy: our agent branch (with Li's Phase 5 patch already adopted) + Li's science code.

    python scripts/prepare_combined.py --physics ../carbonlab-physics --destination ../carbonlab-combined [--agent-ref HEAD]

Same steps as Li's integration/prepare_phase5.py + prepare_phase6.py, except that the agent side is taken at
--agent-ref (default HEAD) and the Phase 5 patch is NOT re-applied: since 8830744 it is part of our branch
(checked below). Neither branch nor main is changed; an existing destination is refused.
"""

from __future__ import annotations

import argparse
import io
import shutil
import subprocess
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LI_FOLDERS = ["src/science", "src/worker", "src/analysis", "src/security", "potentials", "docker", "integration"]
SHARED = ["src/contracts/schemas.py", "src/contracts/limits.py", "src/memory/store.py"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--physics", type=Path, required=True, help="checkout of feature/physics-tools")
    ap.add_argument("--destination", type=Path, required=True)
    ap.add_argument("--agent-ref", default="HEAD")
    a = ap.parse_args()
    physics, dest = a.physics.resolve(), a.destination.resolve()
    if dest.exists():
        raise SystemExit("Choose a new destination; an existing test copy is never overwritten")
    ref = subprocess.run(["git", "rev-parse", "--short", a.agent_ref], cwd=ROOT, check=True,
                         capture_output=True, text=True).stdout.strip()
    li_ref = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=physics, check=True,
                            capture_output=True, text=True).stdout.strip()
    dest.mkdir(parents=True)
    archive = subprocess.run(["git", "archive", ref], cwd=ROOT, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as handle:
        handle.extractall(dest, filter="data")

    for rel in SHARED:
        if (physics / rel).read_bytes() != (dest / rel).read_bytes():
            raise SystemExit(f"{rel} differs between the branches; sync it before combining")
    if "def analyze(state: AgentState)" not in (dest / "src/agent/graph.py").read_text():
        raise SystemExit("Li's Phase 5 patch is not in this agent ref; use Li's integration/prepare_phase6.py instead")

    for folder in LI_FOLDERS:
        shutil.copytree(physics / folder, dest / folder, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(physics / "requirements-physics.txt", dest / "requirements-physics.txt")
    for path in (physics / "tests").glob("test_*.py"):
        if not (dest / "tests" / path.name).exists():
            shutil.copy2(path, dest / "tests" / path.name)
    for name, target in [("phase5_bridge_tests.py", "test_phase5_bridge.py"), ("phase6_bridge_tests.py", "test_phase6_bridge.py")]:
        if (physics / "integration" / name).exists():
            shutil.copy2(physics / "integration" / name, dest / "tests" / target)
    (dest / "COMBINED_FROM.txt").write_text(f"agent {ref} (feature/agent-workflow)\nphysics {li_ref} (feature/physics-tools)\n")
    print(f"Combined copy: {dest}\nagent {ref} + physics {li_ref}; Phase 5 patch already in the agent side")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
