"""Final report rules (numbers and citations checked in code) and the out-of-scope decline."""

from __future__ import annotations

import pytest

from src.agent.decider import LLMDecider
from src.agent.llm import LLMSession
from src.agent.report import ReportRejected, RunFacts, check_report, render_checked_results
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


def test_directional_difference_requires_both_run_citations():
    difference = {
        "armchair_run_id": "run-armchair", "zigzag_run_id": "run-zigzag",
        "absolute_difference_N_per_m": 0.087426, "percent_difference": 0.024637,
    }
    armchair = RunFacts("run-armchair", {"strain": {"max_strain_fraction": 0.01}},
                        {"Y_2D_N_per_m": 354.892896, "lattice_constant_A": 2.46}, {}, difference)
    zigzag = RunFacts("run-zigzag", {}, {"Y_2D_N_per_m": 354.805470}, {})
    runs = {r.run_id: r for r in (armchair, zigzag)}
    statement = "The directional moduli differ by about 0.09 N/m, or 0.025% of their mean."
    summary = "The calculated directional difference is approximately 0.09 N/m."
    accepted = report({"statement": statement, "run_ids": list(runs)}, summary=summary)
    assert check_report(accepted, question="Compare the directions", evidence={}, runs=runs) == accepted
    misplaced = report({"statement": statement, "evidence_ids": ["run-armchair"], "run_ids": ["run-zigzag"]})
    [normalized] = check_report(misplaced, question="Compare the directions", evidence={}, runs=runs).claims
    assert normalized.evidence_ids == [] and normalized.run_ids == ["run-zigzag", "run-armchair"]
    wrong_percentage = report({"statement": statement.replace("0.025%", "2.46%"), "run_ids": list(runs)})
    with pytest.raises(ReportRejected, match="2.46"):
        check_report(wrong_percentage, question="Compare the directions", evidence={}, runs=runs)
    correct_with_window = report({"statement": statement + " Both runs use a ±1% strain window.",
                                  "run_ids": list(runs)})
    assert check_report(correct_with_window, question="Compare the directions", evidence={}, runs=runs) == correct_with_window
    wrong_summary = report({"statement": statement, "run_ids": list(runs)},
                           summary="The moduli differ by 2.46% of their mean.")
    with pytest.raises(ReportRejected, match="summary"):
        check_report(wrong_summary, question="Compare the directions", evidence={}, runs=runs)
    unknown = report({"statement": statement, "evidence_ids": ["run-other"], "run_ids": list(runs)})
    with pytest.raises(ReportRejected, match="not retrieved"):
        check_report(unknown, question="Compare the directions", evidence={}, runs=runs)
    for single in runs:
        unsupported = report({"statement": statement, "run_ids": [single]})
        with pytest.raises(ReportRejected, match="cited sources"):
            check_report(unsupported, question="Compare the directions", evidence={}, runs=runs)
    unsupported_summary = report({"statement": "The checked armchair modulus is 354.893 N/m.",
                                  "run_ids": ["run-armchair"]}, summary=summary)
    with pytest.raises(ReportRejected, match="summary"):
        check_report(unsupported_summary, question="Compare the directions", evidence={}, runs=runs)
    markdown = render_checked_results(study_id="study-test", outcome="passed", runs=[armchair, zigzag], fake=False)
    assert "Armchair `run-armchair` and zigzag `run-zigzag`: 0.08743 N/m (0.02464%" in markdown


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


def test_report_rejected_saves_only_checked_results(tmp_path):
    bad = reply(tool_calls=[call("write_report", summary="Our computed modulus is about 1.0 TPa overall.",
                                 claims=[{"statement": "Our computed modulus is 1.0 TPa.", "evidence_ids": []}])])
    run, store, _ = _run(tmp_path, [SUFFICIENT, PLAN, REDUCE, bad, bad, bad])
    final = run.run_with_policy(AUTO_APPROVE)
    assert final["outcome"] == "passed_after_correction" and not final.get("report")
    rejected = next(r["data"] for r in run.tracer.read() if r["step"] == "report_rejected")
    assert "cites nothing" in rejected["error"] and len(rejected["refused_attempts"]) == 3
    failed_run, passed_run = final["run_ids"]
    fallback = final["checked_results"]
    assert f"## Run `{passed_run}`" in fallback["markdown"]
    assert f"## Run `{failed_run}`" not in fallback["markdown"]
    assert "Our computed modulus is 1.0 TPa." not in fallback["markdown"]
    events = [r for r in run.tracer.read() if r["step"] in {"report", "checked_results"}]
    assert len(events) == 1 and events[0]["step"] == "checked_results"
    assert events[0]["data"]["run_ids"] == [passed_run]
    assert (tmp_path / "reports" / f"FAKE-{run.study_id}-checked-results.md").read_text() == fallback["markdown"]
    assert "Checked results:" in next(iter(store.notebook.values())).summary


@pytest.mark.parametrize("remaining", [0, 700])
def test_report_budget_stop_saves_checked_results(tmp_path, remaining, monkeypatch):
    monkeypatch.setenv("LLM_MAX_OUTPUT_TOKENS", "1000")
    # Leave room for planning preflight as its prompt/schema evolve, then consume the
    # budget in the measured correction response. This test targets report-stage stopping.
    budget = 10_000
    earlier_usage = sum(msg.usage_metadata["total_tokens"] for msg in (SUFFICIENT, PLAN))
    measured_correction = reply(inp=budget - earlier_usage - remaining - 860, out=860,
                                tool_calls=REDUCE.tool_calls)
    run, _, llm = _run(tmp_path, [SUFFICIENT, PLAN, measured_correction])
    llm.token_budget = budget
    final = run.run_with_policy(AUTO_APPROVE)
    trace = run.tracer.read()

    assert final["outcome"] == "passed_after_correction"
    assert "report" not in final and "checked_results" in final
    [stop] = [r["data"] for r in trace if r["step"] == "budget_stop"]
    assert stop["stage"] == "report"
    assert llm.tokens.calls == 3
    assert llm.tokens.total_tokens == budget - remaining


def test_report_retry_reserves_budget_again(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_MAX_OUTPUT_TOKENS", "2000")
    too_long = reply(inp=1750, out=1200, tool_calls=[call("write_report", summary="X" * 1501, claims=[])])
    run, _, llm = _run(tmp_path, [SUFFICIENT, PLAN, REDUCE, too_long, REPORT])
    llm.token_budget = 6000
    final = run.run_with_policy(AUTO_APPROVE)

    assert final["outcome"] == "passed_after_correction" and "checked_results" in final and "report" not in final
    assert llm.tokens.calls == 4 and llm.tokens.total_tokens < llm.token_budget
    [stop] = [r["data"] for r in run.tracer.read() if r["step"] == "budget_stop"]
    assert stop["stage"] == "report" and "estimated" in stop["error"]
    assert len(stop["refused_attempts"]) == 1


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


def test_literature_modulus_is_converted_from_the_cited_thickness_convention():
    evidence = {
        "ev-summary": {"source_id": "lee2008", "page": 1, "passage": "Young’s modulus is 1.0 TPa."},
        "ev-thickness": {"source_id": "lee2008", "page": 4,
                         "passage": "Young’s modulus of E = 1.0 ± 0.1 TPa and third-order stiffness of "
                                    "D = −2.0 ± 0.4 TPa, assuming an effective graphene thickness of 0:335 nm."},
    }
    statement = "The paper’s 1.0 TPa is equivalent to 335 ± 33.5 N m−1 under its thickness convention."
    converted = report({"statement": statement, "evidence_ids": ["ev-thickness"]},
                       summary="Converted using the paper’s thickness convention, the modulus is 335 N/m.")
    assert check_report(converted, question="Compare graphene moduli.", evidence=evidence, runs={}) == converted

    failures = [
        (statement, "ev-summary"),
        ("The converted Young’s modulus is 670 N/m.", "ev-thickness"),
        ("The converted Young’s modulus is 335 N/m².", "ev-thickness"),
        ("The paper directly measured 335 N/m.", "ev-thickness"),
    ]
    for unsupported, cited in failures:
        with pytest.raises(ReportRejected, match="cited sources"):
            check_report(report({"statement": unsupported, "evidence_ids": [cited]}),
                         question="Compare graphene moduli.", evidence=evidence, runs={})


def test_literature_conversion_does_not_combine_unlinked_passages():
    evidence = {
        "ev-modulus": {"source_id": "lee2008", "page": 1, "passage": "Young’s modulus is 1.0 TPa."},
        "ev-thickness": {"source_id": "lee2008", "page": 4, "passage": "The film has a thickness of 0.335 nm."},
    }
    combined = report({"statement": "The converted modulus is 335 N/m.",
                       "evidence_ids": ["ev-modulus", "ev-thickness"]})
    with pytest.raises(ReportRejected, match="cited sources"):
        check_report(combined, question="Compare graphene moduli.", evidence=evidence, runs={})


def test_literature_conversion_supports_angstrom_thickness():
    evidence = {"ev-lee": {"source_id": "lee2008", "page": 4,
                           "passage": "Young’s modulus is 1.0 TPa using an effective thickness of 3.35 Å."}}
    claim = report({"statement": "The paper gives an equivalent 335 N/m at its stated thickness.",
                    "evidence_ids": ["ev-lee"]})
    assert check_report(claim, question="Compare graphene moduli.", evidence=evidence, runs={}) == claim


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


@pytest.mark.parametrize("token", ["2.83e-4", "2.83e‑4", "2.83×10⁻⁴", "2.83 × 10^−4"])
def test_scientific_notation_checks_the_whole_quantity(token):
    run = RunFacts("run-relax", {}, {"max_force_eV_per_A": 0.000283115636}, {})
    claim = {"statement": f"The maximum residual force is {token} eV/Å.", "run_ids": [run.run_id]}
    check_report(report(claim), question="Relax graphene", evidence={}, runs={run.run_id: run})
    wrong = {**claim, "statement": claim["statement"].replace("2.83", "3.83")}
    with pytest.raises(ReportRejected, match="cited sources"):
        check_report(report(wrong), question="Relax graphene", evidence={}, runs={run.run_id: run})


def test_scientific_notation_is_read_from_cited_passages():
    evidence = {"ev-force": {"source_id": "reference", "page": 1,
                             "passage": "The residual force was 2.83 × 10⁻⁴ eV/Å."}}
    claim = {"statement": "The paper reports 0.000283 eV/Å.", "evidence_ids": ["ev-force"]}
    check_report(report(claim), question="Relax graphene", evidence=evidence, runs={})
