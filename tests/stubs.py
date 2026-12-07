"""Offline stand-ins shared by tests (no network)."""

from __future__ import annotations

from langchain_core.messages import AIMessage


class StubChatModel:
    """Minimal stand-in for a LangChain chat model: returns scripted AIMessages in order."""

    model = "stub-model"

    def __init__(self, replies):
        self.replies = list(replies)
        self.bound_tools = None
        self.prompts = []
        self.unscripted = 0

    def bind_tools(self, tools, **kwargs):
        self.bound_tools = (tools, kwargs)
        return self

    def invoke(self, messages):
        self.prompts.append(messages)
        if not self.replies:
            # Out of script: answer in text (no tool call), which the decider records as a rejection.
            # Lets older tests ignore steps added later (e.g. the final report); count with .calls.
            self.unscripted += 1
            return AIMessage(content="(stub: no scripted reply)")
        return self.replies.pop(0)


def reply(inp: int = 100, out: int = 20, tool_calls=None, content: str = "") -> AIMessage:
    return AIMessage(
        content=content,
        tool_calls=tool_calls or [],
        usage_metadata={"input_tokens": inp, "output_tokens": out, "total_tokens": inp + out},
    )


def call(name: str, **args) -> dict:
    return {"name": name, "args": args, "id": f"call-{name}"}


# Moved to evals/attacks/pdfgen.py so attack scripts can use it too; re-exported for tests.
from evals.attacks.pdfgen import make_pdf  # noqa: E402,F401
