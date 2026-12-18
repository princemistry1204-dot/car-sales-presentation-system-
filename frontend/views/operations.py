import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import datetime

from frontend.components import page_layout as pl
from utils.helpers import API_BASE_URL

def customer_inputs():
    tab_add, tab_update, tab_delete, tab_view = st.tabs([
        "➕ Add Customer",
        "✏️ Update Customer",
        "🗑️ Delete Customer",
        "📋 View All Customers"
    ])

    try:
        res = requests.get(f"{API_BASE_URL}/get_customers", timeout=10)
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
                        res = requests.post(f"{API_BASE_URL}/add_customer", json=cust_data, timeout=10)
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
                        res = requests.post(f"{API_BASE_URL}/update_customer", json=upd_payload, timeout=10)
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
                    res = requests.post(f"{API_BASE_URL}/delete_customer", json={"cust_id": del_opts[sel_del]}, timeout=10)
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
        res = requests.get(f"{API_BASE_URL}/get_employees", timeout=10)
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
                        res = requests.post(f"{API_BASE_URL}/add_employee", json=emp_data, timeout=10)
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
                        res = requests.post(f"{API_BASE_URL}/update_employee", json=upd_emp, timeout=10)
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
                    res = requests.post(f"{API_BASE_URL}/delete_employee", json={"emp_id": del_opts[sel_del]}, timeout=10)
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
        res = requests.get(f"{API_BASE_URL}/get_bookings", timeout=10)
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
                    res = requests.post(f"{API_BASE_URL}/add_booking", json=data, timeout=10)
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
                        res = requests.post(f"{API_BASE_URL}/update_booking", json={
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
                    res = requests.post(f"{API_BASE_URL}/delete_booking", json={"booking_id": del_opts[sel_del]}, timeout=10)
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
        res = requests.get(f"{API_BASE_URL}/get_payments", timeout=10)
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
                    res = requests.post(f"{API_BASE_URL}/add_payment", json=data, timeout=10)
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
                        res = requests.post(f"{API_BASE_URL}/update_payment", json={"payment_id": row["Payment ID"], "payment_status": u_status}, timeout=10)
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
                    res = requests.post(f"{API_BASE_URL}/delete_payment", json={"payment_id": del_opts[sel_del]}, timeout=10)
                    st.success("Payment Deleted! 🗑️")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.info("No payments to delete.")

    with tab_view:
        pl.lovable_header("Payment Transactions", "Complete financial ledger and settlement records", badge_text=f"{len(df)} Transactions")
        pl.render_data_table(df, caption="Payment Ledger", status_col="Status")


