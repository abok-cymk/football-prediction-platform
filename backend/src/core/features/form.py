from __future__ import annotations

from collections import defaultdict, deque

import pandas as pd


def _team_form_summary(history: deque[dict[str, int]]) -> dict[str, float]:
    if not history:
        return {
            "goals_for": 0.0,
            "goals_against": 0.0,
            "points_per_match": 0.0,
            "wins": 0.0,
            "draws": 0.0,
            "losses": 0.0,
        }

    total_matches = len(history)
    goals_for = sum(item["goals_for"] for item in history)
    goals_against = sum(item["goals_against"] for item in history)
    points = sum(item["points"] for item in history)
    wins = sum(item["win"] for item in history)
    draws = sum(item["draw"] for item in history)
    losses = sum(item["loss"] for item in history)
    return {
        "goals_for": goals_for / total_matches,
        "goals_against": goals_against / total_matches,
        "points_per_match": points / total_matches,
        "wins": float(wins),
        "draws": float(draws),
        "losses": float(losses),
    }


def add_form_features(matches: pd.DataFrame, window: int = 5) -> pd.DataFrame:
    """Add rolling form features per team using only matches played before the current one."""
    required_columns = ["match_id", "date", "home_team", "away_team", "home_goals", "away_goals"]
    missing = [column for column in required_columns if column not in matches.columns]
    if missing:
        raise ValueError(f"Missing required columns for form computation: {missing}")

    ordered = matches.sort_values(["date", "match_id"]).reset_index(drop=True)
    histories: dict[str, deque[dict[str, int]]] = defaultdict(lambda: deque(maxlen=window))
    rows: list[dict[str, object]] = []

    for _, row in ordered.iterrows():
        home_team = row["home_team"]
        away_team = row["away_team"]
        home_history = histories[home_team]
        away_history = histories[away_team]

        home_summary = _team_form_summary(home_history)
        away_summary = _team_form_summary(away_history)

        rows.append(
            {
                "match_id": row["match_id"],
                "home_form_goals_for": home_summary["goals_for"],
                "home_form_goals_against": home_summary["goals_against"],
                "home_form_points_per_match": home_summary["points_per_match"],
                "home_form_wins": home_summary["wins"],
                "home_form_draws": home_summary["draws"],
                "home_form_losses": home_summary["losses"],
                "away_form_goals_for": away_summary["goals_for"],
                "away_form_goals_against": away_summary["goals_against"],
                "away_form_points_per_match": away_summary["points_per_match"],
                "away_form_wins": away_summary["wins"],
                "away_form_draws": away_summary["draws"],
                "away_form_losses": away_summary["losses"],
            }
        )

        home_goals = int(row["home_goals"])
        away_goals = int(row["away_goals"])
        if home_goals > away_goals:
            home_points, away_points = 3, 0
            home_win, home_draw, home_loss = 1, 0, 0
            away_win, away_draw, away_loss = 0, 0, 1
        elif home_goals < away_goals:
            home_points, away_points = 0, 3
            home_win, home_draw, home_loss = 0, 0, 1
            away_win, away_draw, away_loss = 1, 0, 0
        else:
            home_points = away_points = 1
            home_win = away_win = 0
            home_draw = away_draw = 1
            home_loss = away_loss = 0

        histories[home_team].append(
            {
                "goals_for": home_goals,
                "goals_against": away_goals,
                "points": home_points,
                "win": home_win,
                "draw": home_draw,
                "loss": home_loss,
            }
        )
        histories[away_team].append(
            {
                "goals_for": away_goals,
                "goals_against": home_goals,
                "points": away_points,
                "win": away_win,
                "draw": away_draw,
                "loss": away_loss,
            }
        )

    return pd.DataFrame(rows)
