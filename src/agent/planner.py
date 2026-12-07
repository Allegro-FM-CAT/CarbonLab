"""Study plans (owner: Tian).

The LLM proposes a plan with the typed `propose_plan` tool (src/agent/tool_calls.py).
`build_plan` turns that proposal into a `PlanRevision` in code and refuses it, with a message
the model can act on, when:
- a calculation breaks a limit or is inconsistent (re-checked by `SimulationSpec`);
- the plan has more than MAX_PLAN_JOBS calculations;
- a setting is labeled "literature" without citing an evidence_id that was actually retrieved.

The potential is not the model's choice: it is the one allowed potential. Settings the model
does not label are recorded as "default".

`initial_plan` is the old fixed template, kept for unit tests of corrections.
"""

from __future__ import annotations

import re
from typing import Optional

from pydantic import ValidationError

from src.agent.prescribed import apply_prescription, extract, mismatches
from src.agent.tool_calls import CalcProposal, ProposePlanArgs
from src.memory.recall import MemoryContext, ReuseRejected, check_reuse, repeats_known_failure
from src.contracts import limits
from src.contracts.schemas import Evidence, PlanRevision, SimulationSpec

PLANNER_VERSION = "llm-propose-plan-v1"

# Agent-side study budget (PLAN_FINAL.md Section 6.2: "automatic 8 jobs"); larger plans are refused.
MAX_PLAN_JOBS = 8

# A defect needs a cell big enough to be a defect in graphene, not a broken unit cell
# (PLAN_FINAL.md 1: start from 4x4 primitive = 32 atoms before removal). Seen in a real run: 1x1 cells.
MIN_DEFECT_CELL_ATOMS = 32

# Provisional per-calculation time estimates shown at approval; Li replaces them with measured times.
_MINUTES = {"relax": 0.5, "energy": 0.2, "strain_energy_per_point": 0.25}

POTENTIAL_ID = sorted(limits.ALLOWED_POTENTIALS)[0]


class PlanRejected(ValueError):
    """The proposal cannot become a plan; the message says why (shown to the model on retry)."""


def _spec_dict(study_id: str, plan_id: str, i: int, c: CalcProposal) -> dict:
    sid = f"{study_id}-c{i}-{c.calc_type}-{c.defect}" + (f"-v{c.divacancy_variant}" if c.divacancy_variant is not None else "")
    d: dict = {
        "spec_id": sid,
        "plan_id": plan_id,
        "calc_type": c.calc_type,
        "potential_id": POTENTIAL_ID,
        "defect": c.defect,
        "divacancy_variant": c.divacancy_variant,
        "cell_shape": c.cell_shape,
        "supercell": [c.supercell_nx, c.supercell_ny],
        "seed": 0,
        "input_structure_run_id": c.reuse_run_id,
    }
    if c.calc_type in ("relax", "strain_energy"):
        d["relax"] = {
            "max_iterations": c.max_iterations,
            "force_tolerance_eV_per_A": c.force_tolerance_eV_per_A,
            "relax_cell": c.relax_cell,
            "minimizer": c.minimizer,
        }
    strain_fields = (c.strain_direction, c.strain_points, c.max_strain_fraction)
    if c.calc_type == "strain_energy":
        if None in strain_fields:
            names = ("strain_direction", "strain_points", "max_strain_fraction")
            missing = [name for name, value in zip(names, strain_fields) if value is None]
            raise PlanRejected(
                f"calculation {i}: strain_energy needs strain_direction, strain_points and max_strain_fraction; "
                f"missing or null: {', '.join(missing)}. Put each value directly in calculations[{i}], "
                "not only in settings_sources: strain_direction is 'armchair' or 'zigzag', "
                f"strain_points is {limits.MIN_STRAIN_POINTS}-{limits.MAX_STRAIN_POINTS}, and "
                f"0 < max_strain_fraction <= {limits.MAX_STRAIN_FRACTION} (0.01 means +/-1%). "
                "Use the requested values when specified. If stiffness is only discussed qualitatively "
                "from papers, omit this unrequested strain calculation instead."
            )
        d["strain"] = {"direction": c.strain_direction, "points": c.strain_points,
                       "max_strain_fraction": c.max_strain_fraction}
    elif any(v is not None for v in strain_fields):
        raise PlanRejected(f"calculation {i}: strain settings are only for strain_energy")
    return d


def estimate_minutes(specs: list[SimulationSpec]) -> float:
    total = 0.0
    for s in specs:
        if s.calc_type.value == "strain_energy":
            total += _MINUTES["relax"] + _MINUTES["strain_energy_per_point"] * s.strain.points
        else:
            total += _MINUTES.get(s.calc_type.value, 0.5)
    return round(total, 2)


def build_plan(study_id: str, question: str, proposal: ProposePlanArgs, evidence: list[Evidence],
               memory: Optional[MemoryContext] = None) -> PlanRevision:
    if len(proposal.calculations) > MAX_PLAN_JOBS:
        raise PlanRejected(f"{len(proposal.calculations)} calculations exceeds the study budget of {MAX_PLAN_JOBS}")

    plan_id = f"{study_id}-plan-0"
    # Settings the request spells out are applied by code to every calculation they fit (labeled "user").
    # Scored runs v2/v3: refusing and asking the model to fix them failed 3 times in a row on one setup.
    prescribed = extract(question)
    calcs = [apply_prescription(prescribed, c) for c in proposal.calculations]
    specs = []
    for i, calc in enumerate(calcs):
        try:
            specs.append(SimulationSpec.model_validate(_spec_dict(study_id, plan_id, i, calc)))
        except ValidationError as e:  # limits, divacancy rules, etc.
            msgs = "; ".join(err["msg"] for err in e.errors(include_input=False))
            raise PlanRejected(f"calculation {i} ({calc.purpose[:60]}): {msgs}") from e
    memory = memory or MemoryContext()
    # Safety net: code applied the prescription above, so this should never trigger; it lists every mismatch.
    wrong = [f"calculation {i}: " + "; ".join(m) for i, s in enumerate(specs) if (m := mismatches(prescribed, s))]
    if wrong:
        raise PlanRejected("the plan does not use the settings the request prescribes — " + " | ".join(wrong)
                           + ". Use the requested values in every calculation they apply to.")
    for i, s in enumerate(specs):
        repeated = repeats_known_failure(memory, s, frozenset(prescribed.provenance_keys()))  # the request wins
        if repeated:
            raise PlanRejected(f"calculation {i}: {repeated}")
        if s.input_structure_run_id is not None:
            try:
                check_reuse(memory, s.input_structure_run_id, s)
            except ReuseRejected as e:
                raise PlanRejected(f"calculation {i}: {e}") from e

    for i, s in enumerate(specs):
        if s.relax and s.relax.relax_cell and s.relax.minimizer == "fire":
            raise PlanRejected(f"calculation {i}: the FIRE minimizer cannot relax the cell; use cg or sd, "
                               "or set relax_cell to false")

    settings = [s.model_dump_json(exclude={"spec_id", "plan_id"}) for s in specs]
    if len(set(settings)) != len(settings):
        raise PlanRejected("two calculations have identical settings; remove the duplicate")

    for i, s in enumerate(specs):
        atoms = s.supercell[0] * s.supercell[1] * limits.ATOMS_PER_CELL[s.cell_shape]
        if s.defect.value != "none" and atoms < MIN_DEFECT_CELL_ATOMS:
            raise PlanRejected(f"calculation {i}: a {s.defect.value} needs at least {MIN_DEFECT_CELL_ATOMS} atoms "
                               f"before removal; {s.cell_shape} {s.supercell[0]}x{s.supercell[1]} has {atoms}")

    # Comparisons need a pristine reference in the same cell (PLAN_FINAL.md 5.1: E_f uses the same
    # potential, cell and strain convention).
    pristine = {(s.calc_type, s.cell_shape, tuple(s.supercell)) for s in specs if s.defect.value == "none"}
    for i, s in enumerate(specs):
        if s.defect.value != "none" and s.calc_type.value in ("relax", "strain_energy"):
            key = (s.calc_type, s.cell_shape, tuple(s.supercell))
            if key not in pristine:
                raise PlanRejected(
                    f"calculation {i} ({s.defect.value} {s.calc_type.value}, {s.cell_shape} "
                    f"{s.supercell[0]}x{s.supercell[1]}) has no pristine {s.calc_type.value} in the same cell; "
                    "add one or use the same cell as the pristine reference"
                )

    retrieved = {e.evidence_id for e in evidence}
    provenance: dict[str, str] = {}
    cited: list[str] = []
    for src in proposal.settings_sources:
        if src.source == "literature":
            if not src.evidence_id or src.evidence_id not in retrieved:
                raise PlanRejected(
                    f"setting '{src.setting}' is labeled literature but evidence_id '{src.evidence_id}' was not "
                    f"retrieved; cite one of {sorted(retrieved)} or label it default"
                )
            cited.append(src.evidence_id)
        if src.source == "memory":
            recalled = memory.entry_ids | {r.run_id for r in memory.runs} | {f["failed_run_id"] for f in memory.fixes}
            # A recalled study id also identifies its notebook entry (scored run v3: the model cited
            # "study-7b9668a4" for entry "study-7b9668a4-nb-session-...").
            recalled |= {e["study_id"] for e in memory.entries}
            if not src.memory_ref or src.memory_ref not in recalled:
                raise PlanRejected(
                    f"setting '{src.setting}' is labeled memory but memory_ref '{src.memory_ref}' is not a recalled "
                    f"notebook entry or run; cite one of {sorted(recalled)} or label it default"
                )
        provenance[src.setting] = src.source
    used = {"cell_shape", "supercell"}
    if any(s.relax for s in specs):
        used |= {"relax.max_iterations", "relax.force_tolerance_eV_per_A", "relax.minimizer", "relax.relax_cell"}
    if any(s.strain for s in specs):
        used |= {"strain.direction", "strain.points", "strain.max_strain_fraction"}
    for key in sorted(used):
        provenance.setdefault(key, "default")
    provenance = {k: v for k, v in provenance.items() if k in used}
    for key in prescribed.provenance_keys() & set(provenance):
        provenance[key] = "user"  # the request itself set this value
    provenance["potential_id"] = "default"

    return PlanRevision(
        study_id=study_id,
        plan_id=plan_id,
        question=question,
        specs=specs,
        settings_provenance=provenance,
        evidence_ids=list(dict.fromkeys(cited + _ids_in_text(proposal.rationale, retrieved))),
        estimated_jobs=len(specs),
        estimated_minutes=estimate_minutes(specs),
        status="draft",
    )


_EV_ID = re.compile(r"ev[\-\u2010\u2011\u2012\u2013\u2212]([0-9a-f]{12})")


def _ids_in_text(text: str, retrieved: set[str]) -> list[str]:
    """Retrieved evidence ids mentioned in the rationale (models sometimes write a Unicode hyphen)."""
    found = [f"ev-{m}" for m in _EV_ID.findall(text)]
    return [i for i in dict.fromkeys(found) if i in retrieved]


def initial_plan(study_id: str, question: str, evidence: list[Evidence]) -> PlanRevision:
    """Fixed template (+/-5% strain window, the planned natural failure). Tests only."""
    plan_id = f"{study_id}-plan-0"
    spec = {
        "spec_id": f"{study_id}-strain-pristine-ac",
        "plan_id": plan_id,
        "calc_type": "strain_energy",
        "potential_id": POTENTIAL_ID,
        "defect": "none",
        "cell_shape": "rectangular",
        "supercell": [4, 4],
        "seed": 0,
        "relax": {"max_iterations": 500, "force_tolerance_eV_per_A": 0.01},
        "strain": {"direction": "armchair", "points": 7, "max_strain_fraction": 0.05},
    }
    return PlanRevision.model_validate({
        "study_id": study_id, "plan_id": plan_id, "question": question, "specs": [spec],
        "settings_provenance": {"potential_id": "default", "supercell": "default", "strain.points": "default",
                                "strain.max_strain_fraction": "default", "relax.force_tolerance_eV_per_A": "default"},
        "evidence_ids": [e.evidence_id for e in evidence], "estimated_jobs": 1, "estimated_minutes": 1.5,
        "status": "draft",
    })
