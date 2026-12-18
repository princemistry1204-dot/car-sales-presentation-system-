"""AutoDrive frontend entry point (Streamlit).

Run from the project root:

    streamlit run frontend/app.py
    # or
    python run.py
"""

import sys
from pathlib import Path

# Ensure the project root is importable when this file is run directly.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from database.schema import create_tables
from frontend.components import page_layout as pl
from frontend.views import (
    buyer,
    car_inventory,
    dashboard,
    login,
    marketplace,
    operations,
    prediction,
)

# ==============================
# PAGE CONFIG
# ==============================
st.set_page_config(
    page_title="AutoDrive · Sales Intelligence",
    page_icon="🚘",
    layout="wide"
)

# ==============================
# INITIALIZE DATABASE & SESSION
# ==============================
create_tables()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


# ==============================
# NAVIGATION (SIDEBAR)
# ==============================
def page_config():
    current_user = st.session_state.get("user", {})
    username = (
        (current_user.get("name") or current_user.get("username") or "User")
        if isinstance(current_user, dict) else "User"
    )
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


# ==============================
# LOGIN PAGE
# ==============================
if not st.session_state.logged_in:
    login.login_page()
    st.stop()

# ==============================
# MAIN APPLICATION & LOVABLE SHELL
# ==============================
pl.layout()
setting = page_config()

# ==============================
# ROUTING & VIEWS (MATCHING LOVABLE APPSHELL)
# ==============================
if setting == "Dashboard":
    pl.lovable_header("Admin Dashboard", "Showroom performance and demand signals", badge_text="Live showroom data")
    dashboard.dashboard()

elif setting in ["AI Prediction", "AI Prediction Center"]:
    pl.lovable_header("AI Prediction Center", "Forecasted demand for the next booking period", badge_text="RandomForestRegressor")
    prediction.prediction_center()

elif setting == "Cars":
    car_inventory.cars_inputs()

elif setting == "Customer":
    operations.customer_inputs()

elif setting == "Employees":
    operations.employee_inputs()

elif setting == "Booking":
    operations.booking_inputs()

elif setting == "Payments":
    operations.payment_inputs()

elif setting == "🚘 My Purchased Cars":
    buyer.buyer_purchased_cars()

elif setting == "🏎️ Showroom Fleet":
    buyer.buyer_showroom_cars()

elif setting == "🤝 Buyer Marketplace":
    marketplace.buyer_marketplace_page()

elif setting == "🏷️ Sell Your Car":
    marketplace.sell_your_car_page()

elif setting == "📋 My Listed Cars":
    marketplace.my_listings_page()

elif setting == "💬 Interested Buyers":
    marketplace.interested_buyers_page()

elif setting == "🔔 Notifications":
    marketplace.notifications_page()

elif setting == "📊 Showroom Performance":
    buyer.buyer_showroom_performance()

elif setting == "🏪 Marketplace Admin":
    marketplace.admin_marketplace_page()

elif setting in ("AI Price Estimator", "🤖 AI Price Estimator"):
    marketplace.price_estimator_page()
