"""Combine tool implementations into the toolbox the agent graph uses (owner: shared).

The original search/job/check operations are joined by Li's bounded candidate/status/
analysis methods and checked downloads. The graph's optional analysis stage uses the same
jobs and store. Any fake component keeps the complete toolbox labeled fake.
"""

from __future__ import annotations

from typing import Any, Optional

from src.contracts.schemas import Evidence, Job, SimulationSpec, ValidationObservation


class Toolbox:
    def __init__(self, search: Any, jobs: Any) -> None:
        self._search = search
        self._jobs = jobs
        self.is_fake = bool(getattr(search, "is_fake", False) or getattr(jobs, "is_fake", False))
        self.parts = {
            "search_evidence": type(search).__name__,
            "submit_job/validate_result": type(jobs).__name__,
        }

    def search_evidence(self, query: str, study_id: Optional[str] = None, top_k: int = 5) -> list[Evidence]:
        return self._search.search_evidence(query, study_id, top_k)

    def submit_job(self, spec: SimulationSpec) -> Job:
        return self._jobs.submit_job(spec)

    def validate_result(self, run_id: str) -> ValidationObservation:
        return self._jobs.validate_result(run_id)

    def build_candidate(self, cell_shape, supercell, defect, divacancy_variant, seed):
        return self._jobs.build_candidate(cell_shape, supercell, defect, divacancy_variant, seed)

    def get_job(self, run_id):
        return self._jobs.get_job(run_id)

    def analyze_result(self, run_ids):
        return self._jobs.analyze_result(run_ids)

    def analyze_completed(self, run_ids, store):
        from src.worker.agent_tools import analyze_completed
        return analyze_completed(run_ids, self._jobs, store)

    def read_artifact(self, artifact):
        return self._jobs.read_artifact(artifact)
