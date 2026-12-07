"""FAKE tool responses for building the agent before the real tools exist.

Every value here is EXAMPLE DATA, not a measured result. Never use these in the demo,
the evaluation or the report. They load the files in src/contracts/examples/valid/.
"""

from __future__ import annotations

import json
from pathlib import Path

from src.contracts.schemas import Evidence, Job, SimulationSpec, ValidationObservation

EXAMPLES = Path(__file__).resolve().parents[1] / "contracts" / "examples" / "valid"
FAKE_LABEL = "FAKE-EXAMPLE-DATA"


def _load(name: str) -> dict:
    return json.loads((EXAMPLES / name).read_text())


def search_evidence(query: str, study_id=None, top_k: int = 5) -> list[Evidence]:
    return [Evidence.model_validate(_load("evidence.json"))]


def submit_job(spec: SimulationSpec) -> Job:
    data = _load("job_succeeded.json")
    data.update(plan_id=spec.plan_id, spec_id=spec.spec_id, run_id=f"{FAKE_LABEL}-{spec.spec_id}")
    return Job.model_validate(data)


def validate_result(run_id: str, fail_first: bool = True) -> ValidationObservation:
    """Returns a failed strain-fit check first, so the self-correction loop can be built."""
    name = "validation_fail_fit.json" if fail_first else "validation_pass.json"
    data = _load(name)
    data["run_id"] = run_id
    return ValidationObservation.model_validate(data)


class FakeToolbox:
    """FAKE tools bundled for the agent graph (same methods as the real toolbox will have).

    `validate_result` fails the strain-fit check on a strain_energy run whose window is wider than
    `wide_window` (like the real anharmonic failure), at most `fail_times` times, then passes.
    It must depend on the setting: a fake that failed any first run taught the memory a false
    lesson ("0.01 failed") in a real-model test on 2026-12-05. Every result is EXAMPLE DATA.
    """

    is_fake = True
    label = FAKE_LABEL

    def __init__(self, fail_times: int = 1, wide_window: float = 0.02) -> None:
        self.fail_times = fail_times
        self.wide_window = wide_window
        self.failed = 0
        self.spec_by_run: dict[str, SimulationSpec] = {}

    def search_evidence(self, query: str, study_id=None, top_k: int = 5) -> list[Evidence]:
        return search_evidence(query, study_id, top_k)

    def submit_job(self, spec: SimulationSpec) -> Job:
        job = submit_job(spec)
        self.spec_by_run[job.run_id] = spec
        return job

    def validate_result(self, run_id: str) -> ValidationObservation:
        spec = self.spec_by_run.get(run_id)
        too_wide = spec is not None and spec.strain is not None and spec.strain.max_strain_fraction > self.wide_window
        fail = too_wide and self.failed < self.fail_times
        self.failed += int(fail)
        return validate_result(run_id, fail_first=fail)
