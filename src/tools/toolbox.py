"""Combine tool implementations into the toolbox the agent graph uses (owner: shared).

The graph needs `search_evidence`, `submit_job` and `validate_result`. Each comes from
whichever implementation is ready: real paper search (Tian) can be combined with FAKE
jobs/checks until Li's worker is merged. The toolbox is marked fake if ANY part is fake,
so traces and notebook entries stay labeled.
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
