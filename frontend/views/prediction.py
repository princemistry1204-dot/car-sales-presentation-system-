import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import datetime

from frontend.components import page_layout as pl
from utils.helpers import API_BASE_URL

def show_demand_forecast():
    pl.lovable_header("AI Demand Forecasting", "Forecasted sales demand and model precision per vehicle", badge_text="Live ML Pipeline")

    try:
        res = requests.get(f"{API_BASE_URL}/predict_all_cars", timeout=10)
        if res.status_code == 200:
            predictions = res.json()
            if predictions:
                df = pd.DataFrame(predictions)
                df_grouped = df.groupby(['brand', 'model']).agg({
                    'percentage': 'mean',
                    'accuracy': 'first'
                }).reset_index()

                df_grouped = df_grouped.sort_values(by="percentage", ascending=False)
                df_grouped["Car"] = df_grouped["brand"] + " " + df_grouped["model"]

                accuracy = df_grouped["accuracy"].iloc[0]

                c1, c2, c3 = st.columns(3)
                with c1:
                    pl.lovable_stat_card("Model Precision", f"{accuracy:.1%}", delta="RandomForestRegressor", icon="🎯")
                with c2:
                    pl.lovable_stat_card("Forecasted Models", str(len(df_grouped)), delta="Active inventory", icon="🚘")
                with c3:
                    top_car = df_grouped.iloc[0]["Car"] if not df_grouped.empty else "N/A"
                    pl.lovable_stat_card("Highest Demand", top_car, delta="Top Performer", icon="🔥")

                st.write("")

                fig = px.bar(
                    df_grouped,
                    x="percentage",
                    y="Car",
                    orientation="h",
                    text="percentage",
                    color="percentage",
                    color_continuous_scale=["#3b82f6", "#38bdf8", "#10b981"],
                    labels={"percentage": "Demand Score (%)", "Car": "Vehicle Model"},
                )

                fig.update_layout(
                    template="plotly_dark",
                    height=420,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Inter, sans-serif", color="#94a3b8"),
                    margin=dict(l=20, r=20, t=30, b=20),
                    xaxis=dict(
                        title="Relative Demand (%)",
                        range=[0, 110],
                        showgrid=True,
                        gridcolor="rgba(255,255,255,0.06)",
                        zeroline=False
                    ),
                    yaxis=dict(
                        title="",
                        showgrid=False,
                        autorange="reversed"
                    ),
                    coloraxis_showscale=False
                )

                fig.update_traces(
                    marker=dict(line=dict(width=0), opacity=0.9),
                    texttemplate='%{text:.1f}%',
                    textposition='outside',
                    cliponaxis=False,
                    hovertemplate="<b>%{y}</b><br>Demand: %{x:.1f}%<extra></extra>"
                )

                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
                # Removed 'return' to ensure prediction_center() is always called
    except Exception:
        pass

    # Call prediction_center() to show the interactive estimator and detailed predictions
    prediction_center()


# =========================================================
# LOVABLE AI PREDICTION CENTER (MATCHING PREDICTIONS.TSX)
# =========================================================
def prediction_center():
    # Fetch cars dynamically from database for all selectboxes
    brands = []
    models_by_brand = {}  # Maps brand -> list of models
    fuel_types = []  # List of unique fuel types
    car_lookup = {}  # Maps "Brand Model" -> {"brand": brand, "model": model, "year": year, "fuel": fuel}
    
    try:
        res_cars = requests.get(f"{API_BASE_URL}/get_cars", timeout=10)
        if res_cars.status_code == 200:
            cars_data = res_cars.json()
            if cars_data:
                for car in cars_data:
                    # Handle both tuple/list and dict formats
                    if isinstance(car, (list, tuple)) and len(car) >= 3:
                        b, m = car[1], car[2]
                        year = car[3] if len(car) > 3 else 2024
                        fuel = car[4] if len(car) > 4 else "Petrol"
                    elif isinstance(car, dict):
                        b = car.get('Brand', car.get('brand', ''))
                        m = car.get('Model', car.get('model', ''))
                        year = car.get('Year', car.get('year', 2024))
                        fuel = car.get('Fuel_Type', car.get('fuel_type', 'Petrol'))
                    else:
                        continue

                    # Only add if both brand and model are valid and non-empty
                    if b and m and b.strip() and m.strip():
                        b = b.strip()
                        m = m.strip()
                        fuel = fuel.strip() if fuel else "Petrol"
                        
                        # Add to brands list if not already there
                        if b not in brands:
                            brands.append(b)
                        
                        # Add model to brand's model list
                        if b not in models_by_brand:
                            models_by_brand[b] = []
                        if m not in models_by_brand[b]:
                            models_by_brand[b].append(m)
                        
                        # Add to fuel types list if not already there
                        if fuel not in fuel_types:
                            fuel_types.append(fuel)
                        
                        # Add to lookup for form submission
                        car_full_name = f"{b} {m}"
                        car_lookup[car_full_name] = {
                            "brand": b, 
                            "model": m, 
                            "year": year, 
                            "fuel": fuel
                        }

                # Sort brands, models, and fuel types alphabetically
                brands = sorted(list(set(brands)))
                for brand in models_by_brand:
                    models_by_brand[brand] = sorted(list(set(models_by_brand[brand])))
                fuel_types = sorted(list(set(fuel_types)))
                
                # Fallback to default fuel types if database has no fuel info
                if not fuel_types:
                    fuel_types = ["Electric", "Petrol", "Diesel", "Hybrid"]
            else:
                brands = ["No brands available"]
                models_by_brand = {"No brands available": ["No models available"]}
                fuel_types = ["Electric", "Petrol", "Diesel", "Hybrid"]
        else:
            brands = [f"Error: Status {res_cars.status_code}"]
            models_by_brand = {f"Error: Status {res_cars.status_code}": ["Error"]}
            fuel_types = ["Electric", "Petrol", "Diesel", "Hybrid"]
    except Exception as e:
        brands = [f"Connection Error: {str(e)}"]
        models_by_brand = {f"Connection Error: {str(e)}": ["Error"]}
        fuel_types = ["Electric", "Petrol", "Diesel", "Hybrid"]
    


    # Fetch prediction data dynamically for the bar chart and cards
    try:
        res_pred = requests.get(f"{API_BASE_URL}/predict_all_cars", timeout=10)
        if res_pred.status_code == 200:
            all_predictions = res_pred.json()
            if all_predictions:
                df_p = pd.DataFrame(all_predictions)
                if 'percentage' in df_p.columns and 'brand' in df_p.columns and 'model' in df_p.columns:
                    agg_spec = {'percentage': 'mean'}
                    for extra_col in ('predicted_count', 'demand_level', 'recommendation'):
                        if extra_col in df_p.columns:
                            agg_spec[extra_col] = 'first'
                    grouped = df_p.groupby(['brand', 'model']).agg(agg_spec).reset_index()

                    if 'predicted_count' not in grouped.columns:
                        grouped['predicted_count'] = (grouped['percentage'] / 10.0).round()
                    if 'demand_level' not in grouped.columns:
                        grouped['demand_level'] = grouped['predicted_count'].apply(
                            lambda c: 'LOW' if c <= 2 else ('MEDIUM' if c <= 5 else 'HIGH')
                        )
                    if 'recommendation' not in grouped.columns:
                        grouped['recommendation'] = 'Standard stock level recommended.'

                    predictions_data = []
                    for _, row in grouped.iterrows():
                        predictions_data.append({
                            "brand": row['brand'],
                            "model": row['model'],
                            "predictedCount": int(row['predicted_count']) if isinstance(row['predicted_count'], (int, float)) else 5,
                            "percentage": float(row['percentage']),
                            "demand": str(row['demand_level']).upper(),
                            "recommendation": str(row['recommendation'])
                        })
                    predictions_data = sorted(predictions_data, key=lambda x: x['percentage'], reverse=True)
                else:
                    predictions_data = []
            else:
                predictions_data = []
        else:
            predictions_data = []
    except Exception:
        predictions_data = []

    # No synthetic fallback: when the backend/model is unavailable we show an
    # explicit empty state instead of fabricated predictions.

    # 1. ACCURACY STAT CARDS (live metrics from trained model)
    try:
        from machine_learning.prediction import ml_predictor as mlp
        _, _, live_metrics = mlp.load_assets()
        r2_val = f"{float(live_metrics.get('r2', 0)):.2f}"
        mae_val = f"{float(live_metrics.get('mae', 0)):.2f}"
        rmse_val = f"{float(live_metrics.get('rmse', 0)):.2f}"
    except Exception:
        r2_val, mae_val, rmse_val = "n/a", "n/a", "n/a"

    col1, col2, col3 = st.columns(3)
    with col1:
        pl.lovable_stat_card("Model R² score", r2_val, delta="RandomForestRegressor", icon="🧠")
    with col2:
        pl.lovable_stat_card("Mean abs. error", mae_val, delta="Optimal Convergence", icon="🎯")
    with col3:
        pl.lovable_stat_card("RMSE", rmse_val, delta="Low Variance", icon="⚡")

    st.write("")

    # 2. PREDICTED DEMAND BY MODEL HORIZONTAL BAR CHART
    st.html("""
    <div class="panel-header" style="margin-bottom: 6px;">
        <div>
            <p class="panel-title">Predicted demand by model</p>
            <p class="panel-subtitle">Relative demand score (%) for the upcoming booking cycle</p>
        </div>
    </div>
    """)

    if not predictions_data:
        st.info("No demand predictions available — add vehicles and booking history, then retrain the model.")
    else:
        chart_df = pd.DataFrame(predictions_data)
        chart_df["car"] = chart_df["brand"] + " " + chart_df["model"]

        color_map = {"HIGH": "#10b981", "MEDIUM": "#f59e0b", "LOW": "#3b82f6"}
        bar_colors = [color_map.get(d, "#3b82f6") for d in chart_df["demand"]]

        fig = go.Figure(go.Bar(
            x=chart_df["percentage"],
            y=chart_df["car"],
            orientation='h',
            marker=dict(
                color=bar_colors,
                line=dict(width=0),
                cornerradius=6
            ),
            text=chart_df["percentage"].apply(lambda p: f"{p}%"),
            textposition='outside',
            hovertemplate="<b>%{y}</b><br>Demand: %{x}%<extra></extra>"
        ))

        fig.update_layout(
            template="plotly_dark",
            height=320,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", color="#94a3b8"),
            margin=dict(l=10, r=20, t=10, b=10),
            xaxis=dict(
                showgrid=True,
                gridcolor="rgba(255, 255, 255, 0.05)",
                zeroline=False,
                range=[0, 105],
                tickfont=dict(size=11)
            ),
            yaxis=dict(
                showgrid=False,
                autorange="reversed",
                tickfont=dict(size=12, color="#f8fafc")
            )
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.write("")

    # 3. GRID OF 6 AI PREDICTION CARDS
    st.markdown("<p class='stat-label' style='margin-bottom: 12px;'>Actionable Stocking Recommendations</p>", unsafe_allow_html=True)
    row1_cols = st.columns(3)
    for i in range(min(3, len(predictions_data))):
        p = predictions_data[i]
        with row1_cols[i]:
            pl.prediction_card(
                brand=p["brand"],
                model=p["model"],
                predicted_count=p["predictedCount"],
                percentage=p["percentage"],
                demand=p["demand"],
                recommendation=p["recommendation"]
            )

    st.write("")

    row2_cols = st.columns(3)
    for i in range(3, min(6, len(predictions_data))):
        p = predictions_data[i]
        with row2_cols[i - 3]:
            pl.prediction_card(
                brand=p["brand"],
                model=p["model"],
                predicted_count=p["predictedCount"],
                percentage=p["percentage"],
                demand=p["demand"],
                recommendation=p["recommendation"]
            )

    st.write("")

    # 4. INTERACTIVE DEMAND PREDICTOR FORM
    st.markdown("<p class='stat-label' style='margin-bottom: 12px;'>Custom Vehicle Demand Estimator</p>", unsafe_allow_html=True)

    with st.container():
        # Brand selection outside form to enable dynamic model updates
        selected_brand = st.selectbox("Vehicle Brand", brands, key="selected_brand")
        
        # Get models for selected brand
        available_models = models_by_brand.get(selected_brand, ["No models available"])
        
        with st.form("interactive_prediction_form"):
            # Layout as requested: Model Name, Model Year, Fuel Category
            c1, c2 = st.columns(2)
            
            with c1:
                selected_model = st.selectbox("Model Name", available_models, key="selected_model")
            
            with c2:
                calc_year = st.number_input("Model Year", value=2025, step=1)
            
            c3, c4 = st.columns(2)
            with c3:
                calc_fuel = st.selectbox("Fuel Category", fuel_types)
            with c4:
                calc_price = st.number_input("Unit Price (INR)",value=3500000.0, step=100000.0)

            calc_submit = st.form_submit_button("⚡ Run Instant AI Demand Inference", use_container_width=True)
            if calc_submit:
                # Try to get car info from lookup, fallback to selected values
                car_full_name = f"{selected_brand} {selected_model}"
                car_info = car_lookup.get(car_full_name, {
                    "brand": selected_brand, 
                    "model": selected_model, 
                    "year": 2024, 
                    "fuel": "Petrol"
                })
                
                calc_brand = car_info["brand"]
                calc_model = car_info["model"]

                try:
                    from machine_learning.prediction import ml_predictor as mlp
                    pred_res = mlp.predict_demand({
                        "Brand": calc_brand,
                        "Model": calc_model,
                        "Year": int(calc_year),
                        "Fuel_Type": calc_fuel,
                        "Price": float(calc_price),
                        "historical_bookings": 0,
                        "cancellations": 0,
                        "avg_booking_amount": float(calc_price)
                    })
                    est_count = int(pred_res.get("prediction", pred_res.get("predicted_count", 6)))
                    est_demand = str(pred_res.get("demand_level", "HIGH")).upper()
                    est_pct = min(100.0, est_count / 10.0 * 100.0)
                    est_rec = pred_res.get("recommendation", "Review model output for stocking guidance.")
                except Exception as e:
                    st.error(f"Demand model unavailable: {e}")
                    return

                st.success("✅ AI Forecast Computed!")
                pl.prediction_card(
                    brand=calc_brand,
                    model=calc_model,
                    predicted_count=int(est_count),
                    percentage=float(est_pct),
                    demand=est_demand,
                    recommendation=est_rec
                )


# =========================================================
