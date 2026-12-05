"""Li's real job-tools object for Tian's Toolbox(search=..., jobs=...)."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from pathlib import Path
import time
from uuid import uuid4

from src.contracts.schemas import (
    Artifact, CheckResult, FailureClass, Job, SimulationSpec, ValidationObservation,
)
from src.memory.store import ExperimentStore
from src.science.relax import check_supported
from src.science.validation import validate_graphene
from src.security.paths import output_file, run_directory
from src.worker.runner import DockerRunner


class PhysicsJobTools:
    is_fake = False

    def __init__(self, store: ExperimentStore, runner: DockerRunner | None = None) -> None:
        self.store = store
        self.runner = runner or DockerRunner()

    def submit_job(self, spec: SimulationSpec) -> Job:
        spec = SimulationSpec.model_validate(spec.model_dump(mode="json"))
        check_supported(spec)
        plan = self.store.get_plan(spec.plan_id)
        if plan is None or plan.status != "approved":
            raise ValueError("The study plan must be approved before a job can run")
        expected = spec.model_dump(mode="json")
        if not any(s.model_dump(mode="json") == expected for s in plan.specs):
            raise ValueError("The requested calculation differs from the approved study plan")
        run_id = "run-" + uuid4().hex[:16]
        directory = run_directory(self.runner.runtime_root, run_id)
        job = Job(run_id=run_id, plan_id=spec.plan_id, spec_id=spec.spec_id, status="running",
                  started_at=datetime.now(timezone.utc), result_dir=str(directory))
        self.store.save_job(job)
        started = time.perf_counter()
        try:
            self.runner.run(spec, run_id)
            job = job.model_copy(update={"status": "succeeded"})
        except Exception as error:
            job = job.model_copy(update={"status": "failed", "error": str(error)[:2000]})
        job = job.model_copy(update={"finished_at": datetime.now(timezone.utc),
                                     "wall_seconds": time.perf_counter() - started})
        self.store.save_job(job)
        return job

    def get_job(self, run_id: str) -> Job:
        job = self.store.get_job(run_id)
        if job is None:
            raise ValueError("Unknown worker run ID")
        return job

    def validate_result(self, run_id: str) -> ValidationObservation:
        job = self.get_job(run_id)
        if job.status not in {"succeeded", "failed"}:
            raise ValueError("A running job cannot be validated")
        directory = run_directory(self.runner.runtime_root, run_id)
        if job.status == "failed":
            observation = ValidationObservation(run_id=run_id, checks=[CheckResult(
                name="execution", passed=False, failure_class=FailureClass.model_limitation,
                message=job.error or "Worker execution did not complete")])
        else:
            plan = self.store.get_plan(job.plan_id)
            spec = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
            if spec is None:
                raise ValueError("Saved plan/spec is unavailable for validation")
            observation = validate_graphene(run_id, spec, directory)
        self.store.save_validation(observation)
        if job.status == "succeeded":
            status = "passed" if observation.passed else "failed"
            for name, kind in [("initial.extxyz", "structure"), ("final.extxyz", "structure"),
                               ("initial.npz", "data"), ("final.npz", "data"), ("result.json", "data"),
                               ("execution.json", "data"), ("candidate.json", "data"),
                               ("log.lammps", "log"), ("in.lammps", "data")]:
                try:
                    path = output_file(directory, name, required=False)
                except ValueError:
                    continue  # A refused path is never read or published as an artifact.
                if path.is_file():
                    self.store.save_artifact(Artifact(
                        artifact_id=f"{run_id}:{name}", run_id=run_id, path=name, kind=kind,
                        check_status="unchecked" if name.startswith("initial.") or kind == "log" else status,
                        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                        units={"energy": "eV", "length": "angstrom", "force": "eV/angstrom"},
                    ))
        return observation

    def analyze_result(self, run_ids: list[str]) -> list[Artifact]:
        """Formation energies and plots from explicitly supplied, checked reference/defect runs."""
        from src.analysis.energies import analyze_formation_energies

        return analyze_formation_energies(run_ids, self.store, self.runner.runtime_root)
