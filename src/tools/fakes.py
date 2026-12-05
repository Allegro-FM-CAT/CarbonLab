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
