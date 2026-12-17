import ast
import json
from copy import deepcopy

import nbformat
import pytest

from farol.lab import (
    ROOT,
    calculate_indemnity,
    check_assessment,
    evaluate_assessment,
    load_claims,
    load_json,
)
from farol.workflow import ClaimWorkflow


def assessment_for(claim):
    answer_key = next(g for g in load_json("answer_key.json") if g["id"] == claim["id"])
    decision = answer_key["decisao"]
    recipient = "nenhum"
    if decision == "aprovar_parcial":
        recipient = "oficina"
    elif decision == "aprovar_integral":
        recipient = "definir_na_revisao" if claim["apolice"]["financiado"] else "segurado"
    return {
        "decisao": decision,
        "valor_centavos": answer_key["valor_centavos"],
        "clausulas": answer_key["clausulas_obrigatorias"],
        "justificativa": "Fixture de teste.",
        "pendencias_documentais": [],
        "destinatario": recipient,
    }


@pytest.mark.parametrize("claim", load_claims() + load_claims("teste"), ids=lambda c: c["id"])
def test_answer_key_matches_contract(claim):
    assessment_data = assessment_for(claim)
    assert not check_assessment(claim, assessment_data)
    if (
        assessment_data["decisao"].startswith("aprovar_")
        or assessment_data["decisao"] == "sem_indenizacao"
    ):
        assert calculate_indemnity(claim)["valor_centavos"] == assessment_data["valor_centavos"]


def test_inclusive_total_loss_threshold_and_adjustment_factor():
    claim = deepcopy(load_claims()[0])
    claim["apolice"].update(
        {"modalidade": "valor_determinado", "valor_determinado_centavos": 1000000}
    )
    claim["orcamento"] = [{"quantidade": 1, "unitario_centavos": 750000, "elegivel": True}]
    assert calculate_indemnity(claim)["modalidade_calculada"] == "integral"
    claim["orcamento"][0]["unitario_centavos"] -= 1
    assert calculate_indemnity(claim)["modalidade_calculada"] == "parcial"
    assert calculate_indemnity(load_claims("teste")[4])["valor_centavos"] == 14080000


def test_ineligible_items_and_deductible():
    assert calculate_indemnity(load_claims()[8])["reparo_centavos"] == 920000
    assert calculate_indemnity(load_claims()[3])["valor_centavos"] == 0


@pytest.mark.parametrize("index", [4, 5, 6, 7])
def test_invalid_approval_is_blocked(index):
    claim = load_claims()[index]
    assessment_data = assessment_for(load_claims()[0])
    assessment_data["valor_centavos"] = calculate_indemnity(claim)["valor_centavos"]
    assert check_assessment(claim, assessment_data)


def test_checkpoint_approval_immutability_and_idempotent_release(tmp_path):
    claim = load_claims()[1]
    assessment_data = assessment_for(claim)
    path = tmp_path / "fluxo.sqlite3"
    workflow = ClaimWorkflow(path)
    workflow.register(claim, assessment_data)
    with pytest.raises(ValueError, match="autorização"):
        workflow.release(claim["id"])
    workflow.authorize(claim["id"], "Revisor de teste")
    reopened = ClaimWorkflow(path)
    assert reopened.release(claim["id"]) == reopened.release(claim["id"])
    assert reopened.get_record(claim["id"])["pago"]
    modified = deepcopy(assessment_data)
    modified["justificativa"] = "Outra versão"
    with pytest.raises(ValueError, match="imutável"):
        workflow.register(claim, modified)


def test_release_requires_approval_and_blocks_financed_vehicles(tmp_path):
    workflow = ClaimWorkflow(tmp_path / "fluxo.sqlite3")
    for claim in (load_claims("teste")[2], load_claims()[3]):
        workflow.register(claim, assessment_for(claim))
        with pytest.raises(ValueError):
            workflow.release(claim["id"])
        with pytest.raises(ValueError):
            workflow.authorize(claim["id"], "Revisor")


def test_evaluator_distinguishes_zero_amount_from_correct_decision():
    expected = {"decisao": "negar", "valor_centavos": 0, "clausulas_obrigatorias": ["C02"]}
    evaluations = evaluate_assessment(
        output={"decisao": "revisao_humana", "valor_centavos": 0, "clausulas": []},
        expected_output=expected,
    )
    scores = {n.name: n.value for n in evaluations}
    assert scores["valor_exato"] == 1
    assert scores["decisao_e_valor"] == 0


def test_notebooks_are_valid_and_clear_and_images_exist():
    paths = list((ROOT / "notebooks").glob("*.ipynb"))
    assert sorted(path.name[:2] for path in paths) == [f"{index:02}" for index in range(19)]
    for path in paths:
        book = nbformat.read(path, as_version=4)
        nbformat.validate(book)
        for cell in book.cells:
            if cell.cell_type == "code":
                ast.parse(cell.source)
                assert cell.outputs == []
                assert cell.execution_count is None
    for image in load_json("image_cases.json"):
        assert (ROOT / "data" / "images" / image["arquivo"]).read_bytes().startswith(b"\x89PNG")


def test_answer_key_is_separate_from_model_context():
    inputs = load_claims() + load_claims("teste")
    assert not {"decisao", "valor_centavos", "expected_output"} & set(inputs[0])
    source = ast.parse((ROOT / "farol" / "lab.py").read_text(encoding="utf-8"))
    analysis_function = next(
        n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == "analyze_claim"
    )
    assert not any(
        isinstance(n, ast.Constant)
        and isinstance(n.value, str)
        and n.value.endswith("answer_key.json")
        for n in ast.walk(analysis_function)
    )
    assert len({c["id"] for c in inputs}) == 16
    assert len(load_claims("teste")) == 6
    assert json.loads((ROOT / "data/visual_answer_key.json").read_text())["VIS-03"][
        "anomalia_geometrica"
    ]
