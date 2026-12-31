import streamlit as st
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))
from nav import render_top_nav

# ===== Page Configuration =====
st.set_page_config(
    page_title="Soil pH Analyser",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ===== Load Custom CSS =====
css_path = os.path.join(os.path.dirname(__file__), "styles.css")
if os.path.exists(css_path):
    with open(css_path, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ===== Top Navigation =====
render_top_nav()

# ===== Hero Title Section =====
st.markdown("""
<div class="header-bar">
    <h1>🌱 Soil pH Analyser</h1>
    <p>Smart Soil Analysis for Data-Driven Agriculture</p>
</div>
""", unsafe_allow_html=True)

# ===== Welcome Section =====
st.markdown("""
<div class="welcome-section">
    <h2>Welcome to Soil pH Analyser!</h2>
    <p>
        Navigate through the top menu to explore different sections of the application.
        Start with the <strong>Dashboard</strong> for an overview, then use 
        <strong>Soil Analysis</strong> to input your soil data, view <strong>Results</strong>,
        check <strong>History</strong>, and generate <strong>Reports</strong>.
    </p>
</div>
""", unsafe_allow_html=True)

# ===== Quick Stats =====
st.markdown("### 📊 Quick Overview")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-icon">📊</div>
        <div class="metric-value">12</div>
        <div class="metric-label">Analyses Done</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown("""
    <div class="metric-card warning">
        <div class="metric-icon">🌾</div>
        <div class="metric-value">8</div>
        <div class="metric-label">Crops Suggested</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown("""
    <div class="metric-card info">
        <div class="metric-icon">📋</div>
        <div class="metric-value">5</div>
        <div class="metric-label">Reports Generated</div>
    </div>
    """, unsafe_allow_html=True)
with col4:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-icon">✅</div>
        <div class="metric-value">92%</div>
        <div class="metric-label">Accuracy Rate</div>
    </div>
    """, unsafe_allow_html=True)

# ===== Feature Cards =====
st.markdown("### 🚀 Quick Actions")

feat_col1, feat_col2, feat_col3 = st.columns(3)

with feat_col1:
    st.markdown("""
    <div class="card" style="text-align: center; cursor: pointer;">
        <div style="font-size: 2.5rem;">🧪</div>
        <div class="card-title">New Analysis</div>
        <div class="card-label">Enter soil pH & NPK values to get started</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Start Analysis →", key="home_analysis", use_container_width=True):
        st.switch_page("pages/2_Soil_Analysis.py")

with feat_col2:
    st.markdown("""
    <div class="card" style="text-align: center; cursor: pointer;">
        <div style="font-size: 2.5rem;">📈</div>
        <div class="card-title">View Results</div>
        <div class="card-label">See soil classification & recommendations</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("View Results →", key="home_results", use_container_width=True):
        st.switch_page("pages/3_Results.py")

with feat_col3:
    st.markdown("""
    <div class="card" style="text-align: center; cursor: pointer;">
        <div style="font-size: 2.5rem;">📄</div>
        <div class="card-title">Generate Report</div>
        <div class="card-label">Create PDF reports from your analyses</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Go to Reports →", key="home_reports", use_container_width=True):
        st.switch_page("pages/5_Reports.py")

# Footer
st.markdown("""
<div class="app-footer">
    <p>🌱 Soil pH Analyser | MCA Mini Project | Built with Streamlit</p>
    <p>🌾 Empowering Farmers with Data-Driven Insights</p>
</div>
""", unsafe_allow_html=True)