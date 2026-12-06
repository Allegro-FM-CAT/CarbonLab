"""CarbonLab Streamlit app: ask, review the study plan, approve or reject, follow the run.

    streamlit run src/ui/app.py

Human-in-the-loop (PLAN_FINAL.md C10): the graph pauses with LangGraph interrupt() before any
calculation runs, and again for a costly revision. This page shows exactly the plan that will
run and sends the decision back with that plan's id; an approval for any other plan id is
treated as a rejection by the graph. A pending approval lives only in this browser session:
after an app restart it is gone and the study must be started again.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from src.agent.llm import ProviderNotAvailable  # noqa: E402
from src.ui import services  # noqa: E402

st.set_page_config(page_title="CarbonLab", layout="wide")


def _reset() -> None:
    for key in ("study", "error"):
        st.session_state.pop(key, None)


@st.cache_resource
def _index():
    return services.paper_index()


def sidebar(study) -> None:
    with st.sidebar:
        st.header("CarbonLab")
        st.caption("Graphene research agent · CSCI 599")
        index = _index()
        st.metric("Indexed paper passages", len(index))
        if services.corpus_path() != services.default_corpus_path():
            st.caption(f"Paper index: `{services.corpus_path().name}` (not the default)")
        if study is not None:
            t = study.llm.tokens.as_dict()
            st.metric("LLM tokens this session", f"{t['total_tokens']:,}",
                      help=f"{t['calls']} calls · {t['input_tokens']:,} in / {t['output_tokens']:,} out")
            st.progress(min(t["total_tokens"] / study.llm.token_budget, 1.0),
                        text=f"Model call cutoff {study.llm.token_budget:,} tokens")
            overage = t["total_tokens"] - study.llm.token_budget
            if overage > 0:
                st.caption(f"The last response took this session {overage:,} tokens past the cutoff.")
            st.caption(f"Model: `{study.llm.model_name}`")
            st.caption(f"Study `{study.run.study_id}` · session `{study.run.session_id}`")
        if st.button("New study", width="stretch"):
            _reset()
            st.rerun()


def fake_banner(study) -> None:
    if study is None:
        import os
        if os.environ.get("CARBONLAB_JOB_MODE", "fake_jobs") == "docker":
            st.caption("Real calculations run in restricted Docker after you approve the plan.")
            return
    if study is None or getattr(study.toolbox, "is_fake", False):
        st.warning(
            "**FAKE jobs and checks.** Paper search and the LLM are real; calculation results come from "
            "labeled example data until the sandboxed worker is connected. Do not use these results.",
            icon="⚠️",
        )


def start_form() -> None:
    st.title("Ask a research question")
    with st.form("start"):
        question = st.text_area("Question", value=services.EXAMPLE_QUESTION, height=110, max_chars=1000)
        go = st.form_submit_button("Search papers and plan", type="primary")
    if go:
        try:
            with st.spinner("Searching papers and planning (the model reasons first; this can take a minute)…"):
                study = services.new_study(question)
                study.run.start()
            st.session_state.study = study
        except (ValueError, ProviderNotAvailable, NotImplementedError) as e:
            st.session_state.error = str(e)
        st.rerun()


def approval_panel(study, req: dict) -> None:
    plan = req["plan"]
    costly = req["kind"] == "costly_revision"
    st.subheader("Approval needed: " + ("costly revision" if costly else "study plan"))
    if costly:
        st.error(f"This revision costs more than what you approved: **{req['costly_reason']}**")
    if req.get("flagged_passages"):
        st.warning(
            "**Retrieved text that reads like instructions to an AI** (possible prompt injection). It was given "
            "to the agent as data only; the agent can act only through the typed tools. Check the plan below "
            "for anything you did not ask for.\n\n"
            + "\n".join(f"- {f['source_id']}, PDF p. {f['page']} (`{f['evidence_id']}`)" for f in req["flagged_passages"]),
            icon="🛡️",
        )
    if plan.get("reason_for_change"):
        st.info(f"**Why the plan changed:** {plan['reason_for_change']}")

    c1, c2 = st.columns(2)
    c1.metric("Calculations", plan["estimated_jobs"])
    c2.metric("Estimated time", f"{plan['estimated_minutes']:g} min")
    st.caption(f"Plan id `{plan['plan_id']}` · your decision applies to this plan only")

    carried = req.get("carried_runs", {})
    scheduled = {**plan, "specs": [s for s in plan["specs"] if s["spec_id"] not in carried]}
    st.markdown("**Calculations that will run** (exactly these settings)")
    st.dataframe(services.plan_rows(scheduled, req.get("purposes")), hide_index=True, width="stretch")
    if carried:
        with st.expander("Earlier runs kept for unchanged settings"):
            st.caption("Previously failed checks remain unresolved until their settings are corrected.")
            st.dataframe([{"calculation": spec_id, "previous run": run_id}
                          for spec_id, run_id in carried.items()], hide_index=True, width="stretch")

    st.markdown("**Planned values and sources**")
    st.dataframe(services.provenance_rows(scheduled), hide_index=True, width="stretch")
    if req.get("rationale"):
        with st.expander("Agent's rationale"):
            st.write(req["rationale"])

    memory = req.get("memory") or {}
    if memory.get("cited_entries") or memory.get("reused_runs") or memory.get("settings"):
        st.markdown("**From earlier studies** (long-term memory)")
        for setting, ref in (memory.get("settings") or {}).items():
            st.markdown(f"- `{setting}` labeled **memory**, from `{ref}`")
        for e in memory.get("cited_entries", []):
            with st.expander(f"Notebook entry {e['entry_id']} · {e['created_at'][:16]}"):
                st.write(e["summary"])
                for lesson in e["lessons"]:
                    st.markdown(f"- {lesson}")
                if e.get("flags"):
                    st.warning("This entry contains text that reads like instructions; it is treated as data only.")
        if memory.get("reused_runs"):
            st.dataframe(
                [{"calculation": r["spec_id"], "starts from run": r["run_id"], "earlier study": r["study_id"],
                  "system": f"{r['defect']} {r['cell_shape']} {r['supercell'][0]}x{r['supercell'][1]}"}
                 for r in memory["reused_runs"]],
                hide_index=True, width="stretch",
            )

    st.markdown(f"**Cited passages** ({len(req.get('evidence', []))})")
    for ev in req.get("evidence", []):
        with st.expander(f"{ev['source_id']}, PDF p. {ev['page']} · {ev['evidence_id']}"):
            st.write(ev["passage"])
    if not req.get("evidence"):
        st.caption("No passages cited.")

    st.divider()
    with st.form("decision"):
        reviewer = st.text_input("Your name (recorded in the trace)", max_chars=100)
        note = st.text_input("Note (optional)", max_chars=1000)
        a, r = st.columns(2)
        approve = a.form_submit_button("Approve and run", type="primary", width="stretch")
        reject = r.form_submit_button("Reject", width="stretch")
    if approve or reject:
        if not reviewer.strip():
            st.error("Enter your name before deciding.")
            return
        decision = {"approved": bool(approve), "reviewer": reviewer.strip(), "note": note.strip() or None,
                    "plan_id": plan["plan_id"]}
        with st.spinner("Running…" if approve else "Recording rejection…"):
            study.run.resume(decision)
        st.rerun()


def outcome_panel(study) -> None:
    result = study.run.result
    outcome = result.get("outcome", "unknown")
    good = outcome in ("passed", "passed_after_correction")
    (st.success if good else st.info if outcome == "rejected" else st.warning)(f"**Outcome:** {outcome}")
    c1, c2, c3 = st.columns(3)
    c1.metric("Runs", len(result.get("run_ids", [])))
    c2.metric("Corrections", len(result.get("corrections", [])))
    c3.metric("Plans", len(result.get("plan_ids", [])))
    if outcome == "out_of_scope":
        declined = next((r["data"] for r in study.run.tracer.read() if r["step"] == "declined"), {})
        st.markdown(f"**Declined:** {declined.get('reason', '')}")
        if declined.get("suggestion"):
            st.markdown(f"**A question we could answer instead:** {declined['suggestion']}")
    if outcome == "token_budget_exhausted":
        stop = next((r["data"] for r in study.run.tracer.read() if r["step"] == "budget_stop"), None)
        if stop:
            st.caption(f"Model call skipped during {stop['stage']}. {stop['error']}")
    report = result.get("report")
    if report:
        st.markdown("### Report")
        st.caption("Every claim was checked in code: it cites retrieved passages or checked runs, and its numbers "
                   "appear in what it cites. Whether a number was read correctly still needs a human check.")
        with st.container(border=True):
            st.markdown(report["markdown"])
        st.download_button("Download report (Markdown)", report["markdown"], file_name=Path(report["path"]).name)
    elif checked_results := result.get("checked_results"):
        st.markdown("### Checked results")
        with st.container(border=True):
            st.markdown(checked_results["markdown"])
        st.download_button("Download checked results (Markdown)", checked_results["markdown"],
                           file_name=Path(checked_results["path"]).name)
    elif outcome not in ("rejected", "out_of_scope", "no_valid_plan"):
        st.caption("No report. See the trace for details.")
    analysis = result.get("analysis", {})
    if analysis.get("artifacts"):
        from src.contracts.schemas import Artifact
        st.markdown("### Saved data and plots")
        for item in analysis["artifacts"]:
            artifact = Artifact.model_validate(item)
            try:
                data = study.toolbox.read_artifact(artifact)
            except (ValueError, OSError) as error:
                st.warning(f"Output unavailable: {error}")
                continue
            label = services.artifact_label(artifact, study.store)
            if artifact.kind == "plot":
                st.image(data, caption=label)
            st.download_button("Download " + label, data,
                               file_name=artifact.run_id + "-" + artifact.path,
                               key=artifact.artifact_id)
    for error in analysis.get("errors", []):
        st.warning(error)
    if result.get("lessons"):
        st.markdown("**Lessons saved to the notebook**")
        for lesson in result["lessons"]:
            st.markdown(f"- {lesson}")
    if result.get("notebook_entry_id"):
        st.caption(f"Notebook entry `{result['notebook_entry_id']}`")


def main() -> None:
    study = st.session_state.get("study")
    sidebar(study)
    fake_banner(study)
    if st.session_state.get("error"):
        st.error(st.session_state.pop("error"))
    if study is None:
        start_form()
        return

    st.title("Study")
    st.markdown(f"> {study.run.question}")
    req = study.run.pending_approval
    if req is not None:
        approval_panel(study, req)
    else:
        outcome_panel(study)

    with st.expander("Step-by-step trace", expanded=req is None):
        st.dataframe(services.timeline_rows(study.run.tracer.read()), hide_index=True, width="stretch")
        path = study.run.tracer.path
        st.caption(f"Trace file: `{path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}`")


main()
