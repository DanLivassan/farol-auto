"""Despacha a fila com progresso independente por sinistro."""

from concurrent.futures import ThreadPoolExecutor
from threading import Lock

from app import runtime_client as workflow
from farol.lab import load_claims

_executor = ThreadPoolExecutor(max_workers=3, thread_name_prefix="farol-claims")
_lock = Lock()
_status = {}


def _work(claim):
    claim_id = claim["id"]
    with _lock:
        _status[claim_id] = "Processando"
    try:
        result = workflow.start_workflow(claim)
        label = result.get("status", "Concluído").replace("_", " ").capitalize()
    except Exception:
        label = "Falha · disponível para nova tentativa"
    with _lock:
        _status[claim_id] = label


def dispatch(claim_ids):
    claims = [claim for claim in load_claims() if claim["id"] in claim_ids]
    with _lock:
        for claim in claims:
            claim_id = claim["id"]
            previous = _status.get(claim_id, "")
            if previous and not previous.startswith("Falha"):
                continue
            _status[claim_id] = "Na fila"
            _executor.submit(_work, claim)


def status():
    with _lock:
        return dict(_status)
