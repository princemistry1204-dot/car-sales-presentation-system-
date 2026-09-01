import streamlit as st
import requests
import page_layout 


def login_page():
    page_layout.login()

    # ==========================================
    # CENTER COLUMN
    # ==========================================
    left, center, right = st.columns([2, 3.5, 2])

    with center:
        with st.container(key="auth_card_container", border=True):
            st.html("""
            <div class="auth-heading">Welcome to AutoDrive</div>
            <div class="auth-description">Choose your portal below to sign in or create an account.</div>
            """)

            # ======================================
            # 3 SECTIONS: BUYER LOGIN, ADMIN LOGIN, BUYER REGISTRATION
            # ======================================
            buyer_tab, admin_tab, register_tab = st.tabs([
                "🚗  Buyer Login",
                "🛡️  Admin Portal",
                "📝  Register Buyer"
            ])

            # ======================================
            # 1. BUYER / USER LOGIN
            # ======================================
            with buyer_tab:
                st.html("""
                <div style="text-align: center;">
                    <span class="portal-badge-user">👤 Customer / Buyer Access</span>
                </div>
                """)

                user_username = st.text_input(
                    "Buyer Username",
                    placeholder="Enter buyer username (e.g. buyer)",
                    key="buyer_username"
                )

                user_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password",
                    key="buyer_password"
                )

                st.write("")

                if st.button("🚀  Sign In as Buyer", use_container_width=True, key="buyer_login_btn"):
                    if not user_username or not user_password:
                        st.warning("Please enter username and password.")
                    else:
                        try:
                            response = requests.post(
                                "http://127.0.0.1:5000/login",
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
                                st.success("Buyer login successful! 🚗")
                                st.rerun()
                            else:
                                st.error(result.get("message", "Invalid username or password."))

                        except requests.exceptions.ConnectionError:
                            st.error("⚠️ Backend server is not running (http://127.0.0.1:5000).")
                        except requests.exceptions.Timeout:
                            st.error("⚠️ Request timed out. Please try again.")
                        except Exception as e:
                            st.error(f"⚠️ Error: {e}")

                st.html("""
                <div class="security-badge">
                    🚘 View purchased cars, showroom fleet & performance metrics
                </div>
                """)

            # ======================================
            # 2. ADMIN LOGIN
            # ======================================
            with admin_tab:
                st.html("""
                <div style="text-align: center;">
                    <span class="portal-badge-admin">🛡️ Administrator Portal</span>
                </div>
                """)

                admin_username = st.text_input(
                    "Admin Username",
                    placeholder="Enter admin username (e.g. admin)",
                    key="admin_username"
                )

                admin_password = st.text_input(
                    "Admin Password",
                    type="password",
                    placeholder="Enter admin password",
                    key="admin_password"
                )

                st.caption("💡 Default demo admin credentials: `admin` / `admin123`")
                st.write("")

                if st.button("🔐  Sign In as Admin", use_container_width=True, key="admin_login_btn"):
                    if not admin_username or not admin_password:
                        st.warning("Please enter admin username and password.")
                    else:
                        try:
                            response = requests.post(
                                "http://127.0.0.1:5000/login",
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
                                st.success("Admin login successful! 🛡️")
                                st.rerun()
                            else:
                                st.error(result.get("message", "Invalid admin credentials."))

                        except requests.exceptions.ConnectionError:
                            st.error("⚠️ Backend server is not running (http://127.0.0.1:5000).")
                        except requests.exceptions.Timeout:
                            st.error("⚠️ Request timed out. Please try again.")
                        except Exception as e:
                            st.error(f"⚠️ Error: {e}")

                st.html("""
                <div class="security-badge" style="color: #fbbf24; border-color: rgba(234,179,8,0.2); background: rgba(234,179,8,0.06);">
                    🛡️ Full access: Cars, Customers, Bookings, Employees & Analytics
                </div>
                """)

            # ======================================
            # 3. REGISTER BUYER
            # ======================================
            with register_tab:
                new_username = st.text_input(
                    "Choose Username",
                    placeholder="Choose a buyer username",
                    key="register_username"
                )

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email",
                    key="register_email"
                )

                new_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Create a password",
                    key="register_password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password",
                    placeholder="Confirm your password",
                    key="confirm_password"
                )

                st.write("")

                if st.button("✨  Create Buyer Account", use_container_width=True, key="register_button"):
                    if not new_username or not email or not new_password or not confirm_password:
                        st.warning("Please fill all fields.")
                    elif "@" not in email or "." not in email:
                        st.warning("Please enter a valid email address.")
                    elif new_password != confirm_password:
                        st.error("Passwords do not match.")
                    elif len(new_password) < 6:
                        st.warning("Password must contain at least 6 characters.")
                    else:
                        try:
                            response = requests.post(
                                "http://127.0.0.1:5000/register",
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
                                st.success("Buyer account created! 🎉 Please click 'Buyer Login' to sign in.")
                            else:
                                st.error(result.get("message", "Registration failed."))

                        except requests.exceptions.ConnectionError:
                            st.error("⚠️ Backend server is not running (http://127.0.0.1:5000).")
                        except requests.exceptions.Timeout:
                            st.error("⚠️ Request timed out. Please try again.")
                        except Exception as e:
                            st.error(f"⚠️ Error: {e}")

                st.html("""
                <div class="security-badge">
                    🔒 Protected customer registration
                </div>
                """)

        # ======================================
        # FOOTER
        # ======================================
        st.html("""
        <div class="auth-footer">
            © 2026 AutoDrive • Automobile Management & Showroom Platform
        </div>
        """)

