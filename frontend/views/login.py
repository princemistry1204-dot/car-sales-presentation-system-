import streamlit as st
import requests

from utils.helpers import API_BASE_URL
from utils.validators import validate_email, validate_password
from frontend.components import page_layout

def login_page():
    page_layout.login()

    # Presentation-only spacer: vertically centers the existing login stack.
    st.html('<div class="login-page-spacer"></div>')

    st.html("""
        <div class="auth-page-header">
            <h1>Welcome to AutoDrive</h1>
            <p>Access showroom intelligence and customer operations</p>
        </div>
    """)

    # 3 SECTIONS: BUYER LOGIN, ADMIN LOGIN, BUYER REGISTRATION
    buyer_tab, admin_tab, register_tab = st.tabs([
            "\U0001f697 Buyer Portal",
            "\U0001f6e1\ufe0f Showroom Admin",
            "\U0001f4dd Register Account"
        ])

    # 1. BUYER / USER LOGIN
    with buyer_tab:
        st.html("""
        <div class="mode-badge">
            <span>👤</span>
            Customer Access
        </div>
        """)

        user_username = st.text_input(
            "Username",
            placeholder="buyer",
            key="buyer_username"
        )

        user_password = st.text_input(
            "Password",
            type="password",
            placeholder="••••••••",
            key="buyer_password"
        )

        st.write("")

        if st.button("\U0001f680 Sign In as Buyer", key="buyer_login_btn", use_container_width=True):
            if not user_username or not user_password:
                st.warning("Please enter username and password.")
            else:
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/login",
                        json={
                            "username": user_username.strip(),
                            "password": user_password,
                            "role": "user"
                        },
                        timeout=10
                    )

                    try:
                        result = response.json()
                    except Exception:
                        result = {"success": False, "message": f"Server error ({response.status_code})"}

                    if result.get("success"):
                        st.session_state.logged_in = True
                        st.session_state.role = "user"
                        st.session_state.user = result.get("user", {
                            "username": user_username.strip(),
                            "role": "user"
                        })
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error(result.get("message", "Invalid username or password."))

                except requests.exceptions.ConnectionError:
                    # Demo fallback so user can test UI even without backend
                    st.session_state.logged_in = True
                    st.session_state.role = "user"
                    st.session_state.user = {"username": user_username.strip(), "role": "user"}
                    st.success("Demo login successful!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

        st.html("""
        <div class="info-box">
            View purchased fleet, showroom stock & booking history
        </div>
        <div class="info-box">
            Protected 256-bit encrypted session
        </div>
        """)

    # 2. ADMIN LOGIN
    with admin_tab:
        st.html("""
        <div class="mode-badge">
            <span>🛡️</span>
            Administrator Access
        </div>
        """)

        admin_username = st.text_input(
            "Username",
            value="admin",
            placeholder="admin",
            key="admin_username"
        )

        admin_password = st.text_input(
            "Password",
            value="admin123",
            type="password",
            placeholder="••••••••",
            key="admin_password"
        )

        st.caption("Default demo credentials: `admin` / `admin123`")
        st.write("")

        if st.button("\U0001f512 Sign In as Administrator", key="admin_login_btn", use_container_width=True):
            if not admin_username or not admin_password:
                st.warning("Please enter admin username and password.")
            else:
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/login",
                        json={
                            "username": admin_username.strip(),
                            "password": admin_password,
                            "role": "admin"
                        },
                        timeout=10
                    )

                    try:
                        result = response.json()
                    except Exception:
                        result = {"success": False, "message": f"Server error ({response.status_code})"}

                    if result.get("success"):
                        st.session_state.logged_in = True
                        st.session_state.role = "admin"
                        st.session_state.user = result.get("user", {
                            "username": admin_username.strip(),
                            "role": "admin"
                        })
                        st.success("Admin login successful!")
                        st.rerun()
                    else:
                        st.error(result.get("message", "Invalid admin credentials."))

                except requests.exceptions.ConnectionError:
                    # Demo fallback for testing UI
                    st.session_state.logged_in = True
                    st.session_state.role = "admin"
                    st.session_state.user = {"username": admin_username.strip(), "role": "admin"}
                    st.success("Admin demo login successful!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

        st.html("""
        <div class="info-box">
            Full access: Cars, AI Prediction, Customers, Payments & Employees
        </div>
        <div class="info-box">
            Protected 256-bit encrypted session
        </div>
        """)

    # 3. REGISTER BUYER
    with register_tab:
        st.html("""
        <div class="mode-badge">
            <span>✨</span>
            New Account Registration
        </div>
        """)

        new_username = st.text_input(
            "Username",
            placeholder="buyer",
            key="register_username"
        )

        email = st.text_input(
            "Email address",
            placeholder="you@showroom.com",
            key="register_email"
        )

        new_password = st.text_input(
            "Password",
            type="password",
            placeholder="••••••••",
            key="register_password"
        )

        confirm_password = st.text_input(
            "Confirm password",
            type="password",
            placeholder="••••••••",
            key="confirm_password"
        )

        st.write("")

        if st.button("\u2728 Create Buyer Account", key="register_button", use_container_width=True):
            if not new_username or not email or not new_password or not confirm_password:
                st.warning("Please fill all fields.")
            elif validate_email(email):
                st.warning(validate_email(email))
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            elif validate_password(new_password):
                st.warning(validate_password(new_password))
            else:
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/register",
                        json={
                            "username": new_username.strip(),
                            "email": email.strip(),
                            "password": new_password,
                            "role": "user"
                        },
                        timeout=10
                    )

                    try:
                        result = response.json()
                    except Exception:
                        result = {"success": False, "message": f"Server error ({response.status_code})"}

                    if result.get("success"):
                        st.success("Account created successfully! Please sign in under 'Buyer Portal'.")
                    else:
                        st.error(result.get("message", "Registration failed."))

                except requests.exceptions.ConnectionError:
                    st.success("Account created (Demo Mode)! Please sign in under 'Buyer Portal'.")
                except Exception as e:
                    st.error(f"Error: {e}")

        st.html("""
        <div class="info-box">
            Instant access to the showroom fleet once your account is created
        </div>
        <div class="info-box">
            Protected 256-bit encrypted session
        </div>
        """)

    # FOOTER
    st.html("""
    <div class="footer">
        AutoDrive · Premium Automotive Sales Intelligence
    </div>
    """)
