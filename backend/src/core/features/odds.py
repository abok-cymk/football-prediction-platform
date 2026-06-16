from __future__ import annotations

import pandas as pd


def add_implied_probabilities(odds: pd.DataFrame) -> pd.DataFrame:
    """Add normalized implied probabilities and drop invalid odds rows."""
    required_columns = ["match_id", "home_odds", "draw_odds", "away_odds"]
    missing = [column for column in required_columns if column not in odds.columns]
    if missing:
        raise ValueError(f"Missing required columns for odds computation: {missing}")

    cleaned = odds.copy()
    for column in ["home_odds", "draw_odds", "away_odds"]:
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    cleaned = cleaned[
        cleaned[["home_odds", "draw_odds", "away_odds"]].gt(0).all(axis=1)
    ].copy()

    inverse = pd.DataFrame(
        {
            "p_home_raw": 1.0 / cleaned["home_odds"],
            "p_draw_raw": 1.0 / cleaned["draw_odds"],
            "p_away_raw": 1.0 / cleaned["away_odds"],
        }
    )
    total = inverse.sum(axis=1)
    cleaned["p_home"] = inverse["p_home_raw"] / total
    cleaned["p_draw"] = inverse["p_draw_raw"] / total
    cleaned["p_away"] = inverse["p_away_raw"] / total
    return cleaned.drop(columns=[])
