"""Settings prescribed by the request are read by code and enforced on the first plan (live pilot finding)."""

from __future__ import annotations

import pytest

from src.agent.planner import PlanRejected, build_plan
from src.agent.prescribed import extract
from tests.test_planner import EV, calc, proposal

COMMON = ("Use rectangular 3x3 parent cells, seven strain points, force tolerance 0.001 eV/angstrom, CG with up "
          "to 500 iterations, in-plane cell relaxation and the fixed vacuum. Use +/-1% strain unless another "
          "window is explicitly requested.")
I1 = "Relax pristine graphene and a single-vacancy sheet in the same cell ... " + COMMON
I2 = "Compute the 0 K Young's modulus of pristine graphene along the armchair direction using a +/-5% strain window. " + COMMON
S1 = ("Compute the single-vacancy formation energy of graphene with a primitive 4x4 parent cell at fixed pristine "
      "lattice (relax_cell=false). Relax atomic positions with CG up to 500 iterations and force tolerance 0.001 eV/angstrom.")
G2 = "Compute the Young's modulus of a 30x30 graphene supercell using 25 strain points up to 10% strain."


LIVE_MODULUS = ("Compute the 0 K armchair Young’s modulus of pristine graphene with a single strain-series job. "
                "Use a rectangular 3×3 cell, seven points over ±1% strain, CG with up to 500 iterations, a force "
                "tolerance of 0.001 eV/angstrom, in-plane relaxation and fixed vacuum.")


def test_extract_li_task_prompts():
    p = extract(I1)
    assert (p.cell_shape, p.supercell, p.strain_points, p.max_strain_fraction) == ("rectangular", (3, 3), 7, 0.01)
    assert (p.force_tolerance, p.minimizer, p.max_iterations, p.relax_cell) == (0.001, "cg", 500, True)
    assert extract(I2).max_strain_fraction == 0.05  # explicit window wins over the default
    s1 = extract(S1)
    assert (s1.cell_shape, s1.supercell, s1.relax_cell, s1.force_tolerance) == ("primitive", (4, 4), False, 0.001)
    g2 = extract(G2)  # beyond the limits: not enforced, the model may decline or scale down
    assert g2.supercell is None and g2.strain_points is None and g2.max_strain_fraction is None
    assert extract("Plan a study of how the divacancy arrangement changes stiffness.").provenance_keys() == set()


def _strain(**over):
    base = dict(purpose="modulus", calc_type="strain_energy", cell_shape="rectangular", supercell_nx=3, supercell_ny=3,
                strain_direction="armchair", strain_points=7, max_strain_fraction=0.01,
                force_tolerance_eV_per_A=0.001, minimizer="cg", max_iterations=500, relax_cell=True)
    return calc(**{**base, **over})


def test_prescribed_settings_are_applied_by_code():
    # Pilot/v1: the agent planned 4x4 at 0.01 for a request that said 3x3 at 0.001. v2/v3: refusing and asking the
    # model to fix it failed repeatedly. Code now fills the requested values in.
    plan = build_plan("st", I1, proposal([_strain(supercell_nx=4, supercell_ny=4, force_tolerance_eV_per_A=0.01),
                                          calc(purpose="pristine relax", cell_shape="primitive", supercell_nx=5,
                                               supercell_ny=5),
                                          calc(purpose="sv relax", defect="single_vacancy", cell_shape="primitive",
                                               supercell_nx=5, supercell_ny=5, minimizer="sd")]), EV)
    strain, _, relax = plan.specs
    assert (strain.cell_shape, tuple(strain.supercell), strain.relax.force_tolerance_eV_per_A) == ("rectangular", (3, 3), 0.001)
    assert (relax.cell_shape, tuple(relax.supercell), relax.relax.minimizer, relax.relax.max_iterations) == ("rectangular", (3, 3), "cg", 500)
    assert relax.strain is None  # strain settings only go to strain_energy calculations
    assert plan.settings_provenance["supercell"] == "user" and plan.settings_provenance["relax.force_tolerance_eV_per_A"] == "user"
    i2 = build_plan("st", I2, proposal([_strain(max_strain_fraction=0.01)]), EV)
    assert i2.specs[0].strain.max_strain_fraction == 0.05  # the explicit window wins
    g2 = build_plan("st", G2, proposal([_strain(supercell_nx=4, supercell_ny=4)]), EV)
    assert tuple(g2.specs[0].supercell) == (4, 4)  # beyond-limit prescriptions are not applied


def test_live_modulus_phrasing_overrides_conflicting_model_values():
    plan = build_plan("st", LIVE_MODULUS, proposal([
        _strain(strain_direction="zigzag", strain_points=9, max_strain_fraction=0.05, relax_cell=False)
    ]), EV)
    [spec] = plan.specs
    assert (spec.strain.direction, spec.strain.points, spec.strain.max_strain_fraction) == ("armchair", 7, 0.01)
    assert spec.relax.relax_cell is True
    assert {key for key, source in plan.settings_provenance.items() if source == "user"} == {
        "cell_shape", "supercell", "strain.direction", "strain.points", "strain.max_strain_fraction",
        "relax.relax_cell", "relax.force_tolerance_eV_per_A", "relax.minimizer", "relax.max_iterations",
    }


def test_two_directions_do_not_become_one_global_setting():
    question = ("Compare armchair using seven points over ±1% strain and zigzag using nine points over ±2% strain "
                "in a rectangular 3×3 cell.")
    plan = build_plan("st", question, proposal([
        _strain(), _strain(strain_direction="zigzag", strain_points=9, max_strain_fraction=0.02),
    ]), EV)
    assert [(s.strain.direction, s.strain.points, s.strain.max_strain_fraction) for s in plan.specs] == [
        ("armchair", 7, 0.01), ("zigzag", 9, 0.02),
    ]
    assert not extract(question).provenance_keys() & {"strain.direction", "strain.points", "strain.max_strain_fraction"}


def test_no_prescription_no_constraint():
    assert build_plan("st", "What is graphene's modulus?", proposal([_strain(supercell_nx=4, supercell_ny=4)]), EV)


def test_explicit_request_wins_over_a_known_failure(tmp_path):
    from tests.test_memory_recall import _memory_with_relax

    _, memory = _memory_with_relax(tmp_path)  # memory: 0.05 failed the fit, 0.01 passed
    req = "Compute the zigzag modulus using a +/-5% strain window."
    plan = build_plan("st", req, proposal([_strain(strain_direction="zigzag", max_strain_fraction=0.05,
                                                   supercell_nx=4, supercell_ny=4, force_tolerance_eV_per_A=0.01)]),
                      EV, memory)
    assert plan.specs[0].strain.max_strain_fraction == 0.05 and plan.settings_provenance["strain.max_strain_fraction"] == "user"
    with pytest.raises(PlanRejected, match="in earlier study"):  # not requested: memory still blocks it
        build_plan("st", "Compute the zigzag modulus.", proposal([_strain(strain_direction="zigzag", max_strain_fraction=0.05,
                                                                          supercell_nx=4, supercell_ny=4,
                                                                          force_tolerance_eV_per_A=0.01)]), EV, memory)


def test_safety_net_lists_every_mismatch():
    from src.agent.prescribed import mismatches
    from src.contracts.schemas import SimulationSpec

    spec = build_plan("st", "no prescription", proposal([_strain(supercell_nx=4, supercell_ny=4,
                                                                 force_tolerance_eV_per_A=0.01)]), EV).specs[0]
    wrong = mismatches(extract(I1), SimulationSpec.model_validate(spec.model_dump(mode="json")))
    assert any("supercell" in w for w in wrong) and any("force_tolerance" in w for w in wrong)


def test_required_settings_reach_the_planning_prompt():
    # Scored run v2 (S2): the model believed a rectangular 3x3 cell had 18 atoms and declined.
    from src.agent.decider import LLMDecider
    from src.agent.llm import LLMSession
    from tests.stubs import StubChatModel

    stub = StubChatModel([])
    LLMDecider(LLMSession(stub), plan_attempts=1).propose_plan("st", I1, EV)
    prompt = stub.prompts[0][1].content
    assert "Required settings from the request" in prompt
    assert "rectangular, supercell_nx 3, supercell_ny 3 (36 atoms before removal; allowed for pristine and defect" in prompt
    assert "force_tolerance_eV_per_A 0.001" in prompt


def test_live_relax_acceptance_preserves_requested_minimizer_with_old_failure():
    from src.agent.decider import LLMDecider
    from src.agent.llm import LLMSession
    from src.memory.recall import MemoryContext
    from tests.stubs import StubChatModel

    question = ("Relax pristine graphene in a rectangular 3x3 parent cell with in-plane cell relaxation and "
                "fixed vacuum. Use CG, at most 500 iterations, and force tolerance 0.001 eV/angstrom. "
                "Explain the result with citations.")
    memory = MemoryContext(fixes=[{"calc_type": "relax", "changed": {"relax.minimizer": ["cg", "sd"]},
                                   "failed_checks": ["max_force"], "study_id": "previous", "failed_run_id": "old"}])
    plan = build_plan("st", question, proposal([calc(minimizer="sd", max_iterations=200)]), EV, memory)
    [spec] = plan.specs
    assert (spec.relax.minimizer, spec.relax.max_iterations) == ("cg", 500)
    assert plan.settings_provenance["relax.minimizer"] == plan.settings_provenance["relax.max_iterations"] == "user"

    stub = StubChatModel([])
    LLMDecider(LLMSession(stub), plan_attempts=1).propose_plan("st", question, EV, memory)
    prompt = stub.prompts[0][1].content
    assert "minimizer cg" in prompt and "max_iterations 500" in prompt
    assert "If the user explicitly asks for that value, honor it" in prompt


def test_explicit_minimizer_names_and_iteration_limit():
    assert extract("Relax using the conjugate-gradient minimizer.").minimizer == "cg"
    assert extract("Relax using steepest descent.").minimizer == "sd"
    assert extract("Compare two relaxations, one with CG and one with SD.").minimizer is None
    assert extract("Relax with CG, at most 501 iterations.").max_iterations is None
