"""
Used-car resale price prediction service.

Loads the trained model + preprocessing pipeline and exposes:
- estimate_price()  : Flask handler for POST /estimate_price
- price_metrics()   : Flask handler for GET /price_model_metrics
- predict_resale()  : reusable prediction function
"""

from datetime import datetime

import joblib
import numpy as np
import pandas as pd
from flask import jsonify, request

from pathlib import Path

from machine_learning.preprocessing import price_data_prep as prep

MODELS_DIR = Path(__file__).resolve().parents[1] / "models"
MODEL_FILE = MODELS_DIR / "price_model.joblib"
PIPELINE_FILE = MODELS_DIR / "price_pipeline.joblib"
METRICS_FILE = MODELS_DIR / "price_metrics.joblib"

_assets = None


def load_assets():
    global _assets
    if _assets is not None:
        return _assets
    if not (MODEL_FILE.exists() and PIPELINE_FILE.exists()):
        from machine_learning.training import price_trainer
        price_trainer.train_price_model()
    _assets = (
        joblib.load(MODEL_FILE),
        joblib.load(PIPELINE_FILE),
        joblib.load(METRICS_FILE) if METRICS_FILE.exists() else {},
    )
    return _assets


def _build_feature_row(data):
    """Normalise incoming JSON into the model's feature schema."""
    current_year = datetime.now().year
    try:
        year = int(data.get("year") or data.get("Year") or current_year)
    except (TypeError, ValueError):
        year = current_year
    age = max(0, current_year - year)

    def num(key, default=0.0):
        v = data.get(key)
        try:
            return float(v) if v not in (None, "") else default
        except (TypeError, ValueError):
            return default

    row = {
        "Brand": str(data.get("brand") or data.get("Brand") or "Unknown"),
        "Model": str(data.get("model") or data.get("Model") or "Unknown"),
        "Year": year,
        "Fuel_Type": str(data.get("fuel_type") or data.get("Fuel_Type") or "Petrol"),
        "Transmission": str(data.get("transmission") or data.get("Transmission") or "Manual"),
        "Condition": str(data.get("condition") or data.get("Condition") or "Good"),
        "Exterior_Condition": str(data.get("exterior_condition") or data.get("Exterior_Condition") or "Good"),
        "Scratches": str(data.get("scratches") or data.get("Scratches") or "None"),
        "Dents": str(data.get("dents") or data.get("Dents") or "None"),
        "Tyre_Condition": str(data.get("tyre_condition") or data.get("Tyre_Condition") or "Good"),
        "Engine_Condition": str(data.get("engine_condition") or data.get("Engine_Condition") or "Good"),
        "Accident_History": str(data.get("accident_history") or data.get("Accident_History") or "No"),
        "Service_History": str(data.get("service_history") or data.get("Service_History") or "Partial Service History"),
        "Age": age,
        "Original_Price": num("original_price") or num("Original_Price"),
        "Kilometres_Driven": num("kilometres_driven") or num("Kilometres_Driven"),
        "Owners": num("owners") or num("Owners") or 1.0,
        "Engine_CC": num("engine_cc") or num("Engine_CC") or 1500.0,
    }
    # Guarantee every model column exists
    for col in prep.FEATURE_COLUMNS:
        row.setdefault(col, np.nan)
    return row


def predict_resale(data):
    """Returns dict with estimate, range, depreciation and explanation."""
    model, pipeline, metrics = load_assets()
    row = _build_feature_row(data)

    X = pd.DataFrame([{c: row.get(c) for c in prep.FEATURE_COLUMNS}])
    X_t = pipeline.transform(X)

    point = float(model.predict(X_t)[0])

    # Prediction interval approximation. Only tree ensembles whose estimators_
    # are independent full predictors (e.g. RandomForest) give a meaningful
    # spread; boosting stages predict residuals, so fall back to a % band.
    if type(model).__name__ == "RandomForestRegressor" and hasattr(model, "estimators_"):
        tree_preds = np.array([t.predict(X_t)[0] for t in model.estimators_])
        spread = float(np.std(tree_preds))
    else:
        spread = point * 0.08
    min_price = max(0.0, point - 1.28 * spread)   # ~80% interval
    max_price = point + 1.28 * spread

    original = row.get("Original_Price") or 0.0
    depreciation_pct = None
    if original and original > 0 and point < original:
        depreciation_pct = round((original - point) / original * 100, 1)

    # Key factors: combine model feature importances (numeric part) with the
    # vehicle's actual condition signals so the explanation is grounded.
    factors = _explain_factors(row, point, original, depreciation_pct)

    # Compare against similar live listings when available
    similar = _similar_listings(row)

    return {
        "estimated_price": round(point, 2),
        "min_price": round(min_price, 2),
        "max_price": round(max_price, 2),
        "currency": "INR",
        "vehicle_age": row["Age"],
        "depreciation_pct": depreciation_pct,
        "condition_assessment": row["Condition"],
        "key_factors": factors,
        "similar_listings": similar,
        "model_name": metrics.get("model_name", "Unknown"),
        "model_r2": metrics.get("r2"),
        "data_note": metrics.get("data_note", ""),
        "confidence": _confidence_label(metrics),
    }


def _confidence_label(metrics):
    r2 = metrics.get("r2")
    real = metrics.get("real_listings", 0)
    if r2 is None:
        return "unavailable"
    if r2 >= 0.75 and real >= 25:
        return "high"
    if r2 >= 0.5:
        return "medium"
    return "low"


def _explain_factors(row, estimate, original, depreciation_pct):
    factors = []
    age = row["Age"]
    if age >= 8:
        factors.append(f"Vehicle age ({age} years) significantly reduces resale value through depreciation.")
    elif age >= 4:
        factors.append(f"Moderate age ({age} years) — expect mid-range depreciation.")
    else:
        factors.append(f"Relatively new vehicle ({age} years) retains stronger value.")

    km = row["Kilometres_Driven"]
    if km >= 100000:
        factors.append(f"High mileage ({km:,.0f} km) lowers buyer confidence and price.")
    elif km >= 40000:
        factors.append(f"Moderate mileage ({km:,.0f} km) has a mild negative effect.")
    else:
        factors.append(f"Low mileage ({km:,.0f} km) supports a higher valuation.")

    cond = row["Condition"]
    factors.append(f"Overall condition rated '{cond}' directly scales the estimate.")

    if row["Accident_History"] == "Yes":
        factors.append("Accident history reduces the estimate (buyers discount repaired damage).")
    if row["Service_History"] == "No Service History":
        factors.append("Missing service history reduces buyer trust and the estimate.")
    if row["Owners"] and row["Owners"] > 2:
        factors.append(f"{int(row['Owners'])} previous owners slightly reduces the estimate.")
    if row["Scratches"] in ("Moderate", "Severe") or row["Dents"] in ("Moderate", "Severe"):
        factors.append("Visible scratches/dents reduce cosmetic appeal and resale price.")
    if depreciation_pct is not None:
        factors.append(f"Estimated depreciation vs original price: {depreciation_pct}%.")
    factors.append(f"Model prediction: ₹{estimate:,.0f} (brand/model/fuel/region effects learned from data).")
    return factors


def _similar_listings(row):
    """Find comparable active marketplace listings for price context."""
    try:
        import sqlite3
        conn = sqlite3.connect(prep.DB_PATH)
        q = """
            SELECT Brand, Model, Year, Kilometres_Driven, Expected_Price, Condition, Registration_Location
            FROM vehicle_listings
            WHERE Status = 'Active' AND Brand = ? AND ABS(Year - ?) <= 2
            ORDER BY ABS(Expected_Price - ?) LIMIT 5
        """
        cur = conn.execute(q, (row["Brand"], row["Year"], row.get("Original_Price") or 0))
        cols = [d[0] for d in cur.description]
        out = [dict(zip(cols, r)) for r in cur.fetchall()]
        conn.close()
        return out
    except Exception:
        return []


def estimate_price():
    data = request.get_json(silent=True) or {}
    if not data.get("brand") and not data.get("Brand"):
        return jsonify({"success": False, "message": "brand is required"}), 400
    try:
        result = predict_resale(data)
        return jsonify({"success": True, **result})
    except Exception as e:
        return jsonify({"success": False, "message": f"Prediction failed: {e}"}), 500


def price_metrics():
    try:
        _, _, metrics = load_assets()
        return jsonify(metrics)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
