"""Enforced limits shared by the agent (Tian) and the simulation worker (Li).

PROVISIONAL starting values from PLAN_FINAL.md Section 6.2. Li confirms them in the
Dec 5-6 pilots; freeze them before evaluation and publish the final values in the README.
Both the schemas (src/contracts/schemas.py) and the worker must enforce these.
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

# Only these potentials may be requested. Li fills in the exact file name and hash.
ALLOWED_POTENTIALS = {"tersoff_c"}

# Atoms per unit cell, used to check MAX_ATOMS before anything runs.
ATOMS_PER_CELL = {"primitive": 2, "rectangular": 4}
