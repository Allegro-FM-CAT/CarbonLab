"""Shared formats between the agent side (Tian) and the simulation side (Li).

See PLAN_FINAL.md Section 4. Changes to this file go in their own reviewed commit
and are applied to both feature branches.

Validation here is part of the guardrails: the LLM can only request calculations that
pass these schemas, so it can never send raw LAMMPS, shell or Python text.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from pathlib import PurePosixPath
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from . import limits

RULES_VERSION = "0.1.0"


class Strict(BaseModel):
    """Base model: unknown fields are rejected, so a typo or an injected field fails loudly."""

    model_config = ConfigDict(extra="forbid")


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------


class CalcType(str, Enum):
    relax = "relax"
    energy = "energy"
    strain_energy = "strain_energy"  # 0 K Young's modulus from energy vs. small strain
    md = "md"                        # Tier 2 only


class Defect(str, Enum):
    none = "none"
    single_vacancy = "single_vacancy"
    divacancy = "divacancy"


class Correction(str, Enum):
    """The ONLY corrections the LLM may choose (PLAN_FINAL.md Section 5.2).

    Deliberately absent: changing potential parameters, dropping strain points to hit a
    target, loosening tolerances. The agent corrects the setup, never the answer.
    """

    increase_iterations = "increase_iterations"
    tighten_force_tolerance = "tighten_force_tolerance"
    change_minimizer = "change_minimizer"
    relax_cell_first = "relax_cell_first"
    reduce_strain_range = "reduce_strain_range"
    add_strain_points = "add_strain_points"
    retrieve_convention_and_convert = "retrieve_convention_and_convert"
    enlarge_cell = "enlarge_cell"
    reduce_timestep = "reduce_timestep"  # Tier 2 (MD)


class FailureClass(str, Enum):
    fixable = "fixable"
    model_limitation = "model_limitation"


# ---------------------------------------------------------------------------
# Paper evidence
# ---------------------------------------------------------------------------


class Evidence(Strict):
    evidence_id: str
    source_id: str = Field(description="Key of the paper in reference-paper/README.md")
    page: int = Field(ge=1)
    section: Optional[str] = None
    passage: str = Field(min_length=1)
    supports_claim: str = Field(min_length=1)
    file_sha256: Optional[str] = None  # optional


# ---------------------------------------------------------------------------
# Calculation request
# ---------------------------------------------------------------------------


class RelaxSettings(Strict):
    max_iterations: int = Field(ge=1, le=limits.MAX_RELAX_ITERATIONS)
    force_tolerance_eV_per_A: float = Field(gt=0, le=1.0)
    relax_cell: bool = True
    minimizer: Literal["cg", "fire", "sd"] = "cg"


class StrainSettings(Strict):
    direction: Literal["armchair", "zigzag"]
    points: int = Field(ge=limits.MIN_STRAIN_POINTS, le=limits.MAX_STRAIN_POINTS)
    max_strain_fraction: float = Field(gt=0, le=limits.MAX_STRAIN_FRACTION)


class MDSettings(Strict):
    timestep_fs: float = Field(gt=0, le=2.0)
    temperature_K: float = Field(gt=0, le=2000)
    thermostat_steps: int = Field(ge=0)
    nve_steps: int = Field(ge=1)

    @model_validator(mode="after")
    def _total_steps(self) -> "MDSettings":
        if self.thermostat_steps + self.nve_steps > limits.MAX_MD_STEPS:
            raise ValueError(f"MD steps exceed limit {limits.MAX_MD_STEPS}")
        return self


class SimulationSpec(Strict):
    spec_id: str
    plan_id: str
    calc_type: CalcType
    potential_id: str
    defect: Defect = Defect.none
    divacancy_variant: Optional[int] = Field(default=None, ge=0, le=3)  # up to 4 arrangements
    cell_shape: Literal["primitive", "rectangular"] = "primitive"
    supercell: tuple[int, int] = Field(description="(nx, ny) repeats of the unit cell")
    seed: int = 0
    rules_version: str = RULES_VERSION
    input_structure_run_id: Optional[str] = Field(
        default=None, description="Reuse a checked relaxed structure from an earlier run (memory)"
    )
    relax: Optional[RelaxSettings] = None
    strain: Optional[StrainSettings] = None
    md: Optional[MDSettings] = None

    @field_validator("potential_id")
    @classmethod
    def _allowed_potential(cls, v: str) -> str:
        if v not in limits.ALLOWED_POTENTIALS:
            raise ValueError(f"potential '{v}' is not in the allowed list")
        return v

    @model_validator(mode="after")
    def _consistency_and_limits(self) -> "SimulationSpec":
        nx, ny = self.supercell
        if nx < 1 or ny < 1:
            raise ValueError("supercell repeats must be >= 1")
        atoms = nx * ny * limits.ATOMS_PER_CELL[self.cell_shape]
        if atoms > limits.MAX_ATOMS:
            raise ValueError(f"{atoms} atoms exceeds the limit of {limits.MAX_ATOMS}")
        if (self.defect == Defect.divacancy) != (self.divacancy_variant is not None):
            raise ValueError("divacancy_variant is required for, and only for, a divacancy")
        if self.calc_type == CalcType.strain_energy and self.strain is None:
            raise ValueError("strain_energy needs strain settings")
        if self.calc_type == CalcType.md and self.md is None:
            raise ValueError("md needs md settings")
        if self.calc_type in (CalcType.relax, CalcType.strain_energy) and self.relax is None:
            raise ValueError(f"{self.calc_type.value} needs relax settings")
        return self


# ---------------------------------------------------------------------------
# Plans, jobs, checks, files, notebook
# ---------------------------------------------------------------------------


class PlanRevision(Strict):
    study_id: str
    plan_id: str
    parent_plan_id: Optional[str] = None
    question: str
    specs: list[SimulationSpec] = Field(min_length=1)
    # "memory": the value comes from an earlier study (a recalled notebook lesson or a reused checked run).
    # The label is provenance only: it never replaces reuse checks or the human approval of the plan.
    settings_provenance: dict[str, Literal["literature", "user", "default", "memory"]] = {}
    evidence_ids: list[str] = []
    estimated_jobs: int = Field(ge=1)
    estimated_minutes: float = Field(gt=0)
    reason_for_change: Optional[str] = None
    status: Literal["draft", "awaiting_approval", "approved", "rejected", "superseded"] = "draft"

    @model_validator(mode="after")
    def _revision_needs_reason(self) -> "PlanRevision":
        if self.parent_plan_id and not self.reason_for_change:
            raise ValueError("a revised plan must state reason_for_change")
        return self


class Job(Strict):
    run_id: str
    plan_id: str
    spec_id: str
    status: Literal["queued", "running", "succeeded", "failed"]
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    wall_seconds: Optional[float] = Field(default=None, ge=0)
    result_dir: Optional[str] = None
    error: Optional[str] = None


class CheckResult(Strict):
    name: str
    passed: bool
    measured: Optional[float] = None
    unit: Optional[str] = None
    tolerance: Optional[float] = None
    failure_class: Optional[FailureClass] = None
    message: str = ""

    @model_validator(mode="after")
    def _class_only_on_failure(self) -> "CheckResult":
        if self.passed and self.failure_class is not None:
            raise ValueError("a passed check has no failure_class")
        if not self.passed and self.failure_class is None:
            raise ValueError("a failed check needs a failure_class")
        return self


class ValidationObservation(Strict):
    run_id: str
    rules_version: str = RULES_VERSION
    checks: list[CheckResult] = Field(min_length=1)
    values: dict[str, float] = Field(default_factory=dict, description="Measured values, e.g. E_2D_N_per_m")
    units: dict[str, str] = Field(default_factory=dict)
    allowed_corrections: list[Correction] = []

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)


class Artifact(Strict):
    artifact_id: str
    run_id: str
    path: str = Field(description="Relative to the run's result folder")
    kind: Literal["structure", "log", "data", "plot", "report"]
    units: dict[str, str] = {}
    check_status: Literal["unchecked", "passed", "failed"] = "unchecked"
    sha256: Optional[str] = None  # optional

    @field_validator("path")
    @classmethod
    def _no_escape(cls, v: str) -> str:
        p = PurePosixPath(v)
        if p.is_absolute() or ".." in p.parts or v.startswith("~"):
            raise ValueError("artifact path must stay inside the run folder")
        return v


class NotebookEntry(Strict):
    entry_id: str
    session_id: str
    study_id: str
    created_at: datetime
    summary: str
    plan_ids: list[str] = []
    run_ids: list[str] = []
    evidence_ids: list[str] = []
    artifact_ids: list[str] = []
    lessons: list[str] = Field(default_factory=list, description="e.g. 'a +/-5% strain window failed the fit check'")


# Maps example-file name prefixes to models (used by tests/test_contracts.py).
MODEL_BY_PREFIX = {
    "evidence": Evidence,
    "simulation_spec": SimulationSpec,
    "plan_revision": PlanRevision,
    "job": Job,
    "validation": ValidationObservation,
    "artifact": Artifact,
    "notebook_entry": NotebookEntry,
}
