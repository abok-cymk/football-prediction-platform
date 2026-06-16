import pandas as pd
import pytest

from core.data.validation import validate_matches, validate_odds


def test_validate_matches_filters_invalid_result():
    df = pd.DataFrame(
        [
            {
                "match_id": 1,
                "date": "2020-01-01",
                "league": "EPL",
                "season": "2019-20",
                "home_team": "A",
                "away_team": "B",
                "home_goals": 1,
                "away_goals": 0,
                "result": "H",
            },
            {
                "match_id": 2,
                "date": "2020-01-02",
                "league": "EPL",
                "season": "2019-20",
                "home_team": "C",
                "away_team": "D",
                "home_goals": 0,
                "away_goals": 0,
                "result": "X",  # invalid
            },
        ]
    )

    cleaned = validate_matches(df)
    assert cleaned.shape[0] == 1
    assert cleaned.iloc[0]["result"] == "H"


def test_validate_matches_missing_columns_raises():
    df = pd.DataFrame({"a": [1, 2]})
    with pytest.raises(ValueError):
        validate_matches(df)


def test_validate_odds_drops_nonpositive():
    df = pd.DataFrame(
        [
            {"match_id": 1, "bookmaker": "b", "home_odds": 1.5, "draw_odds": 3.0, "away_odds": 4.0},
            {"match_id": 2, "bookmaker": "b", "home_odds": -1.0, "draw_odds": 2.5, "away_odds": 3.0},
        ]
    )

    cleaned = validate_odds(df)
    assert cleaned.shape[0] == 1
    assert cleaned.iloc[0]["match_id"] == 1


def test_validate_odds_missing_columns_raises():
    df = pd.DataFrame({"x": [1]})
    with pytest.raises(ValueError):
        validate_odds(df)
