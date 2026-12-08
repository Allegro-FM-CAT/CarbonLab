"""Tool signature declarations.

These declarations document the interface; call the implementations through Toolbox.
PaperIndex provides retrieval, SQLiteStore provides persistence, and PhysicsJobTools
provides restricted execution, validation and analysis. Fakes are confined to labeled
test/development mode. The declaration bodies are not runtime implementations.
"""

from __future__ import annotations

from typing import Optional

from src.contracts.schemas import (
    Artifact,
    Defect,
    Evidence,
    Job,
    SimulationSpec,
    ValidationObservation,
)


def search_evidence(query: str, study_id: Optional[str] = None, top_k: int = 5) -> list[Evidence]:
    """Cited passages from reference-paper/, with source and page."""
    raise NotImplementedError


def find_experiments(question: str, study_id: Optional[str] = None) -> list[Job]:
    """Earlier checked runs relevant to the question."""
    raise NotImplementedError


def build_candidate(
    cell_shape: str, supercell: tuple[int, int], defect: Defect, divacancy_variant: Optional[int], seed: int
) -> Artifact:
    """Write the structure file and an atom map of removed atoms."""
    raise NotImplementedError


def submit_job(spec: SimulationSpec) -> Job:
    """Record and execute a job through the restricted worker.

    Must only be called for a spec inside an APPROVED plan; the worker re-checks limits.
    """
    raise NotImplementedError


def get_job(run_id: str) -> Job:
    """Return the stored job and its current status."""
    raise NotImplementedError


def validate_result(run_id: str) -> ValidationObservation:
    """Measured checks, failure class and the allowed corrections.

    Values come only from the run's output files, never from log text or the LLM.
    """
    raise NotImplementedError


def analyze_result(run_ids: list[str]) -> list[Artifact]:
    """Return checked tables and plots from saved numerical data."""
    raise NotImplementedError
