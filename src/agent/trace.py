"""One JSON line per agent step under runtime/traces/ (owner: Tian).

Each line: timestamp, session/study ids, step name, step data, cumulative LLM tokens, and
whether the tools were FAKE. Used by the evaluation (tokens/session, decisions) and for
attack traces. Never write keys or .env values here.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional


def default_trace_dir() -> Path:
    return Path(os.environ.get("CARBONLAB_RUNTIME_DIR", "runtime")) / "traces"


class Tracer:
    def __init__(
        self,
        session_id: str,
        study_id: str,
        *,
        fake_tools: bool,
        tokens: Optional[Callable[[], dict]] = None,
        trace_dir: Optional[Path] = None,
    ) -> None:
        self.session_id = session_id
        self.study_id = study_id
        self.fake_tools = fake_tools
        self._tokens = tokens or (lambda: {})
        d = Path(trace_dir) if trace_dir is not None else default_trace_dir()
        d.mkdir(parents=True, exist_ok=True)
        prefix = "FAKE-" if fake_tools else ""
        self.path = d / f"{prefix}{session_id}.jsonl"

    def write(self, step: str, **data: Any) -> dict:
        rec = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "session_id": self.session_id,
            "study_id": self.study_id,
            "step": step,
            "fake_tools": self.fake_tools,
            "data": data,
            "tokens": self._tokens(),
        }
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, default=str) + "\n")
        return rec

    def read(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line]
