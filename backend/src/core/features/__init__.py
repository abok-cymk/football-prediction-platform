from __future__ import annotations

import pandas as pd

from core.data.validation import validate_matches, validate_odds
from core.features.elo import compute_elo_ratings
from core.features.form import add_form_features
from core.features.odds import add_implied_probabilities


def build_feature_table(matches: pd.DataFrame, odds: pd.DataFrame) -> pd.DataFrame:
    """Build a training feature table from validated matches and odds data."""
    validated_matches = validate_matches(matches)
    validated_odds = validate_odds(odds)

    odds_features = add_implied_probabilities(validated_odds)
    odds_aggregated = (
        odds_features.groupby("match_id", as_index=False)[["p_home", "p_draw", "p_away"]]
        .mean()
        .sort_values("match_id")
    )

    elo_features = compute_elo_ratings(validated_matches)
    form_features = add_form_features(validated_matches)

    feature_table = validated_matches.merge(odds_aggregated, on="match_id", how="left")
    feature_table = feature_table.merge(
        elo_features[
            ["match_id", "elo_home_pre", "elo_away_pre", "elo_home_post", "elo_away_post"]
        ],
        on="match_id",
        how="left",
    )
    feature_table = feature_table.merge(form_features, on="match_id", how="left")
    return feature_table.sort_values(["date", "match_id"]).reset_index(drop=True)
