import streamlit as st
def layout():
    st.markdown("""
        <style>

        /* ================================
        MAIN APP
        ================================ */

        .stApp {
            background: linear-gradient(
                135deg,
                #080c14 0%,
                #0f172a 50%,
                #111827 100%
            );

            color: white;
        }


        /* ================================
        SIDEBAR
        ================================ */

        section[data-testid="stSidebar"] {
            background: linear-gradient(
                180deg,
                #070b12,
                #111827
            );

            border-right: 1px solid rgba(255,255,255,0.08);
        }


        /* Sidebar text */

        section[data-testid="stSidebar"] * {
            color: #e5e7eb;
        }


        /* ================================
        HEADINGS
        ================================ */

        h1 {
            font-size: 40px !important;
            font-weight: 800 !important;
            letter-spacing: -1px;
        }

        h2 {
            font-weight: 750 !important;
        }

        h3 {
            font-weight: 700 !important;
        }


        /* ================================
        HERO CARD
        ================================ */

        .hero {
            padding: 32px;

            border-radius: 24px;

            background:
                radial-gradient(
                    circle at top right,
                    rgba(37,99,235,0.25),
                    transparent 40%
                ),
                linear-gradient(
                    145deg,
                    #151c2b,
                    #0b1120
                );

            border: 1px solid rgba(255,255,255,0.08);

            box-shadow:
                10px 15px 35px rgba(0,0,0,0.40);

            margin-bottom: 30px;
        }


        .hero-title {
            font-size: 36px;
            font-weight: 900;
            color: white;
            margin-bottom: 8px;
        }


        .hero-subtitle {
            color: #9ca3af;
            font-size: 16px;
        }


        /* ================================
        CARDS
        ================================ */

        .card {
            background: linear-gradient(
                145deg,
                rgba(255,255,255,0.08),
                rgba(255,255,255,0.02)
            );

            border: 1px solid rgba(255,255,255,0.10);

            border-radius: 20px;

            padding: 24px;

            box-shadow:
                8px 8px 25px rgba(0,0,0,0.35);

            backdrop-filter: blur(12px);

            transition: 0.3s ease;
        }


        .card:hover {
            transform: translateY(-4px);

            box-shadow:
                10px 15px 30px rgba(0,0,0,0.45);
        }


        .card-title {
            color: #9ca3af;
            font-size: 14px;
        }


        .card-value {
            color: white;
            font-size: 30px;
            font-weight: 800;
        }


        /* ================================
        BUTTONS
        ================================ */

        .stButton > button {
            border-radius: 12px;

            border: 1px solid rgba(255,255,255,0.10);

            background: linear-gradient(
                145deg,
                #2563eb,
                #1d4ed8
            );

            color: white;

            font-weight: 700;

            padding: 10px 20px;

            transition: 0.25s ease;
        }


        .stButton > button:hover {
            transform: translateY(-2px);

            box-shadow:
                0 8px 20px rgba(37,99,235,0.35);
        }


        /* ================================
        INPUTS
        ================================ */

        .stTextInput input,
        .stNumberInput input,
        .stSelectbox input,
        .stDateInput input {
            border-radius: 10px !important;
        }


        /* ================================
        DIVIDER
        ================================ */

        hr {
            border-color: rgba(255,255,255,0.08);
        }


        /* ================================
        SIDEBAR LOGO
        ================================ */

        .sidebar-logo {
            text-align: center;
            padding: 20px 5px;
        }


        .sidebar-icon {
            font-size: 48px;
        }


        .sidebar-title {
            font-size: 25px;
            font-weight: 800;
            color: white;
            margin-top: 5px;
        }


        .sidebar-subtitle {
            color: #6b7280;
            font-size: 13px;
        }

        </style>
        """, unsafe_allow_html=True)


def sidebar():
    with st.sidebar:
            st.html("""
                <div class="sidebar-logo">
                    <div class="sidebar-icon">🚗</div>

                    <div class="sidebar-title">
                        AutoSphere
                    </div>

                    <div class="sidebar-subtitle">
                        Automobile Management
                    </div>
                </div>
                """)

            st.divider()

def HeroSection():
    st.html("""
    <div class="hero">
        <div class="hero-title">
            🚘 Automobile Management System
        </div>

        <div class="hero-subtitle">
            Manage vehicles, customers, employees, bookings
            and payments from one powerful dashboard.
        </div>
    </div>
    """)
