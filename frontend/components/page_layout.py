import streamlit as st
import pandas as pd

def layout():
    # =========================================================
    # LOVABLE DESIGN SYSTEM (AUTODRIVE SALES INTELLIGENCE)
    # Deep carbon backgrounds, electric-blue accents, amber signal
    # =========================================================

    st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Sora:wght@400;500;600;700;800&display=swap');

/* =========================================================
   DESIGN TOKENS (FROM LOVABLE STYLES.CSS)
========================================================= */
:root {
    --font-display: 'Sora', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-mono: 'JetBrains Mono', monospace;

    --radius: 0.875rem;
    --radius-sm: 0.625rem;
    --radius-lg: 1rem;
    --radius-xl: 1.125rem;

    --background: #0e131f;
    --foreground: #f8fafc;
    --surface: #141c2b;
    --surface-2: #1c2638;
    --card: #141c2b;
    --card-foreground: #f8fafc;

    --primary: #3b82f6;
    --primary-foreground: #ffffff;
    --primary-glow: #38bdf8;

    --secondary: #1c2638;
    --secondary-foreground: #f1f5f9;

    --muted: rgba(255, 255, 255, 0.05);
    --muted-foreground: #94a3b8;

    --accent: #f59e0b;
    --success: #10b981;
    --warning: #f59e0b;
    --destructive: #ef4444;

    --border: rgba(255, 255, 255, 0.08);
    --border-hover: rgba(59, 130, 246, 0.4);

    --gradient-primary: linear-gradient(135deg, #3b82f6, #38bdf8);
    --gradient-surface: linear-gradient(160deg, rgba(28, 38, 56, 0.75), rgba(20, 28, 43, 0.88));
    --gradient-halo: radial-gradient(900px 480px at 15% -10%, rgba(59, 130, 246, 0.18), transparent 70%);
    --shadow-card: 0 1px 0 0 rgba(255, 255, 255, 0.06) inset, 0 18px 40px -32px rgba(0, 0, 0, 0.9);
    --shadow-elegant: 0 24px 60px -28px rgba(59, 130, 246, 0.35);
}

/* =========================================================
   GLOBAL RESET & TYPOGRAPHY
========================================================= */
html, body, [class*="css"] {
    font-family: var(--font-sans) !important;
    -webkit-font-smoothing: antialiased;
}

h1, h2, h3, h4, .font-display {
    font-family: var(--font-display) !important;
    letter-spacing: -0.02em;
}

.stApp {
    background: var(--gradient-halo), var(--background) !important;
    color: var(--foreground) !important;
}

/* Subtle Geometric Grid Background */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    opacity: 0.035;
    background-image:
        linear-gradient(to right, #ffffff 1px, transparent 1px),
        linear-gradient(to bottom, #ffffff 1px, transparent 1px);
    background-size: 56px 56px;
    z-index: 0;
}

.main .block-container {
    padding-top: 2rem !important;
    padding-bottom: 3.5rem !important;
    max-width: 1320px !important;
    animation: pageEnter 0.5s cubic-bezier(0.16, 1, 0.3, 1);
}

@keyframes pageEnter {
    from {
        opacity: 0;
        transform: translateY(12px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* =========================================================
   SIDEBAR (MATCHING LOVABLE APPSHELL)
========================================================= */
section[data-testid="stSidebar"] {
    background: #0f1523 !important;
    border-right: 1px solid var(--border) !important;
    box-shadow: 4px 0 24px rgba(0, 0, 0, 0.25);
}

.brand-box {
    padding: 12px 6px 18px;
    display: flex;
    align-items: center;
    gap: 14px;
}

.brand-logo-icon {
    width: 44px;
    height: 44px;
    display: grid;
    place-items: center;
    border-radius: 13px;
    background: var(--gradient-primary);
    color: #ffffff;
    font-size: 22px;
    box-shadow: 0 8px 24px -4px rgba(59, 130, 246, 0.45);
    flex-shrink: 0;
}

.brand-text-wrapper {
    display: flex;
    flex-direction: column;
}

.brand-name {
    font-family: var(--font-display) !important;
    font-size: 19px;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.1;
    letter-spacing: -0.02em;
}

.brand-subtitle {
    font-size: 11px;
    color: var(--muted-foreground);
    margin-top: 3px;
    font-weight: 500;
    letter-spacing: 0.04em;
}

/* Sidebar Navigation Items */
section[data-testid="stSidebar"] div[data-testid="stRadio"] {
    margin-top: 14px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 5px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    position: relative;
    display: flex !important;
    align-items: center;
    width: 100%;
    padding: 9px 13px !important;
    margin: 1px 0 !important;
    border-radius: 10px;
    background: transparent;
    border: 1px solid transparent;
    cursor: pointer;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
    display: none !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label p {
    margin: 0 !important;
    color: #94a3b8 !important;
    font-size: 13.5px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(255, 255, 255, 0.04);
    transform: translateX(3px);
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover p {
    color: #f1f5f9 !important;
}

/* Active Nav Item */
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: rgba(59, 130, 246, 0.14);
    border: 1px solid rgba(59, 130, 246, 0.28);
    box-shadow: inset 3px 0 0 #3b82f6;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {
    color: #ffffff !important;
    font-weight: 600 !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked)::after {
    content: "";
    position: absolute;
    right: 12px;
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #38bdf8;
    box-shadow: 0 0 10px #38bdf8;
}

/* Sidebar User Info Card */
.sidebar-user-panel {
    background: var(--gradient-surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px 16px;
    margin-top: 20px;
    box-shadow: var(--shadow-card);
}

.sidebar-user-title {
    font-size: 11px;
    color: var(--muted-foreground);
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.sidebar-user-name {
    font-size: 13px;
    font-weight: 600;
    color: #f8fafc;
    margin-top: 3px;
}

/* =========================================================
   LOVABLE APP HEADER (TITLE, SUBTITLE, LIVE BADGE)
========================================================= */
.lovable-app-header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding-bottom: 22px;
    margin-bottom: 24px;
    border-bottom: 1px solid var(--border);
    animation: pageEnter 0.4s ease-out;
}

.lovable-header-title {
    font-family: var(--font-display) !important;
    font-size: 26px !important;
    font-weight: 700 !important;
    color: #f8fafc !important;
    margin: 0 !important;
    letter-spacing: -0.02em;
}

.lovable-header-subtitle {
    font-size: 13.5px !important;
    color: var(--muted-foreground) !important;
    margin: 4px 0 0 0 !important;
}

.lovable-live-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 9999px;
    padding: 6px 14px;
    font-size: 12px;
    color: var(--muted-foreground);
    font-weight: 500;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
}

.lovable-live-badge .live-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 8px #10b981;
    animation: livePulse 2s infinite;
}

@keyframes livePulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.6; transform: scale(0.9); }
}

/* =========================================================
   LOVABLE STAT CARDS (PANEL WITH ACCENT BOTTOM LINE)
========================================================= */
.lovable-stat-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 16px;
    margin-bottom: 24px;
}

.lovable-stat-card {
    position: relative;
    overflow: hidden;
    padding: 20px;
    border-radius: var(--radius-xl);
    background: var(--gradient-surface);
    border: 1px solid var(--border);
    box-shadow: var(--shadow-card);
    transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
}

.lovable-stat-card:hover {
    transform: translateY(-4px);
    border-color: var(--border-hover);
    box-shadow: var(--shadow-elegant);
}

.stat-card-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
}

.stat-label {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    color: var(--muted-foreground);
    font-weight: 600;
}

.stat-value {
    font-family: var(--font-display) !important;
    font-size: 26px;
    font-weight: 700;
    color: #f8fafc;
    margin: 8px 0 2px 0;
    letter-spacing: -0.02em;
}

.stat-delta {
    font-size: 12px;
    color: #34d399;
    font-weight: 500;
}

.stat-delta-muted {
    font-size: 12px;
    color: var(--muted-foreground);
}

.stat-icon-badge {
    display: grid;
    place-items: center;
    width: 42px;
    height: 42px;
    border-radius: 12px;
    background: var(--surface-2);
    border: 1px solid rgba(255, 255, 255, 0.05);
    font-size: 20px;
    color: var(--primary);
    flex-shrink: 0;
}

.stat-card-bottom-line {
    position: absolute;
    inset-x: 0;
    bottom: 0;
    height: 2px;
    background: var(--gradient-primary);
    opacity: 0.7;
}

/* =========================================================
   STATUS PILLS (EXACT MATCH WITH LOVABLE STATCARD.TSX)
========================================================= */
.status-pill {
    display: inline-flex;
    align-items: center;
    padding: 3px 10px;
    border-radius: 9999px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.02em;
}

.pill-success {
    background: rgba(16, 185, 129, 0.15);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.25);
}

.pill-warning {
    background: rgba(245, 158, 11, 0.15);
    color: #fbbf24;
    border: 1px solid rgba(245, 158, 11, 0.25);
}

.pill-primary {
    background: rgba(59, 130, 246, 0.15);
    color: #60a5fa;
    border: 1px solid rgba(59, 130, 246, 0.25);
}

.pill-destructive {
    background: rgba(239, 68, 68, 0.15);
    color: #f87171;
    border: 1px solid rgba(239, 68, 68, 0.25);
}

/* =========================================================
   PANELS & CONTAINERS (MATCHING LOVABLE @UTILITY PANEL)
========================================================= */
.panel {
    background: var(--gradient-surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-xl);
    box-shadow: var(--shadow-card);
    padding: 20px;
    margin-bottom: 20px;
}

.panel-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
}

.panel-title {
    font-family: var(--font-display) !important;
    font-size: 15px;
    font-weight: 600;
    color: #f8fafc;
    margin: 0;
}

.panel-subtitle {
    font-size: 12px;
    color: var(--muted-foreground);
    margin: 2px 0 0 0;
}

/* =========================================================
   LOVABLE VEHICLE CARD (MATCHING CARS.TSX)
========================================================= */
.lovable-car-card {
    position: relative;
    padding: 20px;
    border-radius: var(--radius-xl);
    background: var(--gradient-surface);
    border: 1px solid var(--border);
    box-shadow: var(--shadow-card);
    transition: transform 0.25s ease, border-color 0.25s ease;
}

.lovable-car-card:hover {
    transform: translateY(-4px);
    border-color: var(--border-hover);
}

.car-card-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.car-brand {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    color: var(--muted-foreground);
    font-weight: 600;
}

.car-model {
    font-family: var(--font-display) !important;
    font-size: 18px;
    font-weight: 600;
    color: #f8fafc;
    margin: 8px 0 3px 0;
}

.car-meta {
    font-size: 12px;
    color: var(--muted-foreground);
    margin: 0;
}

.car-price {
    font-family: var(--font-display) !important;
    font-size: 18px;
    font-weight: 700;
    color: var(--primary);
    margin: 16px 0 0 0;
}

/* =========================================================
   LOVABLE AI PREDICTION CARD (MATCHING PREDICTIONS.TSX)
========================================================= */
.lovable-prediction-card {
    position: relative;
    padding: 22px;
    border-radius: var(--radius-xl);
    background: var(--gradient-surface);
    border: 1px solid var(--border);
    box-shadow: var(--shadow-card);
    transition: transform 0.25s ease, border-color 0.25s ease;
}

.lovable-prediction-card:hover {
    transform: translateY(-4px);
    border-color: var(--border-hover);
}

.pred-card-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
}

.pred-brand {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    color: var(--muted-foreground);
    font-weight: 600;
    margin: 0;
}

.pred-model {
    font-family: var(--font-display) !important;
    font-size: 17px;
    font-weight: 600;
    color: #f8fafc;
    margin: 4px 0 0 0;
}

.pred-demand-pill {
    padding: 3px 10px;
    border-radius: 9999px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.05em;
}

.pred-demand-high {
    background: rgba(16, 185, 129, 0.18);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.35);
}

.pred-demand-medium {
    background: rgba(245, 158, 11, 0.18);
    color: #fbbf24;
    border: 1px solid rgba(245, 158, 11, 0.35);
}

.pred-demand-low {
    background: rgba(59, 130, 246, 0.18);
    color: #60a5fa;
    border: 1px solid rgba(59, 130, 246, 0.35);
}

.pred-count {
    font-family: var(--font-display) !important;
    font-size: 26px;
    font-weight: 700;
    color: #f8fafc;
    margin: 16px 0 10px 0;
}

.pred-count-sub {
    font-size: 12px;
    font-weight: 400;
    color: var(--muted-foreground);
    margin-left: 4px;
}

.pred-progress-bg {
    height: 6px;
    border-radius: 9999px;
    background: var(--surface-2);
    overflow: hidden;
    margin-bottom: 14px;
}

.pred-progress-fill {
    height: 100%;
    border-radius: 9999px;
    transition: width 1s ease-in-out;
}

.pred-progress-fill.pred-demand-high { background: #10b981; }
.pred-progress-fill.pred-demand-medium { background: #f59e0b; }
.pred-progress-fill.pred-demand-low { background: #3b82f6; }

.pred-recommendation {
    font-size: 12px;
    line-height: 1.6;
    color: var(--muted-foreground);
    margin: 0;
}

/* =========================================================
   TABLES (MATCHING DATATABLE.TSX)
========================================================= */
.lovable-table-wrapper {
    background: var(--gradient-surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-xl);
    overflow: hidden;
    box-shadow: var(--shadow-card);
    margin-bottom: 24px;
}

.lovable-table-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 20px;
    border-bottom: 1px solid var(--border);
}

.lovable-table-title {
    font-size: 14px;
    font-weight: 600;
    color: #f8fafc;
}

.lovable-table-count {
    font-size: 12px;
    color: var(--muted-foreground);
}

.lovable-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13.5px;
}

.lovable-table th {
    background: var(--surface-2);
    color: var(--muted-foreground);
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    padding: 12px 18px;
    text-align: left;
    border-bottom: 1px solid var(--border);
}

.lovable-table td {
    padding: 13px 18px;
    border-bottom: 1px solid var(--border);
    color: #e2e8f0;
}

.lovable-table tr:last-child td {
    border-bottom: none;
}

.lovable-table tr:hover td {
    background: rgba(28, 38, 56, 0.45);
}

.font-mono-id {
    font-family: var(--font-mono) !important;
    font-size: 12px;
    color: var(--muted-foreground);
}

/* Streamlit Native DataFrame Styling */
div[data-testid="stDataFrame"] {
    border-radius: var(--radius-xl) !important;
    overflow: hidden !important;
    border: 1px solid var(--border) !important;
    background: var(--surface) !important;
    box-shadow: var(--shadow-card) !important;
}

/* =========================================================
   FORM INPUTS & BUTTONS
========================================================= */
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: #f8fafc !important;
    font-size: 13.5px !important;
    transition: all 0.2s ease !important;
}

.stTextInput input:focus,
.stNumberInput input:focus,
.stDateInput input:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2) !important;
}

div[data-baseweb="select"] > div {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: #f8fafc !important;
}

/* Primary Button (Electric Blue Gradient with Glow) */
.stButton > button {
    background: linear-gradient(135deg, #3b82f6, #2563eb) !important;
    border: 1px solid rgba(96, 165, 250, 0.3) !important;
    border-radius: 10px !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    font-size: 13.5px !important;
    padding: 10px 18px !important;
    box-shadow: 0 4px 14px rgba(37, 99, 235, 0.3) !important;
    transition: all 0.2s ease !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(37, 99, 235, 0.45) !important;
    filter: brightness(1.08) !important;
}

/* Tabs */
button[data-baseweb="tab"] {
    font-family: var(--font-sans) !important;
    font-weight: 600 !important;
    font-size: 13.5px !important;
    color: var(--muted-foreground) !important;
    border-bottom: 2px solid transparent !important;
    transition: all 0.2s ease !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #38bdf8 !important;
    border-bottom-color: #38bdf8 !important;
}

/* Dividers */
hr {
    border-color: var(--border) !important;
    opacity: 0.7;
}

/* Custom Scrollbar */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}

::-webkit-scrollbar-track {
    background: var(--background);
}

::-webkit-scrollbar-thumb {
    background: var(--surface-2);
    border-radius: 9999px;
}

::-webkit-scrollbar-thumb:hover {
    background: var(--primary);
}
""")

    # =========================================================
    # SIDEBAR BRAND HEADER
    # =========================================================
    with st.sidebar:
        st.html("""
        <div class="brand-box">
            <div class="brand-logo-icon">🚘</div>
            <div class="brand-text-wrapper">
                <span class="brand-name">AutoDrive</span>
                <span class="brand-subtitle">Sales Intelligence</span>
            </div>
        </div>
        """)
        st.divider()


def sidebar():
    pass


def chart():
    pass


def login():
    st.html("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sora:wght@500;600;700&display=swap');

    :root {
        --login-bg: #0e131f;
        --login-surface: #141c2b;
        --login-surface-raised: #1c2638;
        --login-text: #f8fafc;
        --login-muted: #94a3b8;
        --login-border: rgba(255, 255, 255, 0.08);
        --login-primary: #3b82f6;
        --login-primary-glow: #38bdf8;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    /* Hide the sidebar until the user is authenticated */
    section[data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] {
        display: none !important;
    }

    [data-testid="stAppViewContainer"] {
        min-height: 100vh;
        background:
            radial-gradient(800px 480px at 16% -8%, rgba(59, 130, 246, 0.18), transparent 68%),
            var(--login-bg) !important;
    }

    [data-testid="stAppViewContainer"]::before {
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        opacity: 0.035;
        background-image: linear-gradient(to right, #ffffff 1px, transparent 1px), linear-gradient(to bottom, #ffffff 1px, transparent 1px);
        background-size: 56px 56px;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 100% !important;
        min-height: 100vh;
        padding: 56px 24px 40px !important;
        box-sizing: border-box;
        position: relative;
        z-index: 1;
    }

    .auth-page-header,
    div[data-testid="stTabs"],
    .footer {
        width: min(100%, 460px) !important;
        margin-left: auto !important;
        margin-right: auto !important;
        box-sizing: border-box;
    }

    .auth-page-header {
        margin-bottom: 20px !important;
        text-align: left;
    }

    .auth-brand {
        display: flex;
        align-items: center;
        gap: 11px;
        margin-bottom: 30px;
    }

    .auth-brand-mark {
        display: grid;
        width: 38px;
        height: 38px;
        place-items: center;
        border-radius: 11px;
        background: linear-gradient(135deg, var(--login-primary), var(--login-primary-glow));
        color: #ffffff;
        font-size: 18px;
        box-shadow: 0 8px 20px rgba(59, 130, 246, 0.32);
    }

    .auth-brand-name {
        color: var(--login-text);
        font-family: 'Sora', sans-serif;
        font-size: 17px;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    .auth-brand-subtitle {
        margin-top: 2px;
        color: var(--login-muted);
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }

    .auth-eyebrow {
        margin: 0 0 9px;
        color: #60a5fa;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
    }

    .auth-page-header h1 {
        margin: 0;
        color: var(--login-text);
        font-family: 'Sora', sans-serif;
        font-size: clamp(28px, 5vw, 34px);
        font-weight: 700;
        letter-spacing: -0.04em;
        line-height: 1.15;
    }

    .auth-page-header > p:last-child {
        max-width: 390px;
        margin: 11px 0 0;
        color: var(--login-muted);
        font-size: 14px;
        line-height: 1.6;
    }

    div[data-testid="stTabs"] {
        padding: 8px;
        border: 1px solid var(--login-border);
        border-radius: 18px;
        background: linear-gradient(155deg, rgba(28, 38, 56, 0.82), rgba(20, 28, 43, 0.96));
        box-shadow: 0 1px 0 rgba(255, 255, 255, 0.06) inset, 0 22px 45px -35px rgba(0, 0, 0, 0.95);
    }

    div[data-testid="stTabs"] [data-baseweb="tab-list"] {
        display: flex;
        gap: 4px;
        margin: 0 0 22px;
        padding: 4px;
        border: 1px solid var(--login-border);
        border-radius: 11px;
        background: rgba(8, 13, 23, 0.42);
    }

    div[data-testid="stTabs"] [data-baseweb="tab"] {
        flex: 1 1 0;
        min-height: 36px;
        padding: 0 6px;
        border: 0;
        border-radius: 8px;
        background: transparent;
        color: var(--login-muted);
        font-family: 'Inter', sans-serif;
        font-size: 11px;
        font-weight: 600;
        white-space: nowrap;
    }

    div[data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"] {
        background: rgba(59, 130, 246, 0.18);
        color: #f8fafc;
        box-shadow: inset 0 0 0 1px rgba(96, 165, 250, 0.26);
    }

    div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
    div[data-testid="stTabs"] [data-baseweb="tab-border"] {
        display: none;
    }

    div[data-testid="stTabs"] [data-baseweb="tab-panel"] {
        padding: 0 16px 16px;
    }

    .mode-badge {
        display: flex;
        align-items: center;
        gap: 8px;
        margin: 0 0 20px;
        color: #cbd5e1;
        font-size: 12px;
        font-weight: 600;
    }

    .mode-badge span {
        display: grid;
        width: 28px;
        height: 28px;
        place-items: center;
        border: 1px solid rgba(59, 130, 246, 0.25);
        border-radius: 8px;
        background: rgba(59, 130, 246, 0.12);
        color: #93c5fd;
        font-size: 14px;
    }

    div[data-testid="stTabs"] .stTextInput {
        margin-bottom: 14px;
    }

    div[data-testid="stTabs"] .stTextInput label {
        margin-bottom: 7px;
        color: #cbd5e1;
        font-size: 12px;
        font-weight: 600;
    }

    div[data-testid="stTabs"] .stTextInput input {
        height: 44px;
        padding: 0 13px;
        border: 1px solid var(--login-border);
        border-radius: 9px;
        background: rgba(8, 13, 23, 0.42);
        color: var(--login-text);
        font-size: 13px;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }

    div[data-testid="stTabs"] .stTextInput input::placeholder {
        color: #64748b;
    }

    div[data-testid="stTabs"] .stTextInput input:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.16);
    }

    div[data-testid="stTabs"] .stButton {
        width: 100%;
        margin-top: 4px;
    }

    div[data-testid="stTabs"] .stButton > button {
        width: 100%;
        min-height: 44px;
        border: 1px solid rgba(96, 165, 250, 0.28);
        border-radius: 9px;
        background: linear-gradient(135deg, #3b82f6, #2563eb);
        color: #ffffff;
        font-family: 'Inter', sans-serif;
        font-size: 13px;
        font-weight: 700;
        box-shadow: 0 7px 18px rgba(37, 99, 235, 0.24);
        transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease;
    }

    div[data-testid="stTabs"] .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 23px rgba(37, 99, 235, 0.34);
        filter: brightness(1.06);
    }

    div[data-testid="stTabs"] [data-testid="stCaptionContainer"] {
        color: var(--login-muted);
        font-size: 11px;
    }

    .info-box {
        display: flex;
        align-items: center;
        gap: 9px;
        margin-top: 11px;
        padding: 10px 11px;
        border: 1px solid var(--login-border);
        border-radius: 9px;
        background: rgba(8, 13, 23, 0.24);
        color: var(--login-muted);
        font-size: 11px;
        line-height: 1.4;
    }

    .info-box span {
        color: #60a5fa;
        font-size: 13px;
    }

    .auth-divider {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 14px 0 16px;
        color: #64748b;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }

    .auth-divider::before,
    .auth-divider::after {
        content: "";
        flex: 1;
        height: 1px;
        background: var(--login-border);
    }

    div[data-testid="stTabs"] .stLinkButton > a {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 9px;
        min-height: 44px;
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 9px;
        background: #ffffff;
        color: #1f2937;
        font-family: 'Inter', sans-serif;
        font-size: 13px;
        font-weight: 700;
        text-decoration: none;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    div[data-testid="stTabs"] .stLinkButton > a:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.28);
        color: #111827;
    }

    .footer {
        margin-top: 22px !important;
        color: #64748b;
        font-size: 11px;
        text-align: center;
    }

    @media (max-width: 520px) {
        [data-testid="stMainBlockContainer"] {
            padding: 32px 16px !important;
        }

        div[data-testid="stTabs"] [data-baseweb="tab"] {
            font-size: 10px;
        }

        div[data-testid="stTabs"] [data-baseweb="tab-panel"] {
            padding: 0 12px 12px;
        }
    }

    /* Lovable Auto Predictor reference: compact, centered auth card. */
    [data-testid="stAppViewContainer"] {
        background: #080e16 !important;
    }

    [data-testid="stAppViewContainer"]::before {
        opacity: 0.04 !important;
        background-image:
            linear-gradient(to right, rgba(148, 163, 184, 0.55) 1px, transparent 1px),
            linear-gradient(to bottom, rgba(148, 163, 184, 0.55) 1px, transparent 1px) !important;
        background-size: 56px 56px !important;
    }

    [data-testid="stMainBlockContainer"] {
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        min-height: 100vh !important;
        padding: 40px 20px !important;
    }

    .auth-page-header,
    div[data-testid="stTabs"],
    .footer {
        width: 100% !important;
        max-width: 450px !important;
    }

    .auth-page-header {
        margin: 0 auto !important;
        padding: 34px 32px 24px !important;
        text-align: center !important;
        background: linear-gradient(160deg, #152131 0%, #101a29 100%) !important;
        border: 1px solid #2b3746 !important;
        border-bottom: 0 !important;
        border-radius: 16px 16px 0 0 !important;
        box-shadow: 0 22px 52px -34px rgba(0, 0, 0, 0.92) !important;
    }

    .auth-page-header h1 {
        margin: 0 0 10px !important;
        color: #f8fafc !important;
        font-family: 'Sora', sans-serif !important;
        font-size: 22px !important;
        font-weight: 700 !important;
        letter-spacing: -0.03em !important;
        line-height: 1.25 !important;
    }

    .auth-page-header > p:last-child {
        max-width: none !important;
        margin: 0 !important;
        color: #9fb4cf !important;
        font-size: 12px !important;
        line-height: 1.5 !important;
    }

    div[data-testid="stTabs"] {
        margin: 0 auto !important;
        padding: 0 32px 32px !important;
        background: linear-gradient(160deg, #152131 0%, #101a29 100%) !important;
        border: 1px solid #2b3746 !important;
        border-top: 0 !important;
        border-radius: 0 0 16px 16px !important;
        box-shadow: 0 22px 52px -34px rgba(0, 0, 0, 0.92) !important;
    }

    div[data-testid="stTabs"] [data-baseweb="tab-list"] {
        gap: 4px !important;
        height: 54px !important;
        margin: 0 0 21px !important;
        padding: 4px !important;
        border: 1px solid #33404e !important;
        border-radius: 16px !important;
        background: #1a2330 !important;
    }

    div[data-testid="stTabs"] [data-baseweb="tab"] {
        min-height: 44px !important;
        padding: 0 6px !important;
        border-radius: 12px !important;
        color: #a9b9cf !important;
        font-size: 11px !important;
        font-weight: 500 !important;
        line-height: 1.15 !important;
        white-space: normal !important;
    }

    div[data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"] {
        background: #202a37 !important;
        color: #f8fafc !important;
        font-weight: 700 !important;
        box-shadow: 0 1px 6px rgba(0, 0, 0, 0.22) !important;
    }

    div[data-testid="stTabs"] [data-baseweb="tab-panel"] {
        padding: 0 !important;
    }

    .mode-badge {
        width: fit-content !important;
        margin: 0 auto 24px !important;
        padding: 7px 14px !important;
        border: 1px solid #2d3947 !important;
        border-radius: 999px !important;
        background: #0d1521 !important;
        color: #aebed5 !important;
        font-size: 11px !important;
        font-weight: 500 !important;
    }

    .mode-badge span {
        display: inline !important;
        width: auto !important;
        height: auto !important;
        border: 0 !important;
        border-radius: 0 !important;
        background: transparent !important;
        color: inherit !important;
        font-size: 11px !important;
    }

    div[data-testid="stTabs"] .stTextInput {
        margin-bottom: 15px !important;
    }

    div[data-testid="stTabs"] .stTextInput label {
        margin-bottom: 7px !important;
        color: #a9c1df !important;
        font-size: 11px !important;
        font-weight: 600 !important;
    }

    div[data-testid="stTabs"] .stTextInput input {
        height: 42px !important;
        padding: 0 13px !important;
        border: 1px solid #374352 !important;
        border-radius: 12px !important;
        background: #1b2430 !important;
        color: #e5edf8 !important;
        font-size: 12px !important;
        box-shadow: none !important;
    }

    div[data-testid="stTabs"] .stTextInput input::placeholder {
        color: #8194af !important;
    }

    div[data-testid="stTabs"] .stTextInput input:focus {
        border-color: #38bdf8 !important;
        box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.13) !important;
    }

    div[data-testid="stTabs"] .stButton {
        margin-top: 8px !important;
    }

    div[data-testid="stTabs"] .stButton > button {
        min-height: 40px !important;
        border: 0 !important;
        border-radius: 13px !important;
        background: linear-gradient(100deg, #31a5f4, #0dc5dc) !important;
        color: #071521 !important;
        font-size: 12px !important;
        font-weight: 700 !important;
        box-shadow: none !important;
    }

    div[data-testid="stTabs"] .stButton > button:hover {
        transform: none !important;
        filter: brightness(1.07) !important;
        box-shadow: 0 0 0 1px rgba(103, 232, 249, 0.22) !important;
    }

    div[data-testid="stTabs"] [data-testid="stCaptionContainer"] {
        color: #9fb4cf !important;
        font-size: 10px !important;
    }

    .info-box {
        display: block !important;
        min-height: 38px !important;
        margin-top: 10px !important;
        padding: 10px 12px !important;
        box-sizing: border-box !important;
        border: 1px solid #34404e !important;
        border-radius: 12px !important;
        background: #1b2430 !important;
        color: #b0c1d7 !important;
        font-size: 11px !important;
        line-height: 1.35 !important;
        text-align: center !important;
    }

    .footer {
        margin: 25px auto 0 !important;
        color: #86bce7 !important;
        font-size: 11px !important;
        text-align: center !important;
    }

    @media (max-width: 520px) {
        [data-testid="stMainBlockContainer"] {
            display: block !important;
            min-height: 0 !important;
            padding: 32px 16px !important;
        }

        .auth-page-header {
            padding: 28px 20px 20px !important;
        }

        div[data-testid="stTabs"] {
            padding: 0 20px 24px !important;
        }
    }

    /* Alignment only: vertically centre the existing login stack. */
    .login-page-spacer {
        height: 90px;
    }

    </style>
    """)


def lovable_header(title: str, subtitle: str, badge_text: str = "Live data"):
    """
    Renders the official Lovable AppShell top header with title, subtitle,
    and the status pill badge.
    """
    badge_html = f'''
        <div class="lovable-live-badge">
            <span class="live-dot"></span>
            <span class="live-badge-icon">📊</span>
            <span>{badge_text}</span>
        </div>
    ''' if badge_text else ""

    st.html(f'''
        <div class="lovable-app-header">
            <div class="lovable-header-text">
                <h1 class="lovable-header-title">{title}</h1>
                <p class="lovable-header-subtitle">{subtitle}</p>
            </div>
            {badge_html}
        </div>
    ''')


def lovable_stat_card(label: str, value: str, delta: str = None, icon: str = "🚗"):
    """
    Renders the official Lovable StatCard component.
    """
    delta_html = f'<div class="stat-delta">{delta}</div>' if delta else ""
    st.html(f'''
        <div class="lovable-stat-card">
            <div class="stat-card-top">
                <div class="stat-info">
                    <p class="stat-label">{label}</p>
                    <p class="stat-value">{value}</p>
                    {delta_html}
                </div>
                <div class="stat-icon-badge">{icon}</div>
            </div>
            <div class="stat-card-bottom-line"></div>
        </div>
    ''')


def status_pill(status: str) -> str:
    """
    Returns HTML for a Lovable status pill badge.
    """
    status_lower = str(status).strip().lower()
    if status_lower in ["available", "confirmed", "settled", "active", "completed"]:
        tone = "pill-success"
    elif status_lower in ["booked", "pending", "processing", "maintenance"]:
        tone = "pill-warning"
    elif status_lower in ["sold", "reserved"]:
        tone = "pill-primary"
    else:
        tone = "pill-destructive"

    return f'<span class="status-pill {tone}">{status}</span>'


def vehicle_card(brand: str, model: str, year: int, fuel: str, price: float, status: str):
    """
    Renders a Lovable showroom vehicle card (from cars.tsx).
    """
    pill = status_pill(status)
    price_formatted = f"₹{price:,.0f}" if price > 100000 else f"${price:,.0f}"
    st.html(f'''
        <article class="lovable-car-card">
            <div class="car-card-top">
                <span class="car-brand">{brand}</span>
                {pill}
            </div>
            <h3 class="car-model">{model}</h3>
            <p class="car-meta">{year} · {fuel}</p>
            <p class="car-price">{price_formatted}</p>
        </article>
    ''')


def prediction_card(brand: str, model: str, predicted_count: int, percentage: float, demand: str, recommendation: str):
    """
    Renders a Lovable AI Demand prediction card (from predictions.tsx).
    """
    demand_class = f"pred-demand-{str(demand).strip().lower()}"
    st.html(f'''
        <article class="lovable-prediction-card">
            <div class="pred-card-top">
                <div>
                    <p class="pred-brand">{brand}</p>
                    <h3 class="pred-model">{model}</h3>
                </div>
                <span class="pred-demand-pill {demand_class}">{demand}</span>
            </div>
            <p class="pred-count">{predicted_count} <span class="pred-count-sub">bookings forecast</span></p>
            <div class="pred-progress-bg">
                <div class="pred-progress-fill {demand_class}" style="width: {min(max(percentage, 5), 100)}%;"></div>
            </div>
            <p class="pred-recommendation">{recommendation}</p>
        </article>
    ''')


def render_data_table(df: pd.DataFrame, caption: str = "Records", status_col: str = None):
    """
    Renders a modern Lovable DataTable with header count and status pills.
    """
    if df.empty:
        st.info(f"No records available in {caption}.")
        return

    columns = df.columns.tolist()
    rows_html = ""
    for _, row in df.iterrows():
        cells_html = ""
        for col in columns:
            val = row[col]
            if status_col and col == status_col:
                rendered_val = status_pill(str(val))
            elif "ID" in col.upper():
                rendered_val = f'<span class="font-mono-id">{val}</span>'
            elif "PRICE" in col.upper() or "AMOUNT" in col.upper():
                try:
                    rendered_val = f"₹{float(val):,.0f}" if float(val) > 100000 else f"${float(val):,.0f}"
                except Exception:
                    rendered_val = str(val)
            else:
                rendered_val = str(val)
            cells_html += f"<td>{rendered_val}</td>"
        rows_html += f"<tr>{cells_html}</tr>"

    headers_html = "".join([f"<th>{col}</th>" for col in columns])

    st.html(f'''
        <div class="lovable-table-wrapper">
            <div class="lovable-table-header">
                <span class="lovable-table-title">{caption}</span>
                <span class="lovable-table-count">{len(df)} records</span>
            </div>
            <div style="overflow-x: auto;">
                <table class="lovable-table">
                    <thead>
                        <tr>{headers_html}</tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>
            </div>
        </div>
    ''')
