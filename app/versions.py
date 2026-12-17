"""Registra propostas de prompt e mantém uma versão ativa por vez."""

import sqlite3
from contextlib import closing

from app.workflow import state_directory
from farol.learning import AgentVersion, aggregate_feedback, evaluate_version, propose_instruction


def _open():
    directory = state_directory()
    directory.mkdir(exist_ok=True, parents=True)
    db = sqlite3.connect(directory / "prompts.sqlite3")
    db.row_factory = sqlite3.Row
    db.execute(
        "CREATE TABLE IF NOT EXISTS versions (id INTEGER PRIMARY KEY, prompt TEXT, reason TEXT)"
    )
    db.execute("CREATE TABLE IF NOT EXISTS active (singleton INTEGER PRIMARY KEY, version INTEGER)")
    with db:
        db.execute("INSERT OR IGNORE INTO versions VALUES (1, '', 'Versão inicial')")
        db.execute("INSERT OR IGNORE INTO active VALUES (1, 1)")
    return db


def versions():
    with closing(_open()) as db:
        active = db.execute("SELECT version FROM active WHERE singleton = 1").fetchone()[0]
        return active, [dict(row) for row in db.execute("SELECT * FROM versions ORDER BY id DESC")]


def active_prompt():
    active, all_versions = versions()
    return active, next(version["prompt"] for version in all_versions if version["id"] == active)


def propose():
    active, instruction = active_prompt()
    version = AgentVersion(f"v{active}", instruction)
    result = evaluate_version(instruction, version.name, limit=2)
    proposal = propose_instruction(version, aggregate_feedback(result))
    with closing(_open()) as db, db:
        db.execute(
            "INSERT INTO versions (prompt, reason) VALUES (?, ?)",
            (proposal.instruction, proposal.reason),
        )


def activate(version_id):
    with closing(_open()) as db, db:
        if not db.execute("SELECT 1 FROM versions WHERE id = ?", (version_id,)).fetchone():
            raise KeyError(version_id)
        db.execute("UPDATE active SET version = ? WHERE singleton = 1", (version_id,))
