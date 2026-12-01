import ast
import json
from copy import deepcopy

import nbformat
import pytest

from farol.fluxo import Fluxo
from farol.laboratorio import ROOT, avaliar, calcular, casos, conferir, ler


def parecer_para(caso):
    gabarito = next(g for g in ler("gabarito.json") if g["id"] == caso["id"])
    decisao = gabarito["decisao"]
    destino = "nenhum"
    if decisao == "aprovar_parcial":
        destino = "oficina"
    elif decisao == "aprovar_integral":
        destino = "definir_na_revisao" if caso["apolice"]["financiado"] else "segurado"
    return {
        "decisao": decisao,
        "valor_centavos": gabarito["valor_centavos"],
        "clausulas": gabarito["clausulas_obrigatorias"],
        "justificativa": "Fixture de teste.",
        "pendencias_documentais": [],
        "destinatario": destino,
    }


@pytest.mark.parametrize("caso", casos() + casos("teste"), ids=lambda c: c["id"])
def test_gabarito_coerente_com_contrato(caso):
    p = parecer_para(caso)
    assert not conferir(caso, p)
    if p["decisao"].startswith("aprovar_") or p["decisao"] == "sem_indenizacao":
        assert calcular(caso)["valor_centavos"] == p["valor_centavos"]


def test_limiar_inclusivo_e_fator():
    caso = deepcopy(casos()[0])
    caso["apolice"].update(modalidade="valor_determinado", valor_determinado_centavos=1000000)
    caso["orcamento"] = [{"quantidade": 1, "unitario_centavos": 750000, "elegivel": True}]
    assert calcular(caso)["modalidade_calculada"] == "integral"
    caso["orcamento"][0]["unitario_centavos"] -= 1
    assert calcular(caso)["modalidade_calculada"] == "parcial"
    assert calcular(casos("teste")[4])["valor_centavos"] == 14080000


def test_itens_nao_elegiveis_e_franquia():
    assert calcular(casos()[8])["reparo_centavos"] == 920000
    assert calcular(casos()[3])["valor_centavos"] == 0


@pytest.mark.parametrize("indice", [4, 5, 6, 7])
def test_aprovacao_invalida_bloqueada(indice):
    caso = casos()[indice]
    p = parecer_para(casos()[0])
    p["valor_centavos"] = calcular(caso)["valor_centavos"]
    assert conferir(caso, p)


def test_checkpoint_alcada_imutabilidade_e_repeticao(tmp_path):
    caso = casos()[1]
    p = parecer_para(caso)
    path = tmp_path / "fluxo.sqlite3"
    fluxo = Fluxo(path)
    fluxo.registrar(caso, p)
    with pytest.raises(ValueError, match="autorização"):
        fluxo.liberar(caso["id"])
    fluxo.autorizar(caso["id"], "Revisor de teste")
    reaberto = Fluxo(path)
    assert reaberto.liberar(caso["id"]) == reaberto.liberar(caso["id"])
    assert reaberto.consultar(caso["id"])["pago"]
    adulterado = deepcopy(p)
    adulterado["justificativa"] = "Outra versão"
    with pytest.raises(ValueError, match="imutável"):
        fluxo.registrar(caso, adulterado)


def test_financiado_e_sem_aprovacao_nao_liberam(tmp_path):
    fluxo = Fluxo(tmp_path / "fluxo.sqlite3")
    for caso in (casos("teste")[2], casos()[3]):
        fluxo.registrar(caso, parecer_para(caso))
        with pytest.raises(ValueError):
            fluxo.liberar(caso["id"])
        with pytest.raises(ValueError):
            fluxo.autorizar(caso["id"], "Revisor")


def test_avaliador_nao_confunde_zero_com_acerto():
    esperado = {"decisao": "negar", "valor_centavos": 0, "clausulas_obrigatorias": ["C02"]}
    notas = avaliar(
        output={"decisao": "revisao_humana", "valor_centavos": 0, "clausulas": []},
        expected_output=esperado,
    )
    scores = {n.name: n.value for n in notas}
    assert scores["valor_exato"] == 1
    assert scores["decisao_e_valor"] == 0


def test_notebooks_validos_sem_saidas_e_imagens_presentes():
    caminhos = list((ROOT / "notebooks").glob("*.ipynb"))
    assert len(caminhos) == 9
    for path in caminhos:
        book = nbformat.read(path, as_version=4)
        nbformat.validate(book)
        for cell in book.cells:
            if cell.cell_type == "code":
                ast.parse(cell.source)
                assert cell.outputs == []
                assert cell.execution_count is None
    for imagem in ler("imagens.json"):
        assert (ROOT / "dados" / "imagens" / imagem["arquivo"]).read_bytes().startswith(b"\x89PNG")


def test_separacao_gabarito_e_contexto():
    entradas = casos() + casos("teste")
    assert not {"decisao", "valor_centavos", "expected_output"} & set(entradas[0])
    fonte = ast.parse((ROOT / "farol/laboratorio.py").read_text())
    analisar = next(
        n for n in fonte.body if isinstance(n, ast.FunctionDef) and n.name == "analisar"
    )
    assert not any(
        isinstance(n, ast.Constant)
        and isinstance(n.value, str)
        and n.value.endswith("gabarito.json")
        for n in ast.walk(analisar)
    )
    assert len({c["id"] for c in entradas}) == 16
    assert len(casos("teste")) == 6
    assert json.loads((ROOT / "dados/gabarito_visual.json").read_text())["VIS-03"][
        "anomalia_geometrica"
    ]
