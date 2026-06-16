from __future__ import annotations

from datetime import date
from typing import Iterable

import pandas as pd


def _normalized_probabilities(home_odds: float | None, draw_odds: float | None, away_odds: float | None) -> tuple[float, float, float]:
    odds = [home_odds, draw_odds, away_odds]
    if any(value is None or value <= 0 for value in odds):
        return 1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0

    inverse = [1.0 / home_odds, 1.0 / draw_odds, 1.0 / away_odds]
    total = sum(inverse)
    return tuple(value / total for value in inverse)


def build_features_for_single_match(
    *,
    home_team: str,
    away_team: str,
    league: str,
    season: str,
    date_value: date,
    home_odds: float | None = None,
    draw_odds: float | None = None,
    away_odds: float | None = None,
    historical_matches: pd.DataFrame | None = None,
    historical_odds: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Build a single-row feature frame for an upcoming match.

    The optional historical inputs are reserved for future lookup-based
    enrichment. For now, the function returns a model-compatible baseline
    row that matches the training schema.
    """
    p_home, p_draw, p_away = _normalized_probabilities(home_odds, draw_odds, away_odds)

    return pd.DataFrame(
        [
            {
                "match_id": 0,
                "date": pd.Timestamp(date_value).isoformat(),
                "league": league,
                "season": season,
                "home_team": home_team,
                "away_team": away_team,
                "home_goals": 0,
                "away_goals": 0,
                "p_home": p_home,
                "p_draw": p_draw,
                "p_away": p_away,
                "elo_home_pre": 1500.0,
                "elo_away_pre": 1500.0,
                "elo_home_post": 1500.0,
                "elo_away_post": 1500.0,
                "home_form_goals_for": 0.0,
                "home_form_goals_against": 0.0,
                "home_form_points_per_match": 0.0,
                "home_form_wins": 0.0,
                "home_form_draws": 0.0,
                "home_form_losses": 0.0,
                "away_form_goals_for": 0.0,
                "away_form_goals_against": 0.0,
                "away_form_points_per_match": 0.0,
                "away_form_wins": 0.0,
                "away_form_draws": 0.0,
                "away_form_losses": 0.0,
            }
        ]
    )
