"""Every valid example must parse; every invalid example must be rejected.

Run: pytest -q
"""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from src.contracts.schemas import MODEL_BY_PREFIX
from src.memory.store import InMemoryStore
from src.contracts.schemas import CalcType, Job, PlanRevision, ValidationObservation
from src.tools import fakes

EXAMPLES = Path(__file__).resolve().parents[1] / "src" / "contracts" / "examples"


def _model_for(path: Path):
    for prefix, model in MODEL_BY_PREFIX.items():
        if path.stem.startswith(prefix):
            return model
    raise AssertionError(f"no model for example {path.name}")


@pytest.mark.parametrize("path", sorted((EXAMPLES / "valid").glob("*.json")), ids=lambda p: p.name)
def test_valid_examples_parse(path):
    _model_for(path).model_validate(json.loads(path.read_text()))


@pytest.mark.parametrize("path", sorted((EXAMPLES / "invalid").glob("*.json")), ids=lambda p: p.name)
def test_invalid_examples_rejected(path):
    with pytest.raises(ValidationError):
        _model_for(path).model_validate(json.loads(path.read_text()))


def test_fake_loop_and_memory_roundtrip():
    """The fakes give a failed check first, then a pass: enough to build the correction loop."""
    plan = PlanRevision.model_validate(json.loads((EXAMPLES / "valid" / "plan_revision.json").read_text()))
    store = InMemoryStore()
    store.save_plan(plan)
    job = fakes.submit_job(plan.specs[0])
    store.save_job(job)
    first = fakes.validate_result(job.run_id, fail_first=True)
    assert not first.passed and first.allowed_corrections
    second = fakes.validate_result(job.run_id, fail_first=False)
    store.save_validation(second)
    found = store.find_experiments(calc_type=CalcType.strain_energy)
    assert [j.run_id for j in found] == [job.run_id]
