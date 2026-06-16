from __future__ import annotations

from collections import defaultdict

import pandas as pd


def _expected_score(home_rating: float, away_rating: float) -> float:
    return 1.0 / (1.0 + 10.0 ** ((away_rating - home_rating) / 400.0))


def _actual_score(home_goals: int, away_goals: int) -> float:
    if home_goals > away_goals:
        return 1.0
    if home_goals < away_goals:
        return 0.0
    return 0.5


def compute_elo_ratings(matches: pd.DataFrame, k_factor: float = 20.0, base_rating: float = 1500.0) -> pd.DataFrame:
    """Compute pre/post match Elo ratings using only prior results."""
    required_columns = ["match_id", "date", "home_team", "away_team", "home_goals", "away_goals"]
    missing = [column for column in required_columns if column not in matches.columns]
    if missing:
        raise ValueError(f"Missing required columns for Elo computation: {missing}")

    ordered = matches.sort_values(["date", "match_id"]).reset_index(drop=True)
    ratings = defaultdict(lambda: base_rating)
    rows: list[dict[str, object]] = []

    for _, row in ordered.iterrows():
        home_team = row["home_team"]
        away_team = row["away_team"]
        home_pre = float(ratings[home_team])
        away_pre = float(ratings[away_team])
        expected_home = _expected_score(home_pre, away_pre)
        actual_home = _actual_score(int(row["home_goals"]), int(row["away_goals"]))
        update = k_factor * (actual_home - expected_home)
        home_post = home_pre + update
        away_post = away_pre - update

        rows.append(
            {
                "match_id": row["match_id"],
                "home_team": home_team,
                "away_team": away_team,
                "elo_home_pre": home_pre,
                "elo_away_pre": away_pre,
                "elo_home_post": home_post,
                "elo_away_post": away_post,
            }
        )

        ratings[home_team] = home_post
        ratings[away_team] = away_post

    return pd.DataFrame(rows)
