"""Li's real job-tools object for Tian's Toolbox(search=..., jobs=...)."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from pathlib import Path
import time
from uuid import uuid4

from src.contracts.schemas import (
    Artifact, CalcType, CheckResult, Correction, Defect, FailureClass, Job, SimulationSpec, ValidationObservation,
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

    def build_candidate(self, cell_shape: str, supercell: tuple[int, int], defect: Defect,
                        divacancy_variant: int | None, seed: int) -> Artifact:
        """Bounded geometry preview only: no property calculation or approval is implied."""
        import json
        from ase.io import write
        from src.science.structures import build_graphene_candidate

        # Reuse the shared limits/type checks; seed is recorded but sites are deterministic.
        spec = SimulationSpec(spec_id="candidate", plan_id="preview", calc_type="energy",
                              potential_id="tersoff_c", cell_shape=cell_shape, supercell=supercell,
                              defect=defect, divacancy_variant=divacancy_variant, seed=seed)
        check_supported(spec)
        atoms = build_graphene_candidate(cell_shape, spec.supercell, defect, divacancy_variant)
        run_id = "run-" + uuid4().hex[:16]
        directory = run_directory(self.runner.runtime_root, run_id)
        directory.mkdir(parents=True, mode=0o700)
        write(directory / "candidate.extxyz", atoms)
        (directory / "candidate.json").write_text(json.dumps(
            {"construction": atoms.info["construction"], "seed": seed,
             "status": "unrelaxed geometry preview; not a reusable checked run"}, indent=2) + "\n")
        outputs = []
        for name, kind in [("candidate.extxyz", "structure"), ("candidate.json", "data")]:
            artifact = Artifact(artifact_id=f"{run_id}:{name}", run_id=run_id, path=name,
                                kind=kind, check_status="unchecked", units={"length": "angstrom"},
                                sha256=hashlib.sha256((directory / name).read_bytes()).hexdigest())
            self.store.save_artifact(artifact)
            outputs.append(artifact)
        return outputs[0]

    def submit_job(self, spec: SimulationSpec) -> Job:
        spec = SimulationSpec.model_validate(spec.model_dump(mode="json"))
        plan = self.store.get_plan(spec.plan_id)
        if plan is None or plan.status != "approved":
            raise ValueError("The study plan must be approved before a job can run")
        expected = spec.model_dump(mode="json")
        if not any(s.model_dump(mode="json") == expected for s in plan.specs):
            raise ValueError("The requested calculation differs from the approved study plan")
        reuse = None
        if spec.input_structure_run_id:
            from src.science.reuse import prepare_reuse
            reuse = prepare_reuse(spec, self.store, self.runner.runtime_root)
        run_id = "run-" + uuid4().hex[:16]
        directory = run_directory(self.runner.runtime_root, run_id)
        job = Job(run_id=run_id, plan_id=spec.plan_id, spec_id=spec.spec_id, status="running",
                  started_at=datetime.now(timezone.utc), result_dir=str(directory))
        self.store.save_job(job)
        started = time.perf_counter()
        try:
            # Authorized but unsupported configurations are recorded as failures,
            # just like execution errors. Never launch an incompatible worker.
            check_supported(spec)
            if reuse is None:
                self.runner.run(spec, run_id)
            else:
                self.runner.run(spec, run_id, reuse=reuse)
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

    def read_artifact(self, artifact: Artifact) -> bytes:
        """Download only an unchanged, checked artifact already registered by these tools."""
        artifact = Artifact.model_validate(artifact)
        if artifact.check_status != "passed" or artifact not in self.store.list_artifacts(artifact.run_id):
            raise ValueError("Artifact is not a saved checked output")
        path = output_file(run_directory(self.runner.runtime_root, artifact.run_id), artifact.path)
        if path.stat().st_size > 8_000_000:
            raise ValueError("Artifact exceeds the download size limit")
        data = path.read_bytes()
        if not artifact.sha256 or hashlib.sha256(data).hexdigest() != artifact.sha256:
            raise ValueError("Saved artifact changed after its checks")
        return data

    def validate_result(self, run_id: str) -> ValidationObservation:
        job = self.get_job(run_id)
        if job.status not in {"succeeded", "failed"}:
            raise ValueError("A running job cannot be validated")
        directory = run_directory(self.runner.runtime_root, run_id)
        if job.status == "failed":
            corrections = []
            plan = self.store.get_plan(job.plan_id)
            spec = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
            if spec and spec.relax and spec.relax.relax_cell and spec.relax.minimizer == "fire":
                # Classify from the saved typed request, never from log/error text.
                repaired = spec.model_dump(mode="json")
                repaired["relax"]["minimizer"] = "cg"
                try:
                    check_supported(SimulationSpec.model_validate(repaired))
                except ValueError:
                    pass  # Another unsupported setting still prevents a safe repair.
                else:
                    corrections = [Correction.change_minimizer]
            observation = ValidationObservation(run_id=run_id, checks=[CheckResult(
                name="supported_configuration" if corrections else "execution", passed=False,
                failure_class=FailureClass.fixable if corrections else FailureClass.model_limitation,
                message=job.error or "Worker execution did not complete")], allowed_corrections=corrections)
        else:
            plan = self.store.get_plan(job.plan_id)
            spec = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
            if spec is None:
                raise ValueError("Saved plan/spec is unavailable for validation")
            if spec.calc_type == CalcType.strain_energy:
                from src.science.strain_validation import validate_strain
                observation = validate_strain(run_id, spec, directory)
            elif spec.calc_type == CalcType.md:
                from src.science.md_validation import validate_md
                observation = validate_md(run_id, spec, directory)
            else:
                observation = validate_graphene(run_id, spec, directory)
        self.store.save_validation(observation)
        if job.status == "succeeded":
            status = "passed" if observation.passed else "failed"
            names = [("initial.extxyz", "structure"), ("final.extxyz", "structure"),
                               ("initial.npz", "data"), ("final.npz", "data"), ("result.json", "data"),
                               ("execution.json", "data"), ("candidate.json", "data"),
                               ("log.lammps", "log"), ("in.lammps", "data")]
            if spec.input_structure_run_id:
                names.extend([("reuse.json", "data"), ("reuse_input.npz", "data")])
            if spec.calc_type == CalcType.strain_energy:
                names.append(("strain.npz", "data"))
                for i in range(spec.strain.points):
                    names.extend([(f"strain_{i:03d}.extxyz", "structure"), (f"strain_{i:03d}.log", "log")])
            if spec.calc_type == CalcType.md:
                names.extend([("md.npz", "data"), ("trajectory.extxyz", "structure")])
            for name, kind in names:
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
        """Analyze one checked calculation family; the graph bridge groups mixed studies."""
        kinds = set()
        calculations = []
        for run_id in run_ids:
            job = self.get_job(run_id)
            plan = self.store.get_plan(job.plan_id)
            calculation = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
            if calculation is None:
                raise ValueError("Saved plan/spec is unavailable for analysis")
            kinds.add(calculation.calc_type)
            calculations.append(calculation)
        if kinds == {CalcType.strain_energy}:
            from src.analysis.elasticity import analyze_elasticity
            return analyze_elasticity(run_ids, self.store, self.runner.runtime_root)
        if kinds == {CalcType.md}:
            from src.analysis.md import analyze_md
            return analyze_md(run_ids, self.store, self.runner.runtime_root)
        if CalcType.md in kinds:
            raise ValueError("Analyze MD histories separately from static energy/strain groups")
        if CalcType.strain_energy in kinds:
            raise ValueError("Analyze strain series separately from formation-energy reference groups")
        if kinds == {CalcType.energy} or all(s.defect == Defect.none for s in calculations):
            from src.analysis.snapshots import analyze_snapshots
            return analyze_snapshots(run_ids, self.store, self.runner.runtime_root)
        from src.analysis.energies import analyze_formation_energies

        return analyze_formation_energies(run_ids, self.store, self.runner.runtime_root)
