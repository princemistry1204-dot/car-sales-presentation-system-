import create as cr
import inputs
import streamlit as st
import page_layout as pl


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="AutoSphere",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# DATABASE
# =========================================================

cr.create_tables()


# =========================================================
# CUSTOM CSS
# =========================================================
layout = pl.layout()


# =========================================================
# SIDEBAR
# =========================================================

sidebar = pl.sidebar()

layout, setting = inputs.page_config()


# =========================================================
# HERO SECTION
# =========================================================

hero = pl.HeroSection()

# =========================================================
# CARS
# =========================================================

if setting == "Cars":

    st.title("🚗 Cars Information")

    st.markdown(
        "Manage your available vehicles and car inventory."
    )

    st.divider()

    inputs.cars_inputs()


# =========================================================
# CUSTOMER
# =========================================================

elif setting == "Customer":

    st.title("👤 Customer Information")

    st.markdown(
        "Manage customer records and information."
    )

    st.divider()

    inputs.customer_inputs()


# =========================================================
# EMPLOYEES
# =========================================================

elif setting == "Employees":

    st.title("👨‍💼 Employee Information")

    st.markdown(
        "Manage your automobile company's employees."
    )

    st.divider()

    inputs.employee_inputs()


# =========================================================
# BOOKING
# =========================================================

elif setting == "Booking":

    st.title("📅 Booking Information")

    st.markdown(
        "Create and manage vehicle bookings."
    )

    st.divider()

    inputs.booking_inputs()


# =========================================================
# PAYMENTS
# =========================================================

elif setting == "Payments":

    st.title("💳 Payment Information")

    st.markdown(
        "Track customer payments and transactions."
    )

    st.divider()

    inputs.payment_inputs()


# =========================================================
# DASHBOARD
# =========================================================

elif setting == "Dashboard":

    inputs.dashboard()