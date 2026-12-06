"""Create a separate combined Phase 6 checkout with the reviewed Phase 5 adapter."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--agent-ref", help="Explicit agent ref for current-branch review")
    args = parser.parse_args()
    destination = args.destination.resolve()
    command = [sys.executable, str(root / "integration/prepare_phase5.py"), "--destination", str(destination)]
    if args.agent_ref:
        command.extend(["--agent-ref", args.agent_ref])
    subprocess.run(command, check=True)
    shutil.copy2(root / "integration/phase6_bridge_tests.py", destination / "tests/test_phase6_bridge.py")
    shutil.copy2(root / "integration/iteration_bridge_tests.py", destination / "tests/test_iteration_bridge.py")
    evidence = destination / "evals/worker/phase5_integration.json"
    evidence.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root / "evals/worker/phase5_integration.json", evidence)
    print(f"Phase 6 test copy: {destination}")


if __name__ == "__main__":
    main()
