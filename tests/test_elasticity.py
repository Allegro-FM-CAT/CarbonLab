"""Analytical unit checks and safeguards against reporting clamped stiffness as Young's modulus."""

import numpy as np
import pytest

from src.contracts.schemas import SimulationSpec
from src.science.elastic_fit import EV_PER_A2_TO_N_PER_M, THICKNESS_M, fit_energy_curve
from src.science.relax import check_supported
from src.science.strain_validation import validate_strain
from src.science.structures import EQUILIBRIUM_LATTICE_A, build_graphene_candidate
from src.worker.results import IsolationEvidence, WorkerResult


def test_known_energy_curvature_and_thickness_units():
    strain = np.linspace(-.01, .01, 7)
    area, energy0, modulus = 120.0, -500.0, 340.0
    energy = energy0 + .5 * modulus / EV_PER_A2_TO_N_PER_M * area * strain**2
    fit = fit_energy_curve(strain, energy, area, energy0)
    assert fit['Y_2D_N_per_m'] == pytest.approx(340, rel=1e-9)
    assert fit['Y_3D_TPa'] == pytest.approx(340/335)
    assert fit['thickness_m'] == THICKNESS_M
    assert fit['quadratic_R2'] > .999999
    assert fit['inner_window_curvature_change'] < 1e-8


def test_nonquadratic_data_is_not_hidden_by_a_positive_modulus():
    strain = np.linspace(-.01, .01, 7)
    fit = fit_energy_curve(strain, 500*strain**2 + 10000*strain**3, 100, 0)
    assert fit['Y_2D_N_per_m'] > 0
    assert fit['cubic_energy_fraction'] > .05


@pytest.mark.parametrize('bad', ['nan', 'duplicate', 'flat'])
def test_unusable_fit_inputs_are_refused(bad):
    strain = np.linspace(-.01,.01,7); energy=200*strain**2
    if bad=='nan': energy[0]=np.nan
    if bad=='duplicate': strain[0]=strain[1]
    if bad=='flat': energy[:]=0
    with pytest.raises(ValueError): fit_energy_curve(strain, energy, 100, 0)


def make_series(tmp_path, direction='zigzag', clamped=False):
    spec=SimulationSpec(spec_id='s',plan_id='p',calc_type='strain_energy',potential_id='tersoff_c',
        cell_shape='rectangular',supercell=(3,3),seed=42,
        relax={'max_iterations':500,'force_tolerance_eV_per_A':.001,'relax_cell':True,'minimizer':'cg'},
        strain={'direction':direction,'points':7,'max_strain_fraction':.01})
    atoms=build_graphene_candidate('rectangular',(3,3)); count=len(atoms)
    area=np.linalg.det(atoms.cell.array[:2,:2]); energy0=-8*count
    for name in ['initial','final']:
        np.savez(tmp_path/f'{name}.npz',energy_eV=np.array(energy0),forces_eV_per_A=np.zeros((count,3)),
            positions_A=atoms.positions,cell_A=atoms.cell.array,atomic_numbers=atoms.numbers,
            pressure_bar=np.zeros(3),parent_index=atoms.arrays['parent_index'])
    strains=np.linspace(-.01,.01,7); cells=[]; positions=[]; pressures=[]
    axis=0 if direction=='zigzag' else 1; lateral=1-axis
    for value in strains:
        cell=atoms.cell.array.copy(); cell[:,axis]*=1+value
        if not clamped: cell[:,lateral]*=1-.2*value
        frame=atoms.copy(); frame.set_cell(cell,scale_atoms=True)
        cells.append(cell); positions.append(frame.positions)
        pressure=np.zeros(3)
        pressure[axis]=-340*value/(cell[lateral,lateral]/atoms.cell[lateral,lateral])/(20*1e-5)
        if clamped: pressure[lateral]=-68*value/(20*1e-5)
        pressures.append(pressure)
    np.savez(tmp_path/'strain.npz',strains=strains,energy_eV=energy0+.5*340/EV_PER_A2_TO_N_PER_M*area*strains**2,
        forces_eV_per_A=np.zeros((7,count,3)),positions_A=np.array(positions),cell_A=np.array(cells),
        pressure_bar=np.array(pressures),atomic_numbers=atoms.numbers,parent_index=atoms.arrays['parent_index'],
        iterations=np.zeros(7,dtype=int))
    isolation=IsolationEvidence(uid=501,gid=20,root_read_only=True,network_interfaces=['lo'],no_new_privileges=True,
        effective_capabilities='0',memory_limit_bytes=2*1024**3,cpu_quota_us=200000,cpu_period_us=100000)
    from src.science.potential import load_carbon_potential
    meta=WorkerResult(format_version='phase4.1',spec=spec,potential_sha256=load_carbon_potential().sha256,
        lammps_version='analytical unit fixture, not a real run',versions={},initial_lattice_constant_A=EQUILIBRIUM_LATTICE_A,
        initial_displacement_std_A=.02,vacuum_padding_A=10,iterations=10,wall_seconds=1,isolation=isolation,
        construction=atoms.info['construction'],method_version='graphene-strain-v1',cell_policy='full_xy',
        strain_series={'direction':direction,'axial_axis':axis,'reference_iterations':10,'point_iterations':[0]*7,
                       'zero_point_reuses_reference':True})
    (tmp_path/'result.json').write_text(meta.model_dump_json())
    return spec


@pytest.mark.parametrize('direction',['zigzag','armchair'])
def test_free_lateral_series_passes_in_both_directions(tmp_path,direction):
    spec=make_series(tmp_path,direction)
    observation=validate_strain('run-0123456789abcdef',spec,tmp_path)
    assert observation.passed, [c for c in observation.checks if not c.passed]
    assert observation.values['Y_2D_N_per_m']==pytest.approx(340,rel=1e-9)
    assert observation.values['stress_energy_relative_difference']<1e-8
    assert observation.values['poisson_ratio']==pytest.approx(.2)


def test_laterally_clamped_curve_cannot_pass_as_youngs_modulus(tmp_path):
    spec=make_series(tmp_path,clamped=True)
    observation=validate_strain('run-0123456789abcdef',spec,tmp_path)
    assert not observation.passed
    assert next(c for c in observation.checks if c.name=='strain_fit_quality').passed
    assert not next(c for c in observation.checks if c.name=='zero_transverse_stress').passed


@pytest.mark.parametrize('fault',['force','axial','nonfinite'])
def test_bad_strain_point_is_not_hidden_by_good_energy_fit(tmp_path,fault):
    spec=make_series(tmp_path)
    p=tmp_path/'strain.npz'
    with np.load(p) as data: arrays={k:data[k] for k in data.files}
    if fault=='force': arrays['forces_eV_per_A'][0,0,0]=1
    if fault=='axial': arrays['cell_A'][0,0,0]*=1.001
    if fault=='nonfinite': arrays['energy_eV'][0]=np.nan
    np.savez(p,**arrays)
    observation=validate_strain('run-0123456789abcdef',spec,tmp_path)
    assert not observation.passed


def test_strain_request_requires_relaxed_rectangular_reference():
    spec=SimulationSpec(spec_id='s',plan_id='p',calc_type='strain_energy',potential_id='tersoff_c',supercell=(4,4),
        relax={'max_iterations':500,'force_tolerance_eV_per_A':.001,'relax_cell':True},
        strain={'direction':'zigzag','points':7,'max_strain_fraction':.01})
    with pytest.raises(ValueError,match='rectangular'): check_supported(spec)


def test_changed_series_cannot_be_published_as_a_validated_fit(tmp_path):
    import hashlib
    import json
    from src.analysis.elasticity import analyze_elasticity
    from src.contracts.schemas import Artifact, Job, PlanRevision
    from src.memory.store import InMemoryStore
    spec=make_series(tmp_path)
    directory=tmp_path/'runs/run-0123456789abcdef'; directory.mkdir(parents=True)
    for name in ['initial.npz','final.npz','result.json','strain.npz']:
        (directory/name).write_bytes((tmp_path/name).read_bytes())
    (directory/'candidate.json').write_text('{}')
    (directory/'execution.json').write_text(json.dumps({'image_id':'sha256:'+'a'*64}))
    store=InMemoryStore()
    store.save_plan(PlanRevision(study_id='st',plan_id='p',question='analytical fixture',specs=[spec],
        estimated_jobs=1,estimated_minutes=1,status='approved'))
    store.save_job(Job(run_id=directory.name,plan_id='p',spec_id='s',status='succeeded'))
    store.save_validation(validate_strain(directory.name,spec,directory))
    for name in ['initial.npz','final.npz','result.json','strain.npz','candidate.json','execution.json']:
        store.save_artifact(Artifact(artifact_id=name,run_id=directory.name,path=name,kind='data',
            sha256=hashlib.sha256((directory/name).read_bytes()).hexdigest()))
    with (directory/'strain.npz').open('ab') as f: f.write(b'changed after validation')
    with pytest.raises(ValueError,match='changed'): analyze_elasticity([directory.name],store,tmp_path)
    assert not (directory/'elastic_fit.json').exists()
