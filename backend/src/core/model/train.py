from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import log_loss
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from core.model import METADATA_FILENAME, MODEL_FILENAME
from core.model.metrics import brier_score


TARGET_MAP = {"H": 0, "D": 1, "A": 2}


def _build_preprocessor(features: pd.DataFrame, excluded_columns: set[str]) -> ColumnTransformer:
    feature_frame = features.drop(columns=[column for column in excluded_columns if column in features.columns])
    numeric_columns = feature_frame.select_dtypes(include=[np.number, "bool"]).columns.tolist()
    categorical_columns = [
        column
        for column in feature_frame.columns
        if column not in numeric_columns and column not in excluded_columns
    ]

    numeric_transformer = Pipeline(steps=[("imputer", SimpleImputer(strategy="median"))])
    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_columns),
            ("cat", categorical_transformer, categorical_columns),
        ],
        remainder="drop",
    )


def _time_based_split(features: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    ordered = features.sort_values(["date", "match_id"]).reset_index(drop=True)
    split_index = max(1, int(len(ordered) * 0.8))
    split_index = min(split_index, len(ordered) - 1)
    return ordered.iloc[:split_index].copy(), ordered.iloc[split_index:].copy()


def train_xgboost_classifier(features: pd.DataFrame, model_dir: str | Path = "models") -> xgb.XGBClassifier:
    """Train and persist a multiclass XGBoost classifier from feature rows."""
    required_columns = {"match_id", "date", "result"}
    missing = [column for column in required_columns if column not in features.columns]
    if missing:
        raise ValueError(f"Missing required columns for training: {missing}")

    train_frame, validation_frame = _time_based_split(features)
    y_train = train_frame["result"].map(TARGET_MAP)
    y_validation = validation_frame["result"].map(TARGET_MAP)

    feature_columns_to_exclude = {"match_id", "date", "result"}
    preprocessor = _build_preprocessor(train_frame, feature_columns_to_exclude)
    classifier = xgb.XGBClassifier(
        objective="multi:softprob",
        num_class=3,
        eval_metric="mlogloss",
        n_estimators=50,
        max_depth=3,
        learning_rate=0.15,
        subsample=0.9,
        colsample_bytree=0.9,
        tree_method="hist",
        random_state=42,
    )

    pipeline = Pipeline(steps=[("preprocessor", preprocessor), ("classifier", classifier)])
    pipeline.fit(train_frame.drop(columns=["result"]), y_train)

    validation_probabilities = pipeline.predict_proba(validation_frame.drop(columns=["result"]))
    validation_predictions = pipeline.predict(validation_frame.drop(columns=["result"]))

    _ = brier_score(y_validation.to_numpy(), validation_probabilities)
    _ = log_loss(y_validation.to_numpy(), validation_probabilities, labels=[0, 1, 2])
    _ = float((validation_predictions == y_validation.to_numpy()).mean())

    model_dir_path = Path(model_dir)
    model_dir_path.mkdir(parents=True, exist_ok=True)
    model_path = model_dir_path / MODEL_FILENAME
    metadata_path = model_dir_path / METADATA_FILENAME
    joblib.dump(pipeline, model_path)
    metadata_path.write_text(
        json.dumps(
            {
                "model_version": datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S"),
                "train_rows": int(len(train_frame)),
                "validation_rows": int(len(validation_frame)),
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    return pipeline
