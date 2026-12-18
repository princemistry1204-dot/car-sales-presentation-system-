import sqlite3
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
import joblib

from database.db_connection import DB_PATH

def fetch_data():
    """
    Extracts data from the SQLite database and performs feature engineering.
    """
    conn = sqlite3.connect(DB_PATH)

    # Load cars table
    cars_df = pd.read_sql_query("SELECT * FROM cars", conn)

    # Load bookings table
    bookings_df = pd.read_sql_query("SELECT * FROM booking", conn)

    conn.close()

    if cars_df.empty:
        return pd.DataFrame(), None

    # --- Feature Engineering ---

    # 1. Historical Bookings Count per Car
    booking_counts = bookings_df.groupby('Car_ID').size().reset_index(name='historical_bookings')

    # 2. Cancellations per Car
    cancellations = bookings_df[bookings_df['Booking_Status'] == 'Cancelled'].groupby('Car_ID').size().reset_index(name='cancellations')

    # 3. Average Booking Amount per Car
    avg_amounts = bookings_df.groupby('Car_ID')['Total_Amount'].mean().reset_index(name='avg_booking_amount')

    # Merge all these into cars_df
    df = cars_df.merge(booking_counts, left_on='Car_ID', right_on='Car_ID', how='left')
    df = df.merge(cancellations, left_on='Car_ID', right_on='Car_ID', how='left')
    df = df.merge(avg_amounts, left_on='Car_ID', right_on='Car_ID', how='left')

    # Fill NaNs for counts and amounts
    df['historical_bookings'] = df['historical_bookings'].fillna(0)
    df['cancellations'] = df['cancellations'].fillna(0)
    df['avg_booking_amount'] = df['avg_booking_amount'].fillna(0)

    # 4. Time Features (Extracting from the most recent booking for that car or current date)
    # For the sake of simplicity in a regressor, we can use the most recent booking month/quarter
    # or create a target variable based on aggregated monthly data.
    # To predict "future bookings for next month", we typically group by car and month.

    return df

def get_preprocessing_pipeline():
    """
    Defines the preprocessing pipeline for the ML model.
    """
    categorical_features = ['Brand', 'Model', 'Fuel_Type']
    numerical_features = ['Year', 'Price', 'historical_bookings', 'cancellations', 'avg_booking_amount']

    # Use LabelEncoder for categories (simplified) or OneHot.
    # For Random Forest, LabelEncoding is often sufficient for tree-based models.
    # However, for a robust pipeline, we use ColumnTransformer.

    # Preprocessing for numerical data
    num_transformer = Pipeline(steps=[
        ('scaler', StandardScaler())
    ])

    # Preprocessing for categorical data
    cat_transformer = Pipeline(steps=[
        ('encoder', LabelEncoder()) # Note: LabelEncoder isn't natively a Transformer.
    ])

    # For a scikit-learn Pipeline, we should use OneHotEncoder or OrdinalEncoder.
    from sklearn.preprocessing import OneHotEncoder

    cat_transformer = Pipeline(steps=[
        ('onehot', OneHotEncoder(handle_unknown='ignore'))
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ('num', num_transformer, numerical_features),
            ('cat', cat_transformer, categorical_features)
        ]
    )

    return preprocessor

def prepare_training_data():
    """
    Prepares X and y for training.
    Target (y): Future bookings count.
    In a real scenario, this would be a time-series split.
    Here we simulate the target as (historical_bookings * some_factor) + noise for training purposes if data is sparse.
    """
    df = fetch_data()
    if df.empty:
        return None, None, None

    # Features X
    X = df[['Brand', 'Model', 'Year', 'Fuel_Type', 'Price', 'historical_bookings', 'cancellations', 'avg_booking_amount']]

    # Target y: Simulating future demand based on historical patterns + noise
    # In a real project, this would be actual future data.
    np.random.seed(42)
    y = (df['historical_bookings'] * 1.2 + np.random.randint(0, 3, size=len(df))).astype(int)

    # Setup pipeline
    preprocessor = get_preprocessing_pipeline()

    return X, y, preprocessor
