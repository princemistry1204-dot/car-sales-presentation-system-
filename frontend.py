import streamlit as st
import requests
import inputs
import create as cr
import login


# ==============================
# PAGE CONFIG
# ==============================

st.set_page_config(
    page_title="AutoDrive",
    page_icon="🚘",
    layout="wide"
)


# ==============================
# INITIALIZE DATABASE & SESSION
# ==============================

cr.create_tables()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


# ==============================
# LOGIN PAGE
# ==============================

if not st.session_state.logged_in:
    login.login_page()
    st.stop()


import page_layout as pl

# ==============================
# MAIN APPLICATION
# ==============================

pl.layout()
setting = inputs.page_config()


# ==============================
# ROUTING & VIEWS
# ==============================

if setting == "Dashboard":
    st.title("Admin Dashboard & Analytics")
    inputs.dashboard()

elif setting == "Cars":
    st.title("Cars Inventory Management")
    inputs.cars_inputs()

elif setting == "Customer":
    st.title("Customer Directory")
    inputs.customer_inputs()

elif setting == "Employees":
    st.title("Employees Directory")
    inputs.employee_inputs()

elif setting == "Booking":
    st.title("Booking Management")
    inputs.booking_inputs()

elif setting == "Payments":
    st.title("Payment Transactions")
    inputs.payment_inputs()

elif setting == "🚘 My Purchased Cars":
    inputs.buyer_purchased_cars()

elif setting == "🏎️ Showroom Fleet":
    inputs.buyer_showroom_cars()

elif setting == "📊 Showroom Performance":
    inputs.buyer_showroom_performance()
elif setting == "AI Prediction Center":
    inputs.prediction_center()
