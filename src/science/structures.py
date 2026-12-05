"""Pristine graphene foundations; defect generation is the next science increment."""

from __future__ import annotations

import math

import numpy as np
from ase import Atoms
from ase.build import graphene, make_supercell

from src.contracts import limits


def build_pristine_graphene(
    cell_shape: str = "primitive",
    supercell: tuple[int, int] = (4, 4),
    lattice_constant_A: float = 2.492,
    vacuum_padding_A: float = 10.0,
) -> Atoms:
    """Build a carbon sheet with periodic x/y and vacuum on each side in z.

    Rectangular x is zigzag and y is armchair. Defaults are starting choices,
    not the final evaluated method. The pilot determines the equilibrium lattice.
    """
    if cell_shape not in limits.ATOMS_PER_CELL:
        raise ValueError(f"Unknown cell shape: {cell_shape!r}")
    if len(supercell) != 2 or any(type(n) is not int or n < 1 for n in supercell):
        raise ValueError("supercell needs two positive integer repeats")
    count = math.prod(supercell) * limits.ATOMS_PER_CELL[cell_shape]
    if count > limits.MAX_ATOMS:
        raise ValueError(f"{count} atoms exceeds {limits.MAX_ATOMS}")
    if not math.isfinite(lattice_constant_A) or lattice_constant_A <= 0:
        raise ValueError("lattice_constant_A must be positive and finite")
    if not math.isfinite(vacuum_padding_A) or vacuum_padding_A <= 0:
        raise ValueError("vacuum_padding_A must be positive and finite")

    unit = graphene(a=lattice_constant_A, vacuum=vacuum_padding_A)
    if cell_shape == "rectangular":
        # Integer cell transform: a1, a1+2*a2, a3. Four atoms, orthogonal x/y.
        unit = make_supercell(unit, np.array([[1, 0, 0], [1, 2, 0], [0, 0, 1]]))
    atoms = unit.repeat((*supercell, 1))
    atoms.pbc = (True, True, False)
    atoms.new_array("parent_index", np.arange(len(atoms), dtype=int))
    atoms.info.update(
        cell_shape=cell_shape, supercell=list(supercell), defect="none",
        lattice_constant_A=float(lattice_constant_A), vacuum_padding_A=float(vacuum_padding_A),
    )
    if cell_shape == "rectangular":
        atoms.info["strain_axis"] = {"zigzag": 0, "armchair": 1}
    return atoms
