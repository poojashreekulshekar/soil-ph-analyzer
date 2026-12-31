import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from nav import render_top_nav
from backend import database as db

# ===== Page Configuration =====
st.set_page_config(
    page_title="Dashboard - Soil pH Analyser",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ===== Load Custom CSS =====
css_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "styles.css")
if os.path.exists(css_path):
    with open(css_path, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ===== Top Navigation =====
render_top_nav()

# ===== Header =====
st.markdown("""
<div class="header-bar">
    <h1>📊 Dashboard</h1>
    <p>Overview of Soil Analysis Activities & Insights</p>
</div>
""", unsafe_allow_html=True)

# ===== Welcome Section =====
st.markdown("""
<div class="welcome-section">
    <h2>Welcome, Farmer! 🌾</h2>
    <p>
        Your one-stop dashboard for monitoring soil health, tracking analyses, and 
        making data-driven decisions for better crop yields. Start by analyzing your 
        soil data and exploring the insights below.
    </p>
</div>
""", unsafe_allow_html=True)

# ===== Fetch Real Data =====
stats = db.get_dashboard_stats()

# ===== Summary Cards =====
st.markdown("### 📈 Summary Overview")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">🔬</div>
        <div class="metric-value">{stats['total']}</div>
        <div class="metric-label">Total Analyses</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card success">
        <div class="metric-icon">✅</div>
        <div class="metric-value">{stats['healthy']}</div>
        <div class="metric-label">Healthy Samples</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card warning">
        <div class="metric-icon">⚠️</div>
        <div class="metric-value">{stats['attention']}</div>
        <div class="metric-label">Needs Attention</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card danger">
        <div class="metric-icon">🔴</div>
        <div class="metric-value">{stats['critical']}</div>
        <div class="metric-label">Critical Samples</div>
    </div>
    """, unsafe_allow_html=True)

# ===== Charts =====
st.markdown("### 📉 Soil pH Distribution")
chart_col1, chart_col2 = st.columns(2)

ph_dist = stats.get("ph_distribution", [])
health_time = stats.get("health_over_time", [])
recent = stats.get("recent", [])

if stats["total"] == 0:
    # No data yet — show empty state
    with chart_col1:
        st.info("No analysis data yet. Run your first soil analysis to see charts!")
    with chart_col2:
        st.info("Nutrient distribution will appear after analyses are saved.")
else:
    # --- pH Distribution Chart ---
    with chart_col1:
        if ph_dist:
            ph_chart_data = pd.DataFrame(ph_dist)
            fig_ph = px.bar(
                ph_chart_data, x="ph_range", y="count",
                color="count",
                color_continuous_scale="greens",
                title="Soil pH Distribution",
            )
            fig_ph.update_layout(
                xaxis_title="pH Range",
                yaxis_title="Number of Samples",
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig_ph, width='stretch')
        else:
            st.info("No pH distribution data available.")

    # --- Health Category Pie Chart ---
    with chart_col2:
        cat_data = pd.DataFrame({
            "Category": ["Healthy", "Needs Attention", "Critical"],
            "Count": [stats["healthy"], stats["attention"], stats["critical"]],
        })
        cat_data = cat_data[cat_data["Count"] > 0]
        if not cat_data.empty:
            fig_cat = px.pie(
                cat_data, names="Category", values="Count",
                title="Soil Health Distribution",
                color_discrete_sequence=px.colors.sequential.Greens,
            )
            fig_cat.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig_cat, width='stretch')
        else:
            st.info("No health category data available.")

    # --- Health Score Over Time ---
    st.markdown("### 🕐 Soil Health Trend")
    if health_time:
        time_df = pd.DataFrame(health_time)
        # Parse timestamps for x-axis
        time_df["date_label"] = pd.to_datetime(time_df["timestamp"]).dt.strftime("%m/%d %H:%M")

        fig_time = go.Figure()
        fig_time.add_trace(go.Scatter(
            x=time_df["date_label"], y=time_df["health_score"],
            mode="lines+markers", name="Health Score",
            line=dict(color="#2e7d32", width=3),
            marker=dict(size=8),
        ))
        fig_time.add_trace(go.Scatter(
            x=time_df["date_label"], y=time_df["soil_ph"],
            mode="lines+markers", name="Soil pH",
            line=dict(color="#ff8f00", width=2),
            marker=dict(size=6),
        ))
        fig_time.update_layout(
            title="Health Score & pH Over Recent Analyses",
            xaxis_title="Date",
            yaxis_title="Value",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
        )
        st.plotly_chart(fig_time, width='stretch')
    else:
        st.info("Not enough data for trend analysis. Run more analyses to see trends.")

# ===== Recent Activity Table =====
st.markdown("### 📋 Recent Activity")

if recent:
    recent_rows = []
    for r in recent:
        status = "Healthy" if r.get("health_score", 0) >= 70 else ("Attention" if r.get("health_score", 0) >= 40 else "Critical")
        recent_rows.append({
            "ID": f"SPH-{r.get('id', 0):03d}",
            "Date": r.get("timestamp", ""),
            "pH Value": r.get("soil_ph", ""),
            "Health Score": r.get("health_score", ""),
            "Classification": r.get("soil_classification", ""),
            "Status": status,
        })
    recent_df = pd.DataFrame(recent_rows)
    st.dataframe(
        recent_df,
        width='stretch',
        hide_index=True,
        column_config={
            "ID": st.column_config.TextColumn("ID", width="small"),
            "Date": st.column_config.TextColumn("Date", width="medium"),
            "pH Value": st.column_config.NumberColumn("pH", format="%.1f", width="small"),
            "Health Score": st.column_config.NumberColumn("Score", format="%.0f", width="small"),
            "Classification": st.column_config.TextColumn("Classification", width="medium"),
            "Status": st.column_config.TextColumn("Status", width="small"),
        },
    )
else:
    st.info("No recent analyses. Run your first soil analysis to see activity here!")

# ===== Quick Actions =====
st.markdown("### ⚡ Quick Actions")
qcol1, qcol2, qcol3 = st.columns(3)
with qcol1:
    if st.button("🧪 New Analysis", use_container_width=True):
        st.switch_page("pages/2_Soil_Analysis.py")
with qcol2:
    if st.button("📈 View Results", use_container_width=True):
        st.switch_page("pages/3_Results.py")
with qcol3:
    if st.button("📄 Generate Report", use_container_width=True):
        st.switch_page("pages/5_Reports.py")

# ===== Footer =====
st.markdown("""
<div class="app-footer">
    <p>📊 Dashboard | Soil pH Analyser | MCA Mini Project</p>
</div>
""", unsafe_allow_html=True)