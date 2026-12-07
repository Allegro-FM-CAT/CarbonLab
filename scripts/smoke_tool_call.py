"""Smoke test: ONE real LLM tool call with the provider in .env, then print tokens used.

    python scripts/smoke_tool_call.py

The model is offered the `search_evidence` tool and asked a question that needs paper
evidence. The script checks that the model chose the tool with valid typed arguments.
It does NOT execute the tool (no paper search, no fake data); it only proves that the
provider, tool binding, strict argument parsing and token counting work end to end.
Exit code 0 = a valid tool call was made.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from langchain_core.messages import HumanMessage, SystemMessage  # noqa: E402

from src.agent.llm import LLMSession  # noqa: E402
from src.agent.tool_calls import ToolCallRejected, parse_tool_call, tool_schema  # noqa: E402

SYSTEM = (
    "You are the planning assistant of CarbonLab, a graphene simulation research agent. "
    "You can only act through the provided tools. Before answering a scientific question, "
    "gather cited evidence from the reference papers with search_evidence."
)
QUESTION = (
    "Which thickness convention do papers use when they report graphene's Young's modulus "
    "in TPa, and what 2D modulus in N/m does that correspond to?"
)


def main() -> int:
    session = LLMSession()
    print(f"provider model: {session.model_name}")
    t0 = time.perf_counter()
    msg = session.invoke(
        [SystemMessage(SYSTEM), HumanMessage(QUESTION)],
        tools=[tool_schema("search_evidence")],
    )
    latency = time.perf_counter() - t0

    print(f"latency_s: {latency:.2f}")
    print(f"tokens: {json.dumps(session.tokens.as_dict())}")
    if not msg.tool_calls:
        print("FAIL: the model answered in text instead of calling a tool:")
        print((msg.content or "")[:500])
        return 1
    for call in msg.tool_calls:
        try:
            name, args = parse_tool_call(call)
        except ToolCallRejected as e:
            print(f"FAIL: rejected tool call: {e}")
            return 1
        print(f"tool_call: {name} {args.model_dump_json()}")
    print("OK: one real tool call with validated arguments")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
