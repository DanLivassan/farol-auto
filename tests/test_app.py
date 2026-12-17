from base64 import b64encode

import pytest
from fastapi.testclient import TestClient

from app import services
from app.main import app


def authorized_client(application, role):
    token = b64encode(f"{role}:{role}-test-key".encode()).decode()
    return TestClient(application, headers={"Authorization": f"Basic {token}"})


client = authorized_client(app, "operator")


@pytest.fixture(autouse=True)
def install_demo_credentials(monkeypatch, tmp_path):
    monkeypatch.setenv("FAROL_OPERATOR_KEY", "operator-test-key")
    monkeypatch.setenv("FAROL_AGENT_KEY", "agent-test-key")
    monkeypatch.setenv("FAROL_APP_DATA", str(tmp_path))

    from app import runtime_api, runtime_client

    def request(path, *, role="agent", payload=None):
        runtime = authorized_client(runtime_api.app, role)
        response = runtime.get(path) if payload is None else runtime.post(path, json=payload)
        if response.status_code == 409:
            raise ValueError(response.json()["detail"])
        response.raise_for_status()
        return response.json()

    monkeypatch.setattr(runtime_client, "_request", request)


def test_desk_lists_public_course_cases():
    response = client.get("/")
    assert response.status_code == 200
    assert "Mesa de Sinistros" in response.text
    assert "SIN-0001" in response.text
    assert "SIN-0011" not in response.text


def test_models_can_analyze_same_claim_and_return_trace(monkeypatch):
    monkeypatch.setenv("FAROL_COMPARISON_MODELS", "first-model,second-model")
    calls = []

    def assess(claim, model, *, profile="full"):
        calls.append((claim["id"], model))
        return {
            "assessment": {
                "decisao": "negar",
                "valor_centavos": 0,
                "justificativa": "Cobertura ausente.",
                "clausulas": ["C02"],
                "pendencias_documentais": [],
            },
            "trace_url": "https://cloud.langfuse.com/project/demo/traces/example",
        }

    monkeypatch.setattr(services, "assess_claim", assess)
    for model in ("first-model", "second-model"):
        response = client.post("/assessments", data={"claim_id": "SIN-0001", "model": model})
        assert response.status_code == 200
        assert "Cobertura ausente" in response.text and "Abrir trace no Langfuse" in response.text
    assert calls == [("SIN-0001", "first-model"), ("SIN-0001", "second-model")]


def test_assessment_rejects_unknown_model_and_renders_provider_error(monkeypatch):
    monkeypatch.setenv("FAROL_COMPARISON_MODELS", "allowed")
    rejected = client.post("/assessments", data={"claim_id": "SIN-0001", "model": "unknown"})
    assert rejected.status_code == 400

    def fail(*args):
        raise RuntimeError("Detalhes privados")

    monkeypatch.setattr(services, "assess_claim", fail)
    failed = client.post("/assessments", data={"claim_id": "SIN-0001", "model": "allowed"})
    assert failed.status_code == 502
    assert "A análise falhou" in failed.text and "Detalhes privados" not in failed.text


def test_detail_shows_partial_and_total_calculations():
    partial = client.get("/claims/SIN-0001")
    total = client.get("/claims/SIN-0002")
    assert partial.status_code == total.status_code == 200
    assert "620000" in partial.text
    assert "<dd>integral</dd>" in total.text
    assert client.get("/claims/SIN-0011").status_code == 404


def test_compare_keeps_claim_and_model_constant(monkeypatch):
    monkeypatch.setenv("FAROL_COMPARISON_MODELS", "allowed")
    calls = []

    def analyze(claim, model, *, profile):
        calls.append((claim["id"], model, profile))
        return {"assessment": {"decisao": "negar", "clausulas": [], "pendencias_documentais": []}}

    monkeypatch.setattr(services, "assess_claim", analyze)
    response = client.post(
        "/assessments", data={"claim_id": "SIN-0001", "model": "allowed", "profile": "compare"}
    )
    assert response.status_code == 200
    assert calls == [("SIN-0001", "allowed", "full"), ("SIN-0001", "allowed", "reduced")]


def test_workflow_waits_for_review_and_survives_repeated_request(monkeypatch, tmp_path):
    from app import workflow
    from tests.test_lab import assessment_for

    monkeypatch.setenv("FAROL_APP_DATA", str(tmp_path))
    monkeypatch.setattr(workflow, "_assess", assessment_for)
    assert client.post("/claims/SIN-0002/workflow").status_code == 200
    assert "Aguardando revisao" in client.get("/claims/SIN-0002").text
    for _ in range(2):
        response = client.post(
            "/claims/SIN-0002/review", data={"approved": "true", "reviewer": "Teste"}
        )
        assert "Liberação simulada" in response.text
    assert "Teste" in client.get("/claims/SIN-0002").text


def test_prompt_activation_and_rollback(monkeypatch, tmp_path):
    from app import versions

    monkeypatch.setenv("FAROL_APP_DATA", str(tmp_path))
    with versions._open() as db:
        db.execute("INSERT INTO versions (prompt, reason) VALUES ('Confira documentos', 'Teste')")
    assert versions.active_prompt() == (1, "")
    assert client.post("/versions/2/activate").status_code == 200
    assert versions.active_prompt() == (2, "Confira documentos")
    assert client.post("/versions/1/activate").status_code == 200
    assert versions.active_prompt() == (1, "")


def test_guardrail_routes_case_without_model_assessment(monkeypatch, tmp_path):
    from app import workflow
    from farol.learning import InstructionReview

    monkeypatch.setenv("FAROL_APP_DATA", str(tmp_path))
    monkeypatch.setattr(
        workflow, "get_client", lambda: type("Trace", (), {"flush": lambda self: None})()
    )
    monkeypatch.setattr(
        workflow,
        "review_input",
        lambda claim: InstructionReview(
            suspicious=True, explanation="Instrução identificada no documento."
        ),
    )
    response = client.post("/claims/SIN-0001/workflow")
    assert response.status_code == 200
    assert "Instrução identificada no documento." in response.text
    assert "Liberação simulada" not in response.text


def test_gateway_distinguishes_auth_failure_and_forbidden_role():
    anonymous = TestClient(app)
    assert anonymous.get("/").status_code == 401
    agent = authorized_client(app, "agent")
    assert agent.post("/claims/SIN-0001/review").status_code == 403
    assert (
        agent.post("/api/tools", params={"name": "search_clauses", "query": "franquia"}).status_code
        == 200
    )
    assert (
        agent.post("/api/tools", params={"name": "approve", "query": "SIN-0001"}).status_code == 403
    )
    assert client.post("/batch", headers={"Origin": "http://outside.invalid"}).status_code == 403


def test_desk_notes_stay_with_customer():
    note = "Prefere uma lista de documentos por escrito"
    assert client.post("/claims/SIN-0001/notes", data={"note": note}).status_code == 200
    assert note in client.get("/claims/SIN-0001").text
    assert note not in client.get("/claims/SIN-0002").text


def test_runtime_preserves_pending_session_and_operator_scope(monkeypatch):
    from app import runtime_api, workflow
    from tests.test_lab import assessment_for

    monkeypatch.setattr(workflow, "_assess", assessment_for)
    runtime = authorized_client(runtime_api.app, "agent")
    route = "/sessions/SIN-0002"
    assert runtime.post(route + "/assess").json()["status"] == "aguardando_revisao"
    assert (
        runtime.post(route + "/review", json={"approved": True, "reviewer": "Teste"}).status_code
        == 403
    )
    reopened = authorized_client(runtime_api.app, "operator")
    assert reopened.get(route).json()["status"] == "aguardando_revisao"
    assert (
        reopened.post(route + "/review", json={"approved": False, "reviewer": "Teste"}).json()[
            "status"
        ]
        == "devolvido"
    )


def test_copilot_reuses_history_and_requires_operator(monkeypatch):
    from app import runtime_api

    contexts = []

    def answer(_, question, history, *, operator_note=None):
        contexts.append(history)
        return {"answer": f"Resposta: {question}", "references": ["C03"]}

    monkeypatch.setattr(runtime_api, "answer_question", answer)
    monkeypatch.setattr(runtime_api, "_chat", {})
    monkeypatch.setattr(
        runtime_api, "get_client", lambda: type("Trace", (), {"flush": lambda self: None})()
    )
    route = "/claims/SIN-0001/copilot"
    session = "my-demo-session-id"
    for question in ("Quais documentos?", "E os próximos passos?"):
        response = client.post(route, data={"session": session, "question": question})
        assert response.status_code == 200 and "C03" in response.text
    assert len(contexts[0]) == 0 and len(contexts[1]) == 1
    agent = authorized_client(runtime_api.app, "agent")
    assert (
        agent.post(
            "/sessions/SIN-0001/copilot", json={"session": session, "question": "Teste"}
        ).status_code
        == 403
    )


def test_visual_evidence_is_scoped_to_a_case(monkeypatch):
    from app import main

    monkeypatch.setattr(
        main,
        "observe_image",
        lambda *args: {
            "danos_visiveis": ["Farol rachado"],
            "limitacoes": ["Não permite examinar o motor"],
            "proximas_evidencias": ["Vistoria física"],
        },
    )
    assert client.get("/claims/SIN-0001/image").headers["content-type"] == "image/png"
    assert client.get("/claims/SIN-0010/image").status_code == 404
    assert "Farol rachado" in client.post("/claims/SIN-0001/image-review").text
