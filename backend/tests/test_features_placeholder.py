import pandas as pd
import pytest

from core.features import build_feature_table


def test_build_feature_table_creates_joined_features():
    matches = pd.DataFrame(
        [
            {"match_id": 1, "date": "2020-01-01", "league": "WC", "season": "2020", "home_team": "A", "away_team": "B", "home_goals": 2, "away_goals": 0, "result": "H"},
            {"match_id": 2, "date": "2020-01-02", "league": "WC", "season": "2020", "home_team": "B", "away_team": "A", "home_goals": 1, "away_goals": 1, "result": "D"},
        ]
    )
    odds = pd.DataFrame(
        [
            {"match_id": 1, "bookmaker": "x", "home_odds": 2.0, "draw_odds": 3.0, "away_odds": 4.0},
            {"match_id": 2, "bookmaker": "x", "home_odds": 2.2, "draw_odds": 3.1, "away_odds": 3.6},
        ]
    )

    table = build_feature_table(matches, odds)
    assert {"p_home", "p_draw", "p_away", "elo_home_pre", "home_form_points_per_match"}.issubset(table.columns)
    assert table.shape[0] == 2
    assert list(table["match_id"]) == [1, 2]
