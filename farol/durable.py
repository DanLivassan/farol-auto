"""Grafo explícito, checkpoint em SQLite e alçada humana."""

from contextlib import contextmanager
from pathlib import Path
from typing import TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from farol.lab import REVIEW_THRESHOLD_CENTS, analyze_claim, check_assessment
from farol.workflow import ClaimWorkflow


class ClaimState(TypedDict, total=False):
    claim: dict
    assessment: dict
    status: str
    reviewer: str
    release: dict


@contextmanager
def claim_graph(directory, assess=analyze_claim):
    directory = Path(directory)
    workflow = ClaimWorkflow(directory / "releases.sqlite3")

    def evaluate(state: ClaimState):
        assessment = assess(state["claim"])
        blockers = check_assessment(state["claim"], assessment)
        if blockers:
            return {"assessment": assessment, "status": "parecer_com_bloqueios"}
        if not assessment["decisao"].startswith("aprovar_"):
            return {"assessment": assessment, "status": "sem_liberacao"}
        if state["claim"]["apolice"]["financiado"]:
            return {"assessment": assessment, "status": "definir_destinatario"}
        return {"assessment": assessment, "status": "avaliado"}

    def register(state: ClaimState):
        workflow.register(state["claim"], state["assessment"])
        return {"status": "registrado"}

    def review(state: ClaimState):
        decision = interrupt(
            {
                "id": state["claim"]["id"],
                "valor_centavos": state["assessment"]["valor_centavos"],
                "mensagem": "O valor supera a alçada automática do exercício.",
            }
        )
        reviewer = decision.get("reviewer", "").strip()
        if decision.get("approved") is not True:
            return {"status": "devolvido"}
        workflow.authorize(state["claim"]["id"], reviewer)
        return {"reviewer": reviewer, "status": "autorizado"}

    def release(state: ClaimState):
        return {
            "status": "liberacao_simulada",
            "release": workflow.release(state["claim"]["id"]),
        }

    builder = StateGraph(ClaimState)
    builder.add_node("evaluate", evaluate)
    builder.add_node("register", register)
    builder.add_node("review", review)
    builder.add_node("release", release)
    builder.add_edge(START, "evaluate")
    builder.add_conditional_edges(
        "evaluate",
        lambda state: "register" if state["status"] == "avaliado" else END,
        ["register", END],
    )
    builder.add_conditional_edges(
        "register",
        lambda state: (
            "review"
            if state["assessment"]["valor_centavos"] > REVIEW_THRESHOLD_CENTS
            else "release"
        ),
        ["review", "release"],
    )
    builder.add_conditional_edges(
        "review",
        lambda state: "release" if state["status"] == "autorizado" else END,
        ["release", END],
    )
    builder.add_edge("release", END)
    with SqliteSaver.from_conn_string(str(directory / "checkpoints.sqlite3")) as checkpointer:
        yield builder.compile(checkpointer=checkpointer)
