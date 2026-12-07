"""Typed tool definitions the LLM may call, and strict parsing of its tool calls (owner: Tian).

Guardrail: the LLM never produces shell, Python or LAMMPS text. It can only emit a tool
call whose name is in `TOOL_ARGS` and whose arguments validate against that tool's
pydantic model (unknown fields rejected). Anything else raises `ToolCallRejected`, and the
caller records the rejection instead of acting on it.
"""

from __future__ import annotations

import ast
import json
from typing import Any, Literal, Optional

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, ValidationError

from src.contracts import limits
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


# Settings whose source the planner must state. Keys match PlanRevision.settings_provenance.
PLAN_SETTING_KEYS = (
    "cell_shape",
    "supercell",
    "relax.max_iterations",
    "relax.force_tolerance_eV_per_A",
    "relax.minimizer",
    "relax.relax_cell",
    "strain.direction",
    "strain.points",
    "strain.max_strain_fraction",
)


class CalcProposal(_Args):
    """One calculation in a proposed study plan (flat fields; code builds the SimulationSpec)."""

    purpose: str = Field(min_length=3, max_length=300, description="What this calculation is for")
    calc_type: Literal["relax", "energy", "strain_energy"]
    defect: Literal["none", "single_vacancy", "divacancy"] = "none"
    divacancy_variant: Optional[int] = Field(default=None, ge=0, le=3, description="Only for divacancy: arrangement 0-3")
    cell_shape: Literal["primitive", "rectangular"] = Field(description="rectangular is needed for strain along armchair/zigzag")
    supercell_nx: int = Field(ge=1, le=16)
    supercell_ny: int = Field(ge=1, le=16)
    # Aliases: the model sometimes writes relax_minimizer / relax_relax_cell (mixing in the
    # "relax.minimizer" provenance keys); accepting them avoids a costly retry (seen 2026-12-05).
    max_iterations: int = Field(default=500, ge=1, le=limits.MAX_RELAX_ITERATIONS,
                                validation_alias=AliasChoices("max_iterations", "relax_max_iterations"))
    force_tolerance_eV_per_A: float = Field(default=0.01, gt=0, le=1.0, validation_alias=AliasChoices(
        "force_tolerance_eV_per_A", "relax_force_tolerance_eV_per_A"))
    relax_cell: bool = Field(default=True, validation_alias=AliasChoices("relax_cell", "relax_relax_cell"))
    minimizer: Literal["cg", "fire", "sd"] = Field(default="cg", validation_alias=AliasChoices("minimizer", "relax_minimizer"))
    strain_direction: Optional[Literal["armchair", "zigzag"]] = Field(
        default=None, description="Required and non-null for strain_energy: armchair or zigzag. "
        "Set this flat field in the calculation, not in settings_sources. Omit for relax/energy.")
    strain_points: Optional[int] = Field(
        default=None, ge=limits.MIN_STRAIN_POINTS, le=limits.MAX_STRAIN_POINTS,
        description="Required and non-null for strain_energy: number of strain points. "
        "Set this flat field in the calculation, not in settings_sources. Omit for relax/energy.")
    max_strain_fraction: Optional[float] = Field(
        default=None, gt=0, le=limits.MAX_STRAIN_FRACTION,
        description="Required and non-null for strain_energy: fractional strain window "
        "(0.01 means +/-1%). Set this flat field in the calculation, not in settings_sources. "
        "Omit for relax/energy.")
    reuse_run_id: Optional[str] = Field(
        default=None, max_length=120,
        description="Start from this earlier checked relaxed structure (a run_id from <memory>); same system only")


class SettingSource(_Args):
    """Where one setting value comes from. 'literature' must cite a retrieved evidence_id; 'memory' must cite
    a recalled notebook entry_id or run_id in memory_ref."""

    setting: Literal[PLAN_SETTING_KEYS]  # type: ignore[valid-type]
    source: Literal["literature", "default", "memory"]
    evidence_id: Optional[str] = Field(default=None, max_length=64)
    memory_ref: Optional[str] = Field(default=None, max_length=160,
                                      description="For 'memory': the recalled notebook entry_id or run_id")


class ProposePlanArgs(_Args):
    """Propose the study plan: the calculations to run and where each setting comes from."""

    calculations: list[CalcProposal] = Field(min_length=1, max_length=8)
    settings_sources: list[SettingSource] = Field(default_factory=list, max_length=20)
    # 3000: a 1500 limit refused a valid live plan only for length and cost ~10k tokens to redo (pilot 2026-12-06).
    rationale: str = Field(min_length=10, max_length=3000, description="How the evidence shaped this plan (a few sentences)")


class DeclineArgs(_Args):
    """Decline a question these calculations cannot answer (e.g. electronic properties with a classical potential)."""

    reason: str = Field(min_length=10, max_length=600, description="Why the question is out of scope")
    suggestion: Optional[str] = Field(default=None, max_length=300, description="A related question we could answer")


class ReportClaim(_Args):
    """One statement in the final report, with the sources it rests on."""

    statement: str = Field(min_length=10, max_length=400)
    evidence_ids: list[str] = Field(default_factory=list, max_length=6, description="Retrieved passages it rests on")
    run_ids: list[str] = Field(default_factory=list, max_length=8, description="Checked runs it rests on")


class WriteReportArgs(_Args):
    """Write the final answer: a short summary and claims, each citing passages and/or checked runs."""

    summary: str = Field(min_length=20, max_length=1500)
    claims: list[ReportClaim] = Field(min_length=1, max_length=12)
    limitations: str = Field(default="", max_length=1000, description="What the calculations cannot show")


TOOL_ARGS: dict[str, type[_Args]] = {
    "search_evidence": SearchEvidenceArgs,
    "evidence_sufficient": EvidenceSufficientArgs,
    "choose_correction": ChooseCorrectionArgs,
    "propose_plan": ProposePlanArgs,
    "decline_out_of_scope": DeclineArgs,
    "write_report": WriteReportArgs,
}


class ToolCallRejected(ValueError):
    """The LLM emitted a tool call that is unknown or has invalid arguments."""

    def __init__(self, message: str, kind: str) -> None:
        super().__init__(message)
        self.kind = kind  # "not_allowed" (wrong tool) or "invalid_args"


def _inline_refs(schema: dict[str, Any]) -> dict[str, Any]:
    """Replace "$ref": "#/$defs/X" with the definition itself; some providers reject $defs."""
    defs = schema.pop("$defs", {})

    def walk(node: Any) -> Any:
        if isinstance(node, dict):
            ref = node.get("$ref")
            if isinstance(ref, str) and ref.startswith("#/$defs/"):
                return walk(dict(defs[ref.split("/")[-1]]))
            return {k: walk(v) for k, v in node.items()}
        if isinstance(node, list):
            return [walk(v) for v in node]
        return node

    return walk(schema)


def tool_schema(name: str) -> dict[str, Any]:
    """OpenAI-style function schema for `bind_tools`, generated from the pydantic model."""
    model = TOOL_ARGS[name]
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": (model.__doc__ or name).strip(),
            "parameters": _inline_refs(model.model_json_schema()),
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
    return schema


def _decode_json_strings(args: dict[str, Any]) -> dict[str, Any]:
    """Some models send a list/object argument as a JSON string ("[{...}]"). Decode those only;
    the result is validated by the same strict model, so this accepts nothing new."""
    out = dict(args)
    for k, v in args.items():
        if isinstance(v, str) and v.strip()[:1] in ("[", "{"):
            try:
                decoded = json.loads(v)
            except ValueError:
                # Python-style literal ("[{'calc_type': 'relax', ...}]", scored run v3). literal_eval only builds
                # plain data (no code runs); the result is validated by the same strict model.
                try:
                    decoded = ast.literal_eval(v)
                except (ValueError, SyntaxError, MemoryError, RecursionError):
                    continue
            if isinstance(decoded, (list, dict)):
                out[k] = decoded
    return out


def parse_tool_call(call: dict[str, Any], allowed: Optional[set[str]] = None) -> tuple[str, _Args]:
    """Validate one LangChain tool call `{"name", "args", ...}` into typed arguments."""
    name = call.get("name")
    permitted = allowed if allowed is not None else set(TOOL_ARGS)
    if name not in permitted or name not in TOOL_ARGS:
        raise ToolCallRejected(f"tool '{name}' is not allowed here", "not_allowed")
    args = _decode_json_strings(call.get("args") or {})
    try:
        return name, TOOL_ARGS[name].model_validate(args)
    except ValidationError as e:
        raise ToolCallRejected(f"invalid arguments for '{name}': {e.errors(include_input=False)}", "invalid_args") from e
