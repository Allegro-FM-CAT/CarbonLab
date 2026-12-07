"""Geometry, scientific-reference and output-integrity tests for the vacancy tools."""

import copy
from dataclasses import replace
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from src.analysis.energies import analyze_formation_energies, check_comparison, formation_energy_eV, load_checked_run
from src.contracts.schemas import Artifact, Job, PlanRevision, SimulationSpec
from src.memory.store import InMemoryStore
from src.science.potential import load_carbon_potential
from src.science.relax import check_supported
from src.science.structures import EQUILIBRIUM_LATTICE_A, build_graphene_candidate
from src.science.validation import validate_graphene
from src.worker.results import IsolationEvidence, WorkerResult


def spec(defect="none", variant=None, size=(4, 4), **relax):
    return SimulationSpec(spec_id=f"{defect}-{variant}", plan_id="p", calc_type="relax",
                          potential_id="tersoff_c", defect=defect, divacancy_variant=variant,
                          supercell=size, seed=42,
                          relax={"max_iterations": 500, "force_tolerance_eV_per_A": 0.01,
                                 "relax_cell": False, "minimizer": "cg", **relax})


@pytest.mark.parametrize("shape,size", [("primitive", (4, 4)), ("primitive", (6, 6)), ("rectangular", (3, 3))])
def test_vacancy_counts_and_parent_maps(shape, size):
    parent = build_graphene_candidate(shape, size)
    for defect, variant, removed in [("single_vacancy", None, 1), ("divacancy", 0, 2), ("divacancy", 1, 2)]:
        atoms = build_graphene_candidate(shape, size, defect, variant)
        info = atoms.info["construction"]
        assert len(atoms) == len(parent) - removed
        assert set(info["parent_indices"]) | set(info["removed_parent_indices"]) == set(range(len(parent)))
        assert not set(info["parent_indices"]) & set(info["removed_parent_indices"])
        assert np.array_equal(atoms.pbc, [True, True, False])
        assert np.array_equal(atoms.cell.array, parent.cell.array)


def test_seeded_and_unseeded_divacancies_use_same_missing_atoms_but_different_positions():
    bare = build_graphene_candidate(defect="divacancy", divacancy_variant=0)
    seeded = build_graphene_candidate(defect="divacancy", divacancy_variant=1)
    assert bare.info["construction"]["removed_parent_indices"] == seeded.info["construction"]["removed_parent_indices"]
    assert np.array_equal(bare.arrays["parent_index"], seeded.arrays["parent_index"])
    assert not np.allclose(bare.positions, seeded.positions)
    assert np.allclose(seeded.positions, build_graphene_candidate(defect="divacancy", divacancy_variant=1).positions)
    lookup = {int(p): i for i, p in enumerate(seeded.arrays["parent_index"])}
    for a, b in seeded.info["construction"]["seeded_bond_parent_pairs"]:
        assert seeded.get_distance(lookup[a], lookup[b], mic=True) == pytest.approx(1.65)
        assert bare.get_distance(lookup[a], lookup[b], mic=True) == pytest.approx(EQUILIBRIUM_LATTICE_A)


@pytest.mark.parametrize("calculation", [spec("divacancy", 2), spec("single_vacancy", size=(2, 8)),
                                         spec("single_vacancy", size=(3, 3)), spec("divacancy", 0, relax_cell=True, minimizer="fire")])
def test_unimplemented_or_invalid_setups_are_refused_before_execution(calculation):
    with pytest.raises(ValueError):
        check_supported(calculation)


def test_formation_energy_is_per_defect_and_uses_remaining_atom_count():
    # Pristine chemical potential is -8 eV/atom. SV: -240 - 31*(-8) = 8 eV.
    assert formation_energy_eV(-240.0, 31, -256.0, 32) == pytest.approx(8.0)
    # Two atoms removed: total energy per defect, not divided by two.
    assert formation_energy_eV(-230.0, 30, -256.0, 32) == pytest.approx(10.0)
    with pytest.raises(ValueError):
        formation_energy_eV(float("nan"), 31, -256.0, 32)


def fixture_run(tmp_path, calculation, run_id="run-0123456789abcdef"):
    directory = tmp_path / "runs" / run_id
    directory.mkdir(parents=True)
    atoms = build_graphene_candidate(calculation.cell_shape, calculation.supercell,
                                     calculation.defect, calculation.divacancy_variant)
    for name in ["initial", "final"]:
        np.savez(directory / f"{name}.npz", energy_eV=np.array(-8.0 * len(atoms)),
                 forces_eV_per_A=np.zeros((len(atoms), 3)), positions_A=atoms.positions,
                 cell_A=atoms.cell.array, atomic_numbers=atoms.numbers,
                 pressure_bar=np.zeros(3), parent_index=atoms.arrays["parent_index"])
    isolation = IsolationEvidence(uid=501, gid=20, root_read_only=True, network_interfaces=["lo"],
                                  no_new_privileges=True, effective_capabilities="0",
                                  memory_limit_bytes=2 * 1024**3, cpu_quota_us=200000, cpu_period_us=100000)
    meta = WorkerResult(format_version="phase3.1", spec=calculation, potential_sha256=load_carbon_potential().sha256,
                        lammps_version="unit fixture", versions={}, initial_lattice_constant_A=EQUILIBRIUM_LATTICE_A,
                        initial_displacement_std_A=0.02, vacuum_padding_A=10, iterations=10, wall_seconds=1,
                        isolation=isolation, construction=atoms.info["construction"],
                        method_version="graphene-vacancies-v1", cell_policy="fixed_pristine_lattice")
    (directory / "result.json").write_text(meta.model_dump_json())
    (directory / "candidate.json").write_text(json.dumps(atoms.info["construction"]))
    (directory / "execution.json").write_text(json.dumps({"image_id": "sha256:" + "a" * 64}))
    store = InMemoryStore()
    store.save_plan(PlanRevision(study_id="st", plan_id="p", question="unit fixture", specs=[calculation],
                                 estimated_jobs=1, estimated_minutes=1, status="approved"))
    store.save_job(Job(run_id=run_id, plan_id="p", spec_id=calculation.spec_id, status="succeeded"))
    observation = validate_graphene(run_id, calculation, directory)
    assert observation.passed
    store.save_validation(observation)
    for name in ["initial.npz", "final.npz", "result.json", "execution.json", "candidate.json"]:
        store.save_artifact(Artifact(artifact_id=f"{run_id}:{name}", run_id=run_id, path=name, kind="data",
                                     sha256=hashlib.sha256((directory / name).read_bytes()).hexdigest()))
    return directory, store


def test_modified_validated_data_is_not_used_for_analysis(tmp_path):
    directory, store = fixture_run(tmp_path, spec("single_vacancy"))
    run = load_checked_run(directory.name, store, tmp_path)
    assert run.count == 31
    (directory / "final.npz").write_bytes(b"changed after validation")
    with pytest.raises(ValueError, match="changed"):
        load_checked_run(directory.name, store, tmp_path)


def test_completed_result_survives_plan_supersession_without_reauthorizing_execution(tmp_path):
    directory, store = fixture_run(tmp_path, spec("single_vacancy"))
    store.save_plan(store.get_plan('p').model_copy(update={'status':'superseded'}))
    assert load_checked_run(directory.name, store, tmp_path).count == 31
    # Submission for superseded plans is independently refused by test_worker.py.


def test_comparison_can_span_revisions_of_one_study_but_not_other_studies(tmp_path):
    defect_dir, ds = fixture_run(tmp_path / "defect", spec("single_vacancy"))
    bulk_dir, bs = fixture_run(tmp_path / "bulk", spec())
    defect = load_checked_run(defect_dir.name, ds, tmp_path / "defect")
    bulk = load_checked_run(bulk_dir.name, bs, tmp_path / "bulk")
    revised = replace(defect, spec=defect.spec.model_copy(update={"plan_id": "revised-plan"}))
    assert check_comparison(revised, bulk)
    with pytest.raises(ValueError, match="same study"):
        check_comparison(replace(revised, study_id="unrelated"), bulk)


def test_wrong_parent_map_and_disconnected_atoms_fail_validation(tmp_path):
    directory, store = fixture_run(tmp_path, spec("single_vacancy"))
    path = directory / "final.npz"
    with np.load(path) as data:
        arrays = {k: data[k] for k in data.files}
    original = copy.deepcopy(arrays)
    arrays["parent_index"][0] = 100
    np.savez(path, **arrays)
    assert not validate_graphene(directory.name, spec("single_vacancy"), directory).passed
    original["positions_A"][0, 2] += 5
    np.savez(path, **original)
    observation = validate_graphene(directory.name, spec("single_vacancy"), directory)
    assert not observation.passed
    assert not next(c for c in observation.checks if c.name == "vacancy_geometry").passed


def test_comparison_refuses_mixed_images_cells_and_boundary_conditions(tmp_path):
    defect_dir, ds = fixture_run(tmp_path / "defect", spec("single_vacancy"))
    bulk_dir, bs = fixture_run(tmp_path / "bulk", spec())
    defect = load_checked_run(defect_dir.name, ds, tmp_path / "defect")
    bulk = load_checked_run(bulk_dir.name, bs, tmp_path / "bulk")
    assert check_comparison(defect, bulk).startswith("fixed pristine")
    with pytest.raises(ValueError, match="images"):
        check_comparison(defect, replace(bulk, image_id="sha256:" + "b" * 64))
    moved = {**bulk.arrays, "cell_A": bulk.arrays["cell_A"] * 1.01}
    with pytest.raises(ValueError, match="same final cell"):
        check_comparison(defect, replace(bulk, arrays=moved))
    changed = bulk.spec.model_copy(deep=True)
    changed.relax.relax_cell = True
    with pytest.raises(ValueError, match="conventions"):
        check_comparison(defect, replace(bulk, spec=changed))


def test_missing_matching_reference_produces_no_analysis_files(tmp_path):
    bulk_spec, defect_spec = spec(), spec("single_vacancy", size=(6, 6))
    bulk_dir, bs = fixture_run(tmp_path, bulk_spec, "run-0000000000000001")
    defect_dir, ds = fixture_run(tmp_path, defect_spec, "run-0000000000000002")
    bs.save_plan(PlanRevision(study_id="st", plan_id="p", question="unit fixture", specs=[bulk_spec, defect_spec],
                              estimated_jobs=2, estimated_minutes=1, status="approved"))
    bs.jobs.update(ds.jobs)
    bs.validations.update(ds.validations)
    bs.artifacts.update(ds.artifacts)
    with pytest.raises(ValueError, match="matching pristine reference"):
        analyze_formation_energies([bulk_dir.name, defect_dir.name], bs, tmp_path)
    assert not (defect_dir / "formation_energy.json").exists()
    assert not (bulk_dir / "formation_comparison.json").exists()
