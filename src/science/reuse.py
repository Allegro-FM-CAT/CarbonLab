"""Checked run-ID reuse. No model-selected filename or extra container mount is accepted."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

from ase import Atoms
import numpy as np
from pydantic import BaseModel, ConfigDict, Field, FiniteFloat

from src.contracts.schemas import CalcType, SimulationSpec
from src.science.potential import load_carbon_potential
from src.science.structures import CandidateMetadata, build_graphene_candidate
from src.security.paths import output_file, run_directory


class ReuseManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_run_id: str = Field(pattern=r"^run-[0-9a-f]{16}$")
    source_spec: SimulationSpec
    source_final_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    source_result_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    source_image_id: str = Field(pattern=r"^sha256:[a-f0-9]{64}$")
    potential_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    construction: CandidateMetadata
    initial_lattice_constant_A: FiniteFloat = Field(gt=0)
    vacuum_padding_A: FiniteFloat = Field(gt=0)


def check_identity(old: SimulationSpec, new: SimulationSpec) -> None:
    if old.calc_type != CalcType.relax or old.relax is None:
        raise ValueError("Reuse requires a checked relaxation, not an energy/strained snapshot")
    for field in ("defect", "divacancy_variant", "cell_shape", "supercell", "potential_id", "rules_version"):
        if getattr(old, field) != getattr(new, field):
            raise ValueError(f"Saved structure has a different {field}")
    # MD preserves the actual saved cell instead of requesting a new cell optimization.
    if new.calc_type != CalcType.md and old.relax.relax_cell != bool(new.relax and new.relax.relax_cell):
        raise ValueError("Saved structure uses a different fixed-cell/zero-stress convention")


@dataclass(frozen=True)
class ReuseInput:
    manifest: ReuseManifest
    snapshot: bytes

    def write(self, directory: Path) -> None:
        if hashlib.sha256(self.snapshot).hexdigest() != self.manifest.source_final_sha256:
            raise ValueError("Saved structure changed before staging")
        (directory / "reuse_input.npz").write_bytes(self.snapshot)
        (directory / "reuse.json").write_text(self.manifest.model_dump_json(indent=2) + "\n")


def prepare_reuse(new: SimulationSpec, store, runtime_root: Path) -> ReuseInput:
    """Host guard: check durable records, hashes, numerical checks, and then capture exact bytes.

    The old image may differ from the current one: this is a starting geometry, whose
    energy/forces are recomputed. Its image and potential hash remain in the provenance.
    """
    from src.science.validation import validate_graphene
    from src.worker.results import WorkerResult

    rid = new.input_structure_run_id
    if rid is None:
        raise ValueError("No saved run was requested")
    directory = run_directory(runtime_root, rid)
    job, obs = store.get_job(rid), store.get_validation(rid)
    if (job is None or job.run_id != rid or job.status != "succeeded" or obs is None
            or obs.run_id != rid or not obs.passed or obs.rules_version != new.rules_version):
        raise ValueError("Saved structure needs a successful job and passing current validation")
    plan = store.get_plan(job.plan_id)
    old = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
    if old is None or plan.status not in {"approved", "superseded"}:
        raise ValueError("Saved structure has no approved historical plan/spec")
    check_identity(old, new)
    artifacts = {a.path: a for a in store.list_artifacts(rid)}
    names = ["initial.npz", "final.npz", "result.json", "execution.json", "candidate.json"]
    if old.input_structure_run_id:
        names += ["reuse.json", "reuse_input.npz"]
    captured = {}
    for name in names:
        path = output_file(directory, name)
        if path.stat().st_size > 8_000_000:
            raise ValueError("Saved reuse file exceeds its size limit")
        data = path.read_bytes()
        artifact = artifacts.get(name)
        if (artifact is None or artifact.run_id != rid or not artifact.sha256
                or artifact.sha256 != hashlib.sha256(data).hexdigest()
                or (name != "initial.npz" and artifact.check_status != "passed")):
            raise ValueError(f"Saved reuse file changed, is unchecked, or lacks a hash: {name}")
        captured[name] = data
    fresh = validate_graphene(rid, old, directory)
    if not fresh.passed:
        raise ValueError("Saved structure no longer passes the numerical/isolation checks")
    # Reject a concurrent edit during the fresh numerical check, too.
    if any(output_file(directory, name).read_bytes() != data for name, data in captured.items()):
        raise ValueError("Saved structure changed during validation")
    meta = WorkerResult.model_validate_json(captured["result.json"])
    if meta.format_version != "phase3.1" or meta.construction is None:
        raise ValueError("Reuse requires the current relaxation construction metadata")
    execution = json.loads(captured["execution.json"])
    manifest = ReuseManifest(
        source_run_id=rid, source_spec=old,
        source_final_sha256=hashlib.sha256(captured["final.npz"]).hexdigest(),
        source_result_sha256=hashlib.sha256(captured["result.json"]).hexdigest(),
        source_image_id=execution["image_id"], potential_sha256=meta.potential_sha256,
        construction=meta.construction, initial_lattice_constant_A=meta.initial_lattice_constant_A,
        vacuum_padding_A=meta.vacuum_padding_A)
    return ReuseInput(manifest, captured["final.npz"])


def load_reuse(spec: SimulationSpec, directory: Path) -> tuple[Atoms, ReuseManifest]:
    """Worker/verifier guard of the fixed-name staged input; never follows the source path."""
    from src.science.validation import load_snapshot

    path = output_file(directory, "reuse.json")
    if path.stat().st_size > 65536:
        raise ValueError("Reuse metadata exceeds its size limit")
    manifest = ReuseManifest.model_validate_json(path.read_bytes())
    if manifest.source_run_id != spec.input_structure_run_id:
        raise ValueError("Reuse input differs from the approved source run")
    check_identity(manifest.source_spec, spec)
    if manifest.potential_sha256 != load_carbon_potential(spec.potential_id).sha256:
        raise ValueError("Saved structure uses different potential parameters")
    expected = build_graphene_candidate(spec.cell_shape, spec.supercell, spec.defect,
                                       spec.divacancy_variant, manifest.initial_lattice_constant_A,
                                       manifest.vacuum_padding_A)
    if manifest.construction.model_dump(mode="json") != expected.info["construction"]:
        raise ValueError("Reuse construction differs from the requested system")
    snapshot_path = output_file(directory, "reuse_input.npz")
    if snapshot_path.stat().st_size > 8_000_000 or hashlib.sha256(snapshot_path.read_bytes()).hexdigest() != manifest.source_final_sha256:
        raise ValueError("Saved structure hash changed")
    data = load_snapshot(directory, "reuse_input", len(expected))
    if data.get("parent_index", np.array([])).tolist() != manifest.construction.parent_indices:
        raise ValueError("Saved structure has a different parent atom map")
    cell = data["cell_A"]
    if (not np.allclose(cell[2], expected.cell.array[2], atol=1e-8, rtol=0)
            or not np.allclose(cell[:2, 2], 0, atol=1e-8, rtol=0)):
        raise ValueError("Saved structure has a different vacuum/boundary convention")
    atoms = Atoms(numbers=data["atomic_numbers"], positions=data["positions_A"],
                  cell=cell, pbc=[True, True, False])
    atoms.new_array("parent_index", data["parent_index"].copy())
    atoms.info["construction"] = manifest.construction.model_dump(mode="json")
    return atoms, manifest
