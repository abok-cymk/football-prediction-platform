from __future__ import annotations

from pydantic import BaseModel
from datetime import date
from typing import Literal


class MatchRecord(BaseModel):
    match_id: int
    date: date
    league: str
    season: str
    home_team: str
    away_team: str
    home_goals: int
    away_goals: int
    result: Literal["H", "D", "A"]


class OddsRecord(BaseModel):
    match_id: int
    bookmaker: str
    home_odds: float
    draw_odds: float
    away_odds: float
