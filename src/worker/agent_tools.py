"""Analysis bridge for Tian's existing graph; it does not create another controller."""

import hashlib
import json

from src.contracts.schemas import CalcType
from src.security.paths import output_file, run_directory


def analyze_completed(run_ids, jobs, store):
    """Only this study's checked results are grouped; failed trials remain in its trace."""
    groups = {"relax": [], "energy": [], "strain_energy": [], "md": []}
    for rid in dict.fromkeys(run_ids):
        job, obs = store.get_job(rid), store.get_validation(rid)
        if job is None or job.status != "succeeded" or obs is None or not obs.passed:
            continue
        plan = store.get_plan(job.plan_id)
        spec = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
        if spec is not None:
            groups[spec.calc_type.value].append(rid)
    artifacts, errors, facts, directional_differences = [], [], {}, []
    for kind, ids in groups.items():
        if not ids:
            continue
        if kind == CalcType.strain_energy.value:
            from src.analysis.elasticity import analyze_elasticity_groups

            produced, group_errors, differences = analyze_elasticity_groups(ids, store, jobs.runner.runtime_root)
            artifacts.extend(produced)
            errors.extend(group_errors)
            directional_differences.extend(differences)
            continue
        try:
            produced = jobs.analyze_result(ids)
            artifacts.extend(produced)
            for artifact in produced:
                if artifact.path != "formation_energy.json":
                    continue
                path = output_file(run_directory(jobs.runner.runtime_root, artifact.run_id), artifact.path)
                if artifact.sha256 != hashlib.sha256(path.read_bytes()).hexdigest():
                    raise ValueError("Analysis artifact changed before reporting")
                row = json.loads(path.read_text())
                if row["run_id"] != artifact.run_id or row["reference_run_id"] not in ids:
                    raise ValueError("Formation analysis has an unexpected producing/reference run")
                facts[artifact.run_id] = {
                    "values": {"formation_energy_eV": float(row["formation_energy_eV"])},
                    "units": {"formation_energy_eV": "eV/defect"},
                    "reference_run_id": row["reference_run_id"],
                }
        except (ValueError, OSError) as error:
            errors.append(f"{kind} analysis: {error}")
    return {"artifacts": [a.model_dump(mode="json") for a in artifacts], "errors": errors, "facts": facts,
            "directional_differences": directional_differences}
