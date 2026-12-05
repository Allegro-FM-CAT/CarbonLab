"""Internal worker metadata, separate from the shared agent contracts."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat

from src.contracts import limits
from src.contracts.schemas import SimulationSpec
from src.science.structures import CandidateMetadata
from src.science.reuse import ReuseManifest


class IsolationEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")
    uid: int = Field(ge=1)
    gid: int = Field(ge=0)
    root_read_only: bool
    network_interfaces: list[str]
    no_new_privileges: bool
    effective_capabilities: str = Field(pattern=r"^[a-fA-F0-9]+$")
    memory_limit_bytes: int | None = Field(gt=0)
    cpu_quota_us: int | None = Field(gt=0)
    cpu_period_us: int | None = Field(gt=0)

    def is_restricted(self) -> bool:
        return (self.uid > 0 and self.root_read_only and self.no_new_privileges
                and self.network_interfaces == ["lo"] and int(self.effective_capabilities, 16) == 0
                and self.memory_limit_bytes is not None
                and self.memory_limit_bytes <= limits.MAX_MEMORY_GB * 1024**3
                and self.cpu_quota_us is not None and self.cpu_period_us is not None
                and self.cpu_quota_us / self.cpu_period_us <= limits.MAX_CPUS)


class WorkerResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    format_version: Literal["phase2.1", "phase3.1", "phase4.1", "md1.0"] = "phase2.1"
    status: Literal["completed"] = "completed"
    spec: SimulationSpec
    potential_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    backend: Literal["LAMMPS"] = "LAMMPS"
    lammps_version: str
    versions: dict[str, str]
    initial_lattice_constant_A: FiniteFloat
    initial_displacement_std_A: FiniteFloat
    vacuum_padding_A: FiniteFloat
    iterations: int = Field(ge=0, le=limits.MAX_RELAX_ITERATIONS)
    wall_seconds: FiniteFloat = Field(ge=0)
    isolation: IsolationEvidence
    construction: CandidateMetadata | None = None
    method_version: Literal["graphene-vacancies-v1", "graphene-strain-v1", "graphene-md-v1"] | None = None
    cell_policy: Literal["fixed_pristine_lattice", "isotropic_xy", "full_xy", "fixed_saved_cell"] | None = None
    strain_series: "StrainSeriesMetadata | None" = None
    reused_structure: ReuseManifest | None = None
    md_series: "MDSeriesMetadata | None" = None


class StrainSeriesMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")
    direction: Literal["zigzag", "armchair"]
    axial_axis: Literal[0, 1]
    reference_iterations: int = Field(ge=0, le=limits.MAX_RELAX_ITERATIONS)
    point_iterations: list[int] = Field(min_length=limits.MIN_STRAIN_POINTS, max_length=limits.MAX_STRAIN_POINTS)
    lateral_and_shear_relaxed: Literal[True] = True
    zero_point_reuses_reference: bool


class MDSeriesMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")
    timestep_fs: FiniteFloat = Field(gt=0, le=2)
    velocity_seed: int = Field(ge=1, le=900_000_000)
    thermostat: Literal["nvt", "none"]
    thermostat_steps: int = Field(ge=0, le=limits.MAX_MD_STEPS)
    nve_steps: int = Field(ge=1, le=limits.MAX_MD_STEPS)
    thermostat_damping_ps: FiniteFloat = Field(gt=0)
    degrees_of_freedom: int = Field(ge=3)
    boltzmann_eV_per_K: Literal[8.617343e-5] = 8.617343e-5
    mass_velocity_to_eV: Literal[1.0364269e-4] = 1.0364269e-4
    carbon_mass_amu: FiniteFloat = Field(gt=0)
    trajectory_stride: Literal[10] = 10
    fixed_cell: Literal[True] = True
    nve_integrator: Literal["velocity_verlet"] = "velocity_verlet"
    no_temperature_rescaling_in_nve: Literal[True] = True


WorkerResult.model_rebuild()
