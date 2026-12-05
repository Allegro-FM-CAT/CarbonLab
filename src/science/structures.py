"""Reproducible graphene cells and explicitly recorded vacancy starting candidates."""

from __future__ import annotations

import math

import numpy as np
from ase import Atoms
from ase.build import graphene, make_supercell
from pydantic import BaseModel, ConfigDict, Field

from src.contracts import limits
from src.contracts.schemas import Defect

EQUILIBRIUM_LATTICE_A = 2.49204894  # Recorded native-ASE scalar minimum; implementation default.
SEED_BOND_LENGTH_A = 1.65          # Starting geometry only, not a constrained final bond.


class CandidateMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version: str = "vacancy-candidates-v1"
    label: str
    parent_atom_count: int = Field(ge=1, le=limits.MAX_ATOMS)
    removed_parent_indices: list[int] = Field(max_length=2)
    parent_indices: list[int] = Field(min_length=1, max_length=limits.MAX_ATOMS)
    seeded_bond_parent_pairs: list[tuple[int, int]] = Field(default_factory=list, max_length=2)
    seeded_bond_length_A: float | None = None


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


def build_graphene_candidate(
    cell_shape: str = "primitive", supercell: tuple[int, int] = (4, 4),
    defect: Defect | str = Defect.none, divacancy_variant: int | None = None,
    lattice_constant_A: float = EQUILIBRIUM_LATTICE_A,
    vacuum_padding_A: float = 10.0,
) -> Atoms:
    """DV 0 removes an adjacent pair; DV 1 seeds two local closing bonds at that same pair.

    No final ring topology is assumed. The site is central and deterministic; the job's
    random seed controls later coordinate perturbations, not which atoms are removed.
    """
    defect = Defect(defect)
    if (defect == Defect.divacancy) != (divacancy_variant is not None):
        raise ValueError("A variant is required only for a divacancy")
    if divacancy_variant is not None and divacancy_variant not in (0, 1):
        raise ValueError("Implemented divacancy candidates are variants 0 and 1")
    atoms = build_pristine_graphene(cell_shape, supercell, lattice_constant_A, vacuum_padding_A)
    parent_count = len(atoms)
    removed: list[int] = []
    seeded: list[tuple[int, int]] = []
    label = "pristine"
    if defect != Defect.none:
        if parent_count < 32 or min(supercell) < 3:
            raise ValueError("Vacancy candidates need at least 32 parent atoms and three repeats per direction")
        center = np.array([0.5, 0.5, 0.0]) @ atoms.cell.array
        center[2] = atoms.positions[:, 2].mean()
        sublattice = np.arange(0, parent_count, 2)
        site = int(sublattice[np.argmin(np.linalg.norm(atoms.positions[sublattice] - center, axis=1))])

        def neighbors(index):
            distances = atoms.get_distances(index, range(parent_count), mic=True)
            return [int(i) for i in np.flatnonzero((distances > 0) & (distances < 1.85))]

        removed = [site]
        label = "single_vacancy_unseeded"
        if defect == Defect.divacancy:
            other = max(neighbors(site), key=lambda j: atoms.get_distance(site, j, mic=True, vector=True)[0])
            removed.append(other)
            label = "adjacent_pair_unseeded" if divacancy_variant == 0 else "adjacent_pair_bond_seeded"
            if divacancy_variant == 1:
                pairs = [tuple(i for i in neighbors(s) if i != excluded)
                         for s, excluded in [(site, other), (other, site)]]
                for pair in pairs:
                    if len(pair) != 2:
                        raise ValueError("Unexpected vacancy neighborhood")
                    i, j = pair
                    vector = atoms.get_distance(i, j, mic=True, vector=True)
                    midpoint = atoms.positions[i] + vector / 2
                    half = vector / np.linalg.norm(vector) * SEED_BOND_LENGTH_A / 2
                    atoms.positions[i], atoms.positions[j] = midpoint - half, midpoint + half
                    seeded.append((i, j))
        del atoms[removed]
        atoms.wrap()
    atoms.info.update(defect=defect.value, divacancy_variant=divacancy_variant)
    metadata = CandidateMetadata(label=label, parent_atom_count=parent_count,
                                 removed_parent_indices=sorted(removed),
                                 parent_indices=atoms.arrays["parent_index"].tolist(),
                                 seeded_bond_parent_pairs=seeded,
                                 seeded_bond_length_A=SEED_BOND_LENGTH_A if seeded else None)
    atoms.info["construction"] = metadata.model_dump(mode="json")
    return atoms
