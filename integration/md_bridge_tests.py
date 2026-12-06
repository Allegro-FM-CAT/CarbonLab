"""Optional MD agent-plan checks for the isolated combined app."""

import pytest
from pydantic import ValidationError

from integration.md_decider import MDProposal, build_md_plan
from src.contracts.schemas import SimulationSpec
from src.memory.recall import MemoryContext, ReusableRun
from src.ui.services import plan_rows


def memory():
    source = SimulationSpec(spec_id="source", plan_id="old-plan", calc_type="relax", potential_id="tersoff_c",
                            cell_shape="rectangular", supercell=(3, 3),
                            relax={"max_iterations": 500, "force_tolerance_eV_per_A": .001, "relax_cell": True})
    return MemoryContext(runs=[ReusableRun("run-0123456789abcdef", "old-study", source)])


def proposal():
    return {"calculations": [{"purpose": "short NVE numerical check", "input_structure_run_id": "run-0123456789abcdef",
                              "md": {"timestep_fs": .25, "temperature_K": 300, "thermostat_steps": 100, "nve_steps": 300}}],
            "rationale": "Use a saved checked structure to test numerical energy conservation."}


def test_md_plan_preserves_source_identity_and_displays_reviewable_settings():
    plan = build_md_plan("new", "Run short MD", MDProposal.model_validate(proposal()), [], memory())
    assert plan.status == "draft" and plan.specs[0].calc_type.value == "md"
    assert plan.specs[0].supercell == (3, 3) and plan.specs[0].relax is None
    row = plan_rows(plan.model_dump(mode="json"))[0]
    assert row["MD timestep (fs)"] == .25 and row["MD thermostat steps"] == 100 and row["MD NVE steps"] == 300
    assert row["saved structure"] == "run-0123456789abcdef"


@pytest.mark.parametrize("extra", [{"output_directory": "/outside"}, {"approved": True}, {"status": "approved"}])
def test_md_proposal_cannot_choose_paths_or_grant_approval(extra):
    data = proposal(); data.update(extra)
    with pytest.raises(ValidationError):
        MDProposal.model_validate(data)


def test_md_proposal_requires_recalled_source_and_valid_limits():
    data = proposal(); data["calculations"][0]["md"]["nve_steps"] = 1000
    with pytest.raises(ValidationError): MDProposal.model_validate(data)
    with pytest.raises(ValueError, match="recalled"):
        build_md_plan("new", "Run MD", MDProposal.model_validate(proposal()), [], MemoryContext())
