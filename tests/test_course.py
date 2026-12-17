import asyncio
from unittest.mock import MagicMock

import pytest
from langgraph.types import Command

from farol.context import HandlerMemory, query_mcp
from farol.durable import claim_graph
from farol.lab import load_claims
from farol.learning import aggregate_feedback, approval_metrics, work_queue
from farol.runtime import CourseRuntime
from tests.test_lab import assessment_for


def test_mcp_lists_and_calls_read_only_tools():
    assert set(asyncio.run(query_mcp(None))) == {
        "search_operations_manual",
        "search_policy_terms",
    }
    found = asyncio.run(query_mcp("search_operations_manual", "orçamento danos anteriores"))
    assert found[0]["id"] == "M01"


@pytest.mark.parametrize("approved, status", [(True, "liberacao_simulada"), (False, "devolvido")])
def test_graph_resumes_after_reopening_database(tmp_path, approved, status):
    claim = load_claims()[1]
    config = {"configurable": {"thread_id": "test-thread"}}
    assess = MagicMock(return_value=assessment_for(claim))
    with claim_graph(tmp_path, assess=assess) as graph:
        graph.invoke({"claim": claim}, config)
        assert graph.get_state(config).next == ("review",)

    with claim_graph(tmp_path, assess=assess) as graph:
        command = Command(resume={"approved": approved, "reviewer": "Instrutor"})
        result = graph.invoke(command, config)
        assert result["status"] == status
        assert graph.get_state(config).next == ()
        assert ("release" in result) == approved
    assess.assert_called_once_with(claim)


def test_runtime_routes_enforce_roles_and_recover_completed_session(tmp_path):
    claim = load_claims()[0]
    request = {"session": "test-session", "claim_id": claim["id"]}
    assess = MagicMock(return_value=assessment_for(claim))
    first_runtime = CourseRuntime(tmp_path, assess=assess)
    with pytest.raises(PermissionError):
        first_runtime.handle("agent", "/review", request)
    with pytest.raises(PermissionError):
        first_runtime.handle("agent", "/tools", {"name": "authorize", "query": claim["id"]})

    result = first_runtime.handle("agent", "/assess", request)
    assert result["status"] == "liberacao_simulada"
    next_runtime = CourseRuntime(tmp_path, assess=assess)
    assert next_runtime.handle("agent", "/assess", request) == result
    assess.assert_called_once_with(claim)


def test_memory_is_partitioned_and_persists_on_reopen(tmp_path):
    path = tmp_path / "notes.sqlite3"
    HandlerMemory(path).remember("CLI-0001", "Nota de teste")
    reopened = HandlerMemory(path)
    assert reopened.recall("CLI-0001") == "Nota de teste"
    assert reopened.recall("CLI-0002") is None


def test_dispatch_and_evaluation_keep_only_aggregate_feedback():
    claims = load_claims()[:3]
    assert work_queue(claims, lambda claim: claim["id"], workers=2) == [
        claim["id"] for claim in claims
    ]
    approved = {"decisao": "aprovar_parcial"}
    denied = {"decisao": "negar"}
    items = [
        MagicMock(
            item={"expected_output": expected},
            output=actual,
            evaluations=[MagicMock(value=int(expected == actual))],
        )
        for expected, actual in [(approved, approved), (denied, approved), (approved, denied)]
    ]
    for item in items:
        item.evaluations[0].name = "decisao_correta"
    experiment = MagicMock(item_results=items)

    scores = approval_metrics(experiment)
    assert (scores["vp"], scores["fp"], scores["fn"]) == (1, 1, 1)
    assert scores["precisão"] == scores["revocação"] == 0.5
    assert aggregate_feedback(experiment) == {
        "decisao_correta": 1 / 3,
        "falsos_aceites": 1,
        "falsas_recusas": 1,
    }
