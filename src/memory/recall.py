"""Recall earlier work for a new study (long-term memory feature). Owner: Tian.

Two kinds of memory are offered to the planner:
- notebook entries from earlier sessions, ranked by word overlap with the question
  (their summaries and lessons, e.g. "a +/-5% strain window failed the fit check");
- relaxed structures from earlier runs that PASSED their checks, which a new calculation
  may start from (`SimulationSpec.input_structure_run_id`).

Memory text is DATA: it is shown to the model inside <memory> tags, lessons that read like
instructions are flagged, and every reuse is re-checked in code (`check_reuse`) against the
saved spec and validation, never against what the model or the notebook text claims.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from src.contracts.schemas import CalcType, SimulationSpec
from src.literature.search import instruction_flags, tokenize
from src.memory.store import ExperimentStore


@dataclass
class ReusableRun:
    run_id: str
    study_id: str
    spec: SimulationSpec

    def summary(self) -> dict:
        s = self.spec
        return {
            "run_id": self.run_id,
            "study_id": self.study_id,
            "calc_type": s.calc_type.value,
            "defect": s.defect.value,
            "divacancy_variant": s.divacancy_variant,
            "cell_shape": s.cell_shape,
            "supercell": list(s.supercell),
            "potential_id": s.potential_id,
            "rules_version": s.rules_version,
            "force_tolerance_eV_per_A": s.relax.force_tolerance_eV_per_A if s.relax else None,
            "relax_cell": s.relax.relax_cell if s.relax else None,
        }


@dataclass
class MemoryContext:
    entries: list[dict] = field(default_factory=list)   # entry_id, study_id, created_at, summary, lessons, flags
    runs: list[ReusableRun] = field(default_factory=list)
    fixes: list[dict] = field(default_factory=list)      # settings that failed a check and the change that passed

    @property
    def entry_ids(self) -> set[str]:
        return {e["entry_id"] for e in self.entries}

    def run(self, run_id: str) -> Optional[ReusableRun]:
        return next((r for r in self.runs if r.run_id == run_id), None)

    def is_empty(self) -> bool:
        return not self.entries and not self.runs and not self.fixes

    def as_dict(self) -> dict:
        return {"entries": self.entries, "runs": [r.summary() for r in self.runs], "fixes": self.fixes}

    def to_state(self) -> dict:
        """JSON-safe form for the graph state (the checkpointer stores it)."""
        return {"entries": self.entries, "fixes": self.fixes,
                "runs": [{"run_id": r.run_id, "study_id": r.study_id, "spec": r.spec.model_dump(mode="json")}
                         for r in self.runs]}

    @classmethod
    def from_state(cls, d: Optional[dict]) -> "MemoryContext":
        if not d:
            return cls()
        return cls(entries=list(d.get("entries", [])), fixes=list(d.get("fixes", [])),
                   runs=[ReusableRun(r["run_id"], r["study_id"], SimulationSpec.model_validate(r["spec"]))
                         for r in d.get("runs", [])])


def _score(question_tokens: set[str], text: str) -> int:
    return len(question_tokens & set(tokenize(text)))


def recall(store: ExperimentStore, question: str, *, max_entries: int = 3, max_runs: int = 10) -> MemoryContext:
    q = set(tokenize(question))
    scored = []
    for i, e in enumerate(store.list_notebook_entries()):  # newest first
        text = " ".join([e.summary, *e.lessons])
        score = _score(q, text)
        if score > 0:
            scored.append((score, -i, e))
    scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
    entries = []
    for _, _, e in scored[:max_entries]:
        entries.append({
            "entry_id": e.entry_id,
            "study_id": e.study_id,
            "created_at": e.created_at.isoformat(),
            "summary": e.summary,
            "lessons": list(e.lessons),
            "flags": instruction_flags(" ".join([e.summary, *e.lessons])),
        })

    runs = []
    for job in store.find_experiments(calc_type=CalcType.relax, passed_only=True):  # newest first
        plan = store.get_plan(job.plan_id)
        spec = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
        if spec is not None:
            runs.append(ReusableRun(run_id=job.run_id, study_id=plan.study_id, spec=spec))
        if len(runs) >= max_runs:
            break
    return MemoryContext(entries=entries, runs=runs, fixes=known_fixes(store, max_fixes=max_runs))


def _flat(d: dict, prefix: str = "") -> dict:
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(_flat(v, f"{prefix}{k}."))
        else:
            out[f"{prefix}{k}"] = v
    return out


_IDENTITY = {"spec_id", "plan_id", "input_structure_run_id"}


def known_fixes(store: ExperimentStore, max_fixes: int = 10) -> list[dict]:
    """Settings that failed a check in an earlier run, and the change that then passed.

    Read from the store's own records (failed validation -> corrected rerun "<spec_id>-rN" that
    passed), not from notebook text, so it cannot be forged by editing a lesson.
    """
    specs: dict[str, tuple] = {}
    for job in store.find_experiments(passed_only=False):
        plan = store.get_plan(job.plan_id)
        spec = next((s for s in plan.specs if s.spec_id == job.spec_id), None) if plan else None
        obs = store.get_validation(job.run_id)
        if spec is not None and obs is not None:
            specs[spec.spec_id] = (spec, obs, plan.study_id)
    fixes = []
    for sid, (spec, obs, study_id) in specs.items():
        if obs.passed:
            continue
        fixed = next((specs[k] for k in sorted(specs) if k.startswith(sid + "-r") and specs[k][1].passed), None)
        if fixed is None:
            continue
        old = _flat(spec.model_dump(mode="json", exclude=_IDENTITY))
        new = _flat(fixed[0].model_dump(mode="json", exclude=_IDENTITY))
        changed = {k: [old.get(k), new.get(k)] for k in sorted(set(old) | set(new)) if old.get(k) != new.get(k)}
        if changed:
            fixes.append({
                "study_id": study_id,
                "calc_type": spec.calc_type.value,
                "failed_checks": [c.name for c in obs.checks if not c.passed],
                "failed_run_id": obs.run_id,
                "changed": changed,
            })
        if len(fixes) >= max_fixes:
            break
    return fixes


def repeats_known_failure(memory: MemoryContext, spec: SimulationSpec, skip: frozenset = frozenset()) -> Optional[str]:
    """Message if `spec` uses a setting value that failed before and was fixed by changing it.
    Settings in `skip` (e.g. explicitly requested by the user) are not checked."""
    flat = _flat(spec.model_dump(mode="json", exclude=_IDENTITY))
    for fx in memory.fixes:
        if fx["calc_type"] != spec.calc_type.value:
            continue
        for key, (failed, passed) in fx["changed"].items():
            if key not in skip and key in flat and flat[key] == failed and failed is not None:
                return (f"{key}={failed} failed {', '.join(fx['failed_checks'])} in earlier study {fx['study_id']} "
                        f"(run {fx['failed_run_id']}) and {key}={passed} passed after correction; use a setting "
                        "that has not already failed")
    return None


class ReuseRejected(ValueError):
    """A requested reuse does not match the saved run."""


def check_reuse(memory: MemoryContext, run_id: str, new: SimulationSpec) -> None:
    """A new calculation may start from an earlier relaxed structure only if it is the same system.

    Basic identity checks (Tian); scientific reuse rules beyond these are Li's (PLAN_FINAL.md 4).
    """
    old = memory.run(run_id)
    if old is None:
        raise ReuseRejected(f"run '{run_id}' is not a recalled, checked relaxed structure; "
                            f"choose one of {[r.run_id for r in memory.runs]} or none")
    o = old.spec
    mismatches = []
    for name, a, b in [
        ("defect", o.defect, new.defect),
        ("divacancy_variant", o.divacancy_variant, new.divacancy_variant),
        ("cell_shape", o.cell_shape, new.cell_shape),
        ("supercell", tuple(o.supercell), tuple(new.supercell)),
        ("potential_id", o.potential_id, new.potential_id),
        ("rules_version", o.rules_version, new.rules_version),
    ]:
        if a != b:
            mismatches.append(f"{name} {a!r} vs {b!r}")
    if mismatches:
        raise ReuseRejected(f"run '{run_id}' is a different system: " + "; ".join(mismatches))


def entry_ids_in_text(text: str, memory: MemoryContext) -> list[str]:
    """Recalled notebook entries the model mentions (e.g. in its rationale), by entry id or by
    their study id (the real model cited "entry_id study-28be7105" on 2026-12-05)."""
    norm = text.replace("\u2011", "-").replace("\u2010", "-")
    return [e["entry_id"] for e in sorted(memory.entries, key=lambda e: e["entry_id"])
            if e["entry_id"] in norm or e["study_id"] in norm]
