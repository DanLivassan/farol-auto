"""Entradas HTTP da mesa de sinistros."""

import logging
import secrets
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import batch, services, versions
from app import runtime_client as workflow
from app.auth import identify, operator
from farol.context import HandlerMemory, dispatch_tool, search_manual
from farol.lab import ROOT as PROJECT_ROOT
from farol.lab import calculate_indemnity, load_claims
from farol.vision import load_image_cases, observe_image

ROOT = Path(__file__).resolve().parent
logger = logging.getLogger(__name__)
app = FastAPI(title="Farol Auto")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
templates = Jinja2Templates(directory=ROOT / "templates")


def render_desk(request, *, claim_id=None, model=None, result=None, error=None, status_code=200):
    claims = load_claims()
    models = services.models_available()
    return templates.TemplateResponse(
        request,
        "desk.html",
        {
            "claims": claims,
            "models": models,
            "selected_claim": claim_id,
            "selected_model": model,
            "result": result,
            "error": error,
            "batch_status": batch.status(),
        },
        status_code=status_code,
    )


@app.get("/", response_class=HTMLResponse, dependencies=[Depends(operator)])
def desk(request: Request):
    return render_desk(request)


@app.post("/assessments", response_class=HTMLResponse, dependencies=[Depends(operator)])
def assessment(
    request: Request,
    claim_id: Annotated[str, Form()],
    model: Annotated[str, Form()],
    profile: Annotated[str, Form()] = "full",
):
    claim = next((claim for claim in load_claims() if claim["id"] == claim_id), None)
    parameters = {"claim_id": claim_id, "model": model}
    if claim is None or model not in services.models_available():
        return render_desk(
            request,
            **parameters,
            error="Selecione um caso e um modelo disponíveis.",
            status_code=400,
        )
    try:
        if profile == "compare":
            comparison = [
                services.assess_claim(claim, model, profile=value) for value in ("full", "reduced")
            ]
            result = {**comparison[0], "comparison": comparison}
        elif profile in {"full", "reduced", "tools", "delegated", "memory"}:
            result = services.assess_claim(claim, model, profile=profile)
        else:
            return render_desk(request, **parameters, error="Contexto inválido.", status_code=400)
    except Exception as exc:
        logger.warning("Falha ao analisar %s: %s", claim_id, type(exc).__name__)
        return render_desk(
            request,
            **parameters,
            error="A análise falhou. Confira a conexão e tente novamente.",
            status_code=502,
        )
    return render_desk(request, **parameters, result=result)


def get_course_claim(claim_id):
    claim = next((claim for claim in load_claims() if claim["id"] == claim_id), None)
    if claim is None:
        raise HTTPException(404, detail="Sinistro indisponível")
    return claim


@app.get("/claims/{claim_id}", response_class=HTMLResponse, dependencies=[Depends(operator)])
def claim_detail(request: Request, claim_id: str):
    return render_claim(request, claim_id)


def render_claim(request, claim_id, error=None, *, chat=None, chat_error=None, visual=None):
    image_case = find_image_case(claim_id)
    claim = get_course_claim(claim_id)
    try:
        state = workflow.get_workflow(claim)
    except workflow.RuntimeUnavailable as exc:
        state = {}
        error = error or str(exc)
    return templates.TemplateResponse(
        request,
        "claim.html",
        {
            "claim": claim,
            "calculation": calculate_indemnity(claim),
            "workflow": state,
            "image_case": image_case,
            "visual": visual,
            "chat_session": chat[0] if chat else secrets.token_urlsafe(18),
            "chat_history": chat[1] if chat else [],
            "chat_error": chat_error,
            "workflow_error": error,
            "operator_note": HandlerMemory(
                workflow.state_directory() / "operator_notes.sqlite3"
            ).recall(claim["segurado"]["id"]),
            "manual_sources": search_manual(claim["evento"]["tipo"].replace("_", " ")),
        },
    )


@app.post("/claims/{claim_id}/workflow", dependencies=[Depends(operator)])
def claim_workflow(request: Request, claim_id: str):
    claim = get_course_claim(claim_id)
    try:
        workflow.start_workflow(claim)
    except Exception as exc:
        logger.warning("Falha no fluxo de %s: %s", claim_id, type(exc).__name__)
        return render_claim(request, claim_id, "Falha na análise. É possível tentar novamente.")
    return RedirectResponse(f"/claims/{claim_id}", status_code=303)


@app.post("/claims/{claim_id}/review", dependencies=[Depends(operator)])
def claim_review(
    request: Request,
    claim_id: str,
    approved: Annotated[bool, Form()],
    reviewer: Annotated[str, Form()],
):
    claim = get_course_claim(claim_id)
    try:
        workflow.review_workflow(claim, approved, reviewer)
    except (ValueError, workflow.RuntimeUnavailable) as exc:
        return render_claim(request, claim_id, str(exc))
    return RedirectResponse(f"/claims/{claim_id}", status_code=303)


@app.post("/batch", dependencies=[Depends(operator)])
def submit_batch(claim_ids: Annotated[list[str] | None, Form()] = None):
    if claim_ids:
        batch.dispatch(claim_ids)
    return RedirectResponse("/#queue", status_code=303)


@app.get("/versions", response_class=HTMLResponse, dependencies=[Depends(operator)])
def version_list(request: Request, error: str | None = None):
    active, candidates = versions.versions()
    return templates.TemplateResponse(
        request, "versions.html", {"active": active, "candidates": candidates, "error": error}
    )


@app.post("/versions/proposals", dependencies=[Depends(operator)])
def propose_version(request: Request):
    try:
        versions.propose()
    except Exception as exc:
        logger.warning("Falha na proposta de prompt: %s", type(exc).__name__)
        return version_list(request, "Não foi possível gerar a proposta.")
    return RedirectResponse("/versions", status_code=303)


@app.post("/versions/{version_id}/activate", dependencies=[Depends(operator)])
def activate_version(version_id: int):
    try:
        versions.activate(version_id)
    except KeyError as exc:
        raise HTTPException(404, detail="Versão indisponível") from exc
    return RedirectResponse("/versions", status_code=303)


@app.get("/health", include_in_schema=False)
def health():
    return {"status": "ativo"}


@app.post("/api/tools")
def lookup_tool(name: str, query: str, role: Annotated[str, Depends(identify)]):
    try:
        return {"results": dispatch_tool(role, name, query=query)}
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/claims/{claim_id}/notes", dependencies=[Depends(operator)])
def save_note(claim_id: str, note: Annotated[str, Form()]):
    claim = get_course_claim(claim_id)
    memory = HandlerMemory(workflow.state_directory() / "operator_notes.sqlite3")
    try:
        memory.remember(claim["segurado"]["id"], note)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return RedirectResponse(f"/claims/{claim_id}", status_code=303)


@app.post("/claims/{claim_id}/copilot", dependencies=[Depends(operator)])
def ask_copilot(
    request: Request,
    claim_id: str,
    session: Annotated[str, Form()],
    question: Annotated[str, Form()],
):
    get_course_claim(claim_id)
    try:
        history = workflow.ask_copilot(claim_id, session, question)
    except workflow.RuntimeUnavailable as exc:
        return render_claim(request, claim_id, chat=(session, []), chat_error=str(exc))
    return render_claim(request, claim_id, chat=(session, history))


IMAGE_CASES = {"SIN-0001": "VIS-01", "SIN-0002": "VIS-02"}


def find_image_case(claim_id):
    case_id = IMAGE_CASES.get(claim_id)
    return next((entry for entry in load_image_cases() if entry["id"] == case_id), None)


@app.get("/claims/{claim_id}/image", dependencies=[Depends(operator)])
def claim_image(claim_id: str):
    case = find_image_case(claim_id)
    if case is None:
        raise HTTPException(404, "Imagem indisponível")
    return FileResponse(PROJECT_ROOT / "data" / "images" / case["arquivo"], media_type="image/png")


@app.post("/claims/{claim_id}/image-review", dependencies=[Depends(operator)])
def review_image(request: Request, claim_id: str):
    from langfuse import get_client

    case = find_image_case(claim_id)
    if case is None:
        raise HTTPException(404, "Imagem indisponível")
    try:
        observation = observe_image(case, services.models_available()[0])
    except Exception as exc:
        logger.warning("Falha na inspeção de %s: %s", claim_id, type(exc).__name__)
        observation = {"error": "Não foi possível inspecionar a imagem."}
    finally:
        get_client().flush()
    return render_claim(request, claim_id, visual=observation)
