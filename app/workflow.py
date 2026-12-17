"""Orquestra as etapas persistentes de uma análise operacional."""

import os
from pathlib import Path
from threading import Lock

from langgraph.types import Command

from app.services import assess_claim
from farol.durable import claim_graph
from farol.lab import ROOT

_locks = {}
_locks_guard = Lock()


def state_directory():
    return Path(os.getenv("FAROL_APP_DATA", str(ROOT / "results" / "desk")))


def session_config(claim_id):
    return {"configurable": {"thread_id": f"desk-{claim_id}"}}


def _case_lock(claim_id):
    with _locks_guard:
        return _locks.setdefault(claim_id, Lock())


def _assess(claim):
    from app.services import models_available
    from app.versions import active_prompt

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
        return _snapshot(graph, config)[0]


def start_workflow(claim):
    config = session_config(claim["id"])
    with _case_lock(claim["id"]), claim_graph(state_directory(), assess=_assess) as graph:
        result, next_steps = _snapshot(graph, config)
        if not result:
            graph.invoke({"claim": claim}, config)
        elif next_steps and next_steps != ("review",):
            graph.invoke(None, config)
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
