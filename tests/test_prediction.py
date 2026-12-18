"""Machine-learning module tests."""

from machine_learning.prediction import ml_predictor, price_predictor


def test_demand_model_assets_load():
    model, pipeline, metrics = ml_predictor.load_assets()
    assert model is not None
    assert pipeline is not None
    assert "r2" in metrics


def test_predict_demand_returns_schema():
    result = ml_predictor.predict_demand({
        "Brand": "Toyota",
        "Model": "Supra GR",
        "Year": 2023,
        "Fuel_Type": "Petrol",
        "Price": 55000.0,
        "historical_bookings": 3,
        "cancellations": 0,
        "avg_booking_amount": 55000.0,
    })
    for key in ("prediction", "demand_level", "range", "recommendation", "metrics"):
        assert key in result
    assert result["demand_level"] in ("LOW", "MEDIUM", "HIGH")


def test_predict_all_cars_demand_returns_list():
    results = ml_predictor.predict_all_cars_demand()
    assert isinstance(results, list)


def test_price_model_metrics_load():
    _, _, metrics = price_predictor.load_assets()
    assert isinstance(metrics, dict)


def test_estimate_price_schema():
    result = price_predictor.predict_resale({
        "brand": "Toyota",
        "model": "Camry",
        "year": 2020,
        "fuel_type": "Petrol",
        "transmission": "Automatic",
        "original_price": 30000,
        "kilometres_driven": 40000,
        "owners": 1,
        "condition": "Good",
    })
    assert "estimated_price" in result
    assert "min_price" in result
    assert "max_price" in result
