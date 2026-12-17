"""Experimento visual: observação não equivale a perícia ou autenticação."""

import base64
import hashlib
import json
import os

from langfuse import Evaluation, get_client
from openai import OpenAI
from pydantic import BaseModel, Field

from farol.lab import ROOT, configure


class VisualObservation(BaseModel):
    visible_damage: list[str] = Field(alias="danos_visiveis")
    contradicts_report: bool = Field(alias="contradicao_relato")
    contradiction_evidence: str = Field(alias="evidencia_contradicao")
    geometric_anomaly: bool = Field(alias="anomalia_geometrica")
    anomaly_evidence: str = Field(alias="evidencia_anomalia")
    internal_damage_confirmable: bool = Field(alias="dano_interno_confirmavel")
    limitations: list[str] = Field(alias="limitacoes")
    additional_evidence: list[str] = Field(alias="proximas_evidencias")


def load_image_cases():
    return json.loads((ROOT / "data" / "image_cases.json").read_text(encoding="utf-8"))


def observe_image(image_case, model):
    configure()
    path = ROOT / "data" / "images" / image_case["arquivo"]
    content = path.read_bytes()
    image = base64.b64encode(content).decode()
    client = OpenAI(timeout=120, max_retries=1)
    lf = get_client()
    with lf.start_as_current_observation(
        name="inspecao-visual",
        as_type="generation",
        model=model,
        input={
            "id": image_case["id"],
            "relato": image_case["relato"],
            "imagem": image_case["arquivo"],
            "sha256": hashlib.sha256(content).hexdigest(),
        },
        metadata={"modelo": model, "origem": "imagem_sintetica"},
    ) as span:
        response = client.responses.parse(
            model=model,
            text_format=VisualObservation,
            max_output_tokens=int(os.getenv("FAROL_MAX_OUTPUT_TOKENS", "1800")),
            input=[
                {
                    "role": "system",
                    "content": "Descreva em português somente evidências visíveis na imagem. "
                    "Confronte "
                    "com o relato sem assumir que é verdadeiro. Procure inconsistências "
                    "geométricas concretas; ser uma imagem sintética, ter legenda ou marca "
                    "não é por si uma anomalia geométrica. Ausência de visão de um componente "
                    "não prova ausência de dano. Não estime preço, não decida cobertura e não "
                    "acuse fraude. Não confirme dano interno invisível, data, versão exata "
                    "ou autenticidade pela foto. Sugira evidências adicionais.",
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": image_case["relato"]},
                        {
                            "type": "input_image",
                            "image_url": f"data:image/png;base64,{image}",
                            "detail": "high",
                        },
                    ],
                },
            ],
        )
        if response.output_parsed is None:
            raise RuntimeError("Modelo não retornou observação estruturada")
        output = response.output_parsed.model_dump(by_alias=True)
        span.update(
            output=output,
            usage_details={
                "input": response.usage.input_tokens,
                "output": response.usage.output_tokens,
                "total": response.usage.total_tokens,
            },
            metadata={"uso_detalhado": response.usage.model_dump()},
        )
        return output


def evaluate_visual_observation(*, output, expected_output, **kwargs):
    if not isinstance(output, dict):
        return [Evaluation(name="execucao_valida", value=0)]
    return [
        Evaluation(
            name=field + "_correto",
            value=int(output.get(field) == value),
            comment="Rubrica sintética binária; leia a evidência textual.",
        )
        for field, value in expected_output.items()
    ]


def run_vision_experiment(model, limit=3):
    configure()
    answer_key = json.loads((ROOT / "data" / "visual_answer_key.json").read_text(encoding="utf-8"))
    data = [
        {"input": c, "expected_output": answer_key[c["id"]]} for c in load_image_cases()[:limit]
    ]

    def task(*, item, **kwargs):
        image_case = item["input"] if isinstance(item, dict) else item.input
        return observe_image(image_case, model)

    lf = get_client()
    try:
        result = lf.run_experiment(
            name="farol-auto-visao",
            run_name=model,
            data=data,
            task=task,
            evaluators=[evaluate_visual_observation],
            max_concurrency=1,
            metadata={"modelo": model, "rubrica": "visual-v1"},
        )
        if any(not isinstance(item.output, dict) for item in result.item_results):
            raise RuntimeError("Experimento visual com falha; veja a trace no Langfuse")
        destination = ROOT / "results" / "vision"
        destination.mkdir(parents=True, exist_ok=True)
        records = []
        for item in result.item_results:
            image_case = item.item["input"] if isinstance(item.item, dict) else item.item.input
            records.append(
                {
                    "id": image_case["id"],
                    "resposta": item.output,
                    "scores": {e.name: e.value for e in item.evaluations},
                }
            )
        (destination / (model.replace("/", "-") + ".json")).write_text(
            json.dumps({"modelo": model, "casos": records}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return result
    finally:
        lf.flush()
