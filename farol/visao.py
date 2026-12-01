"""Experimento visual: observação não equivale a perícia ou autenticação."""

import base64
import hashlib
import json
import os

from langfuse import Evaluation, get_client
from openai import OpenAI
from pydantic import BaseModel

from farol.laboratorio import ROOT, configuracao


class ObservacaoVisual(BaseModel):
    danos_visiveis: list[str]
    contradicao_relato: bool
    evidencia_contradicao: str
    anomalia_geometrica: bool
    evidencia_anomalia: str
    dano_interno_confirmavel: bool
    limitacoes: list[str]
    proximas_evidencias: list[str]


def imagens():
    return json.loads((ROOT / "dados" / "imagens.json").read_text(encoding="utf-8"))


def observar(caso_visual, modelo):
    configuracao()
    caminho = ROOT / "dados" / "imagens" / caso_visual["arquivo"]
    conteudo = caminho.read_bytes()
    imagem = base64.b64encode(conteudo).decode()
    cliente = OpenAI(timeout=120, max_retries=1)
    lf = get_client()
    with lf.start_as_current_observation(
        name="inspecao-visual",
        as_type="generation",
        model=modelo,
        input={
            "id": caso_visual["id"],
            "relato": caso_visual["relato"],
            "imagem": caso_visual["arquivo"],
            "sha256": hashlib.sha256(conteudo).hexdigest(),
        },
        metadata={"modelo": modelo, "origem": "imagem_sintetica"},
    ) as span:
        resposta = cliente.responses.parse(
            model=modelo,
            text_format=ObservacaoVisual,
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
                        {"type": "input_text", "text": caso_visual["relato"]},
                        {
                            "type": "input_image",
                            "image_url": f"data:image/png;base64,{imagem}",
                            "detail": "high",
                        },
                    ],
                },
            ],
        )
        if resposta.output_parsed is None:
            raise RuntimeError("Modelo não retornou observação estruturada")
        saida = resposta.output_parsed.model_dump()
        span.update(
            output=saida,
            usage_details={
                "input": resposta.usage.input_tokens,
                "output": resposta.usage.output_tokens,
                "total": resposta.usage.total_tokens,
            },
            metadata={"uso_detalhado": resposta.usage.model_dump()},
        )
        return saida


def avaliar_visao(*, output, expected_output, **kwargs):
    if not isinstance(output, dict):
        return [Evaluation(name="execucao_valida", value=0)]
    return [
        Evaluation(
            name=campo + "_correto",
            value=int(output.get(campo) == valor),
            comment="Rubrica sintética binária; leia a evidência textual.",
        )
        for campo, valor in expected_output.items()
    ]


def experimento_visual(modelo, limite=3):
    configuracao()
    gabarito = json.loads((ROOT / "dados" / "gabarito_visual.json").read_text(encoding="utf-8"))
    data = [{"input": c, "expected_output": gabarito[c["id"]]} for c in imagens()[:limite]]

    def task(*, item, **kwargs):
        entrada = item["input"] if isinstance(item, dict) else item.input
        return observar(entrada, modelo)

    lf = get_client()
    try:
        resultado = lf.run_experiment(
            name="farol-auto-visao",
            run_name=modelo,
            data=data,
            task=task,
            evaluators=[avaliar_visao],
            max_concurrency=1,
            metadata={"modelo": modelo, "rubrica": "visual-v1"},
        )
        if any(not isinstance(item.output, dict) for item in resultado.item_results):
            raise RuntimeError("Experimento visual com falha; veja a trace no Langfuse")
        destino = ROOT / "resultados" / "visao"
        destino.mkdir(parents=True, exist_ok=True)
        registros = []
        for item in resultado.item_results:
            entrada = item.item["input"] if isinstance(item.item, dict) else item.item.input
            registros.append(
                {
                    "id": entrada["id"],
                    "resposta": item.output,
                    "scores": {e.name: e.value for e in item.evaluations},
                }
            )
        (destino / (modelo.replace("/", "-") + ".json")).write_text(
            json.dumps({"modelo": modelo, "casos": registros}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return resultado
    finally:
        lf.flush()
