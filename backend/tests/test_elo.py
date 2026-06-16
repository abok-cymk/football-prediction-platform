import pandas as pd

from core.features.elo import compute_elo_ratings


def test_compute_elo_ratings_uses_past_results_only():
    matches = pd.DataFrame(
        [
            {"match_id": 1, "date": "2020-01-01", "home_team": "A", "away_team": "B", "home_goals": 2, "away_goals": 0},
            {"match_id": 2, "date": "2020-01-02", "home_team": "A", "away_team": "C", "home_goals": 0, "away_goals": 1},
        ]
    )

    result = compute_elo_ratings(matches)
    first = result.loc[result["match_id"] == 1].iloc[0]
    second = result.loc[result["match_id"] == 2].iloc[0]

    assert first["elo_home_pre"] == 1500.0
    assert first["elo_away_pre"] == 1500.0
    assert second["elo_home_pre"] != 1500.0
    assert second["elo_home_pre"] == first["elo_home_post"]
