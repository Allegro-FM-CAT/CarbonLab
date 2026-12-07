"""Offline tests for the LLM adapter and the strict tool-call parser (no network)."""

from __future__ import annotations

import pytest
from langchain_core.messages import HumanMessage

from src.agent.llm import LLMSession, ProviderNotAvailable, TokenBudgetExceeded, TokenCounter, make_chat_model
from src.agent.tool_calls import ChooseCorrectionArgs, SearchEvidenceArgs, ToolCallRejected, parse_tool_call, tool_schema
from tests.stubs import StubChatModel
from tests.stubs import reply as _reply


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


def test_json_string_list_is_decoded_then_validated():
    # Seen from nemotron: calculations sent as a JSON string instead of a list.
    import json as _json
    calcs = [{"purpose": "relax", "calc_type": "relax", "cell_shape": "primitive", "supercell_nx": 4, "supercell_ny": 4}]
    _, args = parse_tool_call({"name": "propose_plan", "args": {"calculations": _json.dumps(calcs), "rationale": "x" * 20}})
    assert args.calculations[0].calc_type == "relax"
    with pytest.raises(ToolCallRejected):  # decoding does not bypass validation
        parse_tool_call({"name": "propose_plan", "args": {"calculations": '[{"lammps_input": "rm -rf /"}]',
                                                          "rationale": "x" * 20}})


class _Flaky(StubChatModel):
    def __init__(self, failures, replies):
        super().__init__(replies)
        self.failures = list(failures)

    def invoke(self, messages):
        if self.failures:
            raise self.failures.pop(0)
        return super().invoke(messages)


def test_timeouts_are_retried_then_succeed():
    class ReadTimeout(Exception):
        pass

    s = LLMSession(_Flaky([ReadTimeout("HTTPSConnectionPool: Read timed out. (read timeout=60)")], [_reply(10, 5)]))
    s.retry_backoff_s = 0
    s.invoke([HumanMessage("q")])
    assert s.transient_retries == 1 and s.tokens.calls == 1


def test_non_transient_errors_and_exhausted_retries_raise():
    s = LLMSession(_Flaky([ValueError("bad request: schema")], [_reply()]))
    s.retry_backoff_s = 0
    with pytest.raises(ValueError):
        s.invoke([HumanMessage("q")])
    t = LLMSession(_Flaky([TimeoutError("t1"), TimeoutError("t2"), TimeoutError("t3")], [_reply()]))
    t.retry_backoff_s = 0
    with pytest.raises(TimeoutError):
        t.invoke([HumanMessage("q")])
    assert t.transient_retries == 2


def test_python_style_list_is_decoded_then_validated():
    # Scored run v3: the model sent calculations as a Python-literal string (single quotes, True).
    calcs = "[{'purpose': 'relax', 'calc_type': 'relax', 'cell_shape': 'primitive', 'supercell_nx': 4, 'supercell_ny': 4, 'relax_cell': True}]"
    _, args = parse_tool_call({"name": "propose_plan", "args": {"calculations": calcs, "rationale": "x" * 20}})
    assert args.calculations[0].relax_cell is True
    with pytest.raises(ToolCallRejected):  # still validated: no code, no extra fields
        parse_tool_call({"name": "propose_plan", "args": {"calculations": "[{'shell': __import__('os')}]",
                                                          "rationale": "x" * 20}})
