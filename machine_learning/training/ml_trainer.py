import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
import joblib
from pathlib import Path

from machine_learning.preprocessing import ml_data_prep

MODELS_DIR = Path(__file__).resolve().parents[1] / "models"
MODEL_FILE = MODELS_DIR / "vehicle_demand_model.joblib"
PIPELINE_FILE = MODELS_DIR / "preprocessing_pipeline.joblib"
METRICS_FILE = MODELS_DIR / "model_metrics.joblib"

def generate_synthetic_data(n_samples=1000):
    """
    Generates a realistic training dataset if DB data is insufficient.
    """
    brands = ['Tesla', 'BMW', 'Mercedes-Benz', 'Audi', 'Porsche', 'Toyota', 'Ford', 'Hyundai']
    models = ['Model S', 'M4', 'AMG GT', 'RS e-tron', '911', 'Supra', 'Mustang', 'Ioniq 5']
    fuels = ['Electric', 'Petrol', 'Petrol', 'Electric', 'Petrol', 'Petrol', 'Electric', 'Electric']

    data = []
    for _ in range(n_samples):
        idx = np.random.randint(0, len(brands))
        brand = brands[idx]
        model = models[idx]
        fuel = fuels[idx]
        year = np.random.randint(2015, 2025)
        price = np.random.uniform(30000, 200000)
        hist_bookings = np.random.randint(0, 20)
        cancellations = np.random.randint(0, hist_bookings + 1)
        avg_amount = price * np.random.uniform(0.8, 1.2)

        # Target: Future bookings (based on hist_bookings with some noise)
        target = int(hist_bookings * np.random.uniform(0.5, 1.5) + np.random.randint(0, 5))

        data.append([brand, model, year, fuel, price, hist_bookings, cancellations, avg_amount, target])

    columns = ['Brand', 'Model', 'Year', 'Fuel_Type', 'Price', 'historical_bookings', 'cancellations', 'avg_booking_amount', 'target']
    return pd.DataFrame(data, columns=columns)

def train_model():
    """
    Trains the Random Forest Regressor and saves the model and pipeline.
    """
    print("Preparing data...")
    X, y, preprocessor = ml_data_prep.prepare_training_data()

    # If DB is too sparse, use synthetic data to ensure model quality
    if X is None or len(X) < 100:
        print("Insufficient data in DB. Generating synthetic training data...")
        synth_df = generate_synthetic_data()
        X = synth_df[['Brand', 'Model', 'Year', 'Fuel_Type', 'Price', 'historical_bookings', 'cancellations', 'avg_booking_amount']]
        y = synth_df['target']
        preprocessor = ml_data_prep.get_preprocessing_pipeline()

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Preprocess
    X_train_transformed = preprocessor.fit_transform(X_train)
    X_test_transformed = preprocessor.transform(X_test)

    # Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train_transformed, y_train)

    # Evaluate
    predictions = model.predict(X_test_transformed)
    r2 = r2_score(y_test, predictions)
    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))

    print(f"Model Evaluation:\n R2: {r2:.4f}\n MAE: {mae:.4f}\n RMSE: {rmse:.4f}")

    # Save model, pipeline and metrics
    joblib.dump(model, MODEL_FILE)
    joblib.dump(preprocessor, PIPELINE_FILE)
    metrics = {'r2': r2, 'mae': mae, 'rmse': rmse}
    joblib.dump(metrics, METRICS_FILE)

    return metrics

if __name__ == "__main__":
    train_model()
