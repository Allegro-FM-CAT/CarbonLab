"""Real optional MD graph/SQLite/approval check with SCRIPTED model decisions, no API.

Uses a copy of an existing completed real SQLite study; never edits the source database.
"""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from integration.phase5_check import ScriptedModel
from src.agent.llm import LLMSession
from src.literature.search import PaperIndex
from src.memory.sqlite_store import SQLiteStore
from src.tools.runtime import runtime_dir
from src.ui import services


class MDModel(ScriptedModel):
    def __init__(self, source_id):
        super().__init__([], "Short MD from a checked saved structure.")
        self.source_id = source_id
        self.model = "SCRIPTED-MD-graph-check-no-API"

    def invoke(self, messages):
        from langchain_core.messages import AIMessage
        names = {t["name"] for t in self.tools}
        if "propose_md_plan" in names:
            self.calls += 1
            args = {"calculations": [{"purpose": "check NVE drift and correct timestep if needed",
                     "input_structure_run_id": self.source_id, "seed": 42,
                     "md": {"timestep_fs": 2., "temperature_K": 300, "thermostat_steps": 0, "nve_steps": 50}}],
                    "rationale": "Reuse the checked saved geometry; execute an allowed smaller timestep if the measured drift fails."}
            return AIMessage(content="", tool_calls=[{"name": "propose_md_plan", "args": args, "id": "md-plan"}],
                             usage_metadata={"input_tokens": 0, "output_tokens": 0, "total_tokens": 0})
        if "write_report" in names:
            rows = json.loads(messages[-1].content.split("<observation>\n", 1)[1].split("\n</observation>", 1)[0])
            checked = [r for r in rows if "nve_peak_fraction_thermal" in r["measured"]]
            claims = [{"statement": f"Peak NVE total-energy deviation is {r['measured']['nve_peak_fraction_thermal']*100:.8f}% of the target thermal kinetic-energy scale.",
                       "run_ids": [r["run_id"]]} for r in checked]
            args = {"summary": "The checked short MD run passes its declared energy-conservation guard.", "claims": claims,
                    "limitations": "Scripted model decisions; a short numerical run does not establish equilibrium thermodynamic properties."}
            return AIMessage(content="", tool_calls=[{"name": "write_report", "args": args, "id": "md-report"}],
                             usage_metadata={"input_tokens": 0, "output_tokens": 0, "total_tokens": 0})
        return super().invoke(messages)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed-db", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--defect", choices=["none", "single_vacancy"], default="single_vacancy")
    args = parser.parse_args()
    folder = runtime_dir() / "md-agent-check" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    db = folder / "carbonlab.db"
    with sqlite3.connect(args.seed_db.resolve().as_uri() + "?mode=ro", uri=True) as source:
        with sqlite3.connect(db) as destination:
            source.backup(destination)
    store = SQLiteStore(db)
    candidates = []
    for job in store.find_experiments(passed_only=True):
        spec = next(s for s in store.get_plan(job.plan_id).specs if s.spec_id == job.spec_id)
        if spec.calc_type.value == "relax" and spec.defect.value == args.defect:
            candidates.append(job)
    if not candidates:
        raise ValueError("Seed study has no matching checked relaxation")
    source_id = candidates[0].run_id
    store.close()
    os.environ["CARBONLAB_ENABLE_MD"] = "1"
    study = services.new_study("Run short MD and NVE from our saved carbon structure. Begin at 2 fs for 50 NVE steps; "
                               "reduce the timestep if the measured conservation check fails.", mode="docker",
                               llm=LLMSession(MDModel(source_id)), index=PaperIndex.load(args.corpus),
                               db_path=db, trace_dir=folder / "traces")
    study.run.start()
    request = study.run.pending_approval
    assert request is not None and not study.run.result.get("run_ids")
    row = services.plan_rows(request["plan"])[0]
    assert row["MD timestep (fs)"] == 2. and row["MD NVE steps"] == 50
    final = study.run.resume({"approved": True, "reviewer": "SCRIPTED MD integration approval",
                              "plan_id": request["plan"]["plan_id"]})
    evidence = dict(scope=__doc__, source_run_id=source_id, source_defect=args.defect,
                    seed_database=str(args.seed_db), approval=request, result=final,
                    trace=str(study.run.tracer.path), jobs=[], artifacts=final.get("analysis", {}).get("artifacts", []))
    for rid in final.get("run_ids", []):
        evidence["jobs"].append(dict(job=study.store.get_job(rid).model_dump(mode="json"),
            validation=study.store.get_validation(rid).model_dump(mode="json")))
    (folder / "summary.json").write_text(json.dumps(evidence, indent=2, default=str) + "\n")
    study.store.close()
    print(json.dumps({"outcome": final.get("outcome"), "corrections": final.get("corrections"), "run_ids": final.get("run_ids")}))
    print("MD_GRAPH=" + str(folder / "summary.json"))
    if final.get("outcome") != "passed_after_correction" or not final.get("analysis", {}).get("artifacts"):
        raise RuntimeError("MD graph check did not pass after correction; inspect its saved summary/trace")


if __name__ == "__main__":
    main()
