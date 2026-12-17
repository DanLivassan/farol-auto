"""Integração da mesa de sinistros com a OpenAI e o Langfuse."""

import os

from langfuse import get_client

from farol.context import retrieve_for_claim
from farol.lab import analyze_claim, search_clauses
from farol.learning import cost_usd, delegate_evidence_review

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


def assess_claim(claim, model, *, profile="full", instruction=""):
    langfuse = get_client()
    try:
        with langfuse.start_as_current_observation(
            name="claims-desk-assessment", as_type="chain", input={"id": claim["id"]}
        ):
            query = claim["evento"]["tipo"].replace("_", " ") + " " + claim["evento"]["relato"]
            clauses = search_clauses(query) if profile == "reduced" else None
            sources = []

            def retrieve():
                sources.extend(retrieve_for_claim(claim))
                return sources

            if profile == "memory":
                assessment = analyze_claim(
                    claim,
                    model=model,
                    use_tools=True,
                    retrieve=retrieve,
                    instruction="Consulte o manual e indique as fontes relevantes. " + instruction,
                )
            elif profile == "delegated":
                assessment = delegate_evidence_review(claim, model=model)
            elif profile == "tools":
                assessment = analyze_claim(claim, model=model, use_tools=True, max_rounds=6)
            else:
                assessment = analyze_claim(claim, version="v1", model=model, clauses=clauses)
            return {
                "assessment": assessment,
                "trace_url": langfuse.get_trace_url(),
                "profile": profile,
                "sources": sources,
                "estimated_cost": _estimate(assessment["telemetria"], model),
            }
    finally:
        langfuse.flush()


def _estimate(telemetry, model):
    import json

    try:
        rates = json.loads(os.getenv("FAROL_TOKEN_RATES", "{}"))[model]
        return cost_usd(telemetry, input_rate=float(rates[0]), output_rate=float(rates[1]))
    except (ValueError, KeyError, IndexError, TypeError):
        return None
