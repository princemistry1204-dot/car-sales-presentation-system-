import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import datetime


def page_config():

    st.sidebar.markdown(
        "### 🚘 AutoDrive"
    )

    current_user = st.session_state.get("user", {})
    username = current_user.get("username", "User") if isinstance(current_user, dict) else "User"
    role = st.session_state.get("role", "user")

    if role == "admin":
        st.sidebar.markdown(f"**Welcome, {username}** 🛡️ *(Admin)*")
        options = [
            "Dashboard",
            "Cars",
            "Customer",
            "Booking",
            "Employees",
            "Payments"
        ]
    else:
        st.sidebar.markdown(f"**Welcome, {username}** 👤 *(Buyer)*")
        options = [
            "🚘 My Purchased Cars",
            "🏎️ Showroom Fleet",
            "📊 Showroom Performance"
        ]

    setting = st.sidebar.radio(
        "Navigation",
        options
    )

    st.sidebar.divider()

    if st.sidebar.button(
        "🚪 Logout",
        use_container_width=True
    ):

        st.session_state.logged_in = False

        st.session_state.pop(
            "user",
            None
        )
        st.session_state.pop(
            "role",
            None
        )

        st.rerun()

    return setting

def show_demand_forecast():
    st.html("""
    <div class="section-header">
        <div class="section-line"></div>
        <div class="section-title">🔮 Future Demand Forecast</div>
    </div>
    """)

    try:
        res = requests.get("http://127.0.0.1:5000/predict_all_cars", timeout=10)
        if res.status_code == 200:
            predictions = res.json()
            if predictions:
                df = pd.DataFrame(predictions)
                
                # Group by Brand + Model to handle duplicates and aggregate percentages
                df_grouped = df.groupby(['brand', 'model']).agg({
                    'percentage': 'mean',  # Take average percentage for duplicates
                    'accuracy': 'first'    # Take first accuracy value
                }).reset_index()
                
                df_grouped = df_grouped.sort_values(by="percentage", ascending=False)
                df_grouped["Car"] = df_grouped["brand"] + " " + df_grouped["model"]

                accuracy = df_grouped["accuracy"].iloc[0]

                # BEAUTIFIED ACCURACY CARD
                st.markdown(f"""
                <div class="stat-card" style="display: inline-block; min-width: 200px; border: 1px solid rgba(59, 130, 246, 0.3); background: linear-gradient(145deg, #111827, #0b111c);">
                    <div class="stat-label" style="color: #60a5fa;">Model Precision</div>
                    <div class="stat-value" style="color: #ffffff; font-size: 24px;">{accuracy:.2%} Accuracy</div>
                </div>
                """, unsafe_allow_html=True)
                st.write("")

                # IMPROVED CHART DESIGN
                fig = px.bar(
                    df_grouped,
                    x="Car",
                    y="percentage",
                    text="percentage",
                    color="percentage",
                    color_continuous_scale="Blues",
                    labels={"percentage": "Probability of Sale (%)", "Car": "Vehicle"},
                )

                fig.update_layout(
                    template="plotly_dark",
                    height=450,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Inter, Arial", color="#cbd5e1"),
                    margin=dict(l=20, r=20, t=40, b=20),
                    xaxis=dict(
                        title="Vehicle Model",
                        showgrid=False,
                        tickangle=-45
                    ),
                    yaxis=dict(
                        title="Sale Probability (%)",
                        range=[0, 110],
                        showgrid=True,
                        gridcolor="rgba(148,163,184,0.1)"
                    ),
                    coloraxis_showscale=False
                )

                fig.update_traces(
                    marker=dict(
                        line=dict(width=1, color='rgba(59, 130, 246, 0.5)')
                    ),
                    texttemplate='%{text:.1f}%',
                    textposition='outside',
                    cliponaxis=False,
                    hovertemplate="<b>%{x}</b><br>Probability: %{y:.1f}%<extra></extra>"
                )

                st.html('<div class="chart-card" style="padding: 20px; background: rgba(15, 23, 42, 0.8); border-radius: 20px; border: 1px solid #1e293b;"></div>')
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No vehicle demand data available.")
        else:
            st.error("Could not fetch demand predictions.")
    except Exception as e:
        st.error(f"Prediction Error: {e}")

def cars_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ Add Car",
        "✏️ Update Car",
        "🗑️ Delete Car",
        "📋 View All Cars"
    ])

    # 1. ADD CAR
    with tab_add:
        st.subheader("Add New Vehicle")
        with st.form("add_car_form"):
            col1, col2 = st.columns(2)
            with col1:
                brand = st.text_input("Brand", placeholder="e.g. Tesla, BMW")
                model = st.text_input("Model", placeholder="e.g. Model S, M4")
                year = st.number_input("Year", min_value=1990, max_value=2030, value=2024, step=1)
            with col2:
                fuel_type = st.selectbox("Fuel_Type", ["Petrol", "Diesel", "Electric", "Hybrid"])
                status = st.selectbox("Status", ["Available", "Sold", "Reserved", "Under Service"])
                price = st.number_input("Price ($)", min_value=0.0, value=50000.0, step=1000.0)

            add_btn = st.form_submit_button("➕ Add Vehicle", use_container_width=True)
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

    # Fetch cars for update/delete/view
    try:
        response = requests.get("http://127.0.0.1:5000/get_cars", timeout=10)
        cars = response.json()
        df = pd.DataFrame(cars, columns=["Car ID", "Brand", "Model", "Year", "Fuel_Type", "Price", "Status"])
    except Exception as e:
        st.error(f"Error fetching cars: {e}")
        df = pd.DataFrame()

    # 2. UPDATE CAR
    with tab_update:
        st.subheader("Update Vehicle Details")
        if not df.empty:
            car_options = {f"ID {row['Car ID']}: {row['Brand']} {row['Model']} ({row['Year']})": row for _, row in df.iterrows()}
            selected_car_label = st.selectbox("Select Vehicle to Update", list(car_options.keys()), key="update_car_select")
            selected_car = car_options[selected_car_label]

            with st.form("update_car_form"):
                col1, col2 = st.columns(2)
                with col1:
                    u_brand = st.text_input("Brand", value=selected_car["Brand"])
                    u_model = st.text_input("Model", value=selected_car["Model"])
                    u_year = st.number_input("Year", min_value=1990, max_value=2030, value=int(selected_car["Year"]), step=1)
                with col2:
                    fuel_opts = ["Petrol", "Diesel", "Electric", "Hybrid"]
                    fuel_idx = fuel_opts.index(selected_car["Fuel_Type"]) if selected_car["Fuel_Type"] in fuel_opts else 0
                    u_fuel_type = st.selectbox("Fuel Type", fuel_opts, index=fuel_idx)

                    status_opts = ["Available", "Sold", "Reserved", "Under Service"]
                    status_idx = status_opts.index(selected_car["Status"]) if selected_car["Status"] in status_opts else 0
                    u_status = st.selectbox("Status", status_opts, index=status_idx)
                    u_price = st.number_input("Price ($)", min_value=0.0, value=float(selected_car.get("price", 0.0)), step=1000.0)

                upd_btn = st.form_submit_button("💾 Save Changes", use_container_width=True)
                if upd_btn:
                    upd_data = {
                        "car_id": int(selected_car["Car ID"]),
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
        st.subheader("Delete Vehicle")
        if not df.empty:
            del_options = {f"ID {row['Car ID']}: {row['Brand']} {row['Model']} ({row['Year']}) - {row['Status']}": row["Car ID"] for _, row in df.iterrows()}
            selected_del_label = st.selectbox("Select Vehicle to Delete", list(del_options.keys()), key="del_car_select")
            car_id_to_delete = del_options[selected_del_label]

            st.warning(f"⚠️ Are you sure you want to permanently delete **{selected_del_label}**?")
            if st.button("🗑️ Confirm Delete Vehicle", use_container_width=True, key="btn_del_car"):
                try:
                    res = requests.post("http://127.0.0.1:5000/delete_car", json={"car_id": int(car_id_to_delete)}, timeout=10)
                    if res.status_code == 200:
                        st.success("Vehicle Deleted Successfully! 🗑️")
                        st.rerun()
                    else:
                        st.error(f"Error ({res.status_code}): {res.text}")
                except Exception as e:
                    st.error(f"Error deleting vehicle: {e}")
        else:
            st.info("No vehicles available to delete.")

    # 4. VIEW ALL CARS
    with tab_view:
        st.subheader("All Showroom Vehicles")
        if not df.empty:
            st.dataframe(df, hide_index=True, use_container_width=True)
        else:
            st.info("No vehicles in inventory.")


def customer_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ Add Customer",
        "✏️ Update Customer",
        "🗑️ Delete Customer",
        "📋 View All Customers"
    ])

    # Fetch customers
    try:
        response = requests.get("http://127.0.0.1:5000/get_customers", timeout=10)
        customers = response.json()
        df = pd.DataFrame(customers, columns=["ID", "Name", "Phone", "Email", "Driving License"])
    except Exception:
        df = pd.DataFrame()

    # 1. ADD CUSTOMER
    with tab_add:
        st.subheader("Register New Customer")
        with st.form("add_customer_form"):
            name = st.text_input("Full Name", placeholder="e.g. Alexander Pierce")
            col1, col2 = st.columns(2)
            with col1:
                cust_phone = st.text_input("Phone Number", placeholder="e.g. 9876543210")
            with col2:
                email = st.text_input("Email Address", placeholder="e.g. alex@example.com")
            driving_license = st.text_input("Driving License No", placeholder="e.g. DL-2026-XXXX")

            add_btn = st.form_submit_button("➕ Add Customer", use_container_width=True)
            if add_btn:
                if not name:
                    st.warning("Customer name is required.")
                else:
                    cust_data = {
                        "name": name.strip(),
                        "cust_phone": cust_phone.strip(),
                        "email": email.strip(),
                        "driving_license": driving_license.strip()
                    }
                    try:
                        res = requests.post("http://127.0.0.1:5000/add_customer", json=cust_data, timeout=10)
                        if res.status_code == 200:
                            st.success("Customer Registered Successfully! 👥")
                            st.rerun()
                        else:
                            st.error(f"Error ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Error registering customer: {e}")

    # 2. UPDATE CUSTOMER
    with tab_update:
        st.subheader("Update Customer Profile")
        if not df.empty:
            cust_options = {f"ID {row['ID']}: {row['Name']} ({row['Email'] or 'No Email'})": row for _, row in df.iterrows()}
            selected_cust_label = st.selectbox("Select Customer to Update", list(cust_options.keys()), key="upd_cust_select")
            selected_cust = cust_options[selected_cust_label]

            with st.form("update_customer_form"):
                u_name = st.text_input("Full Name", value=str(selected_cust["Name"]))
                col1, col2 = st.columns(2)
                with col1:
                    u_phone = st.text_input("Phone Number", value=str(selected_cust["Phone"]))
                with col2:
                    u_email = st.text_input("Email Address", value=str(selected_cust["Email"]))
                u_dl = st.text_input("Driving License No", value=str(selected_cust["Driving License"]))

                upd_btn = st.form_submit_button("💾 Save Customer Changes", use_container_width=True)
                if upd_btn:
                    upd_cust_data = {
                        "cust_id": int(selected_cust["ID"]),
                        "name": u_name.strip(),
                        "cust_phone": u_phone.strip(),
                        "email": u_email.strip(),
                        "driving_license": u_dl.strip()
                    }
                    try:
                        res = requests.post("http://127.0.0.1:5000/update_customer", json=upd_cust_data, timeout=10)
                        if res.status_code == 200:
                            st.success("Customer Updated Successfully! ✅")
                            st.rerun()
                        else:
                            st.error(f"Error ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Error updating customer: {e}")
        else:
            st.info("No customers found to update.")

    # 3. DELETE CUSTOMER
    with tab_delete:
        st.subheader("Delete Customer Record")
        if not df.empty:
            del_cust_options = {f"ID {row['ID']}: {row['Name']} ({row['Email']})": row["ID"] for _, row in df.iterrows()}
            selected_del_label = st.selectbox("Select Customer to Delete", list(del_cust_options.keys()), key="del_cust_select")
            cust_id_to_del = del_cust_options[selected_del_label]

            st.warning(f"⚠️ Are you sure you want to delete customer **{selected_del_label}**?")
            if st.button("🗑️ Confirm Delete Customer", use_container_width=True, key="btn_del_cust"):
                try:
                    res = requests.post("http://127.0.0.1:5000/delete_customer", json={"cust_id": int(cust_id_to_del)}, timeout=10)
                    if res.status_code == 200:
                        st.success("Customer Deleted Successfully! 🗑️")
                        st.rerun()
                    else:
                        st.error(f"Error ({res.status_code}): {res.text}")
                except Exception as e:
                    st.error(f"Error deleting customer: {e}")
        else:
            st.info("No customers found to delete.")

    # 4. VIEW ALL
    with tab_view:
        st.subheader("Customer Directory")
        if not df.empty:
            st.dataframe(df, hide_index=True, use_container_width=True)
        else:
            st.info("No customers in records.")


def employee_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ Add Employee",
        "✏️ Update Employee",
        "🗑️ Delete Employee",
        "📋 View All Employees"
    ])

    try:
        res = requests.get("http://127.0.0.1:5000/get_employees", timeout=10)
        employees = res.json()
        df = pd.DataFrame(employees, columns=["ID", "Name", "Position", "Phone", "Salary"])
    except Exception:
        df = pd.DataFrame()

    # 1. ADD EMPLOYEE
    with tab_add:
        st.subheader("Add New Staff Member")
        with st.form("add_emp_form"):
            emp_name = st.text_input("Employee Name", placeholder="e.g. Sarah Jenkins")
            col1, col2 = st.columns(2)
            with col1:
                position = st.selectbox("Designation / Role", [
                    "Showroom Manager",
                    "Senior Sales Executive",
                    "Sales Representative",
                    "Service Advisor",
                    "Finance Manager"
                ])
                emp_phone = st.text_input("Phone Number", placeholder="e.g. 9876543210")
            with col2:
                salary = st.number_input("Monthly Salary ($)", min_value=0.0, value=50000.0, step=1000.0)

            add_btn = st.form_submit_button("➕ Add Employee", use_container_width=True)
            if add_btn:
                if not emp_name:
                    st.warning("Employee name is required.")
                else:
                    data = {
                        "emp_name": emp_name.strip(),
                        "position": position,
                        "emp_phone": emp_phone.strip(),
                        "salary": float(salary)
                    }
                    try:
                        res = requests.post("http://127.0.0.1:5000/add_employee", json=data, timeout=10)
                        if res.status_code == 200:
                            st.success("Employee Added Successfully! 👔")
                            st.rerun()
                        else:
                            st.error(f"Error ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Error adding employee: {e}")

    # 2. UPDATE EMPLOYEE
    with tab_update:
        st.subheader("Update Staff Profile")
        if not df.empty:
            emp_options = {f"ID {row['ID']}: {row['Name']} - {row['Position']}": row for _, row in df.iterrows()}
            selected_emp_label = st.selectbox("Select Employee to Update", list(emp_options.keys()), key="upd_emp_select")
            selected_emp = emp_options[selected_emp_label]

            with st.form("update_emp_form"):
                u_name = st.text_input("Employee Name", value=str(selected_emp["Name"]))
                col1, col2 = st.columns(2)
                with col1:
                    u_pos = st.text_input("Position", value=str(selected_emp["Position"]))
                    u_phone = st.text_input("Phone Number", value=str(selected_emp["Phone"]))
                with col2:
                    u_salary = st.number_input("Monthly Salary ($)", min_value=0.0, value=float(selected_emp["Salary"] or 0), step=1000.0)

                upd_btn = st.form_submit_button("💾 Save Employee Changes", use_container_width=True)
                if upd_btn:
                    upd_data = {
                        "emp_id": int(selected_emp["ID"]),
                        "emp_name": u_name.strip(),
                        "position": u_pos.strip(),
                        "emp_phone": u_phone.strip(),
                        "salary": float(u_salary)
                    }
                    try:
                        res = requests.post("http://127.0.0.1:5000/update_employee", json=upd_data, timeout=10)
                        if res.status_code == 200:
                            st.success("Employee Updated Successfully! ✅")
                            st.rerun()
                        else:
                            st.error(f"Error ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Error updating employee: {e}")
        else:
            st.info("No employees found to update.")

    # 3. DELETE EMPLOYEE
    with tab_delete:
        st.subheader("Delete Employee Record")
        if not df.empty:
            del_emp_opts = {f"ID {row['ID']}: {row['Name']} ({row['Position']})": row["ID"] for _, row in df.iterrows()}
            selected_del_label = st.selectbox("Select Employee to Delete", list(del_emp_opts.keys()), key="del_emp_select")
            emp_id_to_del = del_emp_opts[selected_del_label]

            st.warning(f"⚠️ Are you sure you want to remove staff member **{selected_del_label}**?")
            if st.button("🗑️ Confirm Delete Employee", use_container_width=True, key="btn_del_emp"):
                try:
                    res = requests.post("http://127.0.0.1:5000/delete_employee", json={"emp_id": int(emp_id_to_del)}, timeout=10)
                    if res.status_code == 200:
                        st.success("Employee Deleted Successfully! 🗑️")
                        st.rerun()
                    else:
                        st.error(f"Error ({res.status_code}): {res.text}")
                except Exception as e:
                    st.error(f"Error deleting employee: {e}")
        else:
            st.info("No employees found to delete.")

    # 4. VIEW ALL
    with tab_view:
        st.subheader("Employee Directory")
        if not df.empty:
            st.dataframe(df, hide_index=True, use_container_width=True)
        else:
            st.info("No employees recorded.")


def booking_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ Add Booking",
        "✏️ Update Booking",
        "🗑️ Delete Booking",
        "📋 View All Bookings"
    ])

    # Fetch reference tables
    try:
        res = requests.get("http://127.0.0.1:5000/get_bookings", timeout=10)
        bookings = res.json()
        df = pd.DataFrame(bookings, columns=["ID", "Customer ID", "Car ID", "Employee ID", "Booking Date", "Amount", "Status"])
    except Exception:
        df = pd.DataFrame()

    try:
        cust_res = requests.get("http://127.0.0.1:5000/get_customers", timeout=10).json()
        cust_df = pd.DataFrame(cust_res, columns=["ID", "Name", "Phone", "Email", "Driving License"])
    except Exception:
        cust_df = pd.DataFrame()

    try:
        car_res = requests.get("http://127.0.0.1:5000/get_cars", timeout=10).json()
        car_df = pd.DataFrame(car_res, columns=["Car ID", "Brand", "Model", "Year", "FuelType", "Status"])
    except Exception:
        car_df = pd.DataFrame()

    try:
        emp_res = requests.get("http://127.0.0.1:5000/get_employees", timeout=10).json()
        emp_df = pd.DataFrame(emp_res, columns=["ID", "Name", "Position", "Phone", "Salary"])
    except Exception:
        emp_df = pd.DataFrame()

    # 1. ADD BOOKING
    with tab_add:
        st.subheader("Create New Booking")
        st.caption("Assign the car to a buyer below. The purchase will then appear in that buyer's My Purchased Cars page.")
        with st.form("add_booking_form"):
            col1, col2 = st.columns(2)
            with col1:
                if not cust_df.empty:
                    customer_options = {
                        f"ID {row['ID']} — {row['Name']} ({row['Email'] or 'No email'})": int(row["ID"])
                        for _, row in cust_df.iterrows()
                    }
                    selected_customer = st.selectbox(
                        "Buyer / Customer",
                        list(customer_options.keys())
                    )
                    cust_id = customer_options[selected_customer]
                else:
                    cust_id = st.number_input("Customer ID", min_value=1, step=1)
                car_id = st.number_input("Car ID", min_value=1, step=1)
                emp_id = st.number_input("Employee ID", min_value=1, step=1)
            with col2:
                import datetime
                book_date = st.date_input("Booking Date", value=datetime.date.today())
                book_amount = st.number_input("Booking Amount ($)", min_value=0.0, value=50000.0, step=1000.0)
                book_status = st.selectbox("Booking Status", ["Confirmed", "Pending", "Delivered", "Cancelled"])

            add_btn = st.form_submit_button("➕ Create Booking", use_container_width=True)
            if add_btn:
                data = {
                    "cust_id": int(cust_id),
                    "car_id": int(car_id),
                    "emp_id": int(emp_id),
                    "book_date": str(book_date),
                    "book_amount": float(book_amount),
                    "book_status": book_status
                }
                try:
                    res = requests.post("http://127.0.0.1:5000/add_booking", json=data, timeout=10)
                    if res.status_code == 200:
                        st.success("Booking Added Successfully! 📅")
                        st.rerun()
                    else:
                        st.error(f"Error ({res.status_code}): {res.text}")
                except Exception as e:
                    st.error(f"Error creating booking: {e}")

    # 2. UPDATE BOOKING
    with tab_update:
        st.subheader("Update Booking Details")
        if not df.empty:
            book_opts = {f"Booking #{row['ID']}: Cust ID {row['Customer ID']} - Car ID {row['Car ID']} (${row['Amount']}) - {row['Status']}": row for _, row in df.iterrows()}
            selected_book_label = st.selectbox("Select Booking to Update", list(book_opts.keys()), key="upd_book_select")
            selected_book = book_opts[selected_book_label]

            with st.form("update_booking_form"):
                col1, col2 = st.columns(2)
                with col1:
                    u_cust_id = st.number_input("Customer ID", min_value=1, value=int(selected_book["Customer ID"]), step=1)
                    u_car_id = st.number_input("Car ID", min_value=1, value=int(selected_book["Car ID"]), step=1)
                    u_emp_id = st.number_input("Employee ID", min_value=1, value=int(selected_book["Employee ID"] or 1), step=1)
                with col2:
                    u_date = st.text_input("Booking Date (YYYY-MM-DD)", value=str(selected_book["Booking Date"]))
                    u_amount = st.number_input("Amount ($)", min_value=0.0, value=float(selected_book["Amount"] or 0), step=1000.0)
                    status_list = ["Confirmed", "Pending", "Delivered", "Cancelled"]
                    status_idx = status_list.index(selected_book["Status"]) if selected_book["Status"] in status_list else 0
                    u_status = st.selectbox("Status", status_list, index=status_idx)

                upd_btn = st.form_submit_button("💾 Save Booking Changes", use_container_width=True)
                if upd_btn:
                    upd_data = {
                        "booking_id": int(selected_book["ID"]),
                        "cust_id": int(u_cust_id),
                        "car_id": int(u_car_id),
                        "emp_id": int(u_emp_id),
                        "book_date": u_date.strip(),
                        "book_amount": float(u_amount),
                        "book_status": u_status
                    }
                    try:
                        res = requests.post("http://127.0.0.1:5000/update_booking", json=upd_data, timeout=10)
                        if res.status_code == 200:
                            st.success("Booking Updated Successfully! ✅")
                            st.rerun()
                        else:
                            st.error(f"Error ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Error updating booking: {e}")
        else:
            st.info("No bookings available to update.")

    # 3. DELETE BOOKING
    with tab_delete:
        st.subheader("Delete Booking")
        if not df.empty:
            del_book_opts = {f"Booking #{row['ID']}: Cust {row['Customer ID']} - Car {row['Car ID']} ({row['Status']})": row["ID"] for _, row in df.iterrows()}
            selected_del_label = st.selectbox("Select Booking to Delete", list(del_book_opts.keys()), key="del_book_select")
            book_id_to_del = del_book_opts[selected_del_label]

            st.warning(f"⚠️ Are you sure you want to delete **{selected_del_label}**?")
            if st.button("🗑️ Confirm Delete Booking", use_container_width=True, key="btn_del_book"):
                try:
                    res = requests.post("http://127.0.0.1:5000/delete_booking", json={"booking_id": int(book_id_to_del)}, timeout=10)
                    if res.status_code == 200:
                        st.success("Booking Deleted Successfully! 🗑️")
                        st.rerun()
                    else:
                        st.error(f"Error ({res.status_code}): {res.text}")
                except Exception as e:
                    st.error(f"Error deleting booking: {e}")
        else:
            st.info("No bookings to delete.")

    # 4. VIEW ALL
    with tab_view:
        st.subheader("All Bookings")
        if not df.empty:
            st.dataframe(df, hide_index=True, use_container_width=True)
        else:
            st.info("No bookings recorded.")


def payment_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ Add Payment",
        "✏️ Update Payment",
        "🗑️ Delete Payment",
        "📋 View All Payments"
    ])

    try:
        res = requests.get("http://127.0.0.1:5000/get_payments", timeout=10)
        payments = res.json()
        df = pd.DataFrame(payments, columns=["ID", "Booking ID", "Payment Date", "Amount", "Method", "Status"])
    except Exception:
        df = pd.DataFrame()

    # 1. ADD PAYMENT
    with tab_add:
        st.subheader("Record New Payment")
        with st.form("add_payment_form"):
            col1, col2 = st.columns(2)
            with col1:
                booking_id = st.number_input("Booking ID", min_value=1, step=1)
                import datetime
                payment_date = st.date_input("Payment Date", value=datetime.date.today())
            with col2:
                payment_amount = st.number_input("Payment Amount ($)", min_value=0.0, value=50000.0, step=1000.0)
                payment_method = st.selectbox("Payment Method", ["Credit Card", "Bank Transfer", "Debit Card", "Cash", "Financing / Loan"])
                payment_status = st.selectbox("Payment Status", ["Completed", "Pending", "Refunded", "Failed"])

            add_btn = st.form_submit_button("➕ Record Payment", use_container_width=True)
            if add_btn:
                data = {
                    "booking_id": int(booking_id),
                    "payment_date": str(payment_date),
                    "payment_amount": float(payment_amount),
                    "payment_method": payment_method,
                    "payment_status": payment_status
                }
                try:
                    res = requests.post("http://127.0.0.1:5000/add_payment", json=data, timeout=10)
                    st.success("Payment Recorded Successfully! 💳")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error recording payment: {e}")

    # 2. UPDATE PAYMENT
    with tab_update:
        st.subheader("Update Payment Record")
        if not df.empty:
            pay_opts = {f"Payment #{row['ID']}: Booking #{row['Booking ID']} (${row['Amount']}) - {row['Status']}": row for _, row in df.iterrows()}
            selected_pay_label = st.selectbox("Select Payment to Update", list(pay_opts.keys()), key="upd_pay_select")
            selected_pay = pay_opts[selected_pay_label]

            with st.form("update_payment_form"):
                col1, col2 = st.columns(2)
                with col1:
                    u_booking_id = st.number_input("Booking ID", min_value=1, value=int(selected_pay["Booking ID"]), step=1)
                    u_pay_date = st.text_input("Payment Date (YYYY-MM-DD)", value=str(selected_pay["Payment Date"]))
                with col2:
                    u_amount = st.number_input("Amount ($)", min_value=0.0, value=float(selected_pay["Amount"] or 0), step=1000.0)
                    method_list = ["Credit Card", "Bank Transfer", "Debit Card", "Cash", "Financing / Loan"]
                    m_idx = method_list.index(selected_pay["Method"]) if selected_pay["Method"] in method_list else 0
                    u_method = st.selectbox("Method", method_list, index=m_idx)

                    status_list = ["Completed", "Pending", "Refunded", "Failed"]
                    s_idx = status_list.index(selected_pay["Status"]) if selected_pay["Status"] in status_list else 0
                    u_status = st.selectbox("Status", status_list, index=s_idx)

                upd_btn = st.form_submit_button("💾 Save Payment Changes", use_container_width=True)
                if upd_btn:
                    upd_data = {
                        "payment_id": int(selected_pay["ID"]),
                        "booking_id": int(u_booking_id),
                        "payment_date": u_pay_date.strip(),
                        "payment_amount": float(u_amount),
                        "payment_method": u_method,
                        "payment_status": u_status
                    }
                    try:
                        res = requests.post("http://127.0.0.1:5000/update_payment", json=upd_data, timeout=10)
                        if res.status_code == 200:
                            st.success("Payment Updated Successfully! ✅")
                            st.rerun()
                        else:
                            st.error(f"Error ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Error updating payment: {e}")
        else:
            st.info("No payments available to update.")

    # 3. DELETE PAYMENT
    with tab_delete:
        st.subheader("Delete Payment Record")
        if not df.empty:
            del_pay_opts = {f"Payment #{row['ID']}: Booking #{row['Booking ID']} (${row['Amount']})": row["ID"] for _, row in df.iterrows()}
            selected_del_label = st.selectbox("Select Payment to Delete", list(del_pay_opts.keys()), key="del_pay_select")
            pay_id_to_del = del_pay_opts[selected_del_label]

            st.warning(f"⚠️ Are you sure you want to delete payment **{selected_del_label}**?")
            if st.button("🗑️ Confirm Delete Payment", use_container_width=True, key="btn_del_pay"):
                try:
                    res = requests.post("http://127.0.0.1:5000/delete_payment", json={"payment_id": int(pay_id_to_del)}, timeout=10)
                    if res.status_code == 200:
                        st.success("Payment Deleted Successfully! 🗑️")
                        st.rerun()
                    else:
                        st.error(f"Error ({res.status_code}): {res.text}")
                except Exception as e:
                    st.error(f"Error deleting payment: {e}")
        else:
            st.info("No payments to delete.")

    # 4. VIEW ALL
    with tab_view:
        st.subheader("Payment Transactions")
        if not df.empty:
            st.dataframe(df, hide_index=True, use_container_width=True)
        else:
            st.info("No payments recorded.")

            
def dashboard():
    # ==============================
    # DASHBOARD CSS
    # ==============================

    from page_layout import chart
    chart()

    # ==============================
    # GET DATA
    # ==============================

    res = requests.get(
        "http://127.0.0.1:5000/select"
    )

    data = res.json()

    df = pd.DataFrame(
        data,
        columns=[
            "Name",
            "Brand",
            "Model",
            "Fuel_Type",
            "Booking_Date",
            "Booking_Status",
            "Amount",
            "Payment_Method",
            "Payment_Status",
            "Employee_Name"
        ]
    )


    # ==============================
    # BOOKING STATUS CHART
    # ==============================

    booking_count = (
        df["Booking_Status"]
        .value_counts()
        .reset_index()
    )

    booking_count.columns = [
        "Status",
        "Count"
    ]


    fig = px.bar(
        booking_count,
        x="Status",
        y="Count",
        text="Count"
    )


    # Plotly styling

    fig.update_layout(
        template="plotly_dark",
        height=400,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",

        font=dict(
            family="Arial",
            color="#cbd5e1"
        ),

        margin=dict(
            l=30,
            r=30,
            t=20,
            b=40
        ),

        xaxis=dict(
            title="Booking Status",
            showgrid=False,
            zeroline=False
        ),

        yaxis=dict(
            title="Number of Bookings",
            showgrid=True,
            gridcolor="rgba(148,163,184,0.08)",
            zeroline=False
        )
    )


    fig.update_traces(

        marker=dict(
            line=dict(
                width=0
            )
        ),

        textposition="outside",

        hovertemplate=
        "<b>%{x}</b><br>" +
        "Bookings: %{y}" +
        "<extra></extra>"
    )


    # ==============================
    # CHART CONTAINER
    # ==============================

    st.html("""
    <div class="chart-card">

        <div class="chart-title">
            📊 Booking Overview
        </div>

        <div class="chart-description">
            Current bookings grouped by their status.
        </div>

    </div>
    """)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": False
        }
    )


    # ==============================
    # PAYMENT PIE CHART
    # ==============================

    payment_count = (
        df["Payment_Method"]
        .value_counts()
        .reset_index()
    )

    payment_count.columns = [
        "Method",
        "Count"
    ]


    fig2 = px.pie(
        payment_count,
        names="Method",
        values="Count",
        hole=0.55
    )


    fig2.update_layout(
        template="plotly_dark",
        height=400,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",

        font=dict(
            family="Arial",
            color="#cbd5e1"
        ),

        margin=dict(
            l=20,
            r=20,
            t=20,
            b=20
        ),

        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.1,
            xanchor="center",
            x=0.5
        )
    )


    fig2.update_traces(

        textposition="inside",

        hovertemplate=
        "<b>%{label}</b><br>" +
        "Payments: %{value}" +
        "<extra></extra>"
    )


    st.html("""
    <div class="chart-card">

        <div class="chart-title">
            💳 Payment Methods
        </div>

        <div class="chart-description">
            Distribution of payment methods used by customers.
        </div>

    </div>
    """)

    st.plotly_chart(
        fig2,
        use_container_width=True,
        config={
            "displayModeBar": False
        }
    )


    # ==============================
    # DATA TABLE
    # ==============================

    st.html("""
    <div class="chart-card">

        <div class="chart-title">
            🚘 Booking Details
        </div>

        <div class="chart-description">
            Complete booking and payment information.
        </div>

    </div>
    """)

    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True
    )

    st.write("")
    show_demand_forecast()
    
def get_total_vehicles():
    total_vehicles = requests.get("http://127.0.0.1:5000/total_vehicles")
    return total_vehicles.json()["total_vehicles"]


# ==========================================
# BUYER / USER SPECIFIC VIEWS
# ==========================================

def buyer_purchased_cars():
    from page_layout import chart
    chart()
    
    current_user = st.session_state.get("user", {})
    username = current_user.get("username", "") if isinstance(current_user, dict) else ""
    user_id = current_user.get("id") if isinstance(current_user, dict) else None

    st.html("""
    <div class="section-header">
        <div class="section-line"></div>
        <div class="section-title">🚘 My Purchased & Booked Cars</div>
    </div>
    """)

    try:
        res = requests.get(
            "http://127.0.0.1:5000/get_user_cars",
            params={"user_id": user_id},
            timeout=10
        )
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
            st.metric("Total Vehicles", len(df))
        with col2:
            total_spent = df["Amount ($)"].sum()
            st.metric("Total Amount", f"${total_spent:,.2f}")
        with col3:
            active_orders = len(df[df["Booking Status"].astype(str).str.lower() != "delivered"])
            st.metric("Active Bookings", active_orders)

        st.write("")
        st.subheader("📋 Order History & Specifications")
        st.dataframe(df, hide_index=True, use_container_width=True)

        st.subheader("🚗 Vehicle Portfolio Details")
        for idx, row in df.iterrows():
            with st.container(border=True):
                c1, c2, c3 = st.columns([2, 2, 2])
                with c1:
                    st.markdown(f"### {row['Brand']} {row['Model']}")
                    st.caption(f"⚡ Year: **{row['Year']}** | Fuel: **{row['Fuel Type']}**")
                with c2:
                    st.markdown(f"**Booking Date:** {row['Booking Date']}")
                    st.markdown(f"**Booking Status:** `{row['Booking Status']}`")
                    st.markdown(f"**Sales Executive:** {row['Assigned Agent']}")
                with c3:
                    st.markdown(f"**Price:** `${row['Amount ($)']:,.2f}`")
                    st.markdown(f"**Payment:** {row['Payment Method']}")
                    st.markdown(f"**Payment Status:** `{row['Payment Status']}`")
    else:
        st.info(f"👋 Hello {username}! You currently have no purchased or booked vehicles registered under your account.")
        st.markdown("Explore our **🏎️ Showroom Fleet** from the sidebar to browse our collection of luxury and electric vehicles!")


def buyer_showroom_cars():
    st.html("""
    <div class="section-header">
        <div class="section-line"></div>
        <div class="section-title">🏎️ Available Showroom Fleet</div>
    </div>
    """)

    try:
        res = requests.get("http://127.0.0.1:5000/get_cars", timeout=10)
        cars = res.json()
    except Exception:
        cars = []

    if cars:
        df = pd.DataFrame(
            cars,
            columns=["Car ID", "Brand", "Model", "Year", "Fuel Type", "Price", "Status"]
        )

        col1, col2 = st.columns(2)
        with col1:
            brands = ["All"] + sorted(list(df["Brand"].dropna().unique()))
            sel_brand = st.selectbox("Filter by Brand", brands)
        with col2:
            fuels = ["All"] + sorted(list(df["Fuel Type"].dropna().unique()))
            sel_fuel = st.selectbox("Filter by Fuel Type", fuels)

        filtered_df = df.copy()
        if sel_brand != "All":
            filtered_df = filtered_df[filtered_df["Brand"] == sel_brand]
        if sel_fuel != "All":
            filtered_df = filtered_df[filtered_df["Fuel Type"] == sel_fuel]

        st.write("")
        st.dataframe(filtered_df, hide_index=True, use_container_width=True)

        st.subheader("🚘 Showroom Showcase")
        for _, car in filtered_df.iterrows():
            is_avail = str(car["Status"]).lower() == "available"
            status_icon = "🟢" if is_avail else "🔴"
            with st.container(border=True):
                sc1, sc2, sc3 = st.columns([3, 2, 2])
                with sc1:
                    st.markdown(f"#### {car['Brand']} {car['Model']}")
                    st.caption(f"Model Year: {car['Year']}")
                with sc2:
                    st.markdown(f"⛽ **Fuel:** {car['Fuel Type']}")
                with sc3:
                    st.markdown(f"{status_icon} **Status:** {car['Status']}")
    else:
        st.warning("No cars found in the showroom inventory.")


def buyer_showroom_performance():
    from page_layout import chart
    chart()

    st.html("""
    <div class="section-header">
        <div class="section-line"></div>
        <div class="section-title">📊 Showroom Performance & Statistics</div>
    </div>
    """)

    try:
        m_res = requests.get("http://127.0.0.1:5000/get_showroom_metrics", timeout=10)
        metrics = m_res.json()
    except Exception:
        metrics = {"total_cars": 0, "available_cars": 0, "sold_cars": 0, "total_bookings": 0, "total_revenue": 0}

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Showroom Fleet", metrics.get("total_cars", 0))
    with c2:
        st.metric("Vehicles Available", metrics.get("available_cars", 0))
    with c3:
        st.metric("Delivered / Sold", metrics.get("sold_cars", 0))
    with c4:
        st.metric("Total Bookings", metrics.get("total_bookings", 0))

    st.write("")

    try:
        cars_res = requests.get("http://127.0.0.1:5000/get_cars", timeout=10)
        cars_data = cars_res.json()
        cars_df = pd.DataFrame(cars_data, columns=["Car ID", "Brand", "Model", "Year", "Fuel Type", "Status"])
    except Exception:
        cars_df = pd.DataFrame()

    try:
        sel_res = requests.get("http://127.0.0.1:5000/select", timeout=10)
        all_data = sel_res.json()
        all_df = pd.DataFrame(all_data, columns=[
            "Name", "Brand", "Model", "Fuel_Type", "Booking_Date",
            "Booking_Status", "Amount", "Payment_Method", "Payment_Status", "Employee_Name"
        ])
    except Exception:
        all_df = pd.DataFrame()

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        if not cars_df.empty and "Brand" in cars_df.columns:
            brand_counts = cars_df["Brand"].value_counts().reset_index()
            brand_counts.columns = ["Brand", "Count"]
            fig_brand = px.bar(
                brand_counts,
                x="Brand",
                y="Count",
                title="Showroom Fleet by Brand",
                text="Count",
                color="Brand"
            )
            fig_brand.update_layout(template="plotly_dark", height=380, showlegend=False)
            st.plotly_chart(fig_brand, use_container_width=True)

    with chart_col2:
        if not cars_df.empty and "Fuel Type" in cars_df.columns:
            fuel_counts = cars_df["Fuel Type"].value_counts().reset_index()
            fuel_counts.columns = ["Fuel Type", "Count"]
            fig_fuel = px.pie(
                fuel_counts,
                names="Fuel Type",
                values="Count",
                title="Vehicle Fuel Type Distribution",
                hole=0.45
            )
            fig_fuel.update_layout(template="plotly_dark", height=380)
            st.plotly_chart(fig_fuel, use_container_width=True)

    if not all_df.empty and "Booking_Status" in all_df.columns:
        st.subheader("📈 Showroom Delivery & Booking Fulfillment Rate")
        status_df = all_df["Booking_Status"].value_counts().reset_index()
        status_df.columns = ["Status", "Count"]
        fig_status = px.bar(
            status_df,
            x="Status",
            y="Count",
            text="Count",
            color="Status"
        )
        fig_status.update_layout(template="plotly_dark", height=350, showlegend=False)
        st.plotly_chart(fig_status, use_container_width=True)

    st.write("")
    show_demand_forecast()

