import streamlit as st
import requests
import inputs
import create as cr
import login
import page_layout as pl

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
cr.create_tables()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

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
setting = inputs.page_config()

# ==============================
# ROUTING & VIEWS (MATCHING LOVABLE APPSHELL)
# ==============================
if setting == "Dashboard":
    pl.lovable_header("Admin Dashboard", "Showroom performance and demand signals", badge_text="Live showroom data")
    inputs.dashboard()

elif setting in ["AI Prediction", "AI Prediction Center"]:
    pl.lovable_header("AI Prediction Center", "Forecasted demand for the next booking period", badge_text="RandomForestRegressor")
    inputs.prediction_center()

elif setting == "Cars":
    inputs.cars_inputs()

elif setting == "Customer":
    inputs.customer_inputs()

elif setting == "Employees":
    inputs.employee_inputs()

elif setting == "Booking":
    inputs.booking_inputs()

elif setting == "Payments":
    inputs.payment_inputs()

elif setting == "🚘 My Purchased Cars":
    inputs.buyer_purchased_cars()

elif setting == "🏎️ Showroom Fleet":
    inputs.buyer_showroom_cars()

elif setting == "🤝 Buyer Marketplace":
    import marketplace_ui
    marketplace_ui.buyer_marketplace_page()

elif setting == "🏷️ Sell Your Car":
    import marketplace_ui
    marketplace_ui.sell_your_car_page()

elif setting == "📋 My Listed Cars":
    import marketplace_ui
    marketplace_ui.my_listings_page()

elif setting == "💬 Interested Buyers":
    import marketplace_ui
    marketplace_ui.interested_buyers_page()

elif setting == "🔔 Notifications":
    import marketplace_ui
    marketplace_ui.notifications_page()

elif setting == "📊 Showroom Performance":
    inputs.buyer_showroom_performance()

elif setting == "🏪 Marketplace Admin":
    import marketplace_ui
    marketplace_ui.admin_marketplace_page()

elif setting in ("AI Price Estimator", "🤖 AI Price Estimator"):
    import marketplace_ui
    marketplace_ui.price_estimator_page()
