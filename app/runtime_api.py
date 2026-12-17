"""Runtime operacional com checkpoint correlacionado ao Langfuse."""

from threading import Lock
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from langfuse import get_client, propagate_attributes
from pydantic import BaseModel, Field

from app import workflow
from app.auth import identify, operator
from farol.context import HandlerMemory
from farol.copilot import answer_question
from farol.lab import load_claims

app = FastAPI(title="Farol Auto Runtime")


class ReviewRequest(BaseModel):
    approved: bool
    reviewer: str = Field(min_length=1, max_length=100)


def get_claim(claim_id):
    claim = next((entry for entry in load_claims() if entry["id"] == claim_id), None)
    if claim is None:
        raise HTTPException(404, "Sinistro indisponível")
    return claim


@app.get("/health")
def health():
    return {"status": "ativo"}


@app.get("/sessions/{claim_id}", dependencies=[Depends(identify)])
def read_session(claim_id: str):
    return workflow.get_workflow(get_claim(claim_id))


@app.post("/sessions/{claim_id}/assess", dependencies=[Depends(identify)])
def start_session(claim_id: str):
    with propagate_attributes(session_id=f"desk-{claim_id}"):
        return workflow.start_workflow(get_claim(claim_id))


@app.post("/sessions/{claim_id}/review")
def review_session(claim_id: str, payload: ReviewRequest, role: Annotated[str, Depends(operator)]):
    try:
        with propagate_attributes(session_id=f"desk-{claim_id}"):
            return workflow.review_workflow(get_claim(claim_id), payload.approved, payload.reviewer)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc


class CopilotQuestion(BaseModel):
    session: str = Field(min_length=16, max_length=40, pattern=r"^[A-Za-z0-9_-]+$")
    question: str = Field(min_length=1, max_length=1000)


_chat = {}
_chat_locks = {}
_chat_guard = Lock()


@app.post("/sessions/{claim_id}/copilot", dependencies=[Depends(operator)])
def copilot_session(claim_id: str, payload: CopilotQuestion):
    claim = get_claim(claim_id)
    if not payload.question.strip():
        raise HTTPException(422, "Informe uma pergunta.")
    key = (claim_id, payload.session)
    with _chat_guard:
        session_lock = _chat_locks.setdefault(key, Lock())
    with session_lock:
        history = _chat.get(key, [])
        memory = HandlerMemory(workflow.state_directory() / "operator_notes.sqlite3")
        try:
            with propagate_attributes(session_id=f"copilot-{payload.session}"):
                answer = answer_question(
                    claim_id,
                    payload.question,
                    history,
                    operator_note=memory.recall(claim["segurado"]["id"]),
                )
        finally:
            get_client().flush()
        history = (history + [{"pergunta": payload.question, "resposta": answer}])[-6:]
        _chat[key] = history
        return {"history": history}
