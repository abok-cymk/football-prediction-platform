from __future__ import annotations

from typing import Any
import pandas as pd


def read_matches_csv(path: str) -> pd.DataFrame:
    """Read matches CSV into a DataFrame with parsed dates and sensible dtypes."""
    df = pd.read_csv(path, parse_dates=["date"])

    # Ensure expected columns exist; don't raise here — let validation handle strictness
    expected = [
        "match_id",
        "date",
        "league",
        "season",
        "home_team",
        "away_team",
        "home_goals",
        "away_goals",
        "result",
    ]

    # Cast columns when present
    if "match_id" in df.columns:
        df["match_id"] = df["match_id"].astype(int)
    for col in ["home_goals", "away_goals"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    return df


def read_odds_csv(path: str) -> pd.DataFrame:
    """Read odds CSV into a DataFrame with numeric odds."""
    df = pd.read_csv(path)

    if "match_id" in df.columns:
        df["match_id"] = df["match_id"].astype(int)

    for col in ["home_odds", "draw_odds", "away_odds"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df
