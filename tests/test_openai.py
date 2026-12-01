import json
from types import SimpleNamespace
from unittest.mock import MagicMock

from farol import laboratorio
from tests.test_laboratorio import parecer_para


def test_ciclo_de_ferramenta_nao_envia_gabarito(monkeypatch):
    for chave in ("OPENAI_API_KEY", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY"):
        monkeypatch.setenv(chave, "credencial-ficticia-do-teste")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-6-luna")
    monkeypatch.setattr(laboratorio, "get_client", lambda: MagicMock())
    caso = laboratorio.casos()[0]
    chamada = SimpleNamespace(
        type="function_call", name="consultar_documentos", arguments="{}", call_id="tool-1"
    )
    respostas = iter(
        [
            SimpleNamespace(output=[chamada], output_parsed=None),
            SimpleNamespace(output=[], output_parsed=laboratorio.Parecer(**parecer_para(caso))),
        ]
    )
    requisicoes = []

    def parse(**kwargs):
        requisicoes.append(list(kwargs["input"]))
        resposta = next(respostas)
        resposta.usage = SimpleNamespace(
            input_tokens=10, output_tokens=20, total_tokens=30, model_dump=lambda: {}
        )
        return resposta

    cliente = SimpleNamespace(responses=SimpleNamespace(parse=parse))
    saida = laboratorio.analisar(caso, ferramentas=True, cliente=cliente)
    assert saida["ferramentas_usadas"] == ["consultar_documentos"]
    contexto = json.loads(requisicoes[0][1]["content"])
    assert "apolice" not in contexto["caso"]
    assert "expected_output" not in contexto
    assert "gabarito" not in json.dumps(contexto)
    assert requisicoes[1][-1]["type"] == "function_call_output"
    assert not saida["bloqueios"]
