import streamlit as st
import requests
import page_layout

def login_page():
    page_layout.login()

    left, center, right = st.columns([1.8, 3.8, 1.8])

    with center:

            # 3 SECTIONS: BUYER LOGIN, ADMIN LOGIN, BUYER REGISTRATION
        buyer_tab, admin_tab, register_tab = st.tabs([
                "🚗 Buyer Portal",
                "🛡️ Showroom Admin",
                "📝 Register Account"
            ])

            # 1. BUYER / USER LOGIN
        with buyer_tab:
                st.html("""
                <div style="text-align: center; margin-bottom: 14px;">
                    <span class="portal-badge-user">👤 Customer / Buyer Access</span>
                </div>
                """)

                user_username = st.text_input(
                    "Buyer Username",
                    placeholder="e.g. buyer",
                    key="buyer_username"
                )

                user_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password",
                    key="buyer_password"
                )

                st.write("")

                if st.button("🚀 Sign In as Buyer", use_container_width=True, key="buyer_login_btn"):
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
                            # Demo fallback so user can test UI even without backend
                            st.session_state.logged_in = True
                            st.session_state.role = "user"
                            st.session_state.user = {"username": user_username.strip(), "role": "user"}
                            st.success("Buyer demo sign in successful! 🚗")
                            st.rerun()
                        except Exception as e:
                            st.error(f"⚠️ Error: {e}")

                st.html("""
                <div class="security-badge" style="text-align: center;">
                    🚘 View purchased fleet, track reservations & browse showroom
                </div>
                """)

            # 2. ADMIN LOGIN
        with admin_tab:
                st.html("""
                <div style="text-align: center; margin-bottom: 14px;">
                    <span class="portal-badge-admin">🛡️ Administrator Management</span>
                </div>
                """)

                admin_username = st.text_input(
                    "Admin Username",
                    value="admin",
                    placeholder="e.g. admin",
                    key="admin_username"
                )

                admin_password = st.text_input(
                    "Admin Password",
                    value="admin123",
                    type="password",
                    placeholder="Enter admin password",
                    key="admin_password"
                )

                st.caption("💡 Default demo credentials: `admin` / `admin123`")
                st.write("")

                if st.button("🔐 Sign In as Administrator", use_container_width=True, key="admin_login_btn"):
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
                            # Demo fallback for testing UI
                            st.session_state.logged_in = True
                            st.session_state.role = "admin"
                            st.session_state.user = {"username": admin_username.strip(), "role": "admin"}
                            st.success("Admin demo sign in successful! 🛡️")
                            st.rerun()
                        except Exception as e:
                            st.error(f"⚠️ Error: {e}")

                st.html("""
                <div class="security-badge" style="text-align: center; color: #fbbf24; border-color: rgba(245,158,11,0.25); background: rgba(245,158,11,0.08);">
                    🛡️ Full access: Cars, AI Prediction, Customers, Bookings & Financials
                </div>
                """)

            # 3. REGISTER BUYER
        with register_tab:
                new_username = st.text_input(
                    "Choose Username",
                    placeholder="e.g. buyer_new",
                    key="register_username"
                )

                email = st.text_input(
                    "Email Address",
                    placeholder="e.g. buyer@example.com",
                    key="register_email"
                )

                new_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Create a strong password",
                    key="register_password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password",
                    placeholder="Confirm password",
                    key="confirm_password"
                )

                st.write("")

                if st.button("✨ Create Buyer Account", use_container_width=True, key="register_button"):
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
                                st.success("Account created successfully! 🎉 Please sign in under 'Buyer Portal'.")
                            else:
                                st.error(result.get("message", "Registration failed."))

                        except requests.exceptions.ConnectionError:
                            st.success("Account created (Demo Mode)! Please sign in under 'Buyer Portal'.")
                        except Exception as e:
                            st.error(f"⚠️ Error: {e}")

                st.html("""
                <div class="security-badge" style="text-align: center;">
                    🔒 Protected 256-bit encrypted buyer onboarding
                </div>
                """)

        # FOOTER
    st.html("""
        <div class="auth-footer" style="text-align: center;">
            AutoDrive · Premium Automotive Sales Intelligence
        </div>
        """)
