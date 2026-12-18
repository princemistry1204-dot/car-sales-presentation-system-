import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import datetime

from frontend.components import page_layout as pl
from utils.helpers import API_BASE_URL

# =========================================================
# LOVABLE ADMIN DASHBOARD (MATCHING DASHBOARD.TSX)
# =========================================================
def dashboard():
    # 1. TOP STAT CARDS - all values computed live from the backend
    metrics = {}
    n_customers = 0
    try:
        m_res = requests.get(f"{API_BASE_URL}/get_showroom_metrics", timeout=5)
        metrics = m_res.json()
    except Exception:
        metrics = {}
    try:
        c_res = requests.get(f"{API_BASE_URL}/get_customers", timeout=5)
        cust = c_res.json()
        n_customers = len(cust) if isinstance(cust, list) else 0
    except Exception:
        n_customers = 0

    total_cars_val = metrics.get("total_cars", 0)
    avail_val = metrics.get("available_cars", 0)
    sold_val = metrics.get("sold_cars", 0)
    revenue_val = metrics.get("total_revenue", 0)
    bookings_val = metrics.get("total_bookings", 0)
    conversion = round(sold_val / total_cars_val * 100, 1) if total_cars_val else 0.0

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        pl.lovable_stat_card("Cars in stock", str(total_cars_val), delta=f"{avail_val} available", icon="🚘")
    with col2:
        pl.lovable_stat_card("Active customers", str(n_customers), delta="Registered buyers", icon="👥")
    with col3:
        pl.lovable_stat_card("Revenue (completed)", f"₹{revenue_val:,.0f}", delta="Settled payments", icon="💳")
    with col4:
        pl.lovable_stat_card("Conversion rate", f"{conversion}%", delta=f"{bookings_val} bookings", icon="📈")

    st.write("")

    # 2. CHARTS SECTION (2 COLS LEFT: SALES VS BOOKINGS AREA, 1 COL RIGHT: FUEL TYPE MIX DONUT)
    chart_left, chart_right = st.columns([2, 1])

    with chart_left:
        st.html("""
        <div class="panel-header" style="margin-bottom: 8px;">
            <div>
                <p class="panel-title">Sales vs bookings</p>
                <p class="panel-subtitle">Last 7 months showroom activity</p>
            </div>
        </div>
        """)

        months = []
        sales_units = []
        booking_units = []
        bookings_available = False

        try:
            bk_res = requests.get(f"{API_BASE_URL}/get_bookings", timeout=10)
            bk_rows = bk_res.json()
            if bk_rows and len(bk_rows[0]) == 7:
                bk_df = pd.DataFrame(bk_rows, columns=["Booking ID", "Customer ID", "Car ID", "Employee ID", "Date", "Amount", "Status"])
                bk_df["Date"] = pd.to_datetime(bk_df["Date"], errors="coerce")
                bk_df = bk_df.dropna(subset=["Date"])
                if not bk_df.empty:
                    last_month = bk_df["Date"].max().to_period("M")
                    period_range = pd.period_range(end=last_month, periods=7, freq="M")
                    bk_df["Month"] = bk_df["Date"].dt.to_period("M")
                    bookings_counts = bk_df.groupby("Month").size()
                    sales_mask = bk_df["Status"].astype(str).str.lower().isin(["delivered", "confirmed"])
                    sales_counts = bk_df[sales_mask].groupby("Month").size()
                    months = pd.period_range(end=last_month, periods=7, freq="M").strftime("%b").tolist()
                    booking_units = [int(bookings_counts.get(p, 0)) for p in period_range]
                    sales_units = [int(sales_counts.get(p, 0)) for p in period_range]
                    bookings_available = True
        except Exception:
            bookings_available = False

        if not bookings_available:
            st.info("No booking data yet — the trend chart will populate once bookings exist.")
        else:
            fig_area = go.Figure()
            fig_area.add_trace(go.Scatter(
                x=months,
                y=booking_units,
                mode='lines',
                name='Bookings',
                line=dict(color='#f59e0b', width=2.5, shape='spline'),
                fill='tozeroy',
                fillcolor='rgba(245, 158, 11, 0.12)',
                hovertemplate="<b>%{x}</b><br>Bookings: %{y} units<extra></extra>"
            ))
            fig_area.add_trace(go.Scatter(
                x=months,
                y=sales_units,
                mode='lines',
                name='Sales',
                line=dict(color='#3b82f6', width=2.5, shape='spline'),
                fill='tozeroy',
                fillcolor='rgba(59, 130, 246, 0.22)',
                hovertemplate="<b>%{x}</b><br>Sales: %{y} units<extra></extra>"
            ))

            fig_area.update_layout(
                template="plotly_dark",
                height=300,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter, sans-serif", color="#94a3b8"),
                margin=dict(l=10, r=10, t=10, b=10),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                ),
                xaxis=dict(
                    showgrid=False,
                    zeroline=False,
                    tickfont=dict(size=12)
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor="rgba(255, 255, 255, 0.05)",
                    zeroline=False,
                    tickfont=dict(size=12)
                )
            )
            st.plotly_chart(fig_area, use_container_width=True, config={"displayModeBar": False})

    with chart_right:
        st.html("""
        <div class="panel-header" style="margin-bottom: 8px;">
            <div>
                <p class="panel-title">Fuel type mix</p>
                <p class="panel-subtitle">Share of units sold</p>
            </div>
        </div>
        """)

        fuel_data = []

        try:
            cars_res = requests.get(f"{API_BASE_URL}/get_cars", timeout=10)
            cars_rows = cars_res.json()
            if cars_rows and len(cars_rows[0]) == 7:
                cars_df = pd.DataFrame(cars_rows, columns=["Car ID", "Brand", "Model", "Year", "Fuel_Type", "Status", "Price"])
                sold_mask = cars_df["Status"].astype(str).str.lower() == "sold"
                fuel_pool = cars_df[sold_mask] if sold_mask.any() else cars_df
                fuel_counts = fuel_pool["Fuel_Type"].astype(str).str.strip().value_counts()
                if not fuel_counts.empty:
                    fuel_palette = {"Petrol": "#3b82f6", "Diesel": "#38bdf8", "Electric": "#f59e0b", "Hybrid": "#10b981"}
                    fuel_total_live = float(fuel_counts.sum())
                    fuel_data = [
                        {"name": str(fuel), "value": round(int(count) / fuel_total_live * 100), "color": fuel_palette.get(str(fuel), "#38bdf8")}
                        for fuel, count in fuel_counts.items()
                    ]
        except Exception:
            fuel_data = []

        if not fuel_data:
            st.info("No vehicle data yet — fuel mix will appear once inventory exists.")
        else:
            fig_pie = go.Figure(data=[go.Pie(
                labels=[f["name"] for f in fuel_data],
                values=[f["value"] for f in fuel_data],
                hole=0.58,
                marker=dict(colors=[f["color"] for f in fuel_data]),
                textinfo='none',
                hoverinfo='label+percent',
                hovertemplate="<b>%{label}</b>: %{value}%<extra></extra>"
            )])

            fig_pie.update_layout(
                template="plotly_dark",
                height=210,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=5, r=5, t=5, b=5),
                showlegend=False
            )
            st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})

            fuel_total = sum(f["value"] for f in fuel_data) or 1
            legend_items = "".join([
                f'<li style="display: flex; justify-content: space-between; align-items: center; font-size: 12px; margin-bottom: 6px;">'
                f'<span style="display: flex; align-items: center; gap: 8px; color: #94a3b8;">'
                f'<span style="width: 8px; height: 8px; border-radius: 50%; background: {f["color"]};"></span>{f["name"]}'
                f'</span>'
                f'<span style="font-weight: 600; color: #f8fafc;">{f["value"] / fuel_total * 100:.0f}%</span>'
                f'</li>'
                for f in fuel_data
            ])
            st.html(f'<ul style="list-style: none; padding: 0; margin: 8px 0 0 0;">{legend_items}</ul>')

    st.write("")

    # 2b. INVENTORY ANALYTICS - all charts computed live from /get_cars
    _dashboard_inventory_charts()

    # 3. RECENT BOOKINGS TABLE
    view_df = pd.DataFrame()
    try:
        res = requests.get(f"{API_BASE_URL}/select", timeout=10)
        data = res.json()
        if data:
            df = pd.DataFrame(data, columns=[
                "Customer", "Brand", "Model", "Fuel", "Booking_Date",
                "Status", "Amount", "Payment_Method", "Payment_Status", "Agent"
            ])
            df["Vehicle"] = df["Brand"] + " " + df["Model"]
            df["Booking_Date"] = pd.to_datetime(df["Booking_Date"], errors="coerce")
            df = df.sort_values("Booking_Date", ascending=False)
            view_df = df[["Customer", "Vehicle", "Amount", "Status"]].copy()
            view_df["Amount"] = view_df["Amount"].fillna(0)
    except Exception:
        view_df = pd.DataFrame()

    pl.render_data_table(view_df, caption="Recent Bookings & Order Activity", status_col="Status")


def _dashboard_inventory_charts():
    """Live inventory + revenue analytics for the admin dashboard."""
    cars_df = pd.DataFrame()
    try:
        res = requests.get(f"{API_BASE_URL}/get_cars", timeout=10)
        rows = res.json()
        if rows and len(rows[0]) == 7:
            cars_df = pd.DataFrame(rows, columns=["Car ID", "Brand", "Model", "Year", "Fuel_Type", "Status", "Price"])
    except Exception:
        cars_df = pd.DataFrame()

    if cars_df.empty:
        st.info("No inventory data — analytics charts will appear once vehicles are added.")
        return

    st.markdown("<p class='stat-label' style='margin: 8px 0 12px 0;'>Inventory & Revenue Analytics</p>", unsafe_allow_html=True)

    def _panel(title, subtitle=""):
        st.html(f"""
        <div class="panel-header" style="margin-bottom: 8px;">
            <div>
                <p class="panel-title">{title}</p>
                <p class="panel-subtitle">{subtitle}</p>
            </div>
        </div>
        """)

    def _base_layout(fig, height=260):
        fig.update_layout(
            template="plotly_dark", height=height,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", color="#94a3b8"),
            margin=dict(l=10, r=10, t=10, b=10),
            coloraxis_showscale=False,
        )
        return fig

    row1 = st.columns(2)
    with row1[0]:
        _panel("Vehicles by brand", "Live fleet distribution")
        brand_counts = cars_df["Brand"].astype(str).str.strip().value_counts().reset_index()
        brand_counts.columns = ["Brand", "Count"]
        fig = px.bar(brand_counts, x="Brand", y="Count", color="Count",
                     color_continuous_scale=["#3b82f6", "#38bdf8"], text="Count")
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_xaxes(tickangle=-30)
        st.plotly_chart(_base_layout(fig), use_container_width=True, config={"displayModeBar": False})
    with row1[1]:
        _panel("Inventory by year", "Model year distribution")
        year_counts = cars_df["Year"].astype(int).value_counts().sort_index().reset_index()
        year_counts.columns = ["Year", "Count"]
        fig = px.bar(year_counts, x="Year", y="Count", color="Count",
                     color_continuous_scale=["#10b981", "#38bdf8"], text="Count")
        fig.update_traces(textposition="outside", cliponaxis=False)
        st.plotly_chart(_base_layout(fig), use_container_width=True, config={"displayModeBar": False})

    row2 = st.columns(2)
    with row2[0]:
        _panel("Average price by brand", "Showroom pricing (₹)")
        avg_price = cars_df.groupby("Brand")["Price"].mean().reset_index().sort_values("Price")
        avg_price.columns = ["Brand", "AvgPrice"]
        fig = px.bar(avg_price, x="AvgPrice", y="Brand", orientation="h", color="AvgPrice",
                     color_continuous_scale=["#f59e0b", "#f97316"],
                     labels={"AvgPrice": "Avg Price (₹)", "Brand": ""}, text_auto=".2s")
        st.plotly_chart(_base_layout(fig), use_container_width=True, config={"displayModeBar": False})
    with row2[1]:
        _panel("Fleet status distribution", "Available vs sold vs other")
        status_counts = cars_df["Status"].astype(str).str.strip().value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        colors = {"Available": "#10b981", "Sold": "#3b82f6", "Booked": "#f59e0b",
                  "Reserved": "#38bdf8", "Maintenance": "#94a3b8", "Under Service": "#94a3b8"}
        fig = px.pie(status_counts, names="Status", values="Count", hole=0.55,
                     color="Status", color_discrete_map=colors)
        fig.update_traces(textinfo="percent+label")
        st.plotly_chart(_base_layout(fig, 260), use_container_width=True, config={"displayModeBar": False})

    # Monthly revenue from payments
    try:
        p_res = requests.get(f"{API_BASE_URL}/get_payments", timeout=10)
        p_rows = p_res.json()
        if p_rows and len(p_rows[0]) == 6:
            pay_df = pd.DataFrame(p_rows, columns=["Payment ID", "Booking ID", "Date", "Amount", "Method", "Status"])
            pay_df["Date"] = pd.to_datetime(pay_df["Date"], errors="coerce")
            pay_df = pay_df.dropna(subset=["Date"])
            completed = pay_df[pay_df["Status"].astype(str).str.lower() == "completed"]
            if not completed.empty:
                completed = completed.copy()
                completed["Month"] = completed["Date"].dt.to_period("M").astype(str)
                rev = completed.groupby("Month")["Amount"].sum().reset_index()
                _panel("Monthly revenue", "Completed payments only")
                fig = px.bar(rev, x="Month", y="Amount", color="Amount",
                             color_continuous_scale=["#3b82f6", "#10b981"],
                             labels={"Amount": "Revenue (₹)", "Month": ""}, text_auto=".2s")
                st.plotly_chart(_base_layout(fig), use_container_width=True, config={"displayModeBar": False})
    except Exception:
        pass


def get_total_vehicles():
    try:
        res = requests.get(f"{API_BASE_URL}/total_vehicles", timeout=5)
        return res.json().get("total_vehicles", 0)
    except Exception:
        return 0
