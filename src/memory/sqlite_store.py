"""Durable SQLite implementation of `ExperimentStore` (owner: Tian).

This is the storage behind the long-term memory feature: completed experiments survive
closing the app and are found again in a later session.

Design:
- Each record is stored as its full pydantic JSON plus a few indexed columns used for
  filtering. Saving an existing id replaces it (same semantics as `InMemoryStore`).
- Every read goes through `Model.model_validate_json`. The models forbid unknown fields,
  so a tampered or stale row fails loudly instead of feeding extra data to the agent:
  stored memory is data, never instructions.
- Every write commits immediately, so nothing completed is lost on restart.
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Optional, TypeVar

from pydantic import BaseModel

from src.contracts.schemas import (
    Artifact,
    CalcType,
    Defect,
    Evidence,
    Job,
    NotebookEntry,
    PlanRevision,
    ValidationObservation,
)

SCHEMA_VERSION = 1
DB_FILENAME = "carbonlab.db"

M = TypeVar("M", bound=BaseModel)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS evidence (
    evidence_id TEXT PRIMARY KEY,
    source_id   TEXT NOT NULL,
    page        INTEGER NOT NULL,
    body        TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS plans (
    plan_id        TEXT PRIMARY KEY,
    study_id       TEXT NOT NULL,
    parent_plan_id TEXT,
    status         TEXT NOT NULL,
    body           TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS plan_specs (
    plan_id   TEXT NOT NULL,
    spec_id   TEXT NOT NULL,
    calc_type TEXT NOT NULL,
    defect    TEXT NOT NULL,
    PRIMARY KEY (plan_id, spec_id)
);
CREATE TABLE IF NOT EXISTS jobs (
    seq         INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id      TEXT NOT NULL UNIQUE,
    plan_id     TEXT NOT NULL,
    spec_id     TEXT NOT NULL,
    status      TEXT NOT NULL,
    finished_at TEXT,
    body        TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS validations (
    run_id TEXT PRIMARY KEY,
    passed INTEGER NOT NULL,
    body   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS artifacts (
    artifact_id TEXT PRIMARY KEY,
    run_id      TEXT NOT NULL,
    body        TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS notebook (
    seq        INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_id   TEXT NOT NULL UNIQUE,
    session_id TEXT NOT NULL,
    study_id   TEXT NOT NULL,
    created_at TEXT NOT NULL,
    body       TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_jobs_plan ON jobs(plan_id, spec_id);
CREATE INDEX IF NOT EXISTS idx_artifacts_run ON artifacts(run_id);
CREATE INDEX IF NOT EXISTS idx_notebook_study ON notebook(study_id);
"""


def default_db_path() -> Path:
    """`$CARBONLAB_RUNTIME_DIR/carbonlab.db`, defaulting to `runtime/carbonlab.db`."""
    return Path(os.environ.get("CARBONLAB_RUNTIME_DIR", "runtime")) / DB_FILENAME


class SQLiteStore:
    """`ExperimentStore` backed by one SQLite file. One active run at a time."""

    def __init__(self, path: Optional[str | os.PathLike] = None) -> None:
        self.path = Path(path) if path is not None else default_db_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Streamlit reruns may come from different threads; we serialize use ourselves.
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._init_schema()

    # -- lifecycle ---------------------------------------------------------

    def _init_schema(self) -> None:
        (version,) = self._conn.execute("PRAGMA user_version").fetchone()
        if version > SCHEMA_VERSION:
            raise RuntimeError(
                f"{self.path} has schema version {version}; this code supports {SCHEMA_VERSION}"
            )
        with self._conn:
            self._conn.executescript(_SCHEMA)
            self._conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "SQLiteStore":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # -- helpers -----------------------------------------------------------

    def _one(self, model: type[M], sql: str, params: tuple) -> Optional[M]:
        row = self._conn.execute(sql, params).fetchone()
        return model.model_validate_json(row[0]) if row else None

    def _many(self, model: type[M], sql: str, params: tuple = ()) -> list[M]:
        return [model.model_validate_json(r[0]) for r in self._conn.execute(sql, params)]

    # -- ExperimentStore ---------------------------------------------------

    def save_evidence(self, ev: Evidence) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO evidence (evidence_id, source_id, page, body) VALUES (?, ?, ?, ?)",
                (ev.evidence_id, ev.source_id, ev.page, ev.model_dump_json()),
            )

    def save_plan(self, plan: PlanRevision) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO plans (plan_id, study_id, parent_plan_id, status, body)"
                " VALUES (?, ?, ?, ?, ?)",
                (plan.plan_id, plan.study_id, plan.parent_plan_id, plan.status, plan.model_dump_json()),
            )
            self._conn.execute("DELETE FROM plan_specs WHERE plan_id = ?", (plan.plan_id,))
            self._conn.executemany(
                "INSERT INTO plan_specs (plan_id, spec_id, calc_type, defect) VALUES (?, ?, ?, ?)",
                [(plan.plan_id, s.spec_id, s.calc_type.value, s.defect.value) for s in plan.specs],
            )

    def get_plan(self, plan_id: str) -> Optional[PlanRevision]:
        return self._one(PlanRevision, "SELECT body FROM plans WHERE plan_id = ?", (plan_id,))

    def save_job(self, job: Job) -> None:
        finished = job.finished_at.isoformat() if job.finished_at else None
        with self._conn:
            # Upsert keeps the original seq, so ordering reflects first submission.
            self._conn.execute(
                "INSERT INTO jobs (run_id, plan_id, spec_id, status, finished_at, body)"
                " VALUES (?, ?, ?, ?, ?, ?)"
                " ON CONFLICT(run_id) DO UPDATE SET plan_id = excluded.plan_id,"
                " spec_id = excluded.spec_id, status = excluded.status,"
                " finished_at = excluded.finished_at, body = excluded.body",
                (job.run_id, job.plan_id, job.spec_id, job.status, finished, job.model_dump_json()),
            )

    def get_job(self, run_id: str) -> Optional[Job]:
        return self._one(Job, "SELECT body FROM jobs WHERE run_id = ?", (run_id,))

    def save_validation(self, obs: ValidationObservation) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO validations (run_id, passed, body) VALUES (?, ?, ?)",
                (obs.run_id, int(obs.passed), obs.model_dump_json()),
            )

    def get_validation(self, run_id: str) -> Optional[ValidationObservation]:
        return self._one(ValidationObservation, "SELECT body FROM validations WHERE run_id = ?", (run_id,))

    def save_artifact(self, art: Artifact) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO artifacts (artifact_id, run_id, body) VALUES (?, ?, ?)",
                (art.artifact_id, art.run_id, art.model_dump_json()),
            )

    def list_artifacts(self, run_id: str) -> list[Artifact]:
        return self._many(
            Artifact, "SELECT body FROM artifacts WHERE run_id = ? ORDER BY artifact_id", (run_id,)
        )

    def save_notebook_entry(self, entry: NotebookEntry) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT INTO notebook (entry_id, session_id, study_id, created_at, body)"
                " VALUES (?, ?, ?, ?, ?)"
                " ON CONFLICT(entry_id) DO UPDATE SET session_id = excluded.session_id,"
                " study_id = excluded.study_id, created_at = excluded.created_at, body = excluded.body",
                (
                    entry.entry_id,
                    entry.session_id,
                    entry.study_id,
                    entry.created_at.isoformat(),
                    entry.model_dump_json(),
                ),
            )

    def find_experiments(
        self, defect: Optional[Defect] = None, calc_type: Optional[CalcType] = None, passed_only: bool = True
    ) -> list[Job]:
        """Jobs whose spec matches the filters, newest first.

        By default only runs with a passing validation are returned: a run that failed its
        checks, or was never checked, is not reusable memory.
        """
        sql = [
            "SELECT j.body FROM jobs j",
            "JOIN plan_specs s ON s.plan_id = j.plan_id AND s.spec_id = j.spec_id",
            "LEFT JOIN validations v ON v.run_id = j.run_id",
            "WHERE 1 = 1",
        ]
        params: list = []
        if defect is not None:
            sql.append("AND s.defect = ?")
            params.append(Defect(defect).value)
        if calc_type is not None:
            sql.append("AND s.calc_type = ?")
            params.append(CalcType(calc_type).value)
        if passed_only:
            sql.append("AND v.passed = 1")
        sql.append("ORDER BY j.seq DESC")
        return self._many(Job, " ".join(sql), tuple(params))

    # -- extra reads (SQLiteStore only, not yet in ExperimentStore) ----------
    # Proposed for the memory feature; add to the Protocol + InMemoryStore in a
    # separate commit that Li reviews once the agent loop shows they are needed.

    def get_evidence(self, evidence_id: str) -> Optional[Evidence]:
        return self._one(Evidence, "SELECT body FROM evidence WHERE evidence_id = ?", (evidence_id,))

    def list_notebook_entries(self, study_id: Optional[str] = None) -> list[NotebookEntry]:
        """Notebook entries, newest first, optionally for one study."""
        if study_id is None:
            return self._many(NotebookEntry, "SELECT body FROM notebook ORDER BY created_at DESC, seq DESC")
        return self._many(
            NotebookEntry,
            "SELECT body FROM notebook WHERE study_id = ? ORDER BY created_at DESC, seq DESC",
            (study_id,),
        )
