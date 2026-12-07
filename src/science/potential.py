"""The one selected carbon model; paths/parameters are not chosen by an LLM."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

from ase.calculators.tersoff import Tersoff

POTENTIAL_DIR = Path(__file__).resolve().parents[2] / "potentials"


@dataclass(frozen=True)
class CarbonPotential:
    potential_id: str
    path: Path
    sha256: str
    source_id: str

    def ase_calculator(self) -> Tersoff:
        """Native ASE reference backend, using the saved file without parameter edits."""
        self.verify()
        return Tersoff.from_lammps(self.path)

    def verify(self) -> None:
        actual = hashlib.sha256(self.path.read_bytes()).hexdigest()
        if actual != self.sha256:
            raise ValueError("The pinned carbon potential file has changed")


def load_carbon_potential(potential_id: str = "tersoff_c") -> CarbonPotential:
    if potential_id != "tersoff_c":
        raise ValueError(f"Unsupported carbon potential: {potential_id!r}")
    metadata = json.loads((POTENTIAL_DIR / "provenance.json").read_text())
    if metadata["potential_id"] != potential_id or metadata["elements_used"] != ["C"]:
        raise ValueError("Carbon potential provenance does not match the supported model")
    path = (POTENTIAL_DIR / metadata["file"]).resolve()
    if path.parent != POTENTIAL_DIR.resolve():
        raise ValueError("Potential file must stay inside potentials/")
    model = CarbonPotential(potential_id, path, metadata["file_sha256"], metadata["parameter_source_id"])
    model.verify()
    return model
