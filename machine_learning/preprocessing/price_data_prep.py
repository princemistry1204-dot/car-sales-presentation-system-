"""
Data preparation for the used-car resale price model.

Data sources (in priority order):
1. vehicle_listings - real seller asking prices with full vehicle specs.
2. cars - showroom vehicles. Each showroom car is expanded into synthetic
   *used* listings by applying documented depreciation assumptions, because
   the showroom database does not store historical resale transaction prices.

The synthetic expansion is deliberate and disclosed: until enough real
listings/transactions accumulate, the model learns depreciation patterns
generated from real showroom prices rather than invented constants.
"""

import sqlite3
from datetime import datetime

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from database.db_connection import DB_PATH

CATEGORICAL_FEATURES = [
    "Brand", "Model", "Fuel_Type", "Transmission",
    "Condition", "Exterior_Condition", "Scratches", "Dents",
    "Tyre_Condition", "Engine_Condition",
    "Accident_History", "Service_History",
]
NUMERICAL_FEATURES = [
    "Age", "Original_Price", "Kilometres_Driven", "Owners", "Engine_CC",
]
FEATURE_COLUMNS = CATEGORICAL_FEATURES + NUMERICAL_FEATURES
TARGET = "Resale_Price"

CONDITIONS = ["Excellent", "Good", "Fair", "Poor"]
SCRATCH_LEVELS = ["None", "Minor", "Moderate", "Severe"]
SERVICE_OPTIONS = ["Full Service History", "Partial Service History", "No Service History"]
ACCIDENT_OPTIONS = ["No", "Yes"]
TRANSMISSIONS = ["Automatic", "Manual"]

# Documented depreciation model used ONLY to synthesise training targets.
# Resale = Original * base_retention(age) * km_factor * condition_factor * ...
def _depreciation_target(original_price, age, km, owners, condition, accident, scratches, service):
    base = max(0.15, 1.0 - 0.085 * age)              # ~8.5%/yr straight-line-ish
    km_factor = max(0.55, 1.0 - (km / 250000.0) * 0.35)
    cond_map = {"Excellent": 1.00, "Good": 0.90, "Fair": 0.78, "Poor": 0.62}
    cond_factor = cond_map.get(condition, 0.90)
    acc_factor = 0.88 if accident == "Yes" else 1.0
    scratch_factor = {"None": 1.0, "Minor": 0.97, "Moderate": 0.93, "Severe": 0.86}.get(scratches, 1.0)
    service_factor = {"Full Service History": 1.05, "Partial Service History": 1.0, "No Service History": 0.94}.get(service, 1.0)
    owner_factor = max(0.92, 1.0 - 0.03 * max(0, owners - 1))
    noise = np.random.uniform(0.94, 1.06)
    return original_price * base * km_factor * cond_factor * acc_factor * scratch_factor * service_factor * owner_factor * noise


def _expand_showroom_cars(n_per_car=220):
    """Turn showroom (new) cars into synthetic used-car training rows."""
    conn = sqlite3.connect(DB_PATH)
    cars = pd.read_sql_query("SELECT Brand, Model, Year, Fuel_Type, Price FROM cars WHERE Price > 0", conn)
    conn.close()

    rng = np.random.default_rng(42)
    rows = []
    current_year = datetime.now().year
    for _, car in cars.iterrows():
        for _ in range(n_per_car):
            age = int(rng.integers(1, max(2, current_year - int(car["Year"]) + 2)))
            listing_year = current_year - age
            if listing_year < 2000:
                listing_year = 2000
            km = int(rng.gamma(2.2, 18000))
            km = min(km, 350000)
            owners = int(rng.integers(1, 5))
            condition = str(rng.choice(CONDITIONS, p=[0.15, 0.45, 0.30, 0.10]))
            exterior = str(rng.choice(CONDITIONS, p=[0.15, 0.45, 0.30, 0.10]))
            scratches = str(rng.choice(SCRATCH_LEVELS, p=[0.4, 0.35, 0.18, 0.07]))
            dents = str(rng.choice(SCRATCH_LEVELS, p=[0.5, 0.3, 0.15, 0.05]))
            tyres = str(rng.choice(["Good", "Fair", "Poor"], p=[0.6, 0.3, 0.1]))
            engine_cond = str(rng.choice(["Good", "Fair", "Poor"], p=[0.7, 0.22, 0.08]))
            accident = str(rng.choice(ACCIDENT_OPTIONS, p=[0.8, 0.2]))
            service = str(rng.choice(SERVICE_OPTIONS, p=[0.45, 0.35, 0.20]))
            transmission = str(rng.choice(TRANSMISSIONS, p=[0.6, 0.4]))
            engine_cc = int(rng.choice([998, 1197, 1497, 1998, 2354, 2995, 3996]))
            original_price = float(car["Price"])

            target = _depreciation_target(
                original_price, age, km, owners, condition, accident, scratches, service
            )
            rows.append({
                "Brand": car["Brand"], "Model": car["Model"], "Year": listing_year,
                "Fuel_Type": car["Fuel_Type"], "Transmission": transmission,
                "Engine_CC": engine_cc, "Original_Price": original_price,
                "Kilometres_Driven": km, "Owners": owners,
                "Condition": condition, "Exterior_Condition": exterior,
                "Scratches": scratches, "Dents": dents,
                "Tyre_Condition": tyres, "Engine_Condition": engine_cond,
                "Accident_History": accident, "Service_History": service,
                TARGET: round(target, 2),
            })
    return pd.DataFrame(rows)


def _load_real_listings():
    """Real seller listings - sparse but genuine market asking prices."""
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("""
            SELECT Brand, Model, Variant, Year, Expected_Price AS Resale_Price,
                   Kilometres_Driven, Owners, Fuel_Type, Transmission, Engine_CC,
                   Condition, Exterior_Condition, Interior_Condition, Scratches, Dents,
                   Tyre_Condition, Engine_Condition, Accident_History, Service_History,
                   Original_Price, Registration_Location
            FROM vehicle_listings
            WHERE Status IN ('Active','Sold','Paused')
        """, conn)
        conn.close()
    except Exception:
        return pd.DataFrame()

    if df.empty:
        return df
    current_year = datetime.now().year
    df["Age"] = current_year - df["Year"].astype(int)
    df["Original_Price"] = df["Original_Price"].fillna(df["Resale_Price"] * 1.6)
    for col, default in [
        ("Condition", "Good"), ("Exterior_Condition", "Good"), ("Scratches", "None"),
        ("Dents", "None"), ("Tyre_Condition", "Good"), ("Engine_Condition", "Good"),
        ("Accident_History", "No"), ("Service_History", "Partial Service History"),
        ("Transmission", "Manual"), ("Fuel_Type", "Petrol"),
    ]:
        df[col] = df[col].fillna(default)
    df["Kilometres_Driven"] = df["Kilometres_Driven"].fillna(0)
    df["Owners"] = df["Owners"].fillna(1)
    df["Engine_CC"] = df["Engine_CC"].fillna(1500)
    return df


def build_dataset():
    """Returns (X, y, meta) for training the resale price model."""
    current_year = datetime.now().year

    synth = _expand_showroom_cars()
    real = _load_real_listings()

    frames = []
    if not synth.empty:
        synth["Age"] = current_year - synth["Year"].astype(int)
        frames.append(synth)

    n_real = len(real)
    if not real.empty:
        real = real.rename(columns={"Variant": "Variant"})
        frames.append(real)

    if not frames:
        return None, None, {"real_listings": 0, "synthetic_rows": 0, "note": "No data"}

    df = pd.concat(frames, ignore_index=True, sort=False)
    for col in FEATURE_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan
    df = df[FEATURE_COLUMNS + [TARGET]].dropna(subset=[TARGET])

    X = df[FEATURE_COLUMNS]
    y = df[TARGET].astype(float)
    meta = {
        "real_listings": int(n_real),
        "synthetic_rows": int(len(synth)),
        "total_rows": int(len(df)),
        "data_note": (
            f"Trained on {len(df)} records: {n_real} real marketplace listing(s) plus "
            f"{len(synth)} simulated used-car records derived from showroom prices. "
            "Real transaction/resale data will improve accuracy as listings grow."
        ),
    }
    return X, y, meta


def get_preprocessing_pipeline():
    num_transformer = Pipeline(steps=[("imputer", SimpleImputer(strategy="median"))])
    cat_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    return ColumnTransformer(
        transformers=[
            ("num", num_transformer, NUMERICAL_FEATURES),
            ("cat", cat_transformer, CATEGORICAL_FEATURES),
        ]
    )
