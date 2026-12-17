"""Runtime operacional com checkpoint correlacionado ao Langfuse."""

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from langfuse import propagate_attributes
from pydantic import BaseModel, Field

from app import workflow
from app.auth import identify, operator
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
