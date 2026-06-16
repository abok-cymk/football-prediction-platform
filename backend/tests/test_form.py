import pandas as pd

from core.features.form import add_form_features


def test_add_form_features_shifts_past_only():
    matches = pd.DataFrame(
        [
            {"match_id": 1, "date": "2020-01-01", "home_team": "A", "away_team": "B", "home_goals": 2, "away_goals": 0},
            {"match_id": 2, "date": "2020-01-02", "home_team": "A", "away_team": "C", "home_goals": 1, "away_goals": 1},
            {"match_id": 3, "date": "2020-01-03", "home_team": "B", "away_team": "A", "home_goals": 0, "away_goals": 3},
        ]
    )

    features = add_form_features(matches, window=5)
    first = features.loc[features["match_id"] == 1].iloc[0]
    second = features.loc[features["match_id"] == 2].iloc[0]
    third = features.loc[features["match_id"] == 3].iloc[0]

    assert first["home_form_points_per_match"] == 0.0
    assert second["home_form_points_per_match"] == 3.0
    assert third["away_form_points_per_match"] > 0.0
