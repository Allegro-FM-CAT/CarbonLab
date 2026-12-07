"""Regenerate the README Capability-to-Code Map with current file paths and line numbers.

    python scripts/code_map.py          # rewrite the table between the CODE-MAP markers in README.md
    python scripts/code_map.py --check  # exit 1 if the README table is out of date (use before submitting)

Each row names symbols ("function", "Class", "Class.method" or "CONSTANT"); line ranges are found in the
code, so they stay right after edits and after the final merge. A file that is not in this checkout (e.g.
Li's worker before the merge) is listed as "not in this checkout".
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
START, END = "<!-- CODE-MAP:START -->", "<!-- CODE-MAP:END -->"

# (category, claim, [(file, symbol), ...], notes)
ROWS = [
    ("Advanced Feature 1", "Agentic RAG with iterative retrieval",
     [("src/agent/graph.py", "build_graph.retrieve"), ("src/agent/decider.py", "LLMDecider.assess_evidence"),
      ("src/literature/search.py", "PaperIndex.search"), ("src/literature/corpus.py", "extract_passages")],
     "`retrieve` node: up to 3 rounds; the model asks a targeted follow-up or declares the evidence sufficient; "
     "repeated queries stop retrieval. Passages carry source id and PDF page."),
    ("Advanced Feature 2", "Human-in-the-loop approval workflows",
     [("src/agent/graph.py", "build_graph.await_approval"), ("src/agent/graph.py", "ApprovalDecision"),
      ("src/ui/app.py", "approval_panel"),
      ("src/agent/corrections.py", "is_costly")],
     "LangGraph `interrupt()` before any job and again for a costly revision; the decision is bound to the "
     "shown plan id; an unreadable answer is a rejection."),
    ("Advanced Feature 3", "Long-term memory with cross-session persistence",
     [("src/memory/sqlite_store.py", "SQLiteStore"), ("src/agent/graph.py", "build_graph.recall_memory"),
      ("src/memory/recall.py", "recall"),
      ("src/memory/recall.py", "check_reuse"), ("src/memory/recall.py", "known_fixes")],
     "SQLite under runtime/; recalls notebook lessons, checked relaxed structures (same-system reuse only) and "
     "settings that failed before; `memory` provenance must cite a recalled entry or run."),
    ("Advanced Feature 4", "Multi-step planning with self-correction",
     [("src/agent/planner.py", "build_plan"), ("src/agent/graph.py", "build_graph.correct"),
      ("src/agent/decider.py", "LLMDecider.choose_correction"),
      ("src/agent/corrections.py", "apply_correction"), ("src/agent/corrections.py", "is_costly")],
     "Plan from evidence (typed `propose_plan`, checked in code) → run → check → the model picks one allowed "
     "correction → code applies it as a revised plan with `reason_for_change` → rerun → recheck (max 2)."),
    ("Guardrail 1", "Typed tools only; limits enforced in code",
     [("src/agent/tool_calls.py", "parse_tool_call"), ("src/contracts/schemas.py", "SimulationSpec"),
      ("src/contracts/limits.py", "MAX_ATOMS")],
     "The model can only emit offered tool calls with strictly validated arguments; no shell/Python/LAMMPS text."),
    ("Guardrail 2", "Sandboxed worker",
     [("src/worker/runner.py", "DockerRunner"), ("src/worker/entrypoint.py", "isolation_evidence")],
     "Li: fresh container per job, no network, read-only root, non-root, 2 CPU / 2 GB / 300 s, only the run folder."),
    ("Guardrail 3", "Untrusted text is data; paths stay inside run folders",
     [("src/literature/search.py", "instruction_flags"), ("src/contracts/schemas.py", "Artifact"),
      ("src/security/paths.py", "run_directory")],
     "Paper/memory text only inside <evidence>/<memory> tags and flagged; artifact paths cannot escape."),
    ("Guardrail 4", "Numbers in the report come from checked outputs",
     [("src/agent/report.py", "check_report"), ("src/agent/graph.py", "build_graph.write_report")],
     "Every claim cites retrieved passages or checked runs; its numbers must appear in what it cites."),
    ("Worker failure handling", "Unsupported approved configuration is recorded without execution",
     [("src/worker/job_tools.py", "PhysicsJobTools.submit_job"),
      ("src/worker/job_tools.py", "PhysicsJobTools.validate_result"),
      ("tests/test_worker.py", "test_approved_fire_box_request_is_recorded_as_fixable_without_running")],
     "Saved failed job; no worker launch. A compatible repair derives from the saved typed request, never error text."),
    ("Scientific tools", "Vacancy candidates, relaxation and formation energies",
     [("src/science/structures.py", "build_graphene_candidate"), ("src/science/relax.py", "run_graphene"),
      ("src/analysis/energies.py", "analyze_formation_energies")],
     "Checked local candidates, reference runs and formation energy per defect; not verified ground states or experimental predictions."),
    ("Scientific tools", "Small-strain Young's modulus and compatible comparisons",
     [("src/science/strain.py", "run_strain_series"), ("src/science/strain_validation.py", "validate_strain"),
      ("src/analysis/elasticity.py", "analyze_elasticity_groups")],
     "Free lateral/shear stress; 2D units and explicit thickness convention. Compatible groups and matched directional differences are checked."),
    ("Scientific tools", "Short MD and NVE conservation (optional agent adapter)",
     [("src/science/md.py", "run_md"), ("src/science/md_validation.py", "validate_md"),
      ("src/analysis/md.py", "analyze_md")],
     "Worker supports short checked MD with a 1% thermal-scale drift guard; agent MD remains opt-in through integration/prepare_md.py, separate from core live evaluation."),
    ("Scientific reuse", "Recheck a saved relaxation before execution",
     [("src/science/reuse.py", "prepare_reuse"), ("src/worker/job_tools.py", "PhysicsJobTools.submit_job")],
     "Checks status, identity, hashes and numerical data before copying fixed-name inputs into the same restricted worker."),
    ("Integration", "Checked analysis to reports and durable memory",
     [("src/worker/agent_tools.py", "analyze_completed"), ("src/agent/graph.py", "build_graph.analyze")],
     "Tian's compatible elastic groups and checked directional differences are retained; failed runs remain failed."),
    ("Adversarial Evals", "Three live prompt-injection scenarios",
     [("evals/attacks/attack1/run_attack1.py", "run_once"), ("integration/safety_phase6.py", "run_attack"),
      ("integration/review_attack_evidence.py", "analyze")],
     "[Live traces and outcomes](evals/attacks/README.md) cover retrieved paper content, worker logs and a retrieved workflow tip; historical snapshots remain identified."),
    ("Evaluation Harness", "Real-worker full agent vs. one-pass baseline",
     [("integration/evaluate_phase6.py", "run_one"), ("integration/evaluate_phase6.py", "summary"),
      ("src/agent/graph.py", "ONE_PASS_BASELINE"), ("integration/live_acceptance.py", "main")],
     "12 matched evaluation tasks retain their historical snapshots. Separate focused acceptance runs R1/I2/I3 once each; manual UI approval/rejection remains separate."),
    ("Deployment / Persistence", "Local app + Docker worker + SQLite",
     [("src/ui/services.py", "new_study"), ("src/tools/runtime.py", "runtime_dir"),
      ("src/worker/job_tools.py", "PhysicsJobTools")],
     "Streamlit on a laptop with the [worker image](docker/Dockerfile). SQLite and artifacts persist in the host runtime directory."),
]


def _span(path: Path, symbol: str) -> str:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    nodes = tree.body
    target = None
    for part in symbol.split("."):
        target = next((n for n in nodes if getattr(n, "name", None) == part
                       or (isinstance(n, (ast.Assign, ast.AnnAssign))
                           and part in [getattr(t, "id", None) for t in
                                        (n.targets if isinstance(n, ast.Assign) else [n.target])])), None)
        if target is None:
            raise LookupError(f"{symbol} not found in {path.relative_to(ROOT)}")
        nodes = getattr(target, "body", [])
    start = min([target.lineno] + [d.lineno for d in getattr(target, "decorator_list", [])])
    return f"{start}" if target.end_lineno == start else f"{start}–{target.end_lineno}"


def build_table() -> str:
    lines = ["| Category | Claimed Feature / Guardrail / Eval | Source File(s) & Line Numbers | Key Class / Function | Notes / Scope |",
             "|---|---|---|---|---|"]
    for category, claim, refs, notes in ROWS:
        where, names = [], []
        for file, symbol in refs:
            path = ROOT / file
            if path.exists():
                where.append(f"`{file}`:{_span(path, symbol)}")
            else:
                where.append(f"`{file}` (not in this checkout)")
            names.append(f"`{symbol}`")
        lines.append(f"| {category} | {claim} | {'<br>'.join(where)} | {', '.join(names)} | {notes} |")
    return "\n".join(lines)


def main() -> int:
    text = README.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise SystemExit("README.md has no CODE-MAP markers")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    new = f"{head}{START}\n{build_table()}\n{END}{tail}"
    if "--check" in sys.argv:
        if new != text:
            print("Capability-to-Code Map is out of date: run python scripts/code_map.py")
            return 1
        print("Capability-to-Code Map is up to date")
        return 0
    README.write_text(new, encoding="utf-8")
    print("README.md Capability-to-Code Map updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
