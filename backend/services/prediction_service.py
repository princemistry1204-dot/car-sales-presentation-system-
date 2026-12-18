"""Prediction service: translates API payloads into ML feature dicts and
invokes the trained models in ``machine_learning``.
"""

from machine_learning.prediction import ml_predictor as mlp


def build_demand_features(data: dict) -> dict:
    """Normalise a /predict_sales JSON payload into model features."""
    return {
        "Brand": data.get("brand", "Unknown"),
        "Model": data.get("model", "Unknown"),
        "Year": int(data.get("year", 2024)),
        "Fuel_Type": data.get("fuel_type", "Petrol"),
        "Price": float(data.get("price", 0.0)),
        "historical_bookings": int(data.get("historical_bookings", 0)),
        "cancellations": int(data.get("cancellations", 0)),
        "avg_booking_amount": float(data.get("avg_booking_amount", 0.0)),
    }


def predict_demand(data: dict) -> dict:
    """Run the vehicle-demand model for a single car payload."""
    return mlp.predict_demand(build_demand_features(data))


def predict_all_cars() -> list:
    """Run the demand model for every car in the database."""
    return mlp.predict_all_cars_demand()
