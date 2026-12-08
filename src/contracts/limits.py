"""Enforced calculation and workflow limits.

The request schemas, agent planner and restricted worker use these same bounds.
Potential file identity and SHA-256 are recorded in potentials/provenance.json.
"""

# Per-calculation limits
MAX_ATOMS = 128
MAX_RELAX_ITERATIONS = 500
MIN_STRAIN_POINTS = 5
MAX_STRAIN_POINTS = 9
MAX_STRAIN_FRACTION = 0.05  # +/-5% upper bound; the demo's "natural failure" uses this edge
MAX_MD_STEPS = 1000         # Tier 2 only
MAX_CPUS = 2
MAX_MEMORY_GB = 2
MAX_WALL_SECONDS = 300

# Agent-loop limits
MAX_RETRIEVAL_ROUNDS = 3    # per planning stage
MAX_CORRECTIONS = 2         # per study

# Allowed model identifiers; exact file identity is checked by src/science/potential.py.
ALLOWED_POTENTIALS = {"tersoff_c"}

# Atoms per unit cell, used to check MAX_ATOMS before anything runs.
ATOMS_PER_CELL = {"primitive": 2, "rectangular": 4}
