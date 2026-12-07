"""Settings that the user's request prescribes, read by code (owner: Tian).

Found in the live pilot (2026-12-06): the I1 request said "rectangular 3x3 parent cells … force tolerance
0.001 eV/angstrom", and the agent planned 4x4 cells at 0.01 eV/Å. Requested settings must be honored, so
`build_plan` refuses a first plan that contradicts them and labels them "user" in the provenance.
Corrections may still change a setting later (that is the self-correction loop).

Only explicit phrasings are read (no guessing), and a prescription beyond the enforced limits is not
enforced, so the model can still decline or scale down an oversized request.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from src.contracts import limits
from src.contracts.schemas import SimulationSpec

_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
          "ten": 10, "eleven": 11, "twelve": 12}
_N = r"(\d+|" + "|".join(_WORDS) + r")"


def _num(tok: str) -> int:
    return int(tok) if tok.isdigit() else _WORDS[tok.lower()]


@dataclass
class Prescription:
    cell_shape: Optional[str] = None
    supercell: Optional[tuple[int, int]] = None
    strain_direction: Optional[str] = None
    strain_points: Optional[int] = None
    max_strain_fraction: Optional[float] = None
    force_tolerance: Optional[float] = None
    minimizer: Optional[str] = None
    max_iterations: Optional[int] = None
    relax_cell: Optional[bool] = None
    phrases: dict[str, str] = field(default_factory=dict)  # setting -> the words that prescribed it

    def describe(self) -> list[str]:
        """Plain lines for the planning prompt, with atom counts worked out by code (scored run v2: the model
        thought a rectangular 3x3 cell had 18 atoms and declined a valid request)."""
        lines = []
        if self.supercell:
            nx, ny = self.supercell
            atoms = nx * ny * limits.ATOMS_PER_CELL[self.cell_shape]
            from src.agent.planner import MIN_DEFECT_CELL_ATOMS
            ok = "allowed for pristine and defect calculations" if atoms >= MIN_DEFECT_CELL_ATOMS \
                else f"below the {MIN_DEFECT_CELL_ATOMS}-atom minimum for a defect cell"
            lines.append(f"cell_shape {self.cell_shape}, supercell_nx {nx}, supercell_ny {ny} "
                         f"({atoms} atoms before removal; {ok}; limit {limits.MAX_ATOMS})")
        for label, value in [("strain_direction", self.strain_direction), ("strain_points", self.strain_points),
                             ("max_strain_fraction", self.max_strain_fraction),
                             ("force_tolerance_eV_per_A", self.force_tolerance), ("minimizer", self.minimizer),
                             ("max_iterations", self.max_iterations), ("relax_cell", self.relax_cell)]:
            if value is not None:
                lines.append(f"{label} {value}")
        return lines

    def values(self) -> dict:
        settings = {"cell_shape": self.cell_shape, "supercell": self.supercell, "strain.direction": self.strain_direction,
                    "strain.points": self.strain_points, "strain.max_strain_fraction": self.max_strain_fraction,
                    "relax.force_tolerance_eV_per_A": self.force_tolerance, "relax.minimizer": self.minimizer,
                    "relax.max_iterations": self.max_iterations, "relax.relax_cell": self.relax_cell}
        return {key: value for key, value in settings.items() if value is not None}

    def provenance_keys(self) -> set[str]:
        return set(self.values())


def extract(question: str) -> Prescription:
    q = " ".join(question.split())
    p = Prescription()

    m = re.search(r"\b(rectangular|primitive)\s+(\d+)\s*[x×]\s*(\d+)\s+(?:parent\s+)?(?:cell|cells|supercell)\b", q, re.I)
    if m:
        shape, nx, ny = m.group(1).lower(), int(m.group(2)), int(m.group(3))
        if nx * ny * limits.ATOMS_PER_CELL[shape] <= limits.MAX_ATOMS:
            p.cell_shape, p.supercell = shape, (nx, ny)
            p.phrases["cell"] = m.group(0)

    directional = r"(?:armchair|zigzag)"
    directions = set(re.findall(rf"\b{directional}\b", q.lower()))
    if len(directions) == 1 and re.search(
        rf"\b(?:along\s+(?:the\s+)?{directional}|{directional}\s+(?:direction|(?:young['’]s\s+)?modulus))\b",
        q, re.I,
    ):
        p.strain_direction = next(iter(directions))

    window = r"(?:\+/-|±)\s*(\d+(?:\.\d+)?)\s*%\s*strain"
    point_matches = list(re.finditer(
        r"(?<![\w.])" + _N + rf"\s+(?:strain\s+points\b|points\s+(?:over|across|spanning)\s+{window}\b)",
        q, re.I,
    ))
    counts = {_num(m.group(1)) for m in point_matches}
    if len(counts) == 1:
        count = counts.pop()
        if limits.MIN_STRAIN_POINTS <= count <= limits.MAX_STRAIN_POINTS:
            p.strain_points = count
            p.phrases["strain.points"] = point_matches[0].group(0)

    # An explicit window wins over a fallback ("Use +/-1% strain unless ..."). Several
    # different explicit windows may describe separate calculations in a comparison.
    explicit = list(re.finditer(rf"{window}\s+window\b", q, re.I))
    bounded = list(re.finditer(rf"\b(?:over|across|spanning|using|use)\s+(?:a\s+)?{window}\b(?!\s+unless\b)", q, re.I))
    default = list(re.finditer(rf"\buse\s+{window}\s+unless\b", q, re.I))
    windows = explicit + bounded or default
    fractions = {float(m.group(1)) / 100 for m in windows}
    if len(fractions) == 1:
        fraction = fractions.pop()
        if 0 < fraction <= limits.MAX_STRAIN_FRACTION:
            p.max_strain_fraction = fraction
            p.phrases["strain.max_strain_fraction"] = windows[0].group(0)

    m = re.search(r"force\s+tolerance\s+(?:of\s+)?(\d+(?:\.\d+)?(?:[eE]-?\d+)?)\s*eV\s*/\s*(?:angstrom|Å|A)\b", q, re.I)
    if m:
        p.force_tolerance = float(m.group(1))
        p.phrases["relax.force_tolerance_eV_per_A"] = m.group(0)

    methods = r"cg|conjugate[-‑\s]+gradient|sd|steepest[-‑\s]+descent|fire"
    method_matches = list(re.finditer(
        rf"(?<!\bnot )\b(?:use|using|with)\s+(?:the\s+)?({methods})\b"
        rf"|\b(cg|sd|fire)\b(?=\s+(?:with\s+)?up\s+to\s+\d+\s+iterations\b)",
        q, re.I,
    ))
    aliases = {"conjugate": "cg", "steepest": "sd"}
    minimizers = set()
    for match in method_matches:
        method = re.split(r"[-‑\s]+", (match.group(1) or match.group(2)).lower(), maxsplit=1)[0]
        minimizers.add(aliases.get(method, method))
    if len(minimizers) == 1:
        p.minimizer = minimizers.pop()
        p.phrases["relax.minimizer"] = method_matches[0].group(0)

    iteration_matches = list(re.finditer(r"\b(?:up\s+to|at\s+most)\s+(\d+)\s+iterations\b", q, re.I))
    iterations = {int(match.group(1)) for match in iteration_matches}
    if len(iterations) == 1 and 1 <= (limit := iterations.pop()) <= limits.MAX_RELAX_ITERATIONS:
        p.max_iterations = limit
        p.phrases["relax.max_iterations"] = iteration_matches[0].group(0)

    if re.search(r"relax_cell\s*=\s*false|fixed\s+pristine\s+lattice", q, re.I):
        p.relax_cell = False
        p.phrases["relax.relax_cell"] = "relax_cell=false / fixed lattice"
    elif re.search(r"in[-‑–]plane\s+(?:cell\s+)?relaxation|relax_cell\s*=\s*true", q, re.I):
        p.relax_cell = True
        p.phrases["relax.relax_cell"] = "in-plane cell relaxation"
    return p


def apply_prescription(p: Prescription, calc):
    """Return the CalcProposal with the requested settings filled in where they apply (relax settings for relax and
    strain_energy, strain settings for strain_energy, the cell for every calculation)."""
    update = {}
    if p.cell_shape is not None:
        update.update(cell_shape=p.cell_shape, supercell_nx=p.supercell[0], supercell_ny=p.supercell[1])
    if calc.calc_type in ("relax", "strain_energy"):
        for field_name, value in [("force_tolerance_eV_per_A", p.force_tolerance), ("minimizer", p.minimizer),
                                  ("max_iterations", p.max_iterations), ("relax_cell", p.relax_cell)]:
            if value is not None:
                update[field_name] = value
    if calc.calc_type == "strain_energy":
        if p.strain_direction is not None:
            update["strain_direction"] = p.strain_direction
        if p.strain_points is not None:
            update["strain_points"] = p.strain_points
        if p.max_strain_fraction is not None:
            update["max_strain_fraction"] = p.max_strain_fraction
    return calc.model_copy(update=update) if update else calc


def mismatches(p: Prescription, spec: SimulationSpec) -> list[str]:
    out = []

    def differ(name, wanted, got):
        if wanted is not None and got is not None and wanted != got:
            out.append(f"{name}: requested {wanted}, planned {got}")

    differ("cell_shape", p.cell_shape, spec.cell_shape)
    differ("supercell", p.supercell, tuple(spec.supercell))
    if spec.relax:
        differ("relax.force_tolerance_eV_per_A", p.force_tolerance, spec.relax.force_tolerance_eV_per_A)
        differ("relax.minimizer", p.minimizer, spec.relax.minimizer)
        differ("relax.max_iterations", p.max_iterations, spec.relax.max_iterations)
        differ("relax.relax_cell", p.relax_cell, spec.relax.relax_cell)
    if spec.strain:
        differ("strain.direction", p.strain_direction, spec.strain.direction)
        differ("strain.points", p.strain_points, spec.strain.points)
        differ("strain.max_strain_fraction", p.max_strain_fraction, spec.strain.max_strain_fraction)
    return out
