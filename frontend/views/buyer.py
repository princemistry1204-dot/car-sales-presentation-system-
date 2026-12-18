import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import datetime

from frontend.components import page_layout as pl
from utils.helpers import API_BASE_URL

from frontend.views.prediction import show_demand_forecast

# BUYER / USER SPECIFIC VIEWS
# =========================================================
def buyer_purchased_cars():
    current_user = st.session_state.get("user", {})
    username = (
        (current_user.get("name") or current_user.get("username") or "Buyer")
        if isinstance(current_user, dict) else "Buyer"
    )
    user_id = current_user.get("id") if isinstance(current_user, dict) else None

    pl.lovable_header("My Vehicle Portfolio", "Your personal purchased and booked car portfolio", badge_text="Buyer Hub")

    try:
        res = requests.get(f"{API_BASE_URL}/get_user_cars", params={"user_id": user_id}, timeout=10)
        cars = res.json()
    except Exception:
        cars = []

    if cars:
        df = pd.DataFrame(
            cars,
            columns=[
                "Brand", "Model", "Year", "Fuel Type", "Vehicle Status",
                "Booking Date", "Amount ($)", "Booking Status",
                "Payment Method", "Payment Status", "Assigned Agent"
            ]
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            pl.lovable_stat_card("Total Vehicles", str(len(df)), delta="In Garage", icon="🚗")
        with col2:
            total_spent = df["Amount ($)"].sum()
            pl.lovable_stat_card("Portfolio Value", f"₹{total_spent:,.0f}", delta="Settled & Booked", icon="💰")
        with col3:
            active_orders = len(df[df["Booking Status"].astype(str).str.lower() != "delivered"])
            pl.lovable_stat_card("Active Deliveries", str(active_orders), delta="In Progress", icon="📅")

        st.write("")
        pl.render_data_table(df, caption="Order History & Delivery Timeline", status_col="Booking Status")

        # Live purchase analytics: vehicles owned per brand
        try:
            brand_counts = df["Brand"].astype(str).str.strip().value_counts().reset_index()
            brand_counts.columns = ["Brand", "Vehicles"]
            if not brand_counts.empty:
                fig = px.bar(brand_counts, x="Brand", y="Vehicles", color="Vehicles",
                             color_continuous_scale=["#3b82f6", "#38bdf8"], text="Vehicles")
                fig.update_traces(textposition="outside", cliponaxis=False)
                fig.update_layout(template="plotly_dark", height=240,
                                  paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                  font=dict(family="Inter, sans-serif", color="#94a3b8"),
                                  margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False)
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        except Exception:
            pass
    else:
        st.info(f"👋 Welcome {username}! You do not currently have any vehicles registered or booked.")
        st.markdown("Explore our **🏎️ Showroom Fleet** or the **🤝 Buyer Marketplace** from the sidebar!")


def buyer_showroom_cars():
    pl.lovable_header("Showroom Fleet", "Browse available premium, luxury, and electric inventory", badge_text="Available Stock")

    try:
        res = requests.get(f"{API_BASE_URL}/get_cars", timeout=10)
        cars = res.json()
        if cars and len(cars[0]) == 7:
            df = pd.DataFrame(cars, columns=["Car ID", "Brand", "Model", "Year", "Fuel Type", "Status", "Price"])
        else:
            df = pd.DataFrame(cars)
    except Exception:
        df = pd.DataFrame(columns=["Car ID", "Brand", "Model", "Year", "Fuel Type", "Status", "Price"])

    if not df.empty:
        col1, col2 = st.columns(2)
        with col1:
            brands = ["All"] + sorted(list(df["Brand"].dropna().unique()))
            sel_brand = st.selectbox("Filter by Brand", brands)
        with col2:
            fuels = ["All"] + sorted(list(df["Fuel Type"].dropna().unique()))
            sel_fuel = st.selectbox("Filter by Fuel Category", fuels)

        filtered_df = df.copy()
        if sel_brand != "All":
            filtered_df = filtered_df[filtered_df["Brand"] == sel_brand]
        if sel_fuel != "All":
            filtered_df = filtered_df[filtered_df["Fuel Type"] == sel_fuel]

        st.write("")
        card_cols = st.columns(min(len(filtered_df), 4) if len(filtered_df) > 0 else 1)
        for idx, col in enumerate(card_cols):
            if idx < len(filtered_df):
                c = filtered_df.iloc[idx]
                with col:
                    try:
                        p_val = float(c.get("Price", 0))
                    except Exception:
                        p_val = 0.0
                    try:
                        y_val = int(c.get("Year", 2024))
                    except Exception:
                        y_val = 2024
                    pl.vehicle_card(
                        brand=str(c.get("Brand", "")),
                        model=str(c.get("Model", "")),
                        year=y_val,
                        fuel=str(c.get("Fuel Type", "")),
                        price=p_val,
                        status=str(c.get("Status", "Available"))
                    )

        st.write("")
        pl.render_data_table(filtered_df, caption="Filtered Fleet Inventory", status_col="Status")
    else:
        st.warning("No vehicles found in the showroom inventory.")


def buyer_showroom_performance():
    pl.lovable_header("Showroom Analytics", "Market insights, fulfillment velocity, and fleet analytics", badge_text="Showroom KPI")

    try:
        m_res = requests.get(f"{API_BASE_URL}/get_showroom_metrics", timeout=10)
        metrics = m_res.json()
    except Exception:
        metrics = {"total_cars": 0, "available_cars": 0, "sold_cars": 0, "total_bookings": 0}

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        pl.lovable_stat_card("Showroom Fleet", str(metrics.get("total_cars", 0)), delta="In Inventory", icon="🚗")
    with c2:
        pl.lovable_stat_card("Available for Sale", str(metrics.get("available_cars", 0)), delta="Ready for Delivery", icon="✅")
    with c3:
        pl.lovable_stat_card("Delivered Units", str(metrics.get("sold_cars", 0)), delta="YTD Deliveries", icon="📦")
    with c4:
        pl.lovable_stat_card("Total Bookings", str(metrics.get("total_bookings", 0)), delta="All Branches", icon="📅")

    st.write("")
    show_demand_forecast()

