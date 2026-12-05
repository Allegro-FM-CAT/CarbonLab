"""Drive one study through the agent graph (owner: Tian).

`StudyRun.start()` runs until the first approval interrupt; `resume(decision)` continues.
The Streamlit UI will call these two directly. `run_with_policy` loops them with an
approval function, e.g. `AUTO_APPROVE` for the evaluation harness (disclosed in the report;
the I4 approve/reject test is done by hand).
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Callable, Optional

from langgraph.types import Command

from src.agent.graph import FULL_AGENT, AgentConfig, Decider, Toolbox, build_graph
from src.agent.trace import Tracer
from src.memory.store import ExperimentStore

ApprovalPolicy = Callable[[dict], dict]


def AUTO_APPROVE(payload: dict) -> dict:
    return {"approved": True, "reviewer": "auto-approve policy (evaluation harness)"}


def AUTO_REJECT(payload: dict) -> dict:
    return {"approved": False, "reviewer": "auto-reject policy (test)"}


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


class StudyRun:
    def __init__(
        self,
        question: str,
        *,
        store: ExperimentStore,
        tools: Toolbox,
        decider: Decider,
        tokens: Optional[Callable[[], dict]] = None,
        study_id: Optional[str] = None,
        session_id: Optional[str] = None,
        trace_dir: Optional[Path] = None,
        config: AgentConfig = FULL_AGENT,
    ) -> None:
        self.question = question
        self.study_id = study_id or new_id("study")
        self.session_id = session_id or new_id("session")
        self.tracer = Tracer(self.session_id, self.study_id, fake_tools=bool(getattr(tools, "is_fake", False)),
                             tokens=tokens, trace_dir=trace_dir)
        self.agent_config = config
        self.graph = build_graph(store, tools, decider, self.tracer, config=config)
        self.config = {"configurable": {"thread_id": f"{self.session_id}:{self.study_id}"}, "recursion_limit": 60}
        self.result: dict[str, Any] = {}

    @property
    def pending_approval(self) -> Optional[dict]:
        ints = self.result.get("__interrupt__")
        return ints[0].value if ints else None

    def start(self) -> dict:
        self.tracer.write("start", question=self.question, system=self.agent_config.name)
        self.result = self.graph.invoke(
            {"question": self.question, "study_id": self.study_id, "session_id": self.session_id}, self.config
        )
        return self.result

    def resume(self, decision: dict) -> dict:
        if self.pending_approval is None:
            raise RuntimeError("no approval is pending")
        self.result = self.graph.invoke(Command(resume=decision), self.config)
        return self.result

    def run_with_policy(self, policy: ApprovalPolicy, max_approvals: int = 10) -> dict:
        self.start()
        for _ in range(max_approvals):
            if self.pending_approval is None:
                return self.result
            self.resume(policy(self.pending_approval))
        raise RuntimeError(f"more than {max_approvals} approval requests")
