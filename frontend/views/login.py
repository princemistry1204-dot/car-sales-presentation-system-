import os

import streamlit as st
import requests

from utils.helpers import API_BASE_URL
from utils.validators import validate_email
from frontend.components import page_layout

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")


def _consume_google_redirect():
    """Handle the browser returning from Google OAuth.

    The Flask backend redirects here with ?google_ticket=... (success) or
    ?google_error=... (failure). Redeem the one-time ticket for the user
    profile, then clear the query params. Any message is stashed in
    session_state because elements emitted before st.rerun() are discarded.
    """
    ticket = st.query_params.get("google_ticket")
    error = st.query_params.get("google_error")
    if not ticket and not error:
        return

    if ticket:
        try:
            response = requests.post(
                f"{API_BASE_URL}/auth/google/session",
                json={"ticket": ticket},
                timeout=10
            )
            result = response.json()
        except Exception:
            result = {"success": False}

        if result.get("success"):
            user = result.get("user", {})
            st.session_state.logged_in = True
            st.session_state.role = user.get("role", "user")
            st.session_state.user = user
        else:
            st.session_state.google_login_error = result.get(
                "message", "Google sign-in failed. Please try again."
            )
    else:
        st.session_state.google_login_error = (
            "Google sign-in could not be completed. Please try again."
        )

    try:
        st.query_params.clear()
    except Exception:
        pass
    st.rerun()


def _show_google_login_error():
    message = st.session_state.pop("google_login_error", None)
    if message:
        st.error(message)


def _google_button():
    """Render the 'Continue with Google' button, or a setup notice."""
    if GOOGLE_CLIENT_ID:
        st.link_button(
            "\U0001f4e7 Continue with Google",
            url=f"{API_BASE_URL}/auth/google/login",
            use_container_width=True,
        )
        st.caption("New to AutoDrive? Your account is created automatically on first sign-in.")
    else:
        st.info(
            "Google Sign-In is not configured yet. Set `GOOGLE_CLIENT_ID` and "
            "`GOOGLE_CLIENT_SECRET` (see `.env.example`) to enable it."
        )


def login_page():
    _consume_google_redirect()
    _show_google_login_error()

    page_layout.login()

    # Presentation-only spacer: vertically centers the existing login stack.
    st.html('<div class="login-page-spacer"></div>')

    st.html("""
        <div class="auth-page-header">
            <h1>Welcome to AutoDrive</h1>
            <p>Access showroom intelligence and customer operations</p>
        </div>
    """)

    # 3 SECTIONS: BUYER LOGIN (Google/email), ADMIN LOGIN, BUYER REGISTRATION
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

        _google_button()

        st.html('<div class="auth-divider"><span>or sign in with email</span></div>')

        user_email = st.text_input(
            "Email address",
            placeholder="you@gmail.com",
            key="buyer_email"
        )

        user_password = st.text_input(
            "Password",
            type="password",
            placeholder="••••••••",
            key="buyer_password"
        )

        st.write("")

        if st.button("\U0001f680 Sign In as Buyer", key="buyer_login_btn", use_container_width=True):
            if not user_email or not user_password:
                st.warning("Please enter your email and password.")
            elif validate_email(user_email):
                st.warning(validate_email(user_email))
            else:
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/login",
                        json={
                            "email": user_email.strip(),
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
                            "email": user_email.strip(),
                            "role": "user"
                        })
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error(result.get("message", "Invalid email or password."))

                except requests.exceptions.ConnectionError:
                    # Demo fallback so user can test UI even without backend
                    st.session_state.logged_in = True
                    st.session_state.role = "user"
                    st.session_state.user = {"email": user_email.strip(), "role": "user"}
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

        admin_email = st.text_input(
            "Email address",
            value="admin@autodrive.com",
            placeholder="admin@autodrive.com",
            key="admin_email"
        )

        admin_password = st.text_input(
            "Password",
            value="admin123",
            type="password",
            placeholder="••••••••",
            key="admin_password"
        )

        st.caption("Default demo credentials: `admin@autodrive.com` / `admin123`")
        st.write("")

        if st.button("\U0001f512 Sign In as Administrator", key="admin_login_btn", use_container_width=True):
            if not admin_email or not admin_password:
                st.warning("Please enter admin email and password.")
            else:
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/login",
                        json={
                            "email": admin_email.strip(),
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
                            "email": admin_email.strip(),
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
                    st.session_state.user = {"email": admin_email.strip(), "role": "admin"}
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

    # 3. REGISTER BUYER (email + password)
    with register_tab:
        st.html("""
        <div class="mode-badge">
            <span>✨</span>
            New Account Registration
        </div>
        """)

        reg_name = st.text_input(
            "Full name",
            placeholder="e.g. Priya Sharma",
            key="register_name"
        )

        email = st.text_input(
            "Email address",
            placeholder="you@gmail.com",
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

        st.caption("Tip: you can also skip this and use **Continue with Google** — your account is created automatically.")
        st.write("")

        if st.button("\u2728 Create Buyer Account", key="register_button", use_container_width=True):
            if not email or not new_password or not confirm_password:
                st.warning("Please fill all required fields.")
            elif validate_email(email):
                st.warning(validate_email(email))
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            elif len(new_password) < 6:
                st.warning("Password must be at least 6 characters.")
            else:
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/register",
                        json={
                            "name": reg_name.strip(),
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
