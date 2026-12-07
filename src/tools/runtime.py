"""Where runtime data lives (database, paper index, traces). Owner: shared.

`CARBONLAB_RUNTIME_DIR` (default "runtime") is resolved against the repository root when it is
relative, so the app finds the same files whatever folder it is started from. (Found when the
Streamlit server started from the parent folder saw an empty paper index.)
"""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def runtime_dir() -> Path:
    p = Path(os.environ.get("CARBONLAB_RUNTIME_DIR") or "runtime")
    return p if p.is_absolute() else REPO_ROOT / p
