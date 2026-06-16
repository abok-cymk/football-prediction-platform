from __future__ import annotations

from datetime import date

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from core.features.single import build_features_for_single_match
from core.model import get_model_version, load_trained_model


class MatchPredictionRequest(BaseModel):
    home_team: str
    away_team: str
    league: str
    season: str
    date: date
    home_odds: float | None = Field(default=None, gt=0)
    draw_odds: float | None = Field(default=None, gt=0)
    away_odds: float | None = Field(default=None, gt=0)


class MatchPredictionResponse(BaseModel):
    home_win_prob: float
    draw_prob: float
    away_win_prob: float
    model_version: str


router = APIRouter(tags=["predictions"])


@router.post("/predict", response_model=MatchPredictionResponse)
def predict_match(request: MatchPredictionRequest) -> MatchPredictionResponse:
    try:
        model = load_trained_model()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    features = build_features_for_single_match(
        home_team=request.home_team,
        away_team=request.away_team,
        league=request.league,
        season=request.season,
        date_value=request.date,
        home_odds=request.home_odds,
        draw_odds=request.draw_odds,
        away_odds=request.away_odds,
    )

    probabilities = model.predict_proba(features)
    probability_row = probabilities[0]
    class_to_probability = {int(class_label): float(probability) for class_label, probability in zip(model.classes_, probability_row)}

    return MatchPredictionResponse(
        home_win_prob=class_to_probability.get(0, 0.0),
        draw_prob=class_to_probability.get(1, 0.0),
        away_win_prob=class_to_probability.get(2, 0.0),
        model_version=get_model_version(),
    )
