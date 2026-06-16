from __future__ import annotations

from typing import Sequence
import pandas as pd


def _ensure_columns(df: pd.DataFrame, required: Sequence[str]) -> None:
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def validate_matches(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and clean matches DataFrame.

    - Ensures required columns exist (raises ValueError otherwise).
    - Casts `match_id` and goal columns to integers.
    - Filters rows with invalid `result` values.
    - Sorts by date and match_id.
    """
    required = [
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
    _ensure_columns(df, required)

    df = df.copy()
    df["match_id"] = df["match_id"].astype(int)
    df["home_goals"] = pd.to_numeric(df["home_goals"], errors="coerce").fillna(0).astype(int)
    df["away_goals"] = pd.to_numeric(df["away_goals"], errors="coerce").fillna(0).astype(int)

    # keep only expected results
    df = df[df["result"].isin(["H", "D", "A"])].copy()

    # ensure date is datetime
    if not pd.api.types.is_datetime64_any_dtype(df["date"]):
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    df = df.sort_values(["date", "match_id"]).reset_index(drop=True)
    return df


def validate_odds(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and clean odds DataFrame.

    - Ensures required columns exist (raises ValueError otherwise).
    - Casts odds to numeric and drops rows with non‑positive odds.
    """
    required = ["match_id", "bookmaker", "home_odds", "draw_odds", "away_odds"]
    _ensure_columns(df, required)

    df = df.copy()
    df["match_id"] = df["match_id"].astype(int)
    for col in ["home_odds", "draw_odds", "away_odds"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # drop rows with any non-positive or missing odds
    mask = df[["home_odds", "draw_odds", "away_odds"]].gt(0).all(axis=1)
    df = df[mask].reset_index(drop=True)
    return df
