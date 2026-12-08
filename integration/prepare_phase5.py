"""Make an isolated combined test copy; neither feature branch nor main is merged.

Run from the numerical-tools checkout: python integration/prepare_phase5.py
Then install that copy's requirements.txt and requirements-physics.txt in a test venv.
"""

import argparse
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[1]
AGENT_REF = "8b00db7"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path)
    parser.add_argument("--agent-ref", default=AGENT_REF,
                        help="Agent commit/ref; default keeps the historical Phase 5 snapshot")
    args = parser.parse_args()
    destination = args.destination or ROOT / "runtime/integration" / datetime.now().strftime("phase5-%Y%m%d-%H%M%S")
    destination = destination.resolve()
    if destination.exists():
        raise ValueError("Choose a new destination; an existing test copy is never overwritten")
    destination.mkdir(parents=True)
    agent_commit = subprocess.run(["git", "rev-parse", "--verify", f"{args.agent_ref}^{{commit}}"],
                                  cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()
    archive = subprocess.run(["git", "archive", agent_commit], cwd=ROOT, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as handle:
        handle.extractall(destination, filter="data")
    for name in ["src/contracts/schemas.py", "src/contracts/limits.py", "src/memory/store.py"]:
        if (ROOT / name).read_bytes() != (destination / name).read_bytes():
            raise ValueError(f"Shared interface {name} differs; review it before integration")
    for folder in ["src/science", "src/worker", "src/analysis", "src/security", "potentials", "docker", "integration"]:
        shutil.copytree(ROOT / folder, destination / folder, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(ROOT / "requirements-physics.txt", destination / "requirements-physics.txt")
    for path in (ROOT / "tests").glob("test_*.py"):
        if not (destination / "tests" / path.name).exists():
            shutil.copy2(path, destination / "tests" / path.name)
    shutil.copy2(ROOT / "integration/phase5_bridge_tests.py", destination / "tests/test_phase5_bridge.py")
    adopted = "def analyze(state: AgentState)" in (destination / "src/agent/graph.py").read_text()
    if not adopted:
        subprocess.run(["patch", "-p1", "-i", str(ROOT / "integration/tian-phase5.patch")],
                       cwd=destination, check=True, stdin=subprocess.DEVNULL)
    physics_commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
                                    capture_output=True, text=True).stdout.strip()
    provenance = dict(agent_commit=agent_commit, physics_commit=physics_commit,
                      physics_source="Working-tree overlay, including any uncommitted edits",
                      phase5_patch_already_adopted=adopted,
                      validation_sha256=hashlib.sha256((ROOT / "src/science/validation.py").read_bytes()).hexdigest())
    (destination / "COMBINED_FROM.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(f"Combined copy: {destination}")
    print(f"Agent base: {agent_commit}; numerical source: {ROOT}")
    print(f"Phase 5 patch already adopted: {adopted}")
    print("Set CARBONLAB_RUNTIME_DIR to the original numerical runtime for the Colima runs mount.")
    print("Live UI: CARBONLAB_JOB_MODE=docker, configured LLM provider, and a prepared paper index.")


if __name__ == "__main__":
    main()
