import json
from types import SimpleNamespace
from unittest.mock import MagicMock

from farol import lab
from tests.test_lab import assessment_for


def test_tool_loop_excludes_answer_key(monkeypatch):
    for key in ("OPENAI_API_KEY", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY"):
        monkeypatch.setenv(key, "credencial-ficticia-do-teste")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-6-luna")
    monkeypatch.setattr(lab, "get_client", lambda: MagicMock())
    claim = lab.load_claims()[0]
    expected_assessment = assessment_for(claim)
    call = SimpleNamespace(
        type="function_call", name="lookup_documents", arguments="{}", call_id="tool-1"
    )
    responses = iter(
        [
            SimpleNamespace(output=[call], output_parsed=None),
            SimpleNamespace(output=[], output_parsed=lab.ClaimAssessment(**expected_assessment)),
        ]
    )
    requests = []

    def parse(**kwargs):
        assert call.name in {tool["name"] for tool in kwargs["tools"]}
        assert (
            set(kwargs["text_format"].model_json_schema()["required"]) == expected_assessment.keys()
        )
        requests.append(list(kwargs["input"]))
        response = next(responses)
        response.usage = SimpleNamespace(
            input_tokens=10, output_tokens=20, total_tokens=30, model_dump=lambda: {}
        )
        return response

    client = SimpleNamespace(responses=SimpleNamespace(parse=parse))
    output = lab.analyze_claim(claim, use_tools=True, client=client)
    assert output["ferramentas_usadas"] == ["lookup_documents"]
    context = json.loads(requests[0][1]["content"])
    assert "apolice" not in context["caso"]
    assert "expected_output" not in context
    assert "gabarito" not in json.dumps(context)
    assert "answer_key" not in json.dumps(context)
    assert requests[1][-1]["type"] == "function_call_output"
    assert not output["bloqueios"]
    assert {field: output[field] for field in expected_assessment} == expected_assessment
