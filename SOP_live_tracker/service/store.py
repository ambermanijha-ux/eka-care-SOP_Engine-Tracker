"""Live tracker storage (SQLite, WAL). One file: <data_dir>/tracker.sqlite.

results    engine results by text key (sha256 of engine version + language + text); a re-check of the same
           text is instant, also after a restart.
checks     one row per submit: who, which chunk, the result shown, the annotator's decisions, the final text.
decisions  one row per issue decision, for acceptance statistics per rule.
"""
from __future__ import annotations

import json
import sqlite3
import threading
import time
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS results (
  key TEXT PRIMARY KEY, engine_version TEXT, language TEXT, tier TEXT, result_json TEXT, created_at REAL);
CREATE TABLE IF NOT EXISTS checks (
  check_id TEXT PRIMARY KEY, chunk_id TEXT, annotator_id TEXT, round TEXT, domain TEXT, language TEXT,
  text_key TEXT, original_text TEXT, created_at REAL, updated_at REAL, tier TEXT, llm_status TEXT,
  verdict TEXT, n_issues INT, result_json TEXT, decisions_json TEXT, final_text TEXT, decided_at REAL);
CREATE INDEX IF NOT EXISTS checks_chunk ON checks(chunk_id);
CREATE INDEX IF NOT EXISTS checks_created ON checks(created_at);
CREATE TABLE IF NOT EXISTS decisions (
  check_id TEXT, issue_id TEXT, kind TEXT, rule_id TEXT, category TEXT, severity TEXT, source TEXT,
  decision TEXT, at REAL, PRIMARY KEY (check_id, issue_id));
CREATE INDEX IF NOT EXISTS decisions_at ON decisions(at);
"""


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path), check_same_thread=False, timeout=30)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=NORMAL")
        self.db.executescript(SCHEMA)
        self.db.commit()
        self.lock = threading.Lock()

    # ---- results cache -------------------------------------------------------
    def get_result(self, key: str, tier: str = "full") -> dict | None:
        with self.lock:
            row = self.db.execute("SELECT result_json FROM results WHERE key=? AND tier=?", (key, tier)).fetchone()
        return json.loads(row[0]) if row else None

    def put_result(self, key: str, engine_version: str, language: str, tier: str, result: dict) -> None:
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO results VALUES (?,?,?,?,?,?)",
                            (key, engine_version, language, tier, json.dumps(result, ensure_ascii=False), time.time()))
            self.db.commit()

    # ---- checks --------------------------------------------------------------
    def create_check(self, check_id: str, meta: dict, text_key: str, original_text: str, result: dict) -> None:
        now = time.time()
        with self.lock:
            self.db.execute(
                "INSERT INTO checks (check_id, chunk_id, annotator_id, round, domain, language, text_key, original_text,"
                " created_at, updated_at, tier, llm_status, verdict, n_issues, result_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (check_id, meta.get("chunk_id"), meta.get("annotator_id"), meta.get("round"), meta.get("domain"),
                 result.get("language"), text_key, original_text, now, now, result.get("tier"),
                 result.get("llm", {}).get("status"), result.get("verdict"), len(result.get("issues", [])),
                 json.dumps(result, ensure_ascii=False)))
            self.db.commit()

    def update_check_result(self, check_id: str, result: dict) -> None:
        with self.lock:
            self.db.execute("UPDATE checks SET updated_at=?, tier=?, llm_status=?, verdict=?, n_issues=?, result_json=?"
                            " WHERE check_id=?",
                            (time.time(), result.get("tier"), result.get("llm", {}).get("status"), result.get("verdict"),
                             len(result.get("issues", [])), json.dumps(result, ensure_ascii=False), check_id))
            self.db.commit()

    def get_check(self, check_id: str) -> dict | None:
        with self.lock:
            cur = self.db.execute("SELECT * FROM checks WHERE check_id=?", (check_id,))
            row = cur.fetchone()
            cols = [c[0] for c in cur.description]
        return dict(zip(cols, row)) if row else None

    def list_checks(self, chunk_id: str | None = None, limit: int = 50) -> list[dict]:
        q = ("SELECT check_id, chunk_id, annotator_id, round, language, created_at, tier, llm_status, verdict,"
             " n_issues, decided_at FROM checks")
        args: tuple = ()
        if chunk_id:
            q += " WHERE chunk_id=?"
            args = (chunk_id,)
        q += " ORDER BY created_at DESC LIMIT ?"
        with self.lock:
            cur = self.db.execute(q, args + (limit,))
            cols = [c[0] for c in cur.description]
            return [dict(zip(cols, r)) for r in cur.fetchall()]

    def save_decisions(self, check_id: str, issues_by_id: dict, decisions: dict, final_text: str,
                       payload: dict) -> None:
        now = time.time()
        with self.lock:
            self.db.execute("UPDATE checks SET decisions_json=?, final_text=?, decided_at=? WHERE check_id=?",
                            (json.dumps(payload, ensure_ascii=False), final_text, now, check_id))
            self.db.execute("DELETE FROM decisions WHERE check_id=?", (check_id,))
            for iid, d in decisions.items():
                x = issues_by_id.get(iid, {})
                self.db.execute("INSERT OR REPLACE INTO decisions VALUES (?,?,?,?,?,?,?,?,?)",
                                (check_id, iid, x.get("kind"), x.get("rule_id"), x.get("category"),
                                 x.get("severity"), x.get("source"), d, now))
            self.db.commit()

    # ---- statistics -------------------------------------------------------------
    def stats(self, since: float = 0.0) -> dict:
        with self.lock:
            tot = self.db.execute("SELECT COUNT(*), SUM(decided_at IS NOT NULL), SUM(tier='full') FROM checks"
                                  " WHERE created_at>=?", (since,)).fetchone()
            rows = self.db.execute(
                "SELECT rule_id, kind, SUM(decision='accepted'), SUM(decision='rejected') FROM decisions"
                " WHERE at>=? GROUP BY rule_id, kind ORDER BY COUNT(*) DESC", (since,)).fetchall()
        return {"checks": tot[0] or 0, "checks_decided": tot[1] or 0, "checks_with_llm_result": tot[2] or 0,
                "by_rule": [{"rule_id": r, "kind": k, "accepted": a or 0, "rejected": rj or 0,
                             "acceptance_rate": round((a or 0) / ((a or 0) + (rj or 0)), 3) if (a or 0) + (rj or 0) else None}
                            for r, k, a, rj in rows]}
