import pandas as pd

from core.features import build_feature_table
from core.model import load_trained_model
from core.model.train import train_xgboost_classifier


def test_load_trained_model_after_training(tmp_path):
    matches = pd.DataFrame(
        [
            {"match_id": 1, "date": "2020-01-01", "league": "WC", "season": "2020", "home_team": "A", "away_team": "B", "home_goals": 2, "away_goals": 0, "result": "H"},
            {"match_id": 2, "date": "2020-01-02", "league": "WC", "season": "2020", "home_team": "C", "away_team": "D", "home_goals": 1, "away_goals": 1, "result": "D"},
            {"match_id": 3, "date": "2020-01-03", "league": "WC", "season": "2020", "home_team": "B", "away_team": "A", "home_goals": 0, "away_goals": 3, "result": "A"},
            {"match_id": 4, "date": "2020-01-04", "league": "WC", "season": "2020", "home_team": "A", "away_team": "C", "home_goals": 1, "away_goals": 0, "result": "H"},
            {"match_id": 5, "date": "2020-01-05", "league": "WC", "season": "2020", "home_team": "D", "away_team": "B", "home_goals": 0, "away_goals": 2, "result": "A"},
            {"match_id": 6, "date": "2020-01-06", "league": "WC", "season": "2020", "home_team": "C", "away_team": "A", "home_goals": 2, "away_goals": 2, "result": "D"},
            {"match_id": 7, "date": "2020-01-07", "league": "WC", "season": "2020", "home_team": "B", "away_team": "D", "home_goals": 1, "away_goals": 0, "result": "H"},
            {"match_id": 8, "date": "2020-01-08", "league": "WC", "season": "2020", "home_team": "D", "away_team": "A", "home_goals": 1, "away_goals": 4, "result": "A"},
            {"match_id": 9, "date": "2020-01-09", "league": "WC", "season": "2020", "home_team": "A", "away_team": "B", "home_goals": 0, "away_goals": 1, "result": "A"},
        ]
    )
    odds = pd.DataFrame(
        [
            {"match_id": i, "bookmaker": "x", "home_odds": 2.0 + (i % 3) * 0.1, "draw_odds": 3.0, "away_odds": 4.0}
            for i in range(1, 10)
        ]
    )

    features = build_feature_table(matches, odds)
    train_xgboost_classifier(features, model_dir=tmp_path)

    loaded_model = load_trained_model(tmp_path)
    probabilities = loaded_model.predict_proba(features.drop(columns=["result"]))
    assert probabilities.shape[1] == 3
