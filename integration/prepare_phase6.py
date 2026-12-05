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
    args = parser.parse_args()
    destination = args.destination.resolve()
    subprocess.run([sys.executable, str(root / "integration/prepare_phase5.py"),
                    "--destination", str(destination)], check=True)
    shutil.copy2(root / "integration/phase6_bridge_tests.py", destination / "tests/test_phase6_bridge.py")
    print(f"Phase 6 test copy: {destination}")


if __name__ == "__main__":
    main()
