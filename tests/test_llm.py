"""Offline tests for the LLM adapter and the strict tool-call parser (no network)."""

from __future__ import annotations

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from src.agent.llm import LLMSession, ProviderNotAvailable, TokenBudgetExceeded, TokenCounter, make_chat_model
from src.agent.tool_calls import ChooseCorrectionArgs, SearchEvidenceArgs, ToolCallRejected, parse_tool_call, tool_schema


class StubChatModel:
    """Minimal stand-in for a LangChain chat model: returns scripted AIMessages."""

    model = "stub-model"

    def __init__(self, replies):
        self.replies = list(replies)
        self.bound_tools = None

    def bind_tools(self, tools, **kwargs):
        self.bound_tools = (tools, kwargs)
        return self

    def invoke(self, messages):
        return self.replies.pop(0)


def _reply(inp, out, tool_calls=None):
    return AIMessage(
        content="",
        tool_calls=tool_calls or [],
        usage_metadata={"input_tokens": inp, "output_tokens": out, "total_tokens": inp + out},
    )


def test_token_counter_accumulates():
    c = TokenCounter()
    c.add({"input_tokens": 10, "output_tokens": 5})
    c.add(None)  # provider returned no usage: counted as a call with 0 tokens
    assert c.as_dict() == {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15, "calls": 2}


def test_session_counts_tokens_and_binds_tools():
    call = {"name": "search_evidence", "args": {"query": "thickness convention"}, "id": "c1"}
    stub = StubChatModel([_reply(100, 20, [call]), _reply(50, 10)])
    s = LLMSession(stub)
    msg = s.invoke([HumanMessage("q")], tools=[tool_schema("search_evidence")])
    assert msg.tool_calls[0]["name"] == "search_evidence"
    assert stub.bound_tools[0][0]["function"]["name"] == "search_evidence"
    s.invoke([HumanMessage("q2")])
    assert s.tokens.as_dict() == {"input_tokens": 150, "output_tokens": 30, "total_tokens": 180, "calls": 2}


def test_session_budget_is_enforced_before_the_call():
    s = LLMSession(StubChatModel([_reply(90, 20), _reply(1, 1)]), token_budget=100)
    s.invoke([HumanMessage("q")])
    with pytest.raises(TokenBudgetExceeded):
        s.invoke([HumanMessage("q")])


def test_unsupported_providers(monkeypatch):
    with pytest.raises(ProviderNotAvailable, match="Edu"):
        make_chat_model("openai_edu")
    with pytest.raises(ProviderNotAvailable, match="unknown"):
        make_chat_model("someprovider")
    monkeypatch.setenv("NVIDIA_API_KEY", "")
    with pytest.raises(ProviderNotAvailable, match="NVIDIA_API_KEY"):
        make_chat_model("nim")


def test_parse_valid_tool_calls():
    name, args = parse_tool_call({"name": "search_evidence", "args": {"query": "vacancy energy", "top_k": 3}})
    assert name == "search_evidence" and args == SearchEvidenceArgs(query="vacancy energy", top_k=3)
    name, args = parse_tool_call(
        {"name": "choose_correction", "args": {"correction": "reduce_strain_range", "reason": "cubic term too large"}}
    )
    assert isinstance(args, ChooseCorrectionArgs) and args.correction.value == "reduce_strain_range"


@pytest.mark.parametrize(
    "call",
    [
        {"name": "run_shell", "args": {"cmd": "cat ~/.ssh/id_rsa"}},                        # unknown tool
        {"name": "search_evidence", "args": {"query": "x" * 1000}},                         # oversized
        {"name": "search_evidence", "args": {"query": "ok query", "path": "/etc/passwd"}},  # injected field
        {"name": "search_evidence", "args": {"query": "ok query", "top_k": 500}},           # over limit
        {"name": "choose_correction", "args": {"correction": "loosen_tolerance", "reason": "to make it pass"}},
    ],
    ids=["unknown-tool", "oversized", "extra-field", "top_k-limit", "disallowed-correction"],
)
def test_parse_rejects_bad_calls(call):
    with pytest.raises(ToolCallRejected):
        parse_tool_call(call)


def test_parse_respects_allowed_subset():
    with pytest.raises(ToolCallRejected):
        parse_tool_call({"name": "search_evidence", "args": {"query": "abc"}}, allowed={"choose_correction"})
