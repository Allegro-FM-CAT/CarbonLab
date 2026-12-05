"""Typed tool definitions the LLM may call, and strict parsing of its tool calls (owner: Tian).

Guardrail: the LLM never produces shell, Python or LAMMPS text. It can only emit a tool
call whose name is in `TOOL_ARGS` and whose arguments validate against that tool's
pydantic model (unknown fields rejected). Anything else raises `ToolCallRejected`, and the
caller records the rejection instead of acting on it.
"""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from src.contracts.schemas import Correction


class _Args(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SearchEvidenceArgs(_Args):
    """Search the reference papers for passages with source and page citations."""

    query: str = Field(min_length=3, max_length=300, description="What evidence is needed")
    top_k: int = Field(default=5, ge=1, le=10, description="Number of passages to return")


class ChooseCorrectionArgs(_Args):
    """Choose ONE correction from the allowed list after a failed check."""

    correction: Correction = Field(description="Must be one of the allowed corrections shown")
    reason: str = Field(min_length=10, max_length=1500, description="Why this correction fixes the observed failure (a few sentences)")


class EvidenceSufficientArgs(_Args):
    """Declare that the cited passages are enough to plan the study; stop searching."""

    reason: str = Field(min_length=10, max_length=1500, description="Which passages support the plan and why (a few sentences)")


TOOL_ARGS: dict[str, type[_Args]] = {
    "search_evidence": SearchEvidenceArgs,
    "evidence_sufficient": EvidenceSufficientArgs,
    "choose_correction": ChooseCorrectionArgs,
}


class ToolCallRejected(ValueError):
    """The LLM emitted a tool call that is unknown or has invalid arguments."""

    def __init__(self, message: str, kind: str) -> None:
        super().__init__(message)
        self.kind = kind  # "not_allowed" (wrong tool) or "invalid_args"


def tool_schema(name: str) -> dict[str, Any]:
    """OpenAI-style function schema for `bind_tools`, generated from the pydantic model."""
    model = TOOL_ARGS[name]
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": (model.__doc__ or name).strip(),
            "parameters": model.model_json_schema(),
        },
    }


def correction_tool_schema(allowed: list[Correction]) -> dict[str, Any]:
    """`choose_correction` schema whose enum lists only this observation's allowed corrections.

    This narrows what the model is shown; `parse_tool_call` plus the caller's membership
    check still enforce it in code.
    """
    schema = tool_schema("choose_correction")
    params = schema["function"]["parameters"]
    params["properties"]["correction"] = {
        "type": "string",
        "enum": [c.value for c in allowed],
        "description": "One of the allowed corrections for the failed check",
    }
    params.pop("$defs", None)
    return schema


def parse_tool_call(call: dict[str, Any], allowed: Optional[set[str]] = None) -> tuple[str, _Args]:
    """Validate one LangChain tool call `{"name", "args", ...}` into typed arguments."""
    name = call.get("name")
    permitted = allowed if allowed is not None else set(TOOL_ARGS)
    if name not in permitted or name not in TOOL_ARGS:
        raise ToolCallRejected(f"tool '{name}' is not allowed here", "not_allowed")
    try:
        return name, TOOL_ARGS[name].model_validate(call.get("args") or {})
    except ValidationError as e:
        raise ToolCallRejected(f"invalid arguments for '{name}': {e.errors(include_input=False)}", "invalid_args") from e
