import create as cr
import inputs
import streamlit as st
import page_layout

layout, sidebar= page_layout.layout(),page_layout.sidebar()

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="AutoDrive | Management System",
    page_icon="🚘",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# DATABASE
# =========================================================

cr.create_tables()

layout, setting = inputs.page_config()

# =========================================================
# MAIN HERO
# =========================================================

st.html("""
<div class="hero">

    <div class="hero-tag">
        AUTOMOTIVE MANAGEMENT
    </div>

    <div class="hero-title">
        Drive Your Business Forward.
    </div>

    <div class="hero-description">
        Manage your vehicle inventory, customers, employees,
        bookings and payments from one centralized system.
    </div>

</div>
""")


# =========================================================
# DASHBOARD QUICK STATS
# =========================================================

if setting == "Dashboard":

    st.html(f"""
    <div class="stats">

        <div class="stat-card">

            <div class="stat-icon">
                🚘
            </div>

            <div class="stat-label">
                Total Sold Vehicles
            </div>

            <div class="stat-value">
                {inputs.get_total_vehicles()}
            </div>

            <div class="stat-status">
                ● Fleet Active
            </div>

        </div>


        <div class="stat-card">

            <div class="stat-icon">
                👥
            </div>

            <div class="stat-label">
                Customers
            </div>

            <div class="stat-value">
                358
            </div>

            <div class="stat-status">
                ● Customer Base
            </div>

        </div>


        <div class="stat-card">

            <div class="stat-icon">
                📅
            </div>

            <div class="stat-label">
                Bookings
            </div>

            <div class="stat-value">
                87
            </div>

            <div class="stat-status">
                ● Active Bookings
            </div>

        </div>


        <div class="stat-card">

            <div class="stat-icon">
                💰
            </div>

            <div class="stat-label">
                Revenue
            </div>

            <div class="stat-value">
                ₹4.8L
            </div>

            <div class="stat-status">
                ● Current Revenue
            </div>

        </div>

    </div>
    """)


# =========================================================
# CARS
# =========================================================

if setting == "Cars":

    st.html("""
        <div class="stats">

            <div class="stat-card">
                <div class="stat-icon">🚗</div>
                <div class="stat-label">Fleet</div>
                <div class="stat-value">Active</div>
                <div class="stat-status">● System Online</div>
            </div>

            <div class="stat-card">
                <div class="stat-icon">⛽</div>
                <div class="stat-label">Fuel Types</div>
                <div class="stat-value">Mixed</div>
                <div class="stat-status">● Petrol / Diesel / EV</div>
            </div>

            <div class="stat-card">
                <div class="stat-icon">🛠️</div>
                <div class="stat-label">Maintenance</div>
                <div class="stat-value">Ready</div>
                <div class="stat-status">● No Alerts</div>
            </div>

            <div class="stat-card">
                <div class="stat-icon">📦</div>
                <div class="stat-label">Inventory</div>
                <div class="stat-value">Live</div>
                <div class="stat-status">● Database Connected</div>
            </div>

        </div>
        """)

    inputs.cars_inputs()



# =========================================================
# CUSTOMER
# =========================================================

elif setting == "Customer":

    st.html("""
    <div class="section-header">

        <div class="section-line"></div>

        <div class="section-title">
            Customer Management
        </div>

    </div>
    """)

    st.caption(
        "Manage customer information and records."
    )

    inputs.customer_inputs()


# =========================================================
# EMPLOYEES
# =========================================================

elif setting == "Employees":

    st.html("""
    <div class="section-header">

        <div class="section-line"></div>

        <div class="section-title">
            Employee Management
        </div>

    </div>
    """)

    st.caption(
        "Manage employees and staff information."
    )

    inputs.employee_inputs()


# =========================================================
# BOOKING
# =========================================================

elif setting == "Booking":

    st.html("""
    <div class="section-header">

        <div class="section-line"></div>

        <div class="section-title">
            Booking Management
        </div>

    </div>
    """)

    st.caption(
        "Create and manage vehicle bookings."
    )

    inputs.booking_inputs()


# =========================================================
# PAYMENTS
# =========================================================

elif setting == "Payments":

    st.html("""
    <div class="section-header">

        <div class="section-line"></div>

        <div class="section-title">
            Payment Management
        </div>

    </div>
    """)

    st.caption(
        "Track payments and transaction records."
    )

    inputs.payment_inputs()


# =========================================================
# DASHBOARD
# =========================================================

elif setting == "Dashboard":

    st.html("""
    <div class="section-header">

        <div class="section-line"></div>

        <div class="section-title">
            Business Overview
        </div>

    </div>
    """)

    inputs.dashboard()