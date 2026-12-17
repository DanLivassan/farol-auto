"""Runtime HTTP de demonstração em localhost."""

import argparse
import json
import os
import secrets
from contextlib import contextmanager
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Event, Lock, Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from langfuse import get_client, propagate_attributes
from langgraph.types import Command

from farol.context import HandlerMemory, dispatch_tool, get_claim, retrieve_for_claim
from farol.copilot import answer_question
from farol.durable import claim_graph
from farol.lab import ROOT
from farol.learning import guarded_assessment


class CourseRuntime:
    def __init__(self, directory, assess=None):
        self.directory = directory
        self.assess = assess
        self.memory = HandlerMemory(directory / "operator_notes.sqlite3")
        self.conversations = {}
        self.session_locks = {}
        self.lock = Lock()

    def handle(self, role, path, data):
        if path == "/tools":
            return dispatch_tool(role, data["name"], query=data["query"])
        if path not in {"/assess", "/review", "/copilot"}:
            raise LookupError(path)
        if path in {"/review", "/copilot"} and role != "operator":
            raise PermissionError("A ação exige credencial de atendente.")

        session = data["session"]
        if not isinstance(session, str) or not 1 <= len(session.strip()) <= 100:
            raise ValueError("Informe um identificador de sessão.")
        with self.lock:
            session_lock = self.session_locks.setdefault(session, Lock())
        with session_lock, propagate_attributes(session_id=session):
            return self._handle_session(path, data, session)

    def _handle_session(self, path, data, session):
        if path == "/copilot":
            claim_id = data["claim_id"]
            question = data["question"]
            if not isinstance(question, str) or not 1 <= len(question.strip()) <= 1000:
                raise ValueError("A pergunta deve ter de 1 a 1.000 caracteres.")
            history = self.conversations.get((session, claim_id), [])
            customer_id = get_claim(claim_id)["segurado"]["id"]
            answer = answer_question(
                claim_id, question, history, operator_note=self.memory.recall(customer_id)
            )
            self.conversations[(session, claim_id)] = (
                history + [{"pergunta": question, "resposta": answer}]
            )[-6:]
            return answer

        def assess(claim):
            if self.assess is not None:
                return self.assess(claim)
            result = guarded_assessment(claim, retrieve=lambda: retrieve_for_claim(claim))
            if result["status"] == "revisao_manual":
                raise PermissionError("Entrada encaminhada para revisão manual.")
            return result["parecer"]

        config = {"configurable": {"thread_id": session}}
        with claim_graph(self.directory, assess=assess) as graph:
            checkpoint = graph.get_state(config)
            if path == "/review":
                if checkpoint.next != ("review",):
                    raise ValueError("A sessão não está aguardando autorização.")
                approved = data["approved"]
                reviewer = data["reviewer"]
                if (
                    type(approved) is not bool
                    or not isinstance(reviewer, str)
                    or not reviewer.strip()
                ):
                    raise ValueError("Informe a decisão e identifique o atendente.")
                result = graph.invoke(
                    Command(resume={"approved": approved, "reviewer": reviewer}), config
                )
            elif checkpoint.values:
                if checkpoint.values["claim"]["id"] != data["claim_id"]:
                    raise ValueError("Use outra sessão para outro sinistro.")
                if checkpoint.next and checkpoint.next != ("review",):
                    result = graph.invoke(None, config)
                else:
                    result = checkpoint.values
            else:
                result = graph.invoke({"claim": get_claim(data["claim_id"])}, config)
            saved = graph.get_state(config)
        return {
            "status": "aguardando_revisao" if saved.next == ("review",) else result["status"],
            "parecer": result["assessment"],
            "liberacao": result.get("release"),
        }


def _handler(runtime, tokens):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, code, result):
            body = json.dumps(result, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/health":
                self._send(HTTPStatus.OK, {"status": "ativo"})
                return
            self._send(HTTPStatus.NOT_FOUND, {"erro": "Rota não encontrada."})

        def do_POST(self):
            authorization = self.headers.get("Authorization", "")
            role = next(
                (
                    role
                    for role, token in tokens.items()
                    if secrets.compare_digest(authorization.encode(), f"Bearer {token}".encode())
                ),
                None,
            )
            if role is None:
                self._send(HTTPStatus.UNAUTHORIZED, {"erro": "Credencial inválida."})
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 1 <= size <= 8192:
                    raise ValueError("Corpo da requisição fora do limite.")
                data = json.loads(self.rfile.read(size))
                if not isinstance(data, dict):
                    raise ValueError("Envie um objeto JSON.")
                result = runtime.handle(role, self.path, data)
            except PermissionError as exc:
                self._send(HTTPStatus.FORBIDDEN, {"erro": str(exc)})
            except KeyError as exc:
                self._send(HTTPStatus.BAD_REQUEST, {"erro": f"Campo ou registro ausente: {exc}"})
            except ValueError as exc:
                self._send(HTTPStatus.BAD_REQUEST, {"erro": str(exc)})
            except LookupError:
                self._send(HTTPStatus.NOT_FOUND, {"erro": "Rota não encontrada."})
            except Exception:
                self.log_error("Falha ao processar a chamada; confira o Langfuse.")
                self._send(HTTPStatus.BAD_GATEWAY, {"erro": "Falha no processamento."})
            else:
                self._send(HTTPStatus.OK, result)

    return Handler


@contextmanager
def serve(directory, *, port=0, tokens=None, assess=None):
    if tokens is None:
        tokens = {role: secrets.token_urlsafe(32) for role in ("agent", "operator")}
    runtime = CourseRuntime(directory, assess=assess)
    with ThreadingHTTPServer(("127.0.0.1", port), _handler(runtime, tokens)) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}", tokens
        finally:
            server.shutdown()
            thread.join()
            get_client().flush()


def call_runtime(base_url, path, payload=None, *, token=None):
    headers = {"Content-Type": "application/json"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(payload).encode() if payload is not None else None
    try:
        with urlopen(Request(base_url + path, data=body, headers=headers), timeout=300) as response:
            return response.status, json.load(response)
    except HTTPError as response:
        with response:
            return response.code, json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    tokens = {
        "agent": os.getenv("FAROL_AGENT_KEY"),
        "operator": os.getenv("FAROL_OPERATOR_KEY"),
    }
    if any(not token for token in tokens.values()) or tokens["agent"] == tokens["operator"]:
        parser.error("Defina credenciais distintas em FAROL_AGENT_KEY e FAROL_OPERATOR_KEY.")
    with serve(ROOT / "results" / "runtime", port=args.port, tokens=tokens) as (base, _):
        print(f"Runtime local ativo em {base}. Pressione Ctrl+C para encerrar.", flush=True)
        try:
            Event().wait()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
