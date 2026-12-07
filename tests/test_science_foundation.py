"""Numerical checks for the first science increment, independent of the agent."""

import math

import numpy as np
import pytest

from src.science.potential import load_carbon_potential
from src.science.structures import build_pristine_graphene


def test_primitive_and_rectangular_describe_same_pristine_sheet():
    model = load_carbon_potential()
    primitive = build_pristine_graphene("primitive", (4, 4))
    rectangular = build_pristine_graphene("rectangular", (3, 2))
    assert len(primitive) == 32 and len(rectangular) == 24
    assert np.allclose(rectangular.cell.array, np.diag(rectangular.cell.lengths()))
    energies = []
    for atoms in [primitive, rectangular]:
        atoms.calc = model.ase_calculator()
        energies.append(atoms.get_potential_energy() / len(atoms))
        assert np.array_equal(atoms.pbc, [True, True, False])
        assert atoms.get_distance(0, 1, mic=True) == pytest.approx(2.492 / math.sqrt(3))
    assert energies[0] == pytest.approx(energies[1], abs=1e-9)


@pytest.mark.parametrize("shape,repeats", [("primitive", (9, 8)), ("rectangular", (6, 6))])
def test_atom_limit_prevents_oversized_geometry(shape, repeats):
    with pytest.raises(ValueError, match="exceeds"):
        build_pristine_graphene(shape, repeats)


def test_force_matches_energy_derivative_and_conserves_total_force():
    model = load_carbon_potential()
    atoms = build_pristine_graphene()
    atoms.positions[0] += [0.023, -0.017, 0.011]
    atoms.calc = model.ase_calculator()
    forces = atoms.get_forces()
    assert np.max(np.abs(forces)) > 0.01  # Check a non-zero force, not symmetry alone.
    assert np.allclose(forces.sum(axis=0), 0, atol=1e-10)
    step = 1e-5
    for axis in range(3):
        energies = []
        for sign in (1, -1):
            other = atoms.copy()
            other.positions[0, axis] += sign * step
            other.calc = model.ase_calculator()
            energies.append(other.get_potential_energy())
        numerical = -(energies[0] - energies[1]) / (2 * step)
        assert forces[0, axis] == pytest.approx(numerical, abs=1e-5)


def test_modified_potential_is_refused(tmp_path):
    from dataclasses import replace

    model = load_carbon_potential()
    modified = tmp_path / "BNC.tersoff"
    modified.write_bytes(model.path.read_bytes() + b"\n# unexpected edit\n")
    with pytest.raises(ValueError, match="has changed"):
        replace(model, path=modified).ase_calculator()
