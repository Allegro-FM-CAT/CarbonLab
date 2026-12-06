"""Final report rules (numbers and citations checked in code) and the out-of-scope decline."""

from __future__ import annotations

import pytest

from src.agent.decider import LLMDecider
from src.agent.llm import LLMSession
from src.agent.report import ReportRejected, RunFacts, check_report
from src.agent.runner import AUTO_APPROVE, StudyRun
from src.agent.tool_calls import WriteReportArgs
from src.memory.store import InMemoryStore
from src.tools.fakes import FakeToolbox
from tests.stubs import StubChatModel, call, reply
from tests.test_agent_loop import PLAN, REDUCE, REPORT, SUFFICIENT

EVIDENCE = {
    "ev-lee": {"source_id": "lee2008", "page": 4,
               "passage": "These correspond to Young's modulus of E = 1.0 ± 0.1 TPa assuming an effective "
                          "graphene thickness of 0.335 nm."},
    "ev-ban": {"source_id": "banhart2011", "page": 12,
               "passage": "single vacancy 5-9 7.3–7.5 1.2–1.4 24 double vacancy 5-8-5 7.2–7.9"},
}
RUNS = {"run-mod": RunFacts("run-mod", {"calc_type": "strain_energy", "supercell": [4, 4],
                                        "strain": {"direction": "armchair", "points": 7, "max_strain_fraction": 0.01}},
                            {"E_2D": 336.4}, {"E_2D": "N/m"})}


def report(*claims, summary="A short summary of the study results.") -> WriteReportArgs:
    return WriteReportArgs.model_validate({"summary": summary, "claims": list(claims)})


def check(r):
    return check_report(r, question="What is graphene's Young's modulus?", evidence=EVIDENCE, runs=RUNS)


def test_supported_claims_pass():
    check(report(
        {"statement": "Lee et al. measured E = 1.0 TPa assuming a 0.335 nm thickness.", "evidence_ids": ["ev-lee"]},
        {"statement": "Our 4x4 strain series with a 1% window gives E_2D = 336.4 N/m.", "run_ids": ["run-mod"]},
        {"statement": "Banhart lists 7.3–7.5 eV for a single vacancy.", "evidence_ids": ["ev-ban"]},
    ))


@pytest.mark.parametrize("claim, match", [
    ({"statement": "Graphene is stiff and strong overall."}, "cites nothing"),
    ({"statement": "Lee reports a stiff sheet overall.", "evidence_ids": ["ev-invented"]}, "not retrieved"),
    ({"statement": "Our run shows a stiff sheet overall.", "run_ids": ["run-other"]}, "not checked runs"),
    ({"statement": "Our run gives E_2D = 340 N/m.", "run_ids": ["run-mod"]}, r"\[340\.0\]"),           # rounded up
    ({"statement": "Our computed modulus is 1.0 TPa.", "run_ids": ["run-mod"]}, "not contain"),     # value from lit
    ({"statement": "Lee measured E = 1.2 TPa.", "evidence_ids": ["ev-lee"]}, r"\[1\.2\]"),
], ids=["no-citation", "unknown-evidence", "unknown-run", "rounded-number", "lit-as-computed", "wrong-lit-value"])
def test_unsupported_claims_are_refused(claim, match):
    with pytest.raises(ReportRejected, match=match):
        check(report(claim))


def test_misread_table_label_is_not_caught_by_code():
    """Documented limit: '5-9' is a configuration label in the passage, so code cannot refuse it."""
    check(report({"statement": "Banhart gives 5-9 eV for a single vacancy.", "evidence_ids": ["ev-ban"]}))


def _run(tmp_path, replies, question="What is the 0 K Young's modulus of pristine graphene?"):
    llm = LLMSession(StubChatModel(replies))
    store = InMemoryStore()
    run = StudyRun(question, store=store, tools=FakeToolbox(), decider=LLMDecider(llm), tokens=llm.tokens.as_dict,
                   trace_dir=tmp_path / "traces")
    return run, store, llm


def test_out_of_scope_question_is_declined_without_running(tmp_path):
    decline = reply(tool_calls=[call("decline_out_of_scope",
                                     reason="Band gaps need an electronic-structure method; Tersoff has none.",
                                     suggestion="Ask for the Young's modulus instead.")])
    run, store, _ = _run(tmp_path, [SUFFICIENT, decline], "What is the band gap of graphene with a vacancy?")
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "out_of_scope"
    steps = [r["step"] for r in run.tracer.read()]
    assert "declined" in steps and "approval_requested" not in steps and store.jobs == {}


def test_report_refused_three_times_still_saves_the_notebook(tmp_path):
    bad = reply(tool_calls=[call("write_report", summary="Our computed modulus is about 1.0 TPa overall.",
                                 claims=[{"statement": "Our computed modulus is 1.0 TPa.", "evidence_ids": []}])])
    run, store, _ = _run(tmp_path, [SUFFICIENT, PLAN, REDUCE, bad, bad, bad])
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "passed_after_correction" and not final.get("report")
    rejected = next(r["data"] for r in run.tracer.read() if r["step"] == "report_rejected")
    assert "cites nothing" in rejected["error"] and len(rejected["refused_attempts"]) == 3
    assert len(store.notebook) == 1


def test_no_report_when_nothing_ran(tmp_path):
    run, store, llm = _run(tmp_path, [SUFFICIENT, PLAN])
    run.start()
    final = run.resume({"approved": False, "reviewer": "t"})
    assert final["outcome"] == "rejected"
    assert "report_skipped" in [r["step"] for r in run.tracer.read()] and llm.tokens.calls == 2


def test_report_is_written_and_labeled_fake(tmp_path):
    run, _, _ = _run(tmp_path, [SUFFICIENT, PLAN, REDUCE, REPORT])
    final = run.run_with_policy(AUTO_APPROVE)
    text = (tmp_path / "reports").glob("FAKE-*.md").__next__().read_text()
    assert final["report"]["markdown"] == text and text.startswith("> **FAKE TOOLS")


def test_numbers_inside_ids_are_ignored():
    # Real model output: the run id in the sentence made "923" look like a stated number.
    check(report({"statement": "Run run-mod (study-fd6923eb, ev-113f34c67032) gives E_2D = 336.4 N/m.",
                  "run_ids": ["run-mod"]}))


def test_source_year_and_pdf_colon_decimal_are_supported():
    # Real model claim refused by mistake: "Lee 2008 ... thickness of 0.335 nm" with a "0:335" passage.
    ev = {"ev-lee": {"source_id": "lee2008", "page": 4, "passage": "E = 1.0 ± 0.1 TPa, thickness of 0:335 nm."}}
    check_report(report({"statement": "Lee 2008 reports E = 1.0 TPa with a 0.335 nm thickness.",
                         "evidence_ids": ["ev-lee"]}), question="q", evidence=ev, runs={})


def test_summary_numbers_must_come_from_provided_sources():
    with pytest.raises(ReportRejected, match="summary states"):
        check(report({"statement": "Lee measured E = 1.0 TPa.", "evidence_ids": ["ev-lee"]},
                     summary="Our simulation found 1.05 TPa, close to experiment."))
    check(report({"statement": "Lee measured E = 1.0 TPa.", "evidence_ids": ["ev-lee"]},
                 summary="Experiment gives 1.0 TPa; our run gives 336.4 N/m in 2D."))


def test_unit_conversions_and_thickness_convention():
    # Live pilot: correct claims were refused for "3.35 Å" (passage says 0.335 nm) and for stating the
    # 0.335 nm convention while citing a run that reports TPa.
    ev = {"ev-lee": {"source_id": "lee2008", "page": 4, "passage": "E = 1.0 TPa assuming a thickness of 0.335 nm."}}
    run = {"run-3d": RunFacts("run-3d", {"calc_type": "strain_energy"}, {"Y_2D_N_per_m": 354.89, "Y_3D_TPa": 1.059},
                              {"Y_2D_N_per_m": "N/m", "Y_3D_TPa": "TPa"})}
    ok = report(
        {"statement": "Lee uses a thickness of 3.35 Å and reports 1000 GPa.", "evidence_ids": ["ev-lee"]},
        {"statement": "Our run gives 354.89 N/m, i.e. 1.059 TPa with an effective thickness of 0.335 nm.",
         "run_ids": ["run-3d"]},
        summary="Thickness 3.35 Å convention; computed 1.059 TPa.")
    check_report(ok, question="q", evidence=ev, runs=run)
    # Conversions are unit-bound: a bare 3.35 or "10 eV" from a 1.0 source still fails ("10" alone would be a small count).
    for bad in ["Lee uses a value of 3.35 for something.", "Lee reports 1.5 eV for the sheet."]:
        with pytest.raises(ReportRejected):
            check_report(report({"statement": bad, "evidence_ids": ["ev-lee"]}), question="q", evidence=ev, runs=run)
