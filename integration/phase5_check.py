"""Run in the combined checkout. Real Docker/SQLite/papers; SCRIPTED model, no API calls.

This checks integration plumbing and numerical execution, not autonomous LLM decisions.
Use --runtime pointing to the Colima-mounted runtime and --pages to Li's extracted pages.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class ScriptedModel:
    model = "SCRIPTED-integration-check-no-API"

    def __init__(self, calculations, rationale):
        self.calculations = calculations
        self.rationale = rationale
        self.tools = []
        self.calls = 0

    def bind_tools(self, tools, **kwargs):
        self.tools = [t.get("function", t) for t in tools]
        return self

    def invoke(self, messages):
        from langchain_core.messages import AIMessage
        self.calls += 1
        names = {t["name"] for t in self.tools}
        prompt = messages[-1].content
        if "propose_plan" in names:
            name = "propose_plan"
            args = {"calculations": self.calculations, "rationale": self.rationale}
        elif "choose_correction" in names:
            name = "choose_correction"
            tool = next(t for t in self.tools if t["name"] == name)
            allowed = tool["parameters"]["properties"]["correction"]["enum"]
            choice = next((c for c in ["reduce_strain_range", "tighten_force_tolerance", "change_minimizer"] if c in allowed), allowed[0])
            args = {"correction": choice, "reason": "Scripted integration policy selects an allowed response to the measured failed check."}
        elif "write_report" in names:
            name = "write_report"
            rows = json.loads(prompt.split("<observation>\n", 1)[1].split("\n</observation>", 1)[0])
            claims = []
            for row in rows:
                values = row["measured"]
                if "formation_energy_eV" in values:
                    key, title, unit = "formation_energy_eV", "Formation energy", "eV per defect"
                elif "Y_2D_N_per_m" in values:
                    key, title, unit = "Y_2D_N_per_m", "Young's modulus", "N/m"
                else:
                    key, title, unit = "energy_eV", "Total potential energy", "eV"
                claims.append({"statement": f"{title} is {values[key]:.8f} {unit} for the checked candidate.",
                               "run_ids": [row["run_id"]]})
            args = {"summary": "These checked calculations exercise the combined research workflow with a scripted model.",
                    "claims": claims, "limitations": "Numerical integration checks do not establish physical accuracy or autonomous model reasoning."}
        else:
            name = "evidence_sufficient"
            args = {"reason": "Scripted test proceeds with the actual retrieved paper passages."}
        return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": f"script-{self.calls}"}],
                         usage_metadata={"input_tokens": 0, "output_tokens": 0, "total_tokens": 0})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--pages", type=Path, required=True)
    args = parser.parse_args()
    runtime = args.runtime.resolve()
    os.environ["CARBONLAB_RUNTIME_DIR"] = str(runtime)

    from src.agent.decider import LLMDecider
    from src.agent.llm import LLMSession
    from src.agent.runner import StudyRun
    from src.literature.corpus import Passage, split_page
    from src.literature.search import PaperIndex
    from src.memory.sqlite_store import SQLiteStore
    from src.science.validation import load_snapshot
    from src.tools.toolbox import Toolbox
    from src.worker.job_tools import PhysicsJobTools
    from src.worker.runner import DockerRunner
    import numpy as np

    passages = []
    for line in args.pages.read_text().splitlines():
        page = json.loads(line)
        for text in split_page(page["text"]):
            pid = "ev-" + hashlib.sha256(f"{page['source_id']}:{page['page']}:{text}".encode()).hexdigest()[:12]
            passages.append(Passage(passage_id=pid, source_id=page["source_id"], page=page["page"],
                                    text=text, file_sha256=page["file_sha256"]))
    index = PaperIndex(passages)
    assert len(index) > 0
    folder = runtime / "phase5-studies" / uuid4().hex[:8]
    folder.mkdir(parents=True)
    db = folder / "carbonlab.db"
    outcomes = []

    def calc(kind="relax", defect="none", **extra):
        return dict(purpose="checked carbon integration calculation", calc_type=kind, defect=defect,
                    cell_shape="rectangular", supercell_nx=3, supercell_ny=3,
                    max_iterations=500, force_tolerance_eV_per_A=.001, relax_cell=True, **extra)

    def study(label, calculations, rationale, *, reject=False):
        store = SQLiteStore(db)  # New connection/session on every call.
        jobs = PhysicsJobTools(store, DockerRunner(runtime))
        model = ScriptedModel(calculations, rationale)
        llm = LLMSession(model)
        run = StudyRun("Graphene carbon candidate integration: " + label, store=store,
                       tools=Toolbox(index, jobs), decider=LLMDecider(llm), tokens=llm.tokens.as_dict,
                       trace_dir=folder / "traces")
        run.start()
        assert run.pending_approval is not None, run.result
        assert not run.result.get("run_ids"), "A job ran before approval"
        request = run.pending_approval
        result = run.resume({"approved": not reject, "reviewer": "SCRIPTED integration approval policy",
                             "plan_id": request["plan"]["plan_id"]})
        if reject:
            assert result["outcome"] == "rejected" and not result.get("run_ids")
        else:
            assert result["outcome"] in {"passed", "passed_after_correction"}, result
            assert result.get("report") and result.get("analysis", {}).get("artifacts"), result
            assert store.list_notebook_entries(run.study_id)[0].artifact_ids
        record = dict(label=label, study_id=run.study_id, session_id=run.session_id,
                      approval=request, result=result, trace=str(run.tracer.path), scripted_calls=model.calls)
        outcomes.append(record)
        (folder / "progress.json").write_text(json.dumps(outcomes, indent=2, default=str) + "\n")
        print(json.dumps({"study": label, "outcome": result["outcome"], "run_ids": result.get("run_ids", [])}), flush=True)
        store.close()
        return result

    first = study("relaxation and formation energy", [calc(), calc(defect="single_vacancy")],
                  "Relax matching pristine and vacancy cells; compute formation energy from their checked outputs.")
    store = SQLiteStore(db)
    sources = {}
    for rid in first["run_ids"]:
        job = store.get_job(rid)
        spec = next(s for s in store.get_plan(job.plan_id).specs if s.spec_id == job.spec_id)
        sources[spec.defect.value] = rid
    old_entry = first["notebook_entry_id"]
    store.close()
    second = study("reuse after SQLite restart", [
        calc("strain_energy", defect, strain_direction="zigzag", strain_points=7,
             max_strain_fraction=.01, reuse_run_id=rid) for defect, rid in sources.items()],
        f"Reuse checked geometries from {old_entry} after restarting storage; recompute strain energies.")
    assert second["memory_used"]["reused_runs"]
    assert old_entry in second["memory_used"]["cited_entries"]
    equality = []
    for rid in second["run_ids"]:
        directory = runtime / "runs" / rid
        manifest = json.loads((directory / "reuse.json").read_text())
        source = manifest["source_run_id"]
        count = len(manifest["construction"]["parent_indices"])
        before = load_snapshot(directory, "initial", count)
        saved = load_snapshot(runtime / "runs" / source, "final", count)
        for key in ["positions_A", "cell_A", "parent_index", "atomic_numbers"]:
            assert np.allclose(before[key], saved[key], atol=1e-8, rtol=0), key
        equality.append(dict(run_id=rid, source_run_id=source, exact_start_within_A=1e-8))
    correction = study("real numerical failure and scripted correction", [calc(
        "strain_energy", strain_direction="armchair", strain_points=7, max_strain_fraction=.05)],
        "Exercise a wide strain window and let the scripted policy select an allowed correction if it fails.")
    assert correction["outcome"] == "passed_after_correction", "Expected real failure was not triggered; revise the test, never forge one"
    study("rejected approval", [calc()], "Exercise rejection before any real calculation is submitted.", reject=True)
    summary = dict(disclosure="REAL Docker jobs, numerical outputs, paper search and SQLite. SCRIPTED model and approval policy; no live LLM/API, no grading feature/evaluation claim.",
                   paper_passages=len(index), db=str(db), studies=outcomes, reuse_geometry_checks=equality)
    (folder / "summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")
    print("SUMMARY=" + str(folder / "summary.json"))


if __name__ == "__main__":
    main()
