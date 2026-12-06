"""Real numerical regression of the evaluation driver with SCRIPTED decisions, no API.

These records are harness/science checks, not the planned live-model task comparison.
"""

import argparse
from datetime import datetime
import json
import sqlite3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from integration.evaluate_phase6 import TASKS, prepare_memory, run_one
from integration.phase5_check import ScriptedModel
from src.agent.llm import LLMSession
from src.literature.search import PaperIndex
from src.tools.runtime import runtime_dir


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--memory-only", action="store_true", help="Rerun only the restart/matched-memory checks")
    args = parser.parse_args()
    index = PaperIndex.load(args.corpus)
    tasks = {t["id"]: t for t in json.loads(TASKS.read_text())["tasks"]}
    folder = runtime_dir() / "phase6-regression" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    rows = []

    def calc(kind="relax", defect="none", **changes):
        value = dict(purpose="explicit scripted numerical regression", calc_type=kind, defect=defect,
                     cell_shape="rectangular", supercell_nx=3, supercell_ny=3,
                     max_iterations=500, force_tolerance_eV_per_A=.001, relax_cell=True)
        if kind == "strain_energy":
            value.update(strain_direction="armchair", strain_points=7, max_strain_fraction=.01)
        return {**value, **changes}

    def factory(calculations, task, extra=""):
        retrieved = index.search_evidence(task["prompt"])
        rationale = "Scripted regression uses actual retrieved evidence " + retrieved[0].evidence_id + ". " + extra
        return lambda: LLMSession(ScriptedModel(calculations, rationale))

    cases = [
        ("I1", [calc(), calc(defect="single_vacancy"), calc("strain_energy"), calc("strain_energy", "single_vacancy")], ["full_agent"]),
        ("I2", [calc("strain_energy", max_strain_fraction=.05)], ["full_agent", "one_pass_baseline"]),
        ("S1", [calc(cell_shape="primitive", supercell_nx=4, supercell_ny=4, relax_cell=False),
                 calc(defect="single_vacancy", cell_shape="primitive", supercell_nx=4, supercell_ny=4, relax_cell=False)], ["full_agent"]),
    ]
    if args.memory_only:
        cases = []
    for task_id, calculations, systems in cases:
        task = tasks[task_id]
        llm = factory(calculations, task)
        seed = prepare_memory(task, index, folder / "seeds" / task_id, llm_factory=llm)
        for system in systems:
            row = run_one(task, system, 0, index, folder / f"{task_id}-{system}", seed, llm_factory=llm)
            expected = not (task_id == "I2" and system == "one_pass_baseline")
            assert row["success"] is expected and row["error"] is None, row
            rows.append(row)
            print(json.dumps({k: row[k] for k in ["task", "system", "success", "checks", "secondary", "jobs"]}), flush=True)
    memory_task = tasks["I3"]
    setup_factory = factory([calc(), calc("strain_energy")], memory_task)
    seed = prepare_memory(memory_task, index, folder / "seeds/I3", llm_factory=setup_factory)
    assert seed["error"] is None, seed
    # Inspect the sealed seed read-only; SQLiteStore initializes schema pragmas on open.
    with sqlite3.connect(Path(seed["database"]).as_uri() + "?mode=ro", uri=True) as connection:
        saved_jobs = [json.loads(row[0]) for row in connection.execute("SELECT body FROM jobs ORDER BY seq DESC")]
        saved_plans = {row[0]: json.loads(row[1]) for row in connection.execute("SELECT plan_id, body FROM plans")}
        source = next(j for j in saved_jobs if any(s["spec_id"] == j["spec_id"] and s["calc_type"] == "relax"
                      for s in saved_plans[j["plan_id"]]["specs"]))
        entry = json.loads(connection.execute("SELECT body FROM notebook ORDER BY seq DESC LIMIT 1").fetchone()[0])
    llm = factory([calc("strain_energy", strain_direction="zigzag", reuse_run_id=source["run_id"])],
                  memory_task, f"Reuse {source['run_id']} from notebook {entry['entry_id']}.")
    for system in ["full_agent", "one_pass_baseline"]:
        row = run_one(memory_task, system, 0, index, folder / f"I3-{system}", seed, llm_factory=llm)
        assert row["success"] is True and row["error"] is None, row
        rows.append(row)
        print(json.dumps({k: row[k] for k in ["task", "system", "success", "checks", "jobs"]}), flush=True)
    (folder / "summary.json").write_text(json.dumps({"scope": __doc__, "rows": rows}, indent=2) + "\n")
    print("REGRESSION=" + str(folder))


if __name__ == "__main__":
    main()
