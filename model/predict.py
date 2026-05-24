from __future__ import annotations

import os
from pathlib import Path

import joblib
import pandas as pd

os.environ.setdefault("MPLCONFIGDIR", str(Path(".matplotlib").resolve()))

import shap

from utils.features import FEATURES, encode_patient

MODEL_DIR = Path("model/artifacts")
TARGETS = ["PASS", "MCID", "residual_pain", "satisfaction"]


def artifacts_available() -> bool:
    return all((MODEL_DIR / f"{target}.joblib").exists() for target in TARGETS)


def predict_patient(patient: dict) -> tuple[dict, list[tuple[str, float]], pd.DataFrame]:
    encoded = encode_patient(patient)
    x = pd.DataFrame([[encoded[feature] for feature in FEATURES]], columns=FEATURES)
    predictions = {}
    shap_values_for_pass = None

    for target in TARGETS:
        model = joblib.load(MODEL_DIR / f"{target}.joblib")
        predictions[target] = float(model.predict_proba(x)[0, 1])
        if target == "PASS":
            explainer = shap.TreeExplainer(model)
            values = explainer.shap_values(x)
            shap_values_for_pass = values[0] if hasattr(values, "__len__") else values

    top_features = sorted(
        zip(FEATURES, [float(v) for v in shap_values_for_pass]),
        key=lambda item: abs(item[1]),
        reverse=True,
    )
    return predictions, top_features, x
