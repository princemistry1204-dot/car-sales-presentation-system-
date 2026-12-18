"""
Trains the used-car resale price model.

Evaluates RandomForestRegressor and GradientBoostingRegressor on a holdout
split and persists the better performer together with its preprocessing
pipeline and honest validation metrics.

Run:  python price_trainer.py
"""

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from pathlib import Path

from machine_learning.preprocessing import price_data_prep as prep

MODELS_DIR = Path(__file__).resolve().parents[1] / "models"
MODEL_FILE = MODELS_DIR / "price_model.joblib"
PIPELINE_FILE = MODELS_DIR / "price_pipeline.joblib"
METRICS_FILE = MODELS_DIR / "price_metrics.joblib"


def train_price_model():
    X, y, meta = prep.build_dataset()
    if X is None or len(X) < 50:
        raise RuntimeError("Insufficient data to train the price model.")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    preprocessor = prep.get_preprocessing_pipeline()
    X_train_t = preprocessor.fit_transform(X_train)
    X_test_t = preprocessor.transform(X_test)

    candidates = {
        "RandomForestRegressor": RandomForestRegressor(
            n_estimators=200, max_depth=18, min_samples_leaf=2, random_state=42, n_jobs=-1
        ),
        "GradientBoostingRegressor": GradientBoostingRegressor(
            n_estimators=250, learning_rate=0.06, max_depth=5, random_state=42
        ),
    }

    results = {}
    best_name, best_model, best_score = None, None, -np.inf
    for name, model in candidates.items():
        model.fit(X_train_t, y_train)
        preds = model.predict(X_test_t)
        r2 = r2_score(y_test, preds)
        mae = mean_absolute_error(y_test, preds)
        rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
        results[name] = {"r2": float(r2), "mae": float(mae), "rmse": rmse}
        print(f"{name}: R2={r2:.4f} MAE={mae:,.0f} RMSE={rmse:,.0f}")
        if r2 > best_score:
            best_name, best_model, best_score = name, model, r2

    # Refit the winner on the full dataset for the shipped model.
    best_model.fit(preprocessor.fit_transform(X), y)

    joblib.dump(best_model, MODEL_FILE)
    joblib.dump(preprocessor, PIPELINE_FILE)

    metrics = {
        "model_name": best_name,
        "r2": results[best_name]["r2"],
        "mae": results[best_name]["mae"],
        "rmse": results[best_name]["rmse"],
        "all_models": results,
        "training_samples": int(len(X)),
        "data_note": meta.get("data_note", ""),
        "real_listings": meta.get("real_listings", 0),
    }
    joblib.dump(metrics, METRICS_FILE)
    print(f"Selected {best_name} (R2={best_score:.4f}) -> {MODEL_FILE}")
    return metrics


if __name__ == "__main__":
    train_price_model()
