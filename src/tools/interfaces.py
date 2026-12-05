"""Agreed tool signatures (PLAN_FINAL.md Section 4).

These are the only actions the LLM can take. Each real implementation lives in its
owner's folder; the agent (Tian) imports from here. Until Li's tools are ready, the agent
uses src/tools/fakes.py, which returns clearly labeled example data.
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
    """Owner: Tian. Cited passages from reference-paper/, with source and page."""
    raise NotImplementedError


def find_experiments(question: str, study_id: Optional[str] = None) -> list[Job]:
    """Owner: Tian (search) + Li (reuse checks). Earlier checked runs relevant to the question."""
    raise NotImplementedError


def build_candidate(
    cell_shape: str, supercell: tuple[int, int], defect: Defect, divacancy_variant: Optional[int], seed: int
) -> Artifact:
    """Owner: Li. Writes the structure file and an atom map of removed atoms."""
    raise NotImplementedError


def submit_job(spec: SimulationSpec) -> Job:
    """Owner: Tian records/invokes, Li executes in the sandboxed worker.

    Must only be called for a spec inside an APPROVED plan; the worker re-checks limits.
    """
    raise NotImplementedError


def get_job(run_id: str) -> Job:
    """Owner: Tian (database) + Li (status)."""
    raise NotImplementedError


def validate_result(run_id: str) -> ValidationObservation:
    """Owner: Li. Measured checks, failure class and the allowed corrections.

    Values come only from the run's output files, never from log text or the LLM.
    """
    raise NotImplementedError


def analyze_result(run_ids: list[str]) -> list[Artifact]:
    """Owner: Li; Tian adds the outputs to the report. Tables and plots from saved data."""
    raise NotImplementedError
