"""settings_provenance accepts "memory" (issue #1), old plans still load, unknown labels are rejected."""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from src.contracts.schemas import PlanRevision

PLAN = Path(__file__).resolve().parents[1] / "src" / "contracts" / "examples" / "valid" / "plan_revision.json"


def _plan(**provenance):
    data = json.loads(PLAN.read_text())
    if provenance:
        data["settings_provenance"] = provenance
    return data


def test_old_plan_still_loads():
    p = PlanRevision.model_validate(_plan())
    assert set(p.settings_provenance.values()) <= {"literature", "user", "default"}


def test_memory_label_is_accepted_and_round_trips():
    p = PlanRevision.model_validate(_plan(**{"strain.max_strain_fraction": "memory", "potential_id": "default"}))
    assert PlanRevision.model_validate_json(p.model_dump_json()).settings_provenance["strain.max_strain_fraction"] == "memory"


@pytest.mark.parametrize("label", ["guess", "MEMORY", "llm", ""])
def test_unknown_labels_are_rejected(label):
    with pytest.raises(ValidationError):
        PlanRevision.model_validate(_plan(**{"supercell": label}))
