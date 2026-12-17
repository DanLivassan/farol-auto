"""Integração da mesa de sinistros com a OpenAI e o Langfuse."""

import os

from langfuse import get_client

from farol.lab import analyze_claim

DEFAULT_MODEL = "gpt-6-luna"


def models_available():
    primary = os.getenv("OPENAI_MODEL") or os.getenv("MODEL_NAME") or DEFAULT_MODEL
    configured = os.getenv("FAROL_COMPARISON_MODELS") or f"{primary},gpt-4.1-mini"
    return list(
        dict.fromkeys(
            model.strip().removeprefix("openai/")
            for model in configured.split(",")
            if model.strip()
        )
    )


def assess_claim(claim, model):
    langfuse = get_client()
    try:
        with langfuse.start_as_current_observation(
            name="claims-desk-assessment", as_type="chain", input={"id": claim["id"]}
        ):
            assessment = analyze_claim(claim, version="v1", model=model)
            return {"assessment": assessment, "trace_url": langfuse.get_trace_url()}
    finally:
        langfuse.flush()
