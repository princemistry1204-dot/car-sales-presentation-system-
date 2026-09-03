import streamlit as st
def layout():
    # =========================================================
    # CUSTOM UI / CSS
    # =========================================================

    st.html("""
<style>

/* =========================================================
   GLOBAL
========================================================= */

.stApp {
    background:
        radial-gradient(
            circle at 85% 10%,
            rgba(37, 99, 235, 0.14),
            transparent 25%
        ),
        radial-gradient(
            circle at 10% 80%,
            rgba(14, 165, 233, 0.08),
            transparent 25%
        ),
        #070a10;

    color: #f8fafc;
}


/* =========================================================
   ANIMATED BACKGROUND GRID
========================================================= */

.stApp::before {
    content: "";

    position: fixed;

    inset: 0;

    pointer-events: none;

    opacity: 0.035;

    background-image:
        linear-gradient(#64748b 1px, transparent 1px),
        linear-gradient(90deg, #64748b 1px, transparent 1px);

    background-size: 45px 45px;

    animation: gridMove 18s linear infinite;

    z-index: 0;
}


@keyframes gridMove {

    from {
        background-position: 0 0;
    }

    to {
        background-position: 45px 45px;
    }

}


/* =========================================================
   PAGE ENTRANCE
========================================================= */

.main .block-container {
    animation: pageEnter 0.7s ease-out;
}


@keyframes pageEnter {

    from {
        opacity: 0;
        transform: translateY(15px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }

}


/* =========================================================
   SIDEBAR
========================================================= */

section[data-testid="stSidebar"] {

    background:
        radial-gradient(
            circle at 50% 15%,
            rgba(37, 99, 235, 0.10),
            transparent 28%
        ),
        #090d14;

    border-right: 1px solid #1e293b;
}


/* =========================================================
   SIDEBAR BRAND
========================================================= */

.brand-box {
    padding: 18px 8px 28px;

    text-align: center;
}


.brand-logo {

    width: 68px;
    height: 68px;

    margin: auto;

    display: flex;

    align-items: center;
    justify-content: center;

    border-radius: 20px;

    background:
        linear-gradient(
            145deg,
            #2563eb,
            #172554
        );

    border: 1px solid rgba(96,165,250,0.35);

    box-shadow:
        0 0 0 5px rgba(37,99,235,0.04),
        0 10px 35px rgba(37,99,235,0.30);

    font-size: 34px;

    animation: logoFloat 3s ease-in-out infinite;
}


@keyframes logoFloat {

    0%, 100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-5px);
    }

}


.brand-name {

    margin-top: 14px;

    font-size: 23px;

    font-weight: 800;

    color: #f8fafc;
}


.brand-subtitle {

    margin-top: 4px;

    font-size: 10px;

    color: #64748b;

    letter-spacing: 1.2px;
}


/* =========================================================
   SIDEBAR RADIO NAVIGATION
========================================================= */

section[data-testid="stSidebar"]
div[data-testid="stRadio"] {

    margin-top: 10px;
}


section[data-testid="stSidebar"]
div[role="radiogroup"] {

    gap: 6px;
}


section[data-testid="stSidebar"]
div[role="radiogroup"] label {

    position: relative;

    display: flex !important;

    align-items: center;

    width: 100%;

    padding: 11px 14px !important;

    margin: 2px 0 !important;

    border-radius: 12px;

    background: transparent;

    border: 1px solid transparent;

    cursor: pointer;

    transition:
        all 0.25s ease;
}


section[data-testid="stSidebar"]
div[role="radiogroup"]
label > div:first-child {

    display: none !important;
}


section[data-testid="stSidebar"]
div[role="radiogroup"]
label p {

    margin: 0 !important;

    color: #7f8da3 !important;

    font-size: 14px !important;

    font-weight: 550 !important;

    transition: all 0.25s ease;
}


section[data-testid="stSidebar"]
div[role="radiogroup"]
label:hover {

    transform: translateX(5px);

    background:
        rgba(37,99,235,0.07);

    border-color:
        rgba(37,99,235,0.12);
}


section[data-testid="stSidebar"]
div[role="radiogroup"]
label:hover p {

    color: #e2e8f0 !important;
}


/* ACTIVE */

section[data-testid="stSidebar"]
div[role="radiogroup"]
label:has(input:checked) {

    background:
        linear-gradient(
            90deg,
            rgba(37,99,235,0.20),
            rgba(37,99,235,0.04)
        );

    border-color:
        rgba(59,130,246,0.22);

    box-shadow:
        inset 3px 0 #3b82f6,
        0 5px 20px rgba(37,99,235,0.08);
}


section[data-testid="stSidebar"]
div[role="radiogroup"]
label:has(input:checked) p {

    color: white !important;

    font-weight: 700 !important;
}


section[data-testid="stSidebar"]
div[role="radiogroup"]
label:has(input:checked)::after {

    content: "";

    position: absolute;

    right: 14px;

    width: 6px;
    height: 6px;

    border-radius: 50%;

    background: #60a5fa;

    box-shadow:
        0 0 12px #3b82f6;

    animation: pulseDot 1.8s infinite;
}


@keyframes pulseDot {

    0%, 100% {
        box-shadow: 0 0 5px #3b82f6;
    }

    50% {
        box-shadow: 0 0 15px #60a5fa;
    }

}


/* =========================================================
   HERO
========================================================= */

.hero {

    position: relative;

    overflow: hidden;

    min-height: 240px;

    padding: 42px;

    border-radius: 28px;

    border: 1px solid #1e293b;

    background:

        radial-gradient(
            circle at 85% 50%,
            rgba(37,99,235,0.20),
            transparent 30%
        ),

        linear-gradient(
            110deg,
            #111827,
            #0c1320 60%,
            #101d35
        );

    box-shadow:
        0 25px 60px rgba(0,0,0,0.35);

    margin-bottom: 32px;

    animation: heroEnter 0.8s ease-out;
}


@keyframes heroEnter {

    from {
        opacity: 0;
        transform: translateY(-15px) scale(0.98);
    }

    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }

}


/* Hero blue glow */

.hero::before {

    content: "";

    position: absolute;

    width: 300px;
    height: 300px;

    right: -100px;
    top: -130px;

    border-radius: 50%;

    background: #2563eb;

    filter: blur(90px);

    opacity: 0.15;

    animation: glowMove 5s ease-in-out infinite;
}


@keyframes glowMove {

    0%, 100% {
        transform: translate(0,0);
    }

    50% {
        transform: translate(-45px,35px);
    }

}


/* Animated car */

.hero::after {

    content: "🚘";

    position: absolute;

    right: 55px;
    bottom: 22px;

    font-size: 115px;

    opacity: 0.13;

    filter: grayscale(20%);

    animation: carFloat 4s ease-in-out infinite;
}


@keyframes carFloat {

    0%, 100% {
        transform: translateY(0) rotate(-2deg);
    }

    50% {
        transform: translateY(-12px) rotate(2deg);
    }

}


.hero-tag {

    position: relative;

    display: inline-block;

    padding: 6px 13px;

    border-radius: 20px;

    background:
        rgba(37,99,235,0.10);

    border:
        1px solid rgba(59,130,246,0.25);

    color: #60a5fa;

    font-size: 11px;

    font-weight: 750;

    letter-spacing: 1.3px;
}


.hero-title {

    position: relative;

    margin-top: 16px;

    font-size: 40px;

    font-weight: 850;

    color: #f8fafc;

    letter-spacing: -1.2px;
}


.hero-description {

    position: relative;

    margin-top: 10px;

    max-width: 680px;

    color: #94a3b8;

    font-size: 15px;

    line-height: 1.7;
}


/* =========================================================
   STAT CARDS
========================================================= */

.stats {

    display: grid;

    grid-template-columns:
        repeat(4, 1fr);

    gap: 16px;

    margin-bottom: 35px;
}


.stat-card {

    position: relative;

    overflow: hidden;

    padding: 23px;

    min-height: 145px;

    border-radius: 20px;

    background:
        linear-gradient(
            145deg,
            #111827,
            #0b111c
        );

    border:
        1px solid #1e293b;

    box-shadow:
        0 12px 30px rgba(0,0,0,0.25);

    transition:
        transform 0.3s ease,
        border-color 0.3s ease,
        box-shadow 0.3s ease;
}


.stat-card::after {

    content: "";

    position: absolute;

    width: 80px;
    height: 80px;

    right: -30px;
    bottom: -30px;

    border-radius: 50%;

    background: #2563eb;

    filter: blur(35px);

    opacity: 0.10;
}


.stat-card:hover {

    transform:
        translateY(-7px);

    border-color:
        rgba(59,130,246,0.35);

    box-shadow:
        0 20px 45px rgba(0,0,0,0.35),
        0 0 20px rgba(37,99,235,0.07);
}


.stat-icon {

    font-size: 25px;

    margin-bottom: 13px;

    animation:
        iconFloat 3s ease-in-out infinite;
}


@keyframes iconFloat {

    0%, 100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-3px);
    }

}


.stat-label {

    color: #64748b;

    font-size: 11px;

    text-transform: uppercase;

    letter-spacing: 0.8px;
}


.stat-value {

    margin-top: 5px;

    color: #f8fafc;

    font-size: 29px;

    font-weight: 800;
}


.stat-status {

    margin-top: 7px;

    color: #22c55e;

    font-size: 11px;
}


/* =========================================================
   SECTION TITLE
========================================================= */

.section-header {

    display: flex;

    align-items: center;

    gap: 12px;

    margin: 28px 0 14px;
}


.section-line {

    width: 4px;

    height: 27px;

    border-radius: 10px;

    background:
        linear-gradient(
            180deg,
            #60a5fa,
            #2563eb
        );

    box-shadow:
        0 0 12px rgba(59,130,246,0.45);
}


.section-title {

    font-size: 21px;

    font-weight: 750;

    color: #f8fafc;
}


/* =========================================================
   INPUTS
========================================================= */

.stTextInput input,
.stNumberInput input,
.stDateInput input {

    background:
        #0e1522 !important;

    border:
        1px solid #263244 !important;

    border-radius:
        11px !important;

    transition:
        border-color 0.25s ease,
        box-shadow 0.25s ease;
}


.stTextInput input:focus,
.stNumberInput input:focus,
.stDateInput input:focus {

    border-color:
        #3b82f6 !important;

    box-shadow:
        0 0 0 2px rgba(59,130,246,0.10) !important;
}


/* =========================================================
   BUTTON
========================================================= */

.stButton > button {

    position: relative;

    overflow: hidden;

    border-radius: 11px;

    border: 1px solid #2563eb;

    background:
        linear-gradient(
            110deg,
            #2563eb,
            #1d4ed8,
            #2563eb
        );

    background-size: 200% 100%;

    color: white;

    font-weight: 700;

    transition:
        transform 0.2s ease,
        box-shadow 0.2s ease;

    animation:
        buttonGradient 4s linear infinite;
}


@keyframes buttonGradient {

    0% {
        background-position: 0% 50%;
    }

    100% {
        background-position: 200% 50%;
    }

}


.stButton > button:hover {

    transform:
        translateY(-3px);

    box-shadow:
        0 10px 30px rgba(37,99,235,0.30);
}


/* =========================================================
   DATAFRAME
========================================================= */

div[data-testid="stDataFrame"] {

    border-radius: 15px;

    overflow: hidden;

    border: 1px solid #1e293b;

    box-shadow:
        0 15px 35px rgba(0,0,0,0.20);
}


/* =========================================================
   DIVIDERS
========================================================= */

hr {

    border-color:
        #1e293b !important;

    opacity: 0.7;
}


/* =========================================================
   SCROLLBAR
========================================================= */

::-webkit-scrollbar {

    width: 7px;
}


::-webkit-scrollbar-track {

    background: #080b12;
}


::-webkit-scrollbar-thumb {

    background: #263244;

    border-radius: 10px;
}


::-webkit-scrollbar-thumb:hover {

    background: #3b82f6;
}

</style>
""")


    # =========================================================
    # SIDEBAR
    # =========================================================

    with st.sidebar:

        st.html("""
        <div class="brand-box">

            <div class="brand-logo">
                🚘
            </div>

            <div class="brand-name">
                AutoDrive
            </div>

            <div class="brand-subtitle">
                VEHICLE MANAGEMENT SYSTEM
            </div>

        </div>
        """)

        st.divider()


def sidebar():
    st.html("""
        <style>

        /* =====================================================
        SIDEBAR NAVIGATION
        ===================================================== */

        /* Radio container */
        section[data-testid="stSidebar"] div[data-testid="stRadio"] {
            margin-top: 10px;
        }


        /* Radio group */
        section[data-testid="stSidebar"] div[role="radiogroup"] {
            gap: 6px;
        }


        /* Each navigation item */
        section[data-testid="stSidebar"] div[role="radiogroup"] label {
            position: relative;

            display: flex !important;
            align-items: center;

            width: 100%;

            padding: 11px 14px !important;

            margin: 2px 0 !important;

            border-radius: 12px;

            background: transparent;

            border: 1px solid transparent;

            cursor: pointer;

            transition:
                background 0.2s ease,
                border 0.2s ease,
                transform 0.2s ease;
        }


        /* Hide the default radio circle */
        section[data-testid="stSidebar"]
        div[role="radiogroup"]
        label > div:first-child {
            display: none !important;
        }


        /* Navigation text */
        section[data-testid="stSidebar"]
        div[role="radiogroup"]
        label p {
            margin: 0 !important;

            color: #94a3b8 !important;

            font-size: 14px !important;

            font-weight: 550 !important;

            transition: color 0.2s ease;
        }


        /* Hover */
        section[data-testid="stSidebar"]
        div[role="radiogroup"]
        label:hover {
            background: rgba(37, 99, 235, 0.08);

            border: 1px solid rgba(37, 99, 235, 0.12);

            transform: translateX(3px);
        }


        section[data-testid="stSidebar"]
        div[role="radiogroup"]
        label:hover p {
            color: #e2e8f0 !important;
        }


        /* =====================================================
        ACTIVE RADIO ITEM
        ===================================================== */

        /* Selected item */
        section[data-testid="stSidebar"]
        div[role="radiogroup"]
        label:has(input:checked) {
            background:
                linear-gradient(
                    90deg,
                    rgba(37, 99, 235, 0.18),
                    rgba(37, 99, 235, 0.05)
                );

            border: 1px solid rgba(37, 99, 235, 0.25);

            box-shadow:
                inset 3px 0 0 #3b82f6,
                0 5px 15px rgba(0,0,0,0.15);
        }


        /* Selected text */
        section[data-testid="stSidebar"]
        div[role="radiogroup"]
        label:has(input:checked) p {
            color: #ffffff !important;

            font-weight: 700 !important;
        }


        /* =====================================================
        SMALL ACTIVE DOT
        ===================================================== */

        section[data-testid="stSidebar"]
        div[role="radiogroup"]
        label:has(input:checked)::after {
            content: "";

            position: absolute;

            right: 14px;

            width: 6px;
            height: 6px;

            border-radius: 50%;

            background: #3b82f6;

            box-shadow:
                0 0 10px rgba(59,130,246,0.8);
        }


        /* =====================================================
        SIDEBAR DIVIDER
        ===================================================== */

        section[data-testid="stSidebar"] hr {
            margin: 18px 0;

            border-color: #1e293b !important;
        }

        </style>
        """)

# def HeroSection():
#     st.html("""
#     <div class="hero">
#         <div class="hero-title">
#             🚘 Automobile Management System
#         </div>

#         <div class="hero-subtitle">
#             Manage vehicles, customers, employees, bookings
#             and payments from one powerful dashboard.
#         </div>
#     </div>
#     """)


def chart():
    st.html("""
        <style>
    
        /* Dashboard container */
        .dashboard-wrapper {
            padding: 10px 0 30px 0;
            animation: dashboardFade 0.8s ease;
        }
    
        @keyframes dashboardFade {
            from {
                opacity: 0;
                transform: translateY(15px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
    
        /* Dashboard Header */
        .dashboard-header {
            padding: 25px 30px;
            margin-bottom: 25px;
    
            background:
                linear-gradient(
                    135deg,
                    rgba(15, 23, 42, 0.95),
                    rgba(10, 15, 30, 0.98)
                );
    
            border: 1px solid rgba(59, 130, 246, 0.25);
            border-radius: 18px;
    
            box-shadow:
                0 10px 40px rgba(0,0,0,0.35),
                inset 0 0 30px rgba(37,99,235,0.04);
    
            position: relative;
            overflow: hidden;
        }
    
        .dashboard-header::before {
            content: "";
            position: absolute;
            width: 200px;
            height: 200px;
            background: rgba(37,99,235,0.15);
            filter: blur(70px);
            right: -50px;
            top: -80px;
        }
    
        .dashboard-tag {
            font-size: 11px;
            letter-spacing: 3px;
            color: #60a5fa;
            font-weight: 700;
            margin-bottom: 8px;
        }
    
        .dashboard-title {
            font-size: 32px;
            font-weight: 800;
            color: white;
            letter-spacing: -1px;
        }
    
        .dashboard-subtitle {
            color: #94a3b8;
            margin-top: 7px;
            font-size: 14px;
        }
    
    
        /* Chart Card */
        .chart-card {
            background:
                linear-gradient(
                    145deg,
                    rgba(15,23,42,0.96),
                    rgba(9,14,28,0.98)
                );

            border: 1px solid rgba(59, 130, 246, 0.2);
            border-radius: 18px;

            padding: 8px;

            margin-bottom: 20px;

            box-shadow:
                0 12px 35px rgba(0,0,0,0.35),
                inset 0 1px 0 rgba(255,255,255,0.05);

            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }

        .chart-card:hover {
            transform: translateY(-6px);

            border-color:
                rgba(59,130,246,0.5);

            box-shadow:
                0 20px 45px rgba(0,0,0,0.45),
                0 0 25px rgba(37,99,235,0.15);
        }

        .chart-title {
            padding: 12px 18px 0px 18px;

            color: #e2e8f0;
            font-size: 16px;
            font-weight: 700;
            letter-spacing: 0.5px;
        }

        .chart-description {
            padding: 4px 18px;

            color: #64748b;
            font-size: 12px;
        }

        /* =====================================================
        MODEL ACCURACY DESIGN
        ===================================================== */

        .accuracy-card {
            background:
                linear-gradient(
                    145deg,
                    rgba(15,23,42,0.98),
                    rgba(9,14,28,0.99)
                );
            border: 1px solid rgba(59, 130, 246, 0.3);
            border-radius: 20px;
            padding: 25px;
            text-align: center;
            box-shadow: 0 15px 35px rgba(0,0,0,0.4);
            animation: accuracyEnter 0.8s ease-out;
        }

        @keyframes accuracyEnter {
            from { opacity: 0; transform: scale(0.9); }
            to { opacity: 1; transform: scale(1); }
        }

        .accuracy-label {
            color: #60a5fa;
            font-size: 13px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            margin-bottom: 10px;
        }

        .accuracy-value {
            font-size: 48px;
            font-weight: 900;
            color: #ffffff;
            margin-bottom: 15px;
            text-shadow: 0 0 20px rgba(59, 130, 246, 0.5);
        }

        .accuracy-bar-container {
            width: 100%;
            height: 12px;
            background: rgba(30, 41, 59, 0.5);
            border-radius: 6px;
            overflow: hidden;
            position: relative;
            border: 1px solid rgba(59, 130, 246, 0.1);
        }

        .accuracy-bar-fill {
            height: 100%;
            background: linear-gradient(
                90deg,
                #2563eb,
                #60a5fa,
                #3b82f6
            );
            box-shadow: 0 0 15px rgba(59, 130, 246, 0.6);
            border-radius: 6px;
            transition: width 1.5s cubic-bezier(0.17, 0.67, 0.83, 0.67);
            animation: barGlow 3s linear infinite;
        }

        @keyframes barGlow {
            0% { opacity: 0.8; }
            50% { opacity: 1; filter: brightness(1.2); }
            100% { opacity: 0.8; }
        }

        </style>
        """)
    
    
        # ==============================
        # DASHBOARD HEADER
        # ==============================
    
    st.html("""
        <div class="dashboard-wrapper">
    
            <div class="dashboard-header">
    
                <div class="dashboard-tag">
                    AUTOMOTIVE MANAGEMENT
                </div>
    
                <div class="dashboard-title">
                    Business Dashboard
                </div>
    
                <div class="dashboard-subtitle">
                    Monitor bookings, payments and vehicle activity
                    from one centralized dashboard.
                </div>
    
            </div>
    
        </div>
        """)
    
def login():
        # ==========================================
    # AUTH PAGE CSS
    # ==========================================
    st.html("""
    <style>
    /* =========================================
       REMOVE DEFAULT STREAMLIT SPACING & SET THEME
    ========================================= */
    .block-container {
        padding-top: 3rem !important;
        padding-bottom: 2rem !important;
        max-width: 1050px !important;
    }

    /* =========================================
       BACKGROUND GLOW
    ========================================= */
    .auth-background {
        position: fixed;
        inset: 0;
        background: radial-gradient(
            circle at 50% 15%,
            rgba(37, 99, 235, 0.12),
            transparent 45%
        );
        pointer-events: none;
        z-index: -1;
    }

    /* =========================================
       TOP BRAND
    ========================================= */
    .brand-section {
        text-align: center;
        margin-bottom: 18px;
        animation: fadeDown 0.6s ease;
    }

    .brand-logo {
        width: 64px;
        height: 64px;
        margin: 0 auto;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 18px;
        background: linear-gradient(145deg, #2563eb, #172554);
        border: 1px solid rgba(96, 165, 250, 0.35);
        box-shadow: 0 10px 30px rgba(37, 99, 235, 0.30);
        font-size: 30px;
        animation: carFloat 3s ease-in-out infinite;
    }

    @keyframes carFloat {
        0%, 100% {
            transform: translateY(0);
        }
        50% {
            transform: translateY(-4px);
        }
    }

    .brand-name {
        margin-top: 10px;
        color: #f8fafc;
        font-size: 24px;
        font-weight: 800;
        letter-spacing: -0.5px;
    }

    .brand-tagline {
        margin-top: 3px;
        color: #64748b;
        font-size: 11px;
        letter-spacing: 2px;
        font-weight: 600;
    }

    /* =========================================
       AUTH CONTAINER CARD
    ========================================= */
    .st-key-auth_card_container,
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) {
        border-radius: 20px !important;
        background: linear-gradient(
            145deg,
            rgba(17, 24, 39, 0.96),
            rgba(10, 16, 30, 0.98)
        ) !important;
        border: 1px solid rgba(59, 130, 246, 0.22) !important;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.05) !important;
        padding: 24px 28px !important;
        animation: cardEnter 0.6s ease;
    }

    @keyframes cardEnter {
        from {
            opacity: 0;
            transform: translateY(16px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes fadeDown {
        from {
            opacity: 0;
            transform: translateY(-12px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    /* =========================================
       CARD HEADER
    ========================================= */
    .auth-heading {
        text-align: center;
        color: #f8fafc;
        font-size: 22px;
        font-weight: 800;
        margin-bottom: 4px;
    }

    .auth-description {
        text-align: center;
        color: #94a3b8;
        font-size: 13px;
        margin-bottom: 16px;
    }

    .portal-badge-user {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        background: rgba(59, 130, 246, 0.15);
        border: 1px solid rgba(59, 130, 246, 0.35);
        color: #60a5fa;
        font-size: 12px;
        font-weight: 600;
        margin-bottom: 12px;
    }

    .portal-badge-admin {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        background: rgba(234, 179, 8, 0.15);
        border: 1px solid rgba(234, 179, 8, 0.35);
        color: #facc15;
        font-size: 12px;
        font-weight: 600;
        margin-bottom: 12px;
    }

    /* =========================================
       SECURITY BADGE
    ========================================= */
    .security-badge {
        text-align: center;
        margin-top: 14px;
        padding: 8px 12px;
        border-radius: 8px;
        background: rgba(34, 197, 94, 0.06);
        border: 1px solid rgba(34, 197, 94, 0.15);
        color: #4ade80;
        font-size: 11px;
    }

    /* =========================================
       STREAMLIT INPUTS
    ========================================= */
    div[data-baseweb="input"] {
        background: #0f172a !important;
        border: 1px solid rgba(148, 163, 184, 0.2) !important;
        border-radius: 10px !important;
        transition: all 0.25s ease !important;
    }

    div[data-baseweb="input"]:focus-within {
        border-color: rgba(59, 130, 246, 0.75) !important;
        box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.15) !important;
    }

    div[data-baseweb="input"] input {
        color: #f8fafc !important;
    }

    /* =========================================
       BUTTON
    ========================================= */
    .stButton > button {
        width: 100%;
        border: none;
        border-radius: 10px;
        padding: 10px 16px;
        font-weight: 700;
        background: linear-gradient(
            135deg,
            #2563eb,
            #1d4ed8
        );
        color: white;
        box-shadow: 0 6px 18px rgba(37, 99, 235, 0.25);
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 24px rgba(37, 99, 235, 0.40);
    }

    /* =========================================
       TABS
    ========================================= */
    button[data-baseweb="tab"] {
        font-weight: 700;
        color: #94a3b8 !important;
        transition: all 0.25s ease;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #60a5fa !important;
    }

    /* =========================================
       FOOTER
    ========================================= */
    .auth-footer {
        text-align: center;
        color: #475569;
        font-size: 11px;
        margin-top: 20px;
        letter-spacing: 0.5px;
    }
    </style>

    <div class="auth-background"></div>
    """)

    # ==========================================
    # BRAND
    # ==========================================
    st.html("""
    <div class="brand-section">
        <div class="brand-logo">🚘</div>
        <div class="brand-name">AutoDrive</div>
        <div class="brand-tagline">AUTOMOBILE MANAGEMENT SYSTEM</div>
    </div>
    """)
