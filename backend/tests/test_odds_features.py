import pandas as pd

from core.features.odds import add_implied_probabilities


def test_add_implied_probabilities_sums_to_one():
    odds = pd.DataFrame(
        [
            {"match_id": 1, "home_odds": 2.0, "draw_odds": 3.0, "away_odds": 4.0},
            {"match_id": 2, "home_odds": -1.0, "draw_odds": 3.0, "away_odds": 4.0},
        ]
    )

    result = add_implied_probabilities(odds)
    assert result.shape[0] == 1
    row = result.iloc[0]
    total = row["p_home"] + row["p_draw"] + row["p_away"]
    assert abs(total - 1.0) < 1e-9
