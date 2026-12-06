"""Check Li's measured retry permission against Tian's actual correction implementation."""

import pytest

from test_worker import RUN, result_files, spec
from src.agent.corrections import CorrectionNotApplicable, apply_correction
from src.contracts.schemas import Correction, SimulationSpec
from src.science.validation import validate_graphene


@pytest.mark.parametrize("budget,expected", [(200, 400), (300, 500)])
def test_improving_relaxation_can_request_a_bounded_rerun(tmp_path, budget, expected):
    data = spec().model_dump(mode="json")
    data["relax"].update(max_iterations=budget, minimizer="sd")
    old = SimulationSpec.model_validate(data)
    result_files(tmp_path, calculation=old, iterations=70, force=.02)
    observation = validate_graphene(RUN, old, tmp_path)
    assert not observation.passed and Correction.increase_iterations in observation.allowed_corrections
    new = apply_correction(old, Correction.increase_iterations, "new-spec", "new-plan")
    assert new.relax.max_iterations == expected
    old_settings = old.model_dump(exclude={"spec_id", "plan_id"})
    old_settings["relax"]["max_iterations"] = expected
    assert new.model_dump(exclude={"spec_id", "plan_id"}) == old_settings


def test_both_sides_refuse_an_iteration_increase_at_the_global_cap(tmp_path):
    old = spec()
    result_files(tmp_path, calculation=old, iterations=70, force=.02)
    observation = validate_graphene(RUN, old, tmp_path)
    assert not observation.passed and Correction.increase_iterations not in observation.allowed_corrections
    with pytest.raises(CorrectionNotApplicable, match="changes nothing"):
        apply_correction(old, Correction.increase_iterations, "new-spec", "new-plan")


def test_recorded_unsupported_worker_request_has_a_compatible_agent_repair(tmp_path):
    from types import SimpleNamespace
    from test_worker import save_plan
    from src.memory.store import InMemoryStore
    from src.science.relax import check_supported
    from src.worker.job_tools import PhysicsJobTools

    data = spec().model_dump(mode="json")
    data["relax"]["minimizer"] = "fire"
    old = SimulationSpec.model_validate(data)
    store = InMemoryStore()
    save_plan(store, old)
    calls = []
    def forbidden_runner(*args):
        calls.append(args)
        raise AssertionError("An unsupported configuration must never reach the worker")
    tools = PhysicsJobTools(store, SimpleNamespace(runtime_root=tmp_path, run=forbidden_runner))
    job = tools.submit_job(old)
    observation = tools.validate_result(job.run_id)
    assert not calls
    assert job.status == "failed" and observation.allowed_corrections == [Correction.change_minimizer]
    corrected = apply_correction(old, observation.allowed_corrections[0], "new-spec", "new-plan")
    assert corrected.relax.minimizer == "cg" and corrected.relax.relax_cell
    check_supported(corrected)
