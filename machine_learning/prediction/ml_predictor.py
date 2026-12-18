import joblib
import numpy as np
import pandas as pd
from pathlib import Path

from database.db_connection import DB_PATH

MODELS_DIR = Path(__file__).resolve().parents[1] / "models"
MODEL_FILE = MODELS_DIR / "vehicle_demand_model.joblib"
PIPELINE_FILE = MODELS_DIR / "preprocessing_pipeline.joblib"
METRICS_FILE = MODELS_DIR / "model_metrics.joblib"

def load_assets():
    if not MODEL_FILE.exists() or not PIPELINE_FILE.exists():
        # Try training if assets missing
        from machine_learning.training import ml_trainer
        ml_trainer.train_model()

    model = joblib.load(MODEL_FILE)
    pipeline = joblib.load(PIPELINE_FILE)
    metrics = joblib.load(METRICS_FILE)
    return model, pipeline, metrics

def predict_demand(car_data):
    """
    car_data: dict with keys ['Brand', 'Model', 'Year', 'Fuel_Type', 'Price', 'historical_bookings', 'cancellations', 'avg_booking_amount']
    """
    model, pipeline, metrics = load_assets()

    # Convert input to DataFrame
    X_input = pd.DataFrame([car_data])

    # Preprocess
    X_transformed = pipeline.transform(X_input)

    # Predict
    prediction = model.predict(X_transformed)[0]
    predicted_count = round(prediction)

    # Demand Level
    if predicted_count <= 2:
        level = "LOW"
    elif predicted_count <= 5:
        level = "MEDIUM"
    else:
        level = "HIGH"

    # Range
    expected_range = f"{max(0, predicted_count - 1)} - {predicted_count + 1}"

    # Recommendation
    recommendation = ""
    if level == "HIGH":
        recommendation = "High demand expected. Consider increasing stock or adjusting price upward."
    elif level == "MEDIUM":
        recommendation = "Steady demand. Maintain current marketing efforts."
    else:
        recommendation = "Low demand expected. Consider promotional offers or reviewing specs."

    return {
        "prediction": predicted_count,
        "demand_level": level,
        "range": expected_range,
        "recommendation": recommendation,
        "metrics": metrics
    }

def predict_all_cars_demand():
    """
    Predicts demand for all cars in the database and returns a ranked list with percentages.
    """
    import sqlite3
    from machine_learning.preprocessing import ml_data_prep

    # Fetch all cars
    conn = sqlite3.connect(str(DB_PATH))
    cars_df = pd.read_sql_query("SELECT * FROM cars", conn)
    conn.close()

    if cars_df.empty:
        return []

    # Use the same logic as ml_data_prep.fetch_data() to get historical features
    full_df = ml_data_prep.fetch_data()
    if full_df is None or full_df.empty:
        return []

    model, pipeline, metrics = load_assets()
    results = []

    # benchmark for 100% demand (e.g., 10 bookings/month is considered 'Maximum' demand)
    BENCHMARK = 10.0

    for _, row in full_df.iterrows():
        car_data = {
            "Brand": row['Brand'],
            "Model": row['Model'],
            "Year": row['Year'],
            "Fuel_Type": row['Fuel_Type'],
            "Price": row['Price'],
            "historical_bookings": row['historical_bookings'],
            "cancellations": row['cancellations'],
            "avg_booking_amount": row['avg_booking_amount']
        }

        X_input = pd.DataFrame([car_data])
        X_transformed = pipeline.transform(X_input)
        raw_pred = model.predict(X_transformed)[0]

        # Calculate percentage
        percentage = min(100.0, (raw_pred / BENCHMARK) * 100.0)

        results.append({
            "car_id": row['Car_ID'],
            "brand": row['Brand'],
            "model": row['Model'],
            "percentage": float(round(percentage, 2)),
            "accuracy": float(metrics['r2'])
        })

    # Sort by percentage descending
    results = sorted(results, key=lambda x: x['percentage'], reverse=True)

    return results
