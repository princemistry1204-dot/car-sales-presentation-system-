import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import datetime
import page_layout as pl

def page_config():
    current_user = st.session_state.get("user", {})
    username = current_user.get("username", "User") if isinstance(current_user, dict) else "User"
    role = st.session_state.get("role", "user")

    if role == "admin":
        options = [
            "Dashboard",
            "AI Prediction",
            "Cars",
            "Customer",
            "Booking",
            "Employees",
            "Payments",
            "🤖 AI Price Estimator",
            "🏪 Marketplace Admin"
        ]
    else:
        options = [
            "🚘 My Purchased Cars",
            "🏎️ Showroom Fleet",
            "🤝 Buyer Marketplace",
            "🏷️ Sell Your Car",
            "📋 My Listed Cars",
            "💬 Interested Buyers",
            "🤖 AI Price Estimator",
            "🔔 Notifications",
            "📊 Showroom Performance"
        ]

    setting = st.sidebar.radio(
        "Navigation",
        options
    )

    # Lovable user info panel at bottom of sidebar
    role_display = "admin · Showroom HQ" if role == "admin" else f"{username} · Buyer Portal"
    st.sidebar.html(f"""
    <div class="sidebar-user-panel">
        <div class="sidebar-user-title">Signed in as</div>
        <div class="sidebar-user-name">{role_display}</div>
    </div>
    """)

    st.sidebar.write("")
    if st.sidebar.button("🚪 Sign out", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.pop("user", None)
        st.session_state.pop("role", None)
        st.rerun()

    return setting


def show_demand_forecast():
    pl.lovable_header("AI Demand Forecasting", "Forecasted sales demand and model precision per vehicle", badge_text="Live ML Pipeline")

    try:
        res = requests.get("http://127.0.0.1:5000/predict_all_cars", timeout=10)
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


def cars_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ Add Car",
        "✏️ Update Car",
        "🗑️ Delete Car",
        "📋 View All Cars"
    ])

    # Fetch cars for update/delete/view
    try:
        response = requests.get("http://127.0.0.1:5000/get_cars", timeout=10)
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
                        res = requests.post("http://127.0.0.1:5000/add_car", json=car_data, timeout=10)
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
                        res = requests.post("http://127.0.0.1:5000/update_car", json=upd_data, timeout=10)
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
                    res = requests.post("http://127.0.0.1:5000/delete_car", json={"car_id": car_id_to_delete}, timeout=10)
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


def customer_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ Add Customer",
        "✏️ Update Customer",
        "🗑️ Delete Customer",
        "📋 View All Customers"
    ])

    try:
        res = requests.get("http://127.0.0.1:5000/get_customers", timeout=10)
        customers = res.json()
        if customers and len(customers[0]) == 5:
            df = pd.DataFrame(customers, columns=["Customer ID", "Name", "Phone", "Email", "Driving License"])
        else:
            df = pd.DataFrame(customers)
    except Exception:
        df = pd.DataFrame(columns=["Customer ID", "Name", "Phone", "Email", "Driving License"])

    with tab_add:
        pl.lovable_header("Register New Customer", "Expand your client base by adding new customers", badge_text="CRM Portal")
        with st.form("add_customer_form"):
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Full Name", placeholder="e.g. Aarav Sheth")
                phone = st.text_input("Phone Number", placeholder="e.g. +91 98200 11223")
            with c2:
                email = st.text_input("Email Address", placeholder="e.g. aarav@example.com")
                dl = st.text_input("Driving License", placeholder="e.g. DL12345")

            btn = st.form_submit_button("➕ Register Customer", use_container_width=True)
            if btn:
                if not name or not email:
                    st.warning("Please provide customer name and email.")
                else:
                    cust_data = {
                        "name": name.strip(),
                        "cust_phone": phone.strip(),
                        "email": email.strip(),
                        "driving_license": dl.strip()
                    }
                    try:
                        res = requests.post("http://127.0.0.1:5000/add_customer", json=cust_data, timeout=10)
                        st.success("Customer Registered Successfully! 👤")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error registering customer: {e}")

    with tab_update:
        pl.lovable_header("Update Customer Profile", "Manage and update customer contact information", badge_text="CRM Portal")
        if not df.empty:
            opts = {f"ID {row['Customer ID']}: {row['Name']} ({row['Email']})": row for _, row in df.iterrows()}
            selected = st.selectbox("Select Customer to Update", list(opts.keys()), key="upd_cust_sel")
            c_data = opts[selected]

            with st.form("upd_cust_form"):
                c1, c2 = st.columns(2)
                with c1:
                    u_name = st.text_input("Full Name", value=str(c_data["Name"]))
                    u_phone = st.text_input("Phone Number", value=str(c_data["Phone"]))
                with c2:
                    u_email = st.text_input("Email Address", value=str(c_data["Email"]))
                    u_dl = st.text_input("Driving License", value=str(c_data.get("Driving License", "")))

                if st.form_submit_button("💾 Save Changes", use_container_width=True):
                    upd_payload = {
                        "cust_id": c_data["Customer ID"],
                        "name": u_name.strip(),
                        "cust_phone": u_phone.strip(),
                        "email": u_email.strip(),
                        "driving_license": u_dl.strip()
                    }
                    try:
                        res = requests.post("http://127.0.0.1:5000/update_customer", json=upd_payload, timeout=10)
                        st.success("Customer Profile Updated! ✅")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error updating customer: {e}")
        else:
            st.info("No customers available.")

    with tab_delete:
        pl.lovable_header("Delete Customer Record", "Permanently remove a customer from the database", badge_text="CRM Portal")
        if not df.empty:
            del_opts = {f"ID {row['Customer ID']}: {row['Name']}": row["Customer ID"] for _, row in df.iterrows()}
            sel_del = st.selectbox("Select Customer to Delete", list(del_opts.keys()), key="del_cust_sel")
            if st.button("🗑️ Confirm Delete Customer", use_container_width=True):
                try:
                    res = requests.post("http://127.0.0.1:5000/delete_customer", json={"cust_id": del_opts[sel_del]}, timeout=10)
                    st.success("Customer Deleted! 🗑️")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.info("No customers to delete.")

    with tab_view:
        pl.lovable_header("Customer Directory", "Complete client contact directory and relationship history", badge_text=f"{len(df)} Active Clients")
        pl.render_data_table(df, caption="Customer Registry")


def employee_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ Add Staff",
        "✏️ Update Staff",
        "🗑️ Delete Staff",
        "📋 View All Staff"
    ])

    try:
        res = requests.get("http://127.0.0.1:5000/get_employees", timeout=10)
        employees = res.json()
        if employees and len(employees[0]) == 5:
            df = pd.DataFrame(employees, columns=["Employee ID", "Name", "Role", "Phone", "Salary"])
        else:
            df = pd.DataFrame(employees)
    except Exception:
        df = pd.DataFrame(columns=["Employee ID", "Name", "Role", "Phone", "Salary"])

    with tab_add:
        pl.lovable_header("Onboard Staff Member", "Add new dealership personnel and role designations", badge_text="HR Management")
        with st.form("add_emp_form"):
            c1, c2 = st.columns(2)
            with c1:
                e_name = st.text_input("Staff Name", placeholder="e.g. Priya Nair")
                e_role = st.selectbox("Designation / Role", ["Sales Lead", "Sales Executive", "Finance Advisor", "Delivery Manager", "Showroom Admin", "Manager"])
            with c2:
                e_phone = st.text_input("Phone Number", placeholder="e.g. +91 98200 44556")
                e_salary = st.number_input("Monthly Salary (INR)", min_value=0.0, value=85000.0, step=5000.0)

            if st.form_submit_button("➕ Add Staff Member", use_container_width=True):
                if not e_name:
                    st.warning("Please provide staff name.")
                else:
                    emp_data = {
                        "emp_name": e_name.strip(),
                        "position": e_role,
                        "emp_phone": e_phone.strip(),
                        "salary": float(e_salary)
                    }
                    try:
                        res = requests.post("http://127.0.0.1:5000/add_employee", json=emp_data, timeout=10)
                        st.success("Staff Member Added! 🧑‍💼")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

    with tab_update:
        pl.lovable_header("Update Staff Profile", "Update employee designations, contact, or salary records", badge_text="HR Management")
        if not df.empty:
            opts = {f"ID {row['Employee ID']}: {row['Name']} ({row['Role']})": row for _, row in df.iterrows()}
            sel = st.selectbox("Select Employee to Update", list(opts.keys()), key="upd_emp_sel")
            row = opts[sel]
            with st.form("upd_emp_form"):
                c1, c2 = st.columns(2)
                with c1:
                    u_name = st.text_input("Staff Name", value=str(row["Name"]))
                    u_role = st.text_input("Designation", value=str(row["Role"]))
                with c2:
                    u_phone = st.text_input("Phone", value=str(row["Phone"]))
                    try:
                        sal_val = float(row.get("Salary", 50000.0))
                    except Exception:
                        sal_val = 50000.0
                    u_salary = st.number_input("Salary", min_value=0.0, value=sal_val, step=5000.0)

                if st.form_submit_button("💾 Save Employee Changes", use_container_width=True):
                    upd_emp = {
                        "emp_id": row["Employee ID"],
                        "emp_name": u_name.strip(),
                        "position": u_role.strip(),
                        "emp_phone": u_phone.strip(),
                        "salary": float(u_salary)
                    }
                    try:
                        res = requests.post("http://127.0.0.1:5000/update_employee", json=upd_emp, timeout=10)
                        st.success("Employee Profile Updated! ✅")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
        else:
            st.info("No employees recorded.")

    with tab_delete:
        pl.lovable_header("Delete Staff Record", "Remove staff credentials and database entry", badge_text="HR Management")
        if not df.empty:
            del_opts = {f"ID {row['Employee ID']}: {row['Name']}": row["Employee ID"] for _, row in df.iterrows()}
            sel_del = st.selectbox("Select Employee to Delete", list(del_opts.keys()), key="del_emp_sel")
            if st.button("🗑️ Confirm Delete Employee", use_container_width=True):
                try:
                    res = requests.post("http://127.0.0.1:5000/delete_employee", json={"emp_id": del_opts[sel_del]}, timeout=10)
                    st.success("Employee Removed! 🗑️")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.info("No employees to delete.")

    with tab_view:
        pl.lovable_header("Staff Directory", "Comprehensive showroom executive and branch roster", badge_text=f"{len(df)} Active Staff")
        pl.render_data_table(df, caption="Personnel Directory")


def booking_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ New Booking",
        "✏️ Update Booking",
        "🗑️ Delete Booking",
        "📋 All Bookings"
    ])

    try:
        res = requests.get("http://127.0.0.1:5000/get_bookings", timeout=10)
        bookings_data = res.json()
        if bookings_data and len(bookings_data[0]) == 7:
            df = pd.DataFrame(bookings_data, columns=["Booking ID", "Customer ID", "Car ID", "Employee ID", "Date", "Amount", "Status"])
        else:
            df = pd.DataFrame(bookings_data)
    except Exception:
        df = pd.DataFrame(columns=["Booking ID", "Customer ID", "Car ID", "Employee ID", "Date", "Amount", "Status"])

    with tab_add:
        pl.lovable_header("Create New Booking", "Assign a vehicle to a customer and schedule delivery", badge_text="Dispatch")
        with st.form("add_booking_form"):
            c1, c2 = st.columns(2)
            with c1:
                cust_id = st.number_input("Customer ID", min_value=1, value=1, step=1)
                car_id = st.number_input("Car ID", min_value=1, value=1, step=1)
                b_amount = st.number_input("Total Amount", min_value=0.0, value=1500000.0, step=50000.0)
            with c2:
                emp_id = st.number_input("Handled by Employee ID", min_value=1, value=1, step=1)
                b_date = st.date_input("Booking Date", value=datetime.date.today())
                b_status = st.selectbox("Booking Status", ["Confirmed", "Pending", "Processing", "Cancelled"])

            if st.form_submit_button("➕ Schedule Booking", use_container_width=True):
                data = {
                    "cust_id": int(cust_id),
                    "car_id": int(car_id),
                    "emp_id": int(emp_id),
                    "book_date": str(b_date),
                    "book_amount": float(b_amount),
                    "book_status": b_status
                }
                try:
                    res = requests.post("http://127.0.0.1:5000/add_booking", json=data, timeout=10)
                    st.success("Booking Created Successfully! 📅")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    with tab_update:
        pl.lovable_header("Update Booking Details", "Modify delivery schedule and booking fulfillment status", badge_text="Dispatch")
        if not df.empty:
            opts = {f"Booking #{row['Booking ID']}: Cust #{row['Customer ID']} (Car #{row['Car ID']}) - {row['Status']}": row for _, row in df.iterrows()}
            sel = st.selectbox("Select Booking to Update", list(opts.keys()), key="upd_bk_sel")
            row = opts[sel]
            with st.form("upd_bk_form"):
                status_choices = ["Confirmed", "Pending", "Processing", "Cancelled", "Delivered"]
                cur_status = str(row.get("Status", "Confirmed")).strip()
                s_idx = status_choices.index(cur_status) if cur_status in status_choices else 0
                u_status = st.selectbox("Status", status_choices, index=s_idx)

                if st.form_submit_button("💾 Save Booking Status", use_container_width=True):
                    try:
                        res = requests.post("http://127.0.0.1:5000/update_booking", json={
                            "booking_id": row["Booking ID"],
                            "cust_id": row["Customer ID"],
                            "car_id": row["Car ID"],
                            "emp_id": row["Employee ID"],
                            "book_date": row["Date"],
                            "book_amount": row["Amount"],
                            "book_status": u_status
                        }, timeout=10)
                        st.success("Booking Updated! ✅")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
        else:
            st.info("No bookings available.")

    with tab_delete:
        pl.lovable_header("Cancel / Delete Booking", "Remove an active booking record from the schedule", badge_text="Dispatch")
        if not df.empty:
            del_opts = {f"Booking #{row['Booking ID']}: Cust #{row['Customer ID']} (Car #{row['Car ID']})": row["Booking ID"] for _, row in df.iterrows()}
            sel_del = st.selectbox("Select Booking to Delete", list(del_opts.keys()), key="del_bk_sel")
            if st.button("🗑️ Confirm Delete Booking", use_container_width=True):
                try:
                    res = requests.post("http://127.0.0.1:5000/delete_booking", json={"booking_id": del_opts[sel_del]}, timeout=10)
                    st.success("Booking Deleted! 🗑️")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.info("No bookings to delete.")

    with tab_view:
        pl.lovable_header("Booking Management", "Reservations and scheduled vehicle dispatches across branches", badge_text=f"{len(df)} Bookings")
        pl.render_data_table(df, caption="All Bookings", status_col="Status")


def payment_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ Record Payment",
        "✏️ Update Payment",
        "🗑️ Delete Payment",
        "📋 Payment Ledger"
    ])

    try:
        res = requests.get("http://127.0.0.1:5000/get_payments", timeout=10)
        payments_data = res.json()
        if payments_data and len(payments_data[0]) == 6:
            df = pd.DataFrame(payments_data, columns=["Payment ID", "Booking ID", "Date", "Amount", "Method", "Status"])
        else:
            df = pd.DataFrame(payments_data)
    except Exception:
        df = pd.DataFrame(columns=["Payment ID", "Booking ID", "Date", "Amount", "Method", "Status"])

    with tab_add:
        pl.lovable_header("Record New Payment", "Log a financial transaction for a vehicle booking", badge_text="Finance HQ")
        with st.form("add_payment_form"):
            c1, c2 = st.columns(2)
            with c1:
                b_id = st.number_input("Booking ID", min_value=1, value=1, step=1)
                p_amount = st.number_input("Payment Amount", min_value=0.0, value=1500000.0, step=50000.0)
            with c2:
                p_method = st.selectbox("Payment Method", ["Finance", "Credit Card", "Debit Card", "Bank Transfer", "Cash"])
                p_status = st.selectbox("Payment Status", ["Completed", "Processing", "Failed", "Refunded"])

            if st.form_submit_button("💳 Log Payment Transaction", use_container_width=True):
                data = {
                    "booking_id": int(b_id),
                    "payment_date": str(datetime.date.today()),
                    "payment_amount": float(p_amount),
                    "payment_method": p_method,
                    "payment_status": p_status
                }
                try:
                    res = requests.post("http://127.0.0.1:5000/add_payment", json=data, timeout=10)
                    st.success("Payment Recorded Successfully! 💳")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    with tab_update:
        pl.lovable_header("Update Payment Record", "Correct payment status, method, or settlement details", badge_text="Finance HQ")
        if not df.empty:
            opts = {f"Payment #{row['Payment ID']}: Booking #{row['Booking ID']} (₹{row['Amount']:,.0f}) - {row['Status']}": row for _, row in df.iterrows()}
            sel = st.selectbox("Select Payment to Update", list(opts.keys()), key="upd_pay_sel")
            row = opts[sel]
            with st.form("upd_pay_form"):
                p_choices = ["Completed", "Processing", "Failed", "Refunded"]
                cur_status = str(row.get("Status", "Completed")).strip()
                p_idx = p_choices.index(cur_status) if cur_status in p_choices else 0
                u_status = st.selectbox("Status", p_choices, index=p_idx)

                if st.form_submit_button("💾 Save Payment Status", use_container_width=True):
                    try:
                        res = requests.post("http://127.0.0.1:5000/update_payment", json={"payment_id": row["Payment ID"], "payment_status": u_status}, timeout=10)
                        st.success("Payment Updated! ✅")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
        else:
            st.info("No payments recorded.")

    with tab_delete:
        pl.lovable_header("Delete Payment Record", "Remove a duplicate or void transaction entry", badge_text="Finance HQ")
        if not df.empty:
            del_opts = {f"Payment #{row['Payment ID']}: Booking #{row['Booking ID']}": row["Payment ID"] for _, row in df.iterrows()}
            sel_del = st.selectbox("Select Payment to Delete", list(del_opts.keys()), key="del_pay_sel")
            if st.button("🗑️ Confirm Delete Payment", use_container_width=True):
                try:
                    res = requests.post("http://127.0.0.1:5000/delete_payment", json={"payment_id": del_opts[sel_del]}, timeout=10)
                    st.success("Payment Deleted! 🗑️")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.info("No payments to delete.")

    with tab_view:
        pl.lovable_header("Payment Transactions", "Complete financial ledger and settlement records", badge_text=f"{len(df)} Transactions")
        pl.render_data_table(df, caption="Payment Ledger", status_col="Status")


# =========================================================
# LOVABLE ADMIN DASHBOARD (MATCHING DASHBOARD.TSX)
# =========================================================
def dashboard():
    # 1. TOP STAT CARDS - all values computed live from the backend
    metrics = {}
    n_customers = 0
    try:
        m_res = requests.get("http://127.0.0.1:5000/get_showroom_metrics", timeout=5)
        metrics = m_res.json()
    except Exception:
        metrics = {}
    try:
        c_res = requests.get("http://127.0.0.1:5000/get_customers", timeout=5)
        cust = c_res.json()
        n_customers = len(cust) if isinstance(cust, list) else 0
    except Exception:
        n_customers = 0

    total_cars_val = metrics.get("total_cars", 0)
    avail_val = metrics.get("available_cars", 0)
    sold_val = metrics.get("sold_cars", 0)
    revenue_val = metrics.get("total_revenue", 0)
    bookings_val = metrics.get("total_bookings", 0)
    conversion = round(sold_val / total_cars_val * 100, 1) if total_cars_val else 0.0

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        pl.lovable_stat_card("Cars in stock", str(total_cars_val), delta=f"{avail_val} available", icon="🚘")
    with col2:
        pl.lovable_stat_card("Active customers", str(n_customers), delta="Registered buyers", icon="👥")
    with col3:
        pl.lovable_stat_card("Revenue (completed)", f"₹{revenue_val:,.0f}", delta="Settled payments", icon="💳")
    with col4:
        pl.lovable_stat_card("Conversion rate", f"{conversion}%", delta=f"{bookings_val} bookings", icon="📈")

    st.write("")

    # 2. CHARTS SECTION (2 COLS LEFT: SALES VS BOOKINGS AREA, 1 COL RIGHT: FUEL TYPE MIX DONUT)
    chart_left, chart_right = st.columns([2, 1])

    with chart_left:
        st.html("""
        <div class="panel-header" style="margin-bottom: 8px;">
            <div>
                <p class="panel-title">Sales vs bookings</p>
                <p class="panel-subtitle">Last 7 months showroom activity</p>
            </div>
        </div>
        """)

        months = []
        sales_units = []
        booking_units = []
        bookings_available = False

        try:
            bk_res = requests.get("http://127.0.0.1:5000/get_bookings", timeout=10)
            bk_rows = bk_res.json()
            if bk_rows and len(bk_rows[0]) == 7:
                bk_df = pd.DataFrame(bk_rows, columns=["Booking ID", "Customer ID", "Car ID", "Employee ID", "Date", "Amount", "Status"])
                bk_df["Date"] = pd.to_datetime(bk_df["Date"], errors="coerce")
                bk_df = bk_df.dropna(subset=["Date"])
                if not bk_df.empty:
                    last_month = bk_df["Date"].max().to_period("M")
                    period_range = pd.period_range(end=last_month, periods=7, freq="M")
                    bk_df["Month"] = bk_df["Date"].dt.to_period("M")
                    bookings_counts = bk_df.groupby("Month").size()
                    sales_mask = bk_df["Status"].astype(str).str.lower().isin(["delivered", "confirmed"])
                    sales_counts = bk_df[sales_mask].groupby("Month").size()
                    months = pd.period_range(end=last_month, periods=7, freq="M").strftime("%b").tolist()
                    booking_units = [int(bookings_counts.get(p, 0)) for p in period_range]
                    sales_units = [int(sales_counts.get(p, 0)) for p in period_range]
                    bookings_available = True
        except Exception:
            bookings_available = False

        if not bookings_available:
            st.info("No booking data yet — the trend chart will populate once bookings exist.")
        else:
            fig_area = go.Figure()
            fig_area.add_trace(go.Scatter(
                x=months,
                y=booking_units,
                mode='lines',
                name='Bookings',
                line=dict(color='#f59e0b', width=2.5, shape='spline'),
                fill='tozeroy',
                fillcolor='rgba(245, 158, 11, 0.12)',
                hovertemplate="<b>%{x}</b><br>Bookings: %{y} units<extra></extra>"
            ))
            fig_area.add_trace(go.Scatter(
                x=months,
                y=sales_units,
                mode='lines',
                name='Sales',
                line=dict(color='#3b82f6', width=2.5, shape='spline'),
                fill='tozeroy',
                fillcolor='rgba(59, 130, 246, 0.22)',
                hovertemplate="<b>%{x}</b><br>Sales: %{y} units<extra></extra>"
            ))

            fig_area.update_layout(
                template="plotly_dark",
                height=300,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter, sans-serif", color="#94a3b8"),
                margin=dict(l=10, r=10, t=10, b=10),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                ),
                xaxis=dict(
                    showgrid=False,
                    zeroline=False,
                    tickfont=dict(size=12)
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor="rgba(255, 255, 255, 0.05)",
                    zeroline=False,
                    tickfont=dict(size=12)
                )
            )
            st.plotly_chart(fig_area, use_container_width=True, config={"displayModeBar": False})

    with chart_right:
        st.html("""
        <div class="panel-header" style="margin-bottom: 8px;">
            <div>
                <p class="panel-title">Fuel type mix</p>
                <p class="panel-subtitle">Share of units sold</p>
            </div>
        </div>
        """)

        fuel_data = []

        try:
            cars_res = requests.get("http://127.0.0.1:5000/get_cars", timeout=10)
            cars_rows = cars_res.json()
            if cars_rows and len(cars_rows[0]) == 7:
                cars_df = pd.DataFrame(cars_rows, columns=["Car ID", "Brand", "Model", "Year", "Fuel_Type", "Status", "Price"])
                sold_mask = cars_df["Status"].astype(str).str.lower() == "sold"
                fuel_pool = cars_df[sold_mask] if sold_mask.any() else cars_df
                fuel_counts = fuel_pool["Fuel_Type"].astype(str).str.strip().value_counts()
                if not fuel_counts.empty:
                    fuel_palette = {"Petrol": "#3b82f6", "Diesel": "#38bdf8", "Electric": "#f59e0b", "Hybrid": "#10b981"}
                    fuel_total_live = float(fuel_counts.sum())
                    fuel_data = [
                        {"name": str(fuel), "value": round(int(count) / fuel_total_live * 100), "color": fuel_palette.get(str(fuel), "#38bdf8")}
                        for fuel, count in fuel_counts.items()
                    ]
        except Exception:
            fuel_data = []

        if not fuel_data:
            st.info("No vehicle data yet — fuel mix will appear once inventory exists.")
        else:
            fig_pie = go.Figure(data=[go.Pie(
                labels=[f["name"] for f in fuel_data],
                values=[f["value"] for f in fuel_data],
                hole=0.58,
                marker=dict(colors=[f["color"] for f in fuel_data]),
                textinfo='none',
                hoverinfo='label+percent',
                hovertemplate="<b>%{label}</b>: %{value}%<extra></extra>"
            )])

            fig_pie.update_layout(
                template="plotly_dark",
                height=210,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=5, r=5, t=5, b=5),
                showlegend=False
            )
            st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})

            fuel_total = sum(f["value"] for f in fuel_data) or 1
            legend_items = "".join([
                f'<li style="display: flex; justify-content: space-between; align-items: center; font-size: 12px; margin-bottom: 6px;">'
                f'<span style="display: flex; align-items: center; gap: 8px; color: #94a3b8;">'
                f'<span style="width: 8px; height: 8px; border-radius: 50%; background: {f["color"]};"></span>{f["name"]}'
                f'</span>'
                f'<span style="font-weight: 600; color: #f8fafc;">{f["value"] / fuel_total * 100:.0f}%</span>'
                f'</li>'
                for f in fuel_data
            ])
            st.html(f'<ul style="list-style: none; padding: 0; margin: 8px 0 0 0;">{legend_items}</ul>')

    st.write("")

    # 2b. INVENTORY ANALYTICS - all charts computed live from /get_cars
    _dashboard_inventory_charts()

    # 3. RECENT BOOKINGS TABLE
    view_df = pd.DataFrame()
    try:
        res = requests.get("http://127.0.0.1:5000/select", timeout=10)
        data = res.json()
        if data:
            df = pd.DataFrame(data, columns=[
                "Customer", "Brand", "Model", "Fuel", "Booking_Date",
                "Status", "Amount", "Payment_Method", "Payment_Status", "Agent"
            ])
            df["Vehicle"] = df["Brand"] + " " + df["Model"]
            df["Booking_Date"] = pd.to_datetime(df["Booking_Date"], errors="coerce")
            df = df.sort_values("Booking_Date", ascending=False)
            view_df = df[["Customer", "Vehicle", "Amount", "Status"]].copy()
            view_df["Amount"] = view_df["Amount"].fillna(0)
    except Exception:
        view_df = pd.DataFrame()

    pl.render_data_table(view_df, caption="Recent Bookings & Order Activity", status_col="Status")


def _dashboard_inventory_charts():
    """Live inventory + revenue analytics for the admin dashboard."""
    cars_df = pd.DataFrame()
    try:
        res = requests.get("http://127.0.0.1:5000/get_cars", timeout=10)
        rows = res.json()
        if rows and len(rows[0]) == 7:
            cars_df = pd.DataFrame(rows, columns=["Car ID", "Brand", "Model", "Year", "Fuel_Type", "Status", "Price"])
    except Exception:
        cars_df = pd.DataFrame()

    if cars_df.empty:
        st.info("No inventory data — analytics charts will appear once vehicles are added.")
        return

    st.markdown("<p class='stat-label' style='margin: 8px 0 12px 0;'>Inventory & Revenue Analytics</p>", unsafe_allow_html=True)

    def _panel(title, subtitle=""):
        st.html(f"""
        <div class="panel-header" style="margin-bottom: 8px;">
            <div>
                <p class="panel-title">{title}</p>
                <p class="panel-subtitle">{subtitle}</p>
            </div>
        </div>
        """)

    def _base_layout(fig, height=260):
        fig.update_layout(
            template="plotly_dark", height=height,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", color="#94a3b8"),
            margin=dict(l=10, r=10, t=10, b=10),
            coloraxis_showscale=False,
        )
        return fig

    row1 = st.columns(2)
    with row1[0]:
        _panel("Vehicles by brand", "Live fleet distribution")
        brand_counts = cars_df["Brand"].astype(str).str.strip().value_counts().reset_index()
        brand_counts.columns = ["Brand", "Count"]
        fig = px.bar(brand_counts, x="Brand", y="Count", color="Count",
                     color_continuous_scale=["#3b82f6", "#38bdf8"], text="Count")
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_xaxes(tickangle=-30)
        st.plotly_chart(_base_layout(fig), use_container_width=True, config={"displayModeBar": False})
    with row1[1]:
        _panel("Inventory by year", "Model year distribution")
        year_counts = cars_df["Year"].astype(int).value_counts().sort_index().reset_index()
        year_counts.columns = ["Year", "Count"]
        fig = px.bar(year_counts, x="Year", y="Count", color="Count",
                     color_continuous_scale=["#10b981", "#38bdf8"], text="Count")
        fig.update_traces(textposition="outside", cliponaxis=False)
        st.plotly_chart(_base_layout(fig), use_container_width=True, config={"displayModeBar": False})

    row2 = st.columns(2)
    with row2[0]:
        _panel("Average price by brand", "Showroom pricing (₹)")
        avg_price = cars_df.groupby("Brand")["Price"].mean().reset_index().sort_values("Price")
        avg_price.columns = ["Brand", "AvgPrice"]
        fig = px.bar(avg_price, x="AvgPrice", y="Brand", orientation="h", color="AvgPrice",
                     color_continuous_scale=["#f59e0b", "#f97316"],
                     labels={"AvgPrice": "Avg Price (₹)", "Brand": ""}, text_auto=".2s")
        st.plotly_chart(_base_layout(fig), use_container_width=True, config={"displayModeBar": False})
    with row2[1]:
        _panel("Fleet status distribution", "Available vs sold vs other")
        status_counts = cars_df["Status"].astype(str).str.strip().value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        colors = {"Available": "#10b981", "Sold": "#3b82f6", "Booked": "#f59e0b",
                  "Reserved": "#38bdf8", "Maintenance": "#94a3b8", "Under Service": "#94a3b8"}
        fig = px.pie(status_counts, names="Status", values="Count", hole=0.55,
                     color="Status", color_discrete_map=colors)
        fig.update_traces(textinfo="percent+label")
        st.plotly_chart(_base_layout(fig, 260), use_container_width=True, config={"displayModeBar": False})

    # Monthly revenue from payments
    try:
        p_res = requests.get("http://127.0.0.1:5000/get_payments", timeout=10)
        p_rows = p_res.json()
        if p_rows and len(p_rows[0]) == 6:
            pay_df = pd.DataFrame(p_rows, columns=["Payment ID", "Booking ID", "Date", "Amount", "Method", "Status"])
            pay_df["Date"] = pd.to_datetime(pay_df["Date"], errors="coerce")
            pay_df = pay_df.dropna(subset=["Date"])
            completed = pay_df[pay_df["Status"].astype(str).str.lower() == "completed"]
            if not completed.empty:
                completed = completed.copy()
                completed["Month"] = completed["Date"].dt.to_period("M").astype(str)
                rev = completed.groupby("Month")["Amount"].sum().reset_index()
                _panel("Monthly revenue", "Completed payments only")
                fig = px.bar(rev, x="Month", y="Amount", color="Amount",
                             color_continuous_scale=["#3b82f6", "#10b981"],
                             labels={"Amount": "Revenue (₹)", "Month": ""}, text_auto=".2s")
                st.plotly_chart(_base_layout(fig), use_container_width=True, config={"displayModeBar": False})
    except Exception:
        pass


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
        res_cars = requests.get("http://127.0.0.1:5000/get_cars", timeout=10)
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
        res_pred = requests.get("http://127.0.0.1:5000/predict_all_cars", timeout=10)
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
        import ml_predictor as mlp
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
                    import ml_predictor as mlp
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
# BUYER / USER SPECIFIC VIEWS
# =========================================================
def buyer_purchased_cars():
    current_user = st.session_state.get("user", {})
    username = current_user.get("username", "Buyer") if isinstance(current_user, dict) else "Buyer"
    user_id = current_user.get("id") if isinstance(current_user, dict) else None

    pl.lovable_header("My Vehicle Portfolio", "Your personal purchased and booked car portfolio", badge_text="Buyer Hub")

    try:
        res = requests.get("http://127.0.0.1:5000/get_user_cars", params={"user_id": user_id}, timeout=10)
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
        res = requests.get("http://127.0.0.1:5000/get_cars", timeout=10)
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
        m_res = requests.get("http://127.0.0.1:5000/get_showroom_metrics", timeout=10)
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


def get_total_vehicles():
    try:
        res = requests.get("http://127.0.0.1:5000/total_vehicles", timeout=5)
        return res.json().get("total_vehicles", 0)
    except Exception:
        return 0
