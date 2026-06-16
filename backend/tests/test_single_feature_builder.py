from datetime import date

from core.features.single import build_features_for_single_match


def test_build_features_for_single_match_returns_model_shape():
    features = build_features_for_single_match(
        home_team="A",
        away_team="B",
        league="WC",
        season="2020",
        date_value=date(2020, 2, 1),
        home_odds=2.0,
        draw_odds=3.0,
        away_odds=4.0,
    )

    assert features.shape == (1, 27)
    assert features.iloc[0]["home_team"] == "A"
    assert abs((features.iloc[0]["p_home"] + features.iloc[0]["p_draw"] + features.iloc[0]["p_away"]) - 1.0) < 1e-9
