"""Executa uma comparação curta com o conjunto de desenvolvimento."""

import argparse

from langfuse import get_client

from farol.lab import analyze_claim, run_experiment
from farol.learning import approval_metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, choices=range(1, 11), default=3)
    args = parser.parse_args()
    for variant, enabled in (("baseline", False), ("calculator", True)):
        result = run_experiment(
            name="farol-auto-desk",
            run_name=variant,
            limit=args.limit,
            assess=lambda claim, tools=enabled: analyze_claim(
                claim, use_tools=tools, payout_only=tools
            ),
        )
        print(result.format())
        print("Experimento no Langfuse:", result.experiment_id)
        for item in result.item_results:
            if item.trace_id:
                print("Trace:", get_client().get_trace_url(trace_id=item.trace_id))
        print("Métricas de decisão:", approval_metrics(result))


if __name__ == "__main__":
    main()
