"""Prepare the separate combined MD app; the frozen core evaluation uses its own image."""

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
    command = [sys.executable, str(root / "integration/prepare_phase6.py"), "--destination", str(destination)]
    if args.agent_ref:
        command.extend(["--agent-ref", args.agent_ref])
    subprocess.run(command, check=True)
    subprocess.run(["patch", "-p1", "-i", str(root / "integration/tian-md.patch")], cwd=destination,
                   stdin=subprocess.DEVNULL, check=True)
    shutil.copy2(root / "integration/md_bridge_tests.py", destination / "tests/test_md_bridge.py")
    print("MD copy ready. Opt in with CARBONLAB_ENABLE_MD=1 and CARBONLAB_JOB_MODE=docker.")


if __name__ == "__main__":
    main()
