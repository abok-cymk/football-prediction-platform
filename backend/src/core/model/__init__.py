from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib


MODEL_FILENAME = "latest_model.joblib"
METADATA_FILENAME = "metadata.json"


def get_model_version(model_dir: str | Path = "models") -> str:
    metadata_path = Path(model_dir) / METADATA_FILENAME
    if metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        version = metadata.get("model_version", "")
        if version:
            return str(version)
    return "0.0.0"


def load_trained_model(model_dir: str | Path = "models") -> Any:
    model_path = Path(model_dir) / MODEL_FILENAME
    if not model_path.exists():
        raise FileNotFoundError(f"No trained model found at {model_path}")
    return joblib.load(model_path)
