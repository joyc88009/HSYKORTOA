from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

from utils.features import FEATURES

MODEL_DIR = Path("model/artifacts")
DATA_PATH = Path("data/dummy_knee_oa_cohort.csv")
TARGETS = ["PASS", "MCID", "residual_pain", "satisfaction"]


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-x))


def generate_dummy_data(n: int = 1200, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    df = pd.DataFrame(
        {
            "age": rng.normal(66, 9, n).clip(40, 90).round(),
            "sex": rng.integers(0, 2, n),
            "bmi": rng.normal(29, 5, n).clip(18, 48).round(1),
            "smoking": rng.choice([0, 1, 2], n, p=[0.72, 0.18, 0.10]),
            "diabetes": rng.binomial(1, 0.16, n),
            "prior_meniscus_surgery": rng.binomial(1, 0.28, n),
            "prior_acl_surgery": rng.binomial(1, 0.08, n),
            "prior_physiotherapy": rng.binomial(1, 0.70, n),
            "prior_injections": rng.binomial(1, 0.44, n),
            "symptom_duration_months": rng.gamma(3, 10, n).clip(3, 120).round(),
            "arom_flexion": rng.normal(112, 16, n).clip(60, 140).round(),
            "arom_extension_deficit": rng.gamma(1.6, 3, n).clip(0, 25).round(),
            "effusion": rng.choice([0, 1, 2, 3], n, p=[0.42, 0.36, 0.17, 0.05]),
            "instability": rng.choice([0, 1, 2], n, p=[0.72, 0.22, 0.06]),
            "varus_valgus": rng.binomial(1, 0.48, n),
            "mechanical_symptoms": rng.choice([0, 1, 2], n, p=[0.50, 0.42, 0.08]),
            "walking_distance_m": rng.gamma(3.5, 180, n).clip(50, 2500).round(),
            "night_pain": rng.binomial(1, 0.46, n),
            "koos_pain": rng.normal(48, 18, n).clip(0, 100).round(),
            "koos_symptoms": rng.normal(52, 17, n).clip(0, 100).round(),
            "koos_adl": rng.normal(50, 19, n).clip(0, 100).round(),
            "koos_sport": rng.normal(28, 20, n).clip(0, 100).round(),
            "koos_qol": rng.normal(34, 19, n).clip(0, 100).round(),
            "oks": rng.normal(27, 9, n).clip(0, 48).round(),
            "nrs_pain": rng.normal(6.0, 2.0, n).clip(0, 10).round(),
            "kl_grade": rng.choice([0, 1, 2, 3, 4], n, p=[0.02, 0.08, 0.24, 0.38, 0.28]),
            "bone_on_bone": rng.binomial(1, 0.34, n),
            "pf_oa": rng.binomial(1, 0.38, n),
            "alignment": rng.binomial(1, 0.50, n),
            "mri_degenerative_meniscus": rng.binomial(1, 0.52, n),
            "cartilage_grade": rng.choice([0, 1, 2, 3, 4], n, p=[0.02, 0.09, 0.22, 0.35, 0.32]),
        }
    )

    severity = (
        0.65 * df["kl_grade"]
        + 0.9 * df["bone_on_bone"]
        + 0.45 * df["cartilage_grade"]
        + 0.18 * df["nrs_pain"]
        - 0.025 * df["koos_qol"]
        - 0.018 * df["oks"]
        + 0.3 * df["night_pain"]
    )
    risk = (
        0.035 * (df["bmi"] - 30)
        + 0.45 * df["diabetes"]
        + 0.30 * (df["smoking"] == 2)
        + 0.25 * df["instability"]
        + 0.018 * df["arom_extension_deficit"]
    )
    signal = severity - risk + rng.normal(0, 0.7, n)
    df["PASS"] = rng.binomial(1, sigmoid(signal - 2.2))
    df["MCID"] = rng.binomial(1, sigmoid(signal - 1.6))
    df["residual_pain"] = rng.binomial(1, sigmoid(risk + 1.5 - 0.38 * df["kl_grade"] + rng.normal(0, 0.5, n)))
    df["satisfaction"] = rng.binomial(1, sigmoid(signal - 2.0 - 0.45 * df["residual_pain"]))
    return df


def train() -> dict:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df = generate_dummy_data()
    df.to_csv(DATA_PATH, index=False)

    metrics = {}
    for target in TARGETS:
        x_train, x_test, y_train, y_test = train_test_split(
            df[FEATURES], df[target], test_size=0.25, random_state=42, stratify=df[target]
        )
        model = XGBClassifier(
            n_estimators=120,
            max_depth=3,
            learning_rate=0.05,
            subsample=0.9,
            colsample_bytree=0.9,
            eval_metric="logloss",
            random_state=42,
        )
        model.fit(x_train, y_train)
        proba = model.predict_proba(x_test)[:, 1]
        metrics[target] = float(roc_auc_score(y_test, proba))
        joblib.dump(model, MODEL_DIR / f"{target}.joblib")

    joblib.dump({"features": FEATURES, "targets": TARGETS, "metrics": metrics}, MODEL_DIR / "metadata.joblib")
    return metrics


if __name__ == "__main__":
    result = train()
    print("Trained models:")
    for target, auc in result.items():
        print(f"  {target}: AUROC {auc:.3f}")
