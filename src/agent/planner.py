"""Initial study plan (owner: Tian).

TEMPORARY: a fixed template, so the loop can be built before LLM planning exists. It
deliberately starts with a +/-5% strain window, the "natural failure" from PLAN_FINAL.md
Section 5.2 (the strain-fit check is expected to fail and be corrected). Every setting is
labeled "default" in settings_provenance until planning uses retrieved evidence.
"""

from __future__ import annotations

from src.contracts.schemas import Evidence, PlanRevision

PLANNER_VERSION = "template-v0"


def initial_plan(study_id: str, question: str, evidence: list[Evidence]) -> PlanRevision:
    plan_id = f"{study_id}-plan-0"
    spec = {
        "spec_id": f"{study_id}-strain-pristine-ac",
        "plan_id": plan_id,
        "calc_type": "strain_energy",
        "potential_id": "tersoff_c",
        "defect": "none",
        "cell_shape": "rectangular",
        "supercell": [4, 4],
        "seed": 0,
        "relax": {"max_iterations": 500, "force_tolerance_eV_per_A": 0.01},
        "strain": {"direction": "armchair", "points": 7, "max_strain_fraction": 0.05},
    }
    return PlanRevision.model_validate(
        {
            "study_id": study_id,
            "plan_id": plan_id,
            "question": question,
            "specs": [spec],
            "settings_provenance": {
                "potential_id": "default",
                "supercell": "default",
                "strain.points": "default",
                "strain.max_strain_fraction": "default",
                "relax.force_tolerance_eV_per_A": "default",
            },
            "evidence_ids": [e.evidence_id for e in evidence],
            "estimated_jobs": 1,
            "estimated_minutes": 1.5,
            "status": "draft",
        }
    )
