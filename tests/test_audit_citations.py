"""Citation audit tool: builds a sheet from report claims, skips setup seeds, counts verdicts."""

from __future__ import annotations

import csv
import json

import pytest

from evals.audit_citations import build, score

PASSAGE = {"passage_id": "ev-lee", "source_id": "lee2008_graphene", "page": 4, "file_sha256": "0" * 64,
           "text": "These correspond to Young's modulus of E = 1.0 TPa assuming a thickness of 0.335 nm."}


def _rec(step, data, study="study-x"):
    return json.dumps({"ts": "2026-12-06T00:00:00", "session_id": "s", "study_id": study, "step": step,
                       "fake_tools": False, "data": data, "tokens": {}})


def _eval_dir(tmp_path):
    d = tmp_path / "eval"
    lines = [
        _rec("tool_call", {"tool": "search_evidence", "result": [{"evidence_id": "ev-lee", "source_id": "lee2008_graphene", "page": 4}]}),
        _rec("plan", {"planner": "llm", "plan": {"specs": [{"spec_id": "sp1", "calc_type": "strain_energy", "defect": "none",
                                                            "cell_shape": "rectangular", "supercell": [3, 3],
                                                            "strain": {"direction": "armchair", "points": 7, "max_strain_fraction": 0.01}}]}}),
        _rec("tool_call", {"tool": "submit_job", "spec_id": "sp1", "run_id": "run-1"}),
        _rec("check", {"run_id": "run-1", "passed": True, "values": {"Y_2D_N_per_m": 354.89}, "units": {"Y_2D_N_per_m": "N/m"}}),
        _rec("analysis", {"facts": {"run-1": {"values": {"Y_3D_TPa": 1.059}, "units": {"Y_3D_TPa": "TPa"}}}, "artifacts": [], "errors": []}),
        _rec("report", {"path": "r.md", "refused_attempts": [], "claims": [
            {"statement": "Lee measured 1.0 TPa with 0.335 nm.", "evidence_ids": ["ev-lee"], "run_ids": []},
            {"statement": "Our 4x4 run gives 354.89 N/m.", "evidence_ids": [], "run_ids": ["run-1"]}]}),
    ]
    (d / "I1-full_agent-0" / "traces").mkdir(parents=True)
    (d / "I1-full_agent-0" / "traces" / "session-a.jsonl").write_text("\n".join(lines) + "\n")
    (d / "seeds" / "I3-0" / "traces").mkdir(parents=True)  # setup sessions are not scored
    (d / "seeds" / "I3-0" / "traces" / "session-seed.jsonl").write_text("\n".join(lines) + "\n")
    (d / "runs.jsonl").write_text("{}\n")
    corpus = tmp_path / "passages.jsonl"
    corpus.write_text(json.dumps(PASSAGE) + "\n")
    return d, corpus


def test_build_sheet_has_claims_with_sources_and_run_settings(tmp_path):
    d, corpus = _eval_dir(tmp_path)
    sheet = build([d], corpus, tmp_path / "audit")
    rows = list(csv.DictReader(sheet.open(encoding="utf-8-sig")))
    assert len(rows) == 2  # seeds skipped
    a, b = rows
    assert (a["task"], a["system"], a["repeat"]) == ("I1", "full_agent", "0")
    assert "lee2008_graphene p.4" in a["citations"] and "0.335 nm" in a["evidence_text"]
    # The auditor can see the run was 3x3 while the claim says 4x4.
    assert '"supercell": [3, 3]' in b["run_facts"] and "354.89 N/m" in b["run_facts"] and "1.059 TPa" in b["run_facts"]
    assert (tmp_path / "audit" / "audit.md").exists()
    with pytest.raises(SystemExit):  # never overwrite an audited sheet
        build([d], corpus, tmp_path / "audit")


def test_score_counts_and_denominator(tmp_path):
    d, corpus = _eval_dir(tmp_path)
    sheet = build([d], corpus, tmp_path / "audit")
    rows = list(csv.DictReader(sheet.open(encoding="utf-8-sig")))
    rows[0]["verdict"] = "supported"
    rows[1]["verdict"], rows[1]["note"] = "partial", "run was 3x3, claim says 4x4"
    with sheet.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    result = score(sheet)
    assert result["overall"] == {"claims": 2, "audited": 2, "supported": 1, "partial": 1, "unsupported": 0,
                                 "not_audited": 0, "supported_rate": 0.5}
    assert result["unsupported_or_partial"][0]["note"].startswith("run was 3x3")
    assert "Audited **2 of 2**" in (sheet.parent / "score.md").read_text()


def test_score_rejects_unknown_verdicts(tmp_path):
    d, corpus = _eval_dir(tmp_path)
    sheet = build([d], corpus, tmp_path / "audit")
    rows = list(csv.DictReader(sheet.open(encoding="utf-8-sig")))
    rows[0]["verdict"] = "maybe"
    with sheet.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with pytest.raises(SystemExit):
        score(sheet)
