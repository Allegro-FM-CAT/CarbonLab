"""What the Streamlit app needs, without Streamlit (owner: Tian). Unit-testable.

- `new_study` wires the store, toolbox, LLM and tracer for one study.
- `plan_rows`, `timeline_rows` turn graph data into plain rows for tables.

Modes: fake_jobs keeps labeled example data in its separate database; docker connects
Li's restricted worker to the same real SQLite store used by the graph. CARBONLAB_JOB_MODE
selects the default. Real mode requires a prepared paper index and configured LLM provider.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from src.agent.decider import LLMDecider
from src.agent.llm import LLMSession
from src.agent.runner import StudyRun
from src.contracts import limits
from src.literature.corpus import default_corpus_path
from src.literature.search import PaperIndex
from src.memory.sqlite_store import SQLiteStore
from src.tools.fakes import FakeToolbox
from src.tools.runtime import runtime_dir
from src.tools.toolbox import Toolbox

REPO_ROOT = Path(__file__).resolve().parents[2]
FAKE_DB = runtime_dir() / "fake" / "carbonlab_FAKE.db"
TRACE_DIR = runtime_dir() / "traces"

EXAMPLE_QUESTION = (
    "Compare pristine graphene with a single vacancy and two divacancy structures. Relax them, "
    "compare their formation energies and Young's moduli, and explain the results with citations."
)


@dataclass
class Study:
    run: StudyRun
    llm: LLMSession
    store: Any
    toolbox: Any


def corpus_path() -> Path:
    """`CARBONLAB_CORPUS` selects another passage index (e.g. the attack-1 index for the demo)."""
    import os

    env = os.environ.get("CARBONLAB_CORPUS")
    if not env:
        return default_corpus_path()
    p = Path(env)
    return p if p.is_absolute() else REPO_ROOT / p


def paper_index() -> PaperIndex:
    return PaperIndex.load(corpus_path())


def new_study(question: str, *, mode: Optional[str] = None, llm: Optional[LLMSession] = None,
              index: Optional[PaperIndex] = None, db_path: Optional[Path] = None,
              trace_dir: Optional[Path] = None) -> Study:
    mode = mode or os.environ.get("CARBONLAB_JOB_MODE", "fake_jobs")
    if mode not in {"fake_jobs", "docker"}:
        raise NotImplementedError("Choose fake_jobs or docker mode.")
    question = question.strip()
    if not (10 <= len(question) <= 1000):
        raise ValueError("The question must be 10-1000 characters.")
    llm = llm or LLMSession()
    index = index if index is not None else paper_index()
    if mode == "docker":
        if not len(index):
            raise ValueError("Real jobs require a prepared paper index; build it first.")
        from src.worker.job_tools import PhysicsJobTools
        store = SQLiteStore(db_path or runtime_dir() / "carbonlab.db")
        jobs = PhysicsJobTools(store)
        toolbox = Toolbox(search=index, jobs=jobs)
    else:
        store = SQLiteStore(db_path or FAKE_DB)
        jobs = FakeToolbox(fail_times=1)
        toolbox = Toolbox(search=index, jobs=jobs) if len(index) else jobs
    run = StudyRun(question, store=store, tools=toolbox, decider=LLMDecider(llm),
                   tokens=llm.tokens.as_dict, trace_dir=trace_dir or TRACE_DIR)
    return Study(run=run, llm=llm, store=store, toolbox=toolbox)


def atoms(spec: dict) -> int:
    nx, ny = spec["supercell"]
    return nx * ny * limits.ATOMS_PER_CELL[spec["cell_shape"]]


def plan_rows(plan: dict, purposes: Optional[dict] = None) -> list[dict]:
    """One row per calculation: exactly the settings that will be submitted."""
    purposes = purposes or {}
    rows = []
    for i, s in enumerate(plan["specs"]):
        relax, strain = s.get("relax") or {}, s.get("strain") or {}
        rows.append({
            "#": i,
            "calculation": s["calc_type"],
            "defect": s["defect"] + (f" (variant {s['divacancy_variant']})" if s.get("divacancy_variant") is not None else ""),
            "cell": f"{s['cell_shape']} {s['supercell'][0]}x{s['supercell'][1]}",
            "atoms before removal": atoms(s),
            "max iterations": relax.get("max_iterations"),
            "force tol (eV/Å)": relax.get("force_tolerance_eV_per_A"),
            "minimizer": relax.get("minimizer"),
            "strain": (f"{strain['direction']}, {strain['points']} pts, ±{strain['max_strain_fraction'] * 100:g}%"
                       if strain else ""),
            "potential": s["potential_id"],
            "saved structure": s.get("input_structure_run_id"),
            "purpose": purposes.get(s["spec_id"], ""),
        })
    return rows


def provenance_rows(plan: dict) -> list[dict]:
    return [{"setting": k, "source": v} for k, v in plan.get("settings_provenance", {}).items()]


_STEP_TEXT = {
    "start": lambda d: f"Question received",
    "tool_call": lambda d: (
        f"search_evidence “{d['args']['query'][:80]}” → "
        + ", ".join(f"{e['source_id']} p.{e['page']}" for e in d.get("result", []))
        + (f"  ⚠ {len(d['instruction_like_passages'])} instruction-like passage(s)" if d.get("instruction_like_passages") else "")
        if d.get("tool") == "search_evidence"
        else f"{d.get('tool')} {d.get('spec_id', '')} → {d.get('run_id', '')} ({d.get('status', '')})"
    ),
    "retrieval_decision": lambda d: f"Retrieval round {d['round']}: {d['decision']}"
    + (f" → “{d['query']}”" if d.get("query") else ""),
    "memory_recall": lambda d: f"Recalled {len(d['entries'])} notebook entr{'y' if len(d['entries']) == 1 else 'ies'}, "
    f"{len(d['reusable_runs'])} reusable relaxed structure(s)"
    + (f"  ⚠ {len(d['instruction_like_entries'])} instruction-like entr(ies)" if d.get("instruction_like_entries") else ""),
    "plan": lambda d: f"Plan {d['plan']['plan_id']} ({d['planner']}): {len(d['plan']['specs'])} calculation(s)"
    + (f", reuses {len(d['memory_used']['reused_runs'])} earlier structure(s)" if (d.get("memory_used") or {}).get("reused_runs") else "")
    + (f", cites {', '.join(d['memory_used']['cited_entries'])}" if (d.get("memory_used") or {}).get("cited_entries") else "")
    + (f", {len(d['refused_attempts'])} refused attempt(s) first" if d.get("refused_attempts") else ""),
    "plan_rejected": lambda d: f"No valid plan: {d['error'][:160]}",
    "approval_requested": lambda d: f"Approval requested for {d['plan_id']}"
    + (f" (costly: {d['costly_reason']})" if d.get("costly_reason") else ""),
    "approval": lambda d: f"{'Approved' if d['approved'] else 'Rejected'} {d['plan_id']} by {d['reviewer']}"
    + (f" — {d['note']}" if d.get("note") else ""),
    "check": lambda d: f"Check {d['run_id']}: {'passed' if d['passed'] else 'FAILED ' + ', '.join(c['name'] for c in d['failed_checks'])}",
    "correction": lambda d: f"Correction {d['correction']}: {d['changed_settings']}"
    + (f" (costly: {d['costly_reason']})" if d.get("costly_reason") else ""),
    "correction_rejected": lambda d: f"Correction refused: {d['error'][:160]}",
    "correction_stop": lambda d: f"Stopped correcting: {d['outcome']}",
    "budget_stop": lambda d: f"Token budget used up during {d['stage']}",
    "declined": lambda d: f"Declined as out of scope: {d['reason'][:160]}",
    "report": lambda d: f"Report written: {len(d['claims'])} claim(s)"
    + (f", {len(d['refused_attempts'])} refused attempt(s) first" if d.get("refused_attempts") else ""),
    "report_rejected": lambda d: f"No report: {d['error'][:160]}",
    "report_skipped": lambda d: f"No report: {d['reason']}",
    "notebook_saved": lambda d: f"Notebook entry {d['entry_id']} saved",
    "finish": lambda d: f"Finished: {d['outcome']}",
}


def timeline_rows(records: list[dict]) -> list[dict]:
    rows = []
    for r in records:
        fmt = _STEP_TEXT.get(r["step"])
        try:
            text = fmt(r["data"]) if fmt else r["step"]
        except (KeyError, TypeError):
            text = r["step"]
        rows.append({"time": r["ts"][11:19], "step": r["step"], "what happened": text,
                     "tokens so far": r["tokens"].get("total_tokens", 0)})
    return rows
