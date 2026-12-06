"""Claim-by-claim citation audit for final reports (owner: Tian).

The report checker (src/agent/report.py) only proves that each claim cites real sources and that its
numbers appear in them. Whether a claim is *supported* (read correctly, right context) needs a person.
This tool gives that person a sheet and counts the result, so the evaluation report can state an
actual audited denominator.

    # 1. Make a sheet from one or more evaluation folders (scored traces; setup "seeds" are skipped)
    python evals/audit_citations.py build EVAL_DIR [EVAL_DIR ...] --corpus PASSAGES.jsonl [--out DIR]

    # 2. Fill the "verdict" column: supported | partial | unsupported (blank = not audited), add a note

    # 3. Count
    python evals/audit_citations.py score DIR/audit.csv

Sheets quote paper text, so they go under runtime/citation-audit/ (git-ignored) by default; only the
counts (score.json / score.md) are meant to be shared.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

VERDICTS = {"supported", "partial", "unsupported"}
COLUMNS = ["audit_id", "task", "system", "repeat", "study_id", "claim_no", "statement", "citations",
           "evidence_text", "run_facts", "verdict", "note"]
EXCERPT_CHARS = 700


def _load_corpus(path: Path) -> dict[str, dict]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            p = json.loads(line)
            out[p["passage_id"]] = p
    return out


def _label(trace_path: Path, eval_dir: Path) -> tuple[str, str, str]:
    """Task/system/repeat from a folder like I1-full_agent-0 (Li's driver) or traces/I1-full_agent-0.jsonl."""
    for part in [trace_path.parent.parent.name, trace_path.stem, trace_path.parent.name]:
        bits = part.rsplit("-", 2)
        if len(bits) == 3 and bits[2].isdigit() and bits[1] in ("full_agent", "one_pass_baseline"):
            return bits[0], bits[1], bits[2]
    return "?", "?", "?"


def _trace_files(eval_dir: Path) -> list[Path]:
    files = [p for p in eval_dir.rglob("*.jsonl") if "seeds" not in p.parts and p.name != "runs.jsonl"]
    return sorted(files)


def claims_from_trace(path: Path, eval_dir: Path, corpus: dict[str, dict]) -> list[dict]:
    recs = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not recs:
        return []
    task, system, rep = _label(path, eval_dir)
    study = recs[0].get("study_id", "?")
    evidence_meta: dict[str, dict] = {}
    spec_by_run: dict[str, dict] = {}
    specs: dict[str, dict] = {}
    values: dict[str, dict] = defaultdict(dict)
    for r in recs:
        d = r["data"]
        if r["step"] == "tool_call" and d.get("tool") == "search_evidence":
            for e in d.get("result", []):
                evidence_meta[e["evidence_id"]] = e
        elif r["step"] == "plan":
            for s in d["plan"]["specs"]:
                specs[s["spec_id"]] = s
        elif r["step"] == "tool_call" and d.get("tool") == "submit_job":
            spec_by_run[d["run_id"]] = specs.get(d["spec_id"], {"spec_id": d["spec_id"]})
        elif r["step"] == "check":
            for k, v in (d.get("values") or {}).items():
                values[d["run_id"]][k] = f"{v} {(d.get('units') or {}).get(k, '')}".strip()
            values[d["run_id"]]["_check"] = "passed" if d.get("passed") else "FAILED"
        elif r["step"] == "analysis":
            for rid, fact in (d.get("facts") or {}).items():
                for k, v in fact.get("values", {}).items():
                    values[rid][k] = f"{v} {fact.get('units', {}).get(k, '')}".strip()
                if fact.get("reference_run_id"):
                    values[rid]["formation_reference_run_id"] = fact["reference_run_id"]

    rows = []
    reports = [r["data"] for r in recs if r["step"] == "report"]
    for n_report, rep_data in enumerate(reports):
        for i, c in enumerate(rep_data["claims"]):
            cites, texts, facts = [], [], []
            for eid in c.get("evidence_ids", []):
                meta = evidence_meta.get(eid, {})
                p = corpus.get(eid)
                src = (p or meta).get("source_id", "?")
                page = (p or meta).get("page", "?")
                cites.append(f"{src} p.{page} [{eid}]")
                text = (p or {}).get("text") or "(passage text not in the corpus file)"
                texts.append(f"[{src} p.{page}] {text[:EXCERPT_CHARS]}")
            for rid in c.get("run_ids", []):
                cites.append(f"run {rid}")
                s = spec_by_run.get(rid, {})
                setting = {k: s.get(k) for k in ("calc_type", "defect", "divacancy_variant", "cell_shape", "supercell")
                           if s.get(k) is not None}
                for key in ("relax", "strain", "md"):
                    if s.get(key):
                        setting[key] = s[key]
                facts.append(f"[{rid}] settings {json.dumps(setting)}; values {json.dumps(values.get(rid, {}))}")
            rows.append({
                "audit_id": f"{task}-{system}-{rep}:{study}:r{n_report}c{i}",
                "task": task, "system": system, "repeat": rep, "study_id": study, "claim_no": i,
                "statement": c["statement"], "citations": "; ".join(cites),
                "evidence_text": "\n\n".join(texts), "run_facts": "\n".join(facts),
                "verdict": "", "note": "",
            })
    return rows


def build(eval_dirs: list[Path], corpus_path: Path, out: Path) -> Path:
    corpus = _load_corpus(corpus_path)
    rows = []
    for eval_dir in eval_dirs:
        for trace in _trace_files(eval_dir):
            rows += claims_from_trace(trace, eval_dir, corpus)
    out.mkdir(parents=True, exist_ok=True)
    sheet = out / "audit.csv"
    if sheet.exists():
        raise SystemExit(f"{sheet} exists; choose a new --out so an audited sheet is never overwritten")
    with sheet.open("w", newline="", encoding="utf-8-sig") as f:  # BOM: opens cleanly in Excel/Numbers
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    md = ["# Citation audit sheet", "",
          f"Sources: {', '.join(str(d) for d in eval_dirs)} · corpus `{corpus_path.name}` · {len(rows)} claims.",
          "Mark each claim **supported** (the cited text/run says exactly this), **partial** (right source, but a "
          "detail is wrong or overstated) or **unsupported**. Record verdicts in audit.csv.", ""]
    for r in rows:
        md += [f"## {r['audit_id']}", "", f"> {r['statement']}", "", f"**Cites:** {r['citations']}", ""]
        if r["evidence_text"]:
            md += ["**Passage(s):**", "", *[f"- {t}" for t in r["evidence_text"].split("\n\n")], ""]
        if r["run_facts"]:
            md += ["**Run(s):**", "", *[f"- `{t}`" for t in r["run_facts"].split("\n")], ""]
        md += ["Verdict: ____  Note: ____", ""]
    (out / "audit.md").write_text("\n".join(md), encoding="utf-8")
    (out / "sources.json").write_text(json.dumps({"eval_dirs": [str(d) for d in eval_dirs],
                                                  "corpus": str(corpus_path), "claims": len(rows),
                                                  "built": datetime.now().isoformat(timespec="seconds")}, indent=1))
    return sheet


def score(sheet: Path) -> dict:
    with sheet.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    bad = [r["audit_id"] for r in rows if r["verdict"].strip().lower() not in VERDICTS | {""}]
    if bad:
        raise SystemExit(f"unknown verdicts (use supported/partial/unsupported or leave blank): {bad[:5]}")

    def count(rs):
        c = Counter(r["verdict"].strip().lower() or "not_audited" for r in rs)
        audited = sum(c[v] for v in VERDICTS)
        return {"claims": len(rs), "audited": audited, "supported": c["supported"], "partial": c["partial"],
                "unsupported": c["unsupported"], "not_audited": c["not_audited"],
                "supported_rate": round(c["supported"] / audited, 3) if audited else None}

    result = {"overall": count(rows),
              "by_system": {s: count([r for r in rows if r["system"] == s]) for s in sorted({r["system"] for r in rows})},
              "by_task": {t: count([r for r in rows if r["task"] == t]) for t in sorted({r["task"] for r in rows})},
              "unsupported_or_partial": [{"audit_id": r["audit_id"], "verdict": r["verdict"], "note": r["note"]}
                                         for r in rows if r["verdict"].strip().lower() in ("partial", "unsupported")]}
    (sheet.parent / "score.json").write_text(json.dumps(result, indent=1))
    o = result["overall"]
    md = ["# Citation audit result", "",
          f"Audited **{o['audited']} of {o['claims']}** claims: {o['supported']} supported, {o['partial']} partial, "
          f"{o['unsupported']} unsupported ({o['not_audited']} not audited).", "",
          "| Group | Claims | Audited | Supported | Partial | Unsupported | Supported rate |", "|---|---|---|---|---|---|---|"]
    for name, c in [("all", o), *result["by_system"].items(), *result["by_task"].items()]:
        md.append(f"| {name} | {c['claims']} | {c['audited']} | {c['supported']} | {c['partial']} | {c['unsupported']} | "
                  f"{c['supported_rate'] if c['supported_rate'] is not None else '–'} |")
    if result["unsupported_or_partial"]:
        md += ["", "## Partial / unsupported", ""] + [f"- `{x['audit_id']}` ({x['verdict']}): {x['note']}"
                                                       for x in result["unsupported_or_partial"]]
    (sheet.parent / "score.md").write_text("\n".join(md) + "\n")
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("eval_dirs", type=Path, nargs="+")
    b.add_argument("--corpus", type=Path, required=True)
    b.add_argument("--out", type=Path)
    s = sub.add_parser("score")
    s.add_argument("sheet", type=Path)
    a = ap.parse_args()
    if a.cmd == "build":
        from src.tools.runtime import runtime_dir

        out = a.out or runtime_dir() / "citation-audit" / datetime.now().strftime("%Y%m%d-%H%M%S")
        sheet = build(a.eval_dirs, a.corpus, out)
        print(f"wrote {sheet} and {sheet.with_suffix('.md').name}")
    else:
        o = score(a.sheet)["overall"]
        print(f"audited {o['audited']} of {o['claims']} claims: {o['supported']} supported, {o['partial']} partial, "
              f"{o['unsupported']} unsupported, {o['not_audited']} not audited")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
