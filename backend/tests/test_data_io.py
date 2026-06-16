import io

import pandas as pd

from core.data.io import read_matches_csv, read_odds_csv


def test_read_matches_csv():
    csv = io.StringIO(
        """
match_id,date,league,season,home_team,away_team,home_goals,away_goals,result
1,2020-01-01,EPL,2019-20,Team A,Team B,2,1,H
2,2020-01-02,EPL,2019-20,Team C,Team D,0,0,D
"""
    )

    df = read_matches_csv(csv)
    assert "match_id" in df.columns
    assert df.shape[0] == 2
    assert pd.api.types.is_datetime64_any_dtype(df["date"]) or df["date"].dtype == object


def test_read_odds_csv():
    csv = io.StringIO(
        """
match_id,bookmaker,home_odds,draw_odds,away_odds
1,Bookie,1.8,3.5,4.0
2,Bookie,2.0,3.2,3.6
"""
    )

    df = read_odds_csv(csv)
    assert "match_id" in df.columns
    assert df.shape[0] == 2
    assert df["home_odds"].dtype.kind in ("f", "i")
