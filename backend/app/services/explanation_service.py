from collections.abc import Iterable


def build_position_explanation(row: dict, action: str) -> str:
    momentum = row.get("price_momentum_score", 0.0)
    quality = row.get("quality_score", 0.0)
    trend = row.get("trend_score", 0.0)
    risk = row.get("risk_score", 0.0)
    strongest = max(
        [
            ("momentum", momentum),
            ("quality", quality),
            ("trend", trend),
        ],
        key=lambda item: item[1],
    )[0]
    explanation = (
        f"{row['ticker']} {action.lower()}ed the model because it ranked near the top of the eligible universe. "
        f"Its strongest contributor was {strongest}."
    )
    if row.get("free_cash_flow_positive") is True:
        explanation += " Free cash flow was positive."
    if row.get("price_above_sma_200") is True:
        explanation += " Price remained above the 200-day moving average."
    if risk < 0:
        explanation += " Risk score reduced its rank slightly because realized volatility was above the universe median."
    return explanation


def summarize_rebalance(rows: Iterable[dict]) -> list[dict]:
    return [
        {
            "ticker": row["ticker"],
            "action": row["action"],
            "explanation": build_position_explanation(row, row["action"]),
        }
        for row in rows
    ]

