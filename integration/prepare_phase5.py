"""Make an isolated combined test copy; neither feature branch nor main is merged.

Run from Li's checkout: python integration/prepare_phase5.py
Then install that copy's requirements.txt and requirements-physics.txt in a test venv.
"""

import argparse
from datetime import datetime
import io
from pathlib import Path
import shutil
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[1]
AGENT_REF = "8b00db7"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path)
    args = parser.parse_args()
    destination = args.destination or ROOT / "runtime/integration" / datetime.now().strftime("phase5-%Y%m%d-%H%M%S")
    destination = destination.resolve()
    if destination.exists():
        raise ValueError("Choose a new destination; an existing test copy is never overwritten")
    destination.mkdir(parents=True)
    archive = subprocess.run(["git", "archive", AGENT_REF], cwd=ROOT, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as handle:
        handle.extractall(destination, filter="data")
    for name in ["schemas.py", "limits.py"]:
        if (ROOT / "src/contracts" / name).read_bytes() != (destination / "src/contracts" / name).read_bytes():
            raise ValueError("Shared contracts differ; review them before integration")
    for folder in ["src/science", "src/worker", "src/analysis", "src/security", "potentials", "docker", "integration"]:
        shutil.copytree(ROOT / folder, destination / folder, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(ROOT / "requirements-physics.txt", destination / "requirements-physics.txt")
    for path in (ROOT / "tests").glob("test_*.py"):
        if not (destination / "tests" / path.name).exists():
            shutil.copy2(path, destination / "tests" / path.name)
    shutil.copy2(ROOT / "integration/phase5_bridge_tests.py", destination / "tests/test_phase5_bridge.py")
    subprocess.run(["patch", "-p1", "-i", str(ROOT / "integration/tian-phase5.patch")],
                   cwd=destination, check=True, stdin=subprocess.DEVNULL)
    print(f"Combined copy: {destination}")
    print(f"Tian base: {AGENT_REF}; Li source: {ROOT}")
    print("Set CARBONLAB_RUNTIME_DIR to Li's original runtime for the Colima runs mount.")
    print("Live UI: CARBONLAB_JOB_MODE=docker, configured LLM provider, and a prepared paper index.")


if __name__ == "__main__":
    main()
