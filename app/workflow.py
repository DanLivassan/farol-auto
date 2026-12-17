"""Orquestra as etapas persistentes de uma análise operacional."""

import os
import sqlite3
from contextlib import closing
from pathlib import Path
from threading import Lock

from langfuse import get_client
from langgraph.types import Command

from app.services import assess_claim
from farol.durable import claim_graph
from farol.lab import ROOT
from farol.learning import review_input

_locks = {}
_locks_guard = Lock()


def state_directory():
    return Path(os.getenv("FAROL_APP_DATA") or ROOT / "results" / "desk")


def session_config(claim_id):
    return {"configurable": {"thread_id": f"desk-{claim_id}"}}


def _case_lock(claim_id):
    with _locks_guard:
        return _locks.setdefault(claim_id, Lock())


class ManualReviewRequired(Exception):
    pass


def _review_flag(claim_id, reason=None):
    directory = state_directory()
    directory.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(directory / "guardrail.sqlite3")) as db, db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS manual_review (claim_id TEXT PRIMARY KEY, reason TEXT)"
        )
        if reason is not None:
            db.execute("INSERT OR IGNORE INTO manual_review VALUES (?, ?)", (claim_id, reason))
        entry = db.execute(
            "SELECT reason FROM manual_review WHERE claim_id = ?", (claim_id,)
        ).fetchone()
    if entry:
        return {"status": "revisao_manual", "guardrail_reason": entry[0]}
    return None


def _assess(claim):
    from app.services import models_available
    from app.versions import active_prompt

    try:
        review = review_input(claim)
    finally:
        get_client().flush()
    if review.suspicious:
        raise ManualReviewRequired(review.explanation)
    version, instruction = active_prompt()
    result = assess_claim(claim, models_available()[0], profile="memory", instruction=instruction)
    return {**result["assessment"], "prompt_version": version}


def _snapshot(graph, config):
    snapshot = graph.get_state(config)
    result = dict(snapshot.values)
    if snapshot.next == ("review",):
        result["status"] = "aguardando_revisao"
    return result, snapshot.next


def get_workflow(claim):
    config = session_config(claim["id"])
    with _case_lock(claim["id"]), claim_graph(state_directory()) as graph:
        return _review_flag(claim["id"]) or _snapshot(graph, config)[0]


def start_workflow(claim):
    config = session_config(claim["id"])
    with _case_lock(claim["id"]), claim_graph(state_directory(), assess=_assess) as graph:
        flagged = _review_flag(claim["id"])
        if flagged:
            return flagged
        result, next_steps = _snapshot(graph, config)
        try:
            if not result:
                graph.invoke({"claim": claim}, config)
            elif next_steps and next_steps != ("review",):
                graph.invoke(None, config)
        except ManualReviewRequired as exc:
            return _review_flag(claim["id"], str(exc))
        return _snapshot(graph, config)[0]


def review_workflow(claim, approved, reviewer):
    reviewer = reviewer.strip()
    if not reviewer or len(reviewer) > 100:
        raise ValueError("Informe um nome de atendente válido.")
    config = session_config(claim["id"])
    with _case_lock(claim["id"]), claim_graph(state_directory()) as graph:
        result, next_steps = _snapshot(graph, config)
        if next_steps != ("review",):
            if result.get("status") in {"devolvido", "liberacao_simulada"}:
                return result
            raise ValueError("O caso não está aguardando revisão.")
        graph.invoke(Command(resume={"approved": approved, "reviewer": reviewer}), config)
        return _snapshot(graph, config)[0]
