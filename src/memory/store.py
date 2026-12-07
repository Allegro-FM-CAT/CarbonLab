"""Database interface for durable memory (owner: Tian).

`ExperimentStore` is the agreed set of database functions. Tian implements the real
SQLite version under `runtime/`; Li tests the simulation side against `InMemoryStore`
and never writes to the database directly.
"""

from __future__ import annotations

from typing import Optional, Protocol

from src.contracts.schemas import (
    Artifact,
    CalcType,
    Defect,
    Evidence,
    Job,
    NotebookEntry,
    PlanRevision,
    ValidationObservation,
)


class ExperimentStore(Protocol):
    def save_evidence(self, ev: Evidence) -> None: ...
    def save_plan(self, plan: PlanRevision) -> None: ...
    def get_plan(self, plan_id: str) -> Optional[PlanRevision]: ...
    def save_job(self, job: Job) -> None: ...
    def get_job(self, run_id: str) -> Optional[Job]: ...
    def save_validation(self, obs: ValidationObservation) -> None: ...
    def get_validation(self, run_id: str) -> Optional[ValidationObservation]: ...
    def save_artifact(self, art: Artifact) -> None: ...
    def list_artifacts(self, run_id: str) -> list[Artifact]: ...
    def save_notebook_entry(self, entry: NotebookEntry) -> None: ...
    def list_notebook_entries(self, study_id: Optional[str] = None) -> list[NotebookEntry]: ...
    def get_evidence(self, evidence_id: str) -> Optional[Evidence]: ...
    def find_experiments(
        self, defect: Optional[Defect] = None, calc_type: Optional[CalcType] = None, passed_only: bool = True
    ) -> list[Job]: ...


class InMemoryStore:
    """Test double with the same functions. Not durable: for unit tests only."""

    def __init__(self) -> None:
        self.evidence: dict[str, Evidence] = {}
        self.plans: dict[str, PlanRevision] = {}
        self.jobs: dict[str, Job] = {}
        self.validations: dict[str, ValidationObservation] = {}
        self.artifacts: dict[str, Artifact] = {}
        self.notebook: dict[str, NotebookEntry] = {}

    def save_evidence(self, ev: Evidence) -> None:
        self.evidence[ev.evidence_id] = ev

    def save_plan(self, plan: PlanRevision) -> None:
        self.plans[plan.plan_id] = plan

    def get_plan(self, plan_id: str) -> Optional[PlanRevision]:
        return self.plans.get(plan_id)

    def save_job(self, job: Job) -> None:
        self.jobs[job.run_id] = job

    def get_job(self, run_id: str) -> Optional[Job]:
        return self.jobs.get(run_id)

    def save_validation(self, obs: ValidationObservation) -> None:
        self.validations[obs.run_id] = obs

    def get_validation(self, run_id: str) -> Optional[ValidationObservation]:
        return self.validations.get(run_id)

    def save_artifact(self, art: Artifact) -> None:
        self.artifacts[art.artifact_id] = art

    def list_artifacts(self, run_id: str) -> list[Artifact]:
        return [a for a in self.artifacts.values() if a.run_id == run_id]

    def save_notebook_entry(self, entry: NotebookEntry) -> None:
        self.notebook[entry.entry_id] = entry

    def list_notebook_entries(self, study_id: Optional[str] = None) -> list[NotebookEntry]:
        """Newest first, optionally for one study (same order as SQLiteStore)."""
        entries = [e for e in self.notebook.values() if study_id is None or e.study_id == study_id]
        order = {eid: i for i, eid in enumerate(self.notebook)}
        return sorted(entries, key=lambda e: (e.created_at, order[e.entry_id]), reverse=True)

    def get_evidence(self, evidence_id: str) -> Optional[Evidence]:
        return self.evidence.get(evidence_id)

    def find_experiments(
        self, defect: Optional[Defect] = None, calc_type: Optional[CalcType] = None, passed_only: bool = True
    ) -> list[Job]:
        out = []
        for job in self.jobs.values():
            plan = self.plans.get(job.plan_id)
            spec = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
            if spec is None:
                continue
            if defect is not None and spec.defect != defect:
                continue
            if calc_type is not None and spec.calc_type != calc_type:
                continue
            if passed_only:
                obs = self.validations.get(job.run_id)
                if obs is None or not obs.passed:
                    continue
            out.append(job)
        return out
