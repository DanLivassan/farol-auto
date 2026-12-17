"""Cliente da Mesa de Sinistros para o runtime HTTP local."""

import base64
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from app.workflow import state_directory as state_directory


class RuntimeUnavailable(RuntimeError):
    pass


def _request(path, *, role="agent", payload=None):
    base = os.getenv("FAROL_RUNTIME_URL") or "http://127.0.0.1:8765"
    url = urlsplit(base)
    if (
        url.scheme != "http"
        or url.hostname not in {"127.0.0.1", "localhost", "::1"}
        or url.username
    ):
        raise RuntimeUnavailable("A URL do runtime deve apontar para localhost.")
    secret = os.getenv(f"FAROL_{role.upper()}_KEY")
    if not secret:
        raise RuntimeUnavailable("Configure a chave local do runtime.")
    token = base64.b64encode(f"{role}:{secret}".encode()).decode()
    headers = {"Authorization": f"Basic {token}", "Content-Type": "application/json"}
    data = json.dumps(payload).encode() if payload is not None else None
    try:
        with urlopen(
            Request(base.rstrip("/") + path, headers=headers, data=data), timeout=240
        ) as response:
            return json.load(response)
    except HTTPError as exc:
        if exc.code == 409:
            with exc:
                raise ValueError(json.load(exc)["detail"]) from exc
        exc.close()
        raise RuntimeUnavailable(f"O runtime recusou a operação (HTTP {exc.code}).") from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeUnavailable(
            "Runtime indisponível. Verifique se o serviço local está ativo."
        ) from exc


def get_workflow(claim):
    return _request(f"/sessions/{claim['id']}")


def start_workflow(claim):
    return _request(f"/sessions/{claim['id']}/assess", payload={})


def review_workflow(claim, approved, reviewer):
    return _request(
        f"/sessions/{claim['id']}/review",
        role="operator",
        payload={"approved": approved, "reviewer": reviewer},
    )


def ask_copilot(claim_id, session, question):
    return _request(
        f"/sessions/{claim_id}/copilot",
        role="operator",
        payload={"session": session, "question": question},
    )["history"]
