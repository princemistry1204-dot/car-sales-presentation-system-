import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import datetime

from frontend.components import page_layout as pl
from utils.helpers import API_BASE_URL

def cars_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ Add Car",
        "✏️ Update Car",
        "🗑️ Delete Car",
        "📋 View All Cars"
    ])

    # Fetch cars for update/delete/view
    try:
        response = requests.get(f"{API_BASE_URL}/get_cars", timeout=10)
        cars = response.json()
        if cars and len(cars) > 0:
            # DB returns: (Car_ID, Brand, Model, Year, Fuel_Type, Status, Price)
            if len(cars[0]) == 7:
                df = pd.DataFrame(cars, columns=["Car ID", "Brand", "Model", "Year", "Fuel_Type", "Status", "Price"])
            else:
                df = pd.DataFrame(cars)
        else:
            df = pd.DataFrame(columns=["Car ID", "Brand", "Model", "Year", "Fuel_Type", "Status", "Price"])
    except Exception:
        df = pd.DataFrame(columns=["Car ID", "Brand", "Model", "Year", "Fuel_Type", "Status", "Price"])

    # 1. ADD CAR
    with tab_add:
        pl.lovable_header("Add New Vehicle", "Enter vehicle specifications to expand your fleet", badge_text="Showroom Catalog")
        with st.form("add_car_form"):
            col1, col2 = st.columns(2)
            with col1:
                brand = st.text_input("Brand", placeholder="e.g. Tesla, BMW")
                model = st.text_input("Model", placeholder="e.g. Model S, M4")
                year = st.number_input("Year", min_value=1990, max_value=2030, value=2024, step=1)
            with col2:
                fuel_type = st.selectbox("Fuel Type", ["Petrol", "Diesel", "Electric", "Hybrid"])
                status = st.selectbox("Status", ["Available", "Booked", "Reserved", "Sold", "Maintenance", "Under Service"])
                price = st.number_input("Price", min_value=0.0, value=4500000.0, step=50000.0)

            add_btn = st.form_submit_button("➕ Add Vehicle to Inventory", use_container_width=True)
            if add_btn:
                if not brand or not model:
                    st.warning("Please provide Brand and Model.")
                else:
                    car_data = {
                        "brand": brand.strip(),
                        "model": model.strip(),
                        "year": int(year),
                        "fuel_type": fuel_type,
                        "status": status,
                        "price": float(price)
                    }
                    try:
                        res = requests.post(f"{API_BASE_URL}/add_car", json=car_data, timeout=10)
                        st.success("Vehicle Added Successfully! 🚗")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error connecting to backend: {e}")

    # 2. UPDATE CAR
    with tab_update:
        pl.lovable_header("Update Vehicle Details", "Modify existing car information, status, and pricing", badge_text="Fleet Registry")
        if not df.empty:
            car_options = {f"ID {row['Car ID']}: {row['Brand']} {row['Model']} ({row['Year']})": row for _, row in df.iterrows()}
            selected_car_label = st.selectbox("Select Vehicle to Update", list(car_options.keys()), key="update_car_select")
            selected_car = car_options[selected_car_label]

            with st.form("update_car_form"):
                col1, col2 = st.columns(2)
                with col1:
                    u_brand = st.text_input("Brand", value=str(selected_car["Brand"]))
                    u_model = st.text_input("Model", value=str(selected_car["Model"]))
                    try:
                        y_val = int(selected_car["Year"])
                    except Exception:
                        y_val = 2024
                    u_year = st.number_input("Year", min_value=1990, max_value=2030, value=y_val, step=1)
                with col2:
                    fuel_opts = ["Petrol", "Diesel", "Electric", "Hybrid"]
                    car_fuel = str(selected_car.get("Fuel_Type", "Petrol")).strip()
                    fuel_idx = fuel_opts.index(car_fuel) if car_fuel in fuel_opts else 0
                    u_fuel_type = st.selectbox("Fuel Type", fuel_opts, index=fuel_idx)

                    status_opts = ["Available", "Booked", "Reserved", "Sold", "Maintenance", "Under Service"]
                    car_status = str(selected_car.get("Status", "Available")).strip()
                    status_idx = status_opts.index(car_status) if car_status in status_opts else 0
                    u_status = st.selectbox("Status", status_opts, index=status_idx)

                    try:
                        p_val = float(selected_car.get("Price", 0.0))
                    except Exception:
                        p_val = 50000.0
                    u_price = st.number_input("Price", min_value=0.0, value=p_val, step=50000.0)

                upd_btn = st.form_submit_button("💾 Save Changes", use_container_width=True)
                if upd_btn:
                    upd_data = {
                        "car_id": selected_car["Car ID"],
                        "brand": u_brand.strip(),
                        "model": u_model.strip(),
                        "year": int(u_year),
                        "fuel_type": u_fuel_type,
                        "status": u_status,
                        "price": float(u_price)
                    }
                    try:
                        res = requests.post(f"{API_BASE_URL}/update_car", json=upd_data, timeout=10)
                        if res.status_code == 200:
                            st.success("Vehicle Updated Successfully! ✅")
                            st.rerun()
                        else:
                            st.error(f"Error ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Error updating car: {e}")
        else:
            st.info("No vehicles available to update.")

    # 3. DELETE CAR
    with tab_delete:
        pl.lovable_header("Delete Vehicle", "Permanently remove a vehicle from the showroom database", badge_text="Danger Zone")
        if not df.empty:
            del_options = {f"ID {row['Car ID']}: {row['Brand']} {row['Model']} ({row['Year']}) - {row['Status']}": row["Car ID"] for _, row in df.iterrows()}
            selected_del_label = st.selectbox("Select Vehicle to Delete", list(del_options.keys()), key="del_car_select")
            car_id_to_delete = del_options[selected_del_label]

            st.warning(f"⚠️ Are you sure you want to permanently delete **{selected_del_label}**?")
            if st.button("🗑️ Confirm Delete Vehicle", use_container_width=True, key="btn_del_car"):
                try:
                    res = requests.post(f"{API_BASE_URL}/delete_car", json={"car_id": car_id_to_delete}, timeout=10)
                    if res.status_code == 200:
                        st.success("Vehicle Deleted Successfully! 🗑️")
                        st.rerun()
                    else:
                        st.error(f"Error ({res.status_code}): {res.text}")
                except Exception as e:
                    st.error(f"Error deleting vehicle: {e}")
        else:
            st.info("No vehicles available to delete.")

    # 4. VIEW ALL CARS (MATCHING LOVABLE CARS.TSX)
    with tab_view:
        pl.lovable_header("Cars Inventory", "Every vehicle on the showroom floor", badge_text=f"{len(df)} Units in Fleet")
        if not df.empty:
            # Top 4 featured cars cards (Lovable design)
            st.markdown("<p class='stat-label' style='margin-bottom: 12px;'>Featured Showroom Vehicles</p>", unsafe_allow_html=True)
            top_cars = df.head(min(len(df), 4))
            cols = st.columns(len(top_cars))
            for i, col in enumerate(cols):
                c = top_cars.iloc[i]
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
                        fuel=str(c.get("Fuel_Type", "")),
                        price=p_val,
                        status=str(c.get("Status", "Available"))
                    )

            st.write("")
            pl.render_data_table(df, caption="Complete Vehicle Inventory", status_col="Status")
        else:
            st.info("No vehicles in inventory.")


