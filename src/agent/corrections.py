"""Apply an LLM-chosen correction to a calculation request, in code (owner: Tian).

The LLM only names a `Correction`; this module decides what that means numerically. Every
result is re-validated through `SimulationSpec`, so limits (atoms, iterations, strain
points/range) can never be exceeded, and no correction loosens a tolerance or changes the
potential. `is_costly` decides whether a revised plan needs a new human approval
(PLAN_FINAL.md C10: larger cell, extra strain points or extra jobs).
"""

from __future__ import annotations

from typing import Optional

from src.contracts import limits
from src.contracts.schemas import Correction, PlanRevision, SimulationSpec

_MINIMIZER_NEXT = {"cg": "fire", "fire": "sd", "sd": "cg"}
# LAMMPS FIRE cannot relax the box (Li's worker refuses it). With relax_cell the cycle is cg <-> sd.
# Found in the live pilot (2026-12-06): cg -> fire on a box relaxation crashed the workflow.
_MINIMIZER_NEXT_BOX = {"cg": "sd", "sd": "cg", "fire": "cg"}

# Corrections that change a SimulationSpec. `retrieve_convention_and_convert` is an analysis
# revision (needs retrieval + B's analysis step) and is not handled by this loop yet.
SPEC_CORRECTIONS = {
    Correction.increase_iterations,
    Correction.tighten_force_tolerance,
    Correction.change_minimizer,
    Correction.relax_cell_first,
    Correction.reduce_strain_range,
    Correction.add_strain_points,
    Correction.enlarge_cell,
    Correction.reduce_timestep,
}


class CorrectionNotApplicable(ValueError):
    """The correction cannot change this spec (wrong calc type or already at a limit)."""


def apply_correction(spec: SimulationSpec, correction: Correction, new_spec_id: str, new_plan_id: str,
                     tried_minimizers: frozenset = frozenset()) -> SimulationSpec:
    """`tried_minimizers`: minimizers this calculation already failed with; change_minimizer never returns to
    one (scored run v1: cg -> sd -> cg looped on a single-vacancy relaxation until the correction cap)."""
    d = spec.model_dump(mode="json")
    d.update(spec_id=new_spec_id, plan_id=new_plan_id)
    relax, strain, md = d.get("relax"), d.get("strain"), d.get("md")

    def need(section, name):
        if section is None:
            raise CorrectionNotApplicable(f"{correction.value} needs {name} settings")
        return section

    if correction == Correction.increase_iterations:
        r = need(relax, "relax")
        r["max_iterations"] = min(r["max_iterations"] * 2, limits.MAX_RELAX_ITERATIONS)
    elif correction == Correction.tighten_force_tolerance:
        r = need(relax, "relax")
        r["force_tolerance_eV_per_A"] = max(r["force_tolerance_eV_per_A"] / 10, 1e-4)
    elif correction == Correction.change_minimizer:
        r = need(relax, "relax")
        table = _MINIMIZER_NEXT_BOX if r.get("relax_cell", True) else _MINIMIZER_NEXT
        current, candidate = r.get("minimizer", "cg"), None
        nxt = table[current]
        for _ in range(len(table)):
            if nxt != current and nxt not in tried_minimizers:
                candidate = nxt
                break
            nxt = table[nxt]
        if candidate is None:
            raise CorrectionNotApplicable("every compatible minimizer has already been tried for this calculation")
        r["minimizer"] = candidate
    elif correction == Correction.relax_cell_first:
        need(relax, "relax")["relax_cell"] = True
    elif correction == Correction.reduce_strain_range:
        s = need(strain, "strain")
        s["max_strain_fraction"] = 0.01 if s["max_strain_fraction"] > 0.01 else s["max_strain_fraction"] / 2
    elif correction == Correction.add_strain_points:
        s = need(strain, "strain")
        s["points"] = min(s["points"] + 2, limits.MAX_STRAIN_POINTS)
    elif correction == Correction.enlarge_cell:
        nx, ny = d["supercell"]
        per = limits.ATOMS_PER_CELL[d["cell_shape"]]
        if (nx + 1) * (ny + 1) * per > limits.MAX_ATOMS:
            raise CorrectionNotApplicable(f"a larger cell would exceed {limits.MAX_ATOMS} atoms")
        d["supercell"] = [nx + 1, ny + 1]
    elif correction == Correction.reduce_timestep:
        m = need(md, "md")
        m["timestep_fs"] = m["timestep_fs"] / 2
    else:
        raise CorrectionNotApplicable(f"{correction.value} is not a calculation-setting change")

    new = SimulationSpec.model_validate(d)  # limits re-checked here
    old_settings = spec.model_dump(exclude={"spec_id", "plan_id"})
    if new.model_dump(exclude={"spec_id", "plan_id"}) == old_settings:
        raise CorrectionNotApplicable(f"{correction.value} changes nothing (already at its limit)")
    return new


def _cost(plan: PlanRevision) -> tuple[int, int, int]:
    atoms = max(s.supercell[0] * s.supercell[1] * limits.ATOMS_PER_CELL[s.cell_shape] for s in plan.specs)
    points = sum(s.strain.points for s in plan.specs if s.strain)
    return plan.estimated_jobs, atoms, points


def is_costly(old: PlanRevision, new: PlanRevision) -> Optional[str]:
    """Reason a revision needs a new approval, or None if it stays within the approved cost."""
    (oj, oa, op), (nj, na, np_) = _cost(old), _cost(new)
    reasons = []
    if nj > oj:
        reasons.append(f"jobs {oj} -> {nj}")
    if na > oa:
        reasons.append(f"largest cell {oa} -> {na} atoms")
    if np_ > op:
        reasons.append(f"strain points {op} -> {np_}")
    return "; ".join(reasons) or None
