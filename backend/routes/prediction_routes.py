"""Prediction routes: ML demand forecasting and the AI price estimator."""

from flask import Blueprint, jsonify, request

from backend.services import prediction_service
from machine_learning.prediction import price_predictor

prediction_bp = Blueprint("predictions", __name__)


@prediction_bp.route("/predict_all_cars", methods=["GET"])
def predict_all_cars():
    try:
        results = prediction_service.predict_all_cars()
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@prediction_bp.route("/predict_sales", methods=["POST"])
def predict_sales():
    try:
        data = request.get_json()
        return jsonify(prediction_service.predict_demand(data))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================================================
# AI USED-CAR PRICE ESTIMATOR
# =========================================================

@prediction_bp.route("/estimate_price", methods=["POST"])
def estimate_price():
    return price_predictor.estimate_price()


@prediction_bp.route("/price_model_metrics", methods=["GET"])
def price_model_metrics():
    return price_predictor.price_metrics()
