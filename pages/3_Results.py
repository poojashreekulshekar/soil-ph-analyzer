import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from nav import render_top_nav

# ===== Page Configuration =====
st.set_page_config(
    page_title="Results - Soil pH Analyser",
    page_icon="📈",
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
    <h1>📈 Results</h1>
    <p>Soil Analysis Results & Recommendations</p>
</div>
""", unsafe_allow_html=True)

# ===== Check for analysis data =====
if "analysis_done" not in st.session_state or not st.session_state.get("analysis_done", False):
    st.markdown("""
    <div class="welcome-section">
        <h2>No Analysis Data Available 📋</h2>
        <p>Please go to the <strong>Soil Analysis</strong> page to input your soil parameters first.</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("🧪 Go to Soil Analysis", type="primary", use_container_width=True):
        st.switch_page("pages/2_Soil_Analysis.py")
    st.stop()

result = st.session_state.get("analysis_result", {})

# ===== Input Summary =====
st.markdown("### 📊 Input Summary")
st.markdown(f"""
<div class="card">
    <p><strong>📍 Location:</strong> {result.get('location', 'N/A')} | <strong>📅 Date:</strong> {result.get('timestamp', 'N/A')} | <strong>🌍 Soil Type:</strong> {result.get('soil_type', 'N/A')}</p>
    <p><strong>pH:</strong> {result.get('soil_ph', 'N/A')} | <strong>N:</strong> {result.get('nitrogen', 'N/A')} kg/ha | <strong>P:</strong> {result.get('phosphorus', 'N/A')} kg/ha | <strong>K:</strong> {result.get('potassium', 'N/A')} kg/ha</p>
</div>
""", unsafe_allow_html=True)

# ===== 1. Soil Classification =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("### 🌍 Soil Classification")

classification = result.get("soil_classification", "N/A")
class_detail = result.get("soil_classification_detail", "")
ph_rec = result.get("ph_recommendation", "")

st.markdown(f"""
<div class="result-card soil">
    <div class="result-title">Classification</div>
    <div class="result-value">{classification}</div>
    <div class="card-label">{class_detail}</div>
    <div class="card-label" style="margin-top: 0.5rem; color: #2e7d32;"><strong>pH Recommendation:</strong> {ph_rec}</div>
</div>
""", unsafe_allow_html=True)

# ===== 2. Nutrient Assessment =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("### 🧬 Nutrient Assessment (NPK)")

nutrient_assessment = result.get("nutrient_assessment", {})
if isinstance(nutrient_assessment, str):
    try:
        nutrient_assessment = json.loads(nutrient_assessment)
    except Exception:
        nutrient_assessment = {}

nut_col1, nut_col2, nut_col3 = st.columns(3)

for col, key, label in [(nut_col1, "nitrogen", "Nitrogen (N)"),
                          (nut_col2, "phosphorus", "Phosphorus (P)"),
                          (nut_col3, "potassium", "Potassium (K)")]:
    n = nutrient_assessment.get(key, {})
    status = n.get("status", "N/A")
    color = "#d32f2f" if status == "Low" else ("#4caf50" if status == "Optimal" else "#ff8f00")
    with col:
        st.markdown(f"""
        <div class="result-card nutrient" style="border-top-color: {color};">
            <div class="result-title">{label}</div>
            <div class="result-value">{n.get('value', 'N/A')} kg/ha</div>
            <div class="card-label">Status: <span style="color: {color}; font-weight: 600;">{status}</span></div>
            <div class="card-label">Ideal Range: {n.get('optimal_range', 'N/A')}</div>
            <div class="card-label" style="margin-top: 0.3rem;">{n.get('recommendation', '')}</div>
        </div>
        """, unsafe_allow_html=True)

# Nutrient summary
summary = nutrient_assessment.get("summary", "")
if summary:
    st.info(f"**Nutrient Summary:** {summary}")

# NPK Bar Chart
soil_ph_val = result.get("soil_ph", 6.5)
nitrogen = result.get("nitrogen", 40)
phosphorus_val = result.get("phosphorus", 35)
potassium_val = result.get("potassium", 45)

npk_data = pd.DataFrame({
    "Nutrient": ["Nitrogen", "Phosphorus", "Potassium"],
    "Current Value": [nitrogen, phosphorus_val, potassium_val],
    "Ideal Low": [20, 15, 25],
    "Ideal High": [80, 60, 80],
})
fig_npk = px.bar(npk_data, x="Nutrient", y=["Current Value", "Ideal Low", "Ideal High"],
                  barmode="group", title="NPK Levels vs Ideal Ranges",
                  color_discrete_map={"Current Value": "#2e7d32", "Ideal Low": "#ff8f00", "Ideal High": "#4caf50"})
fig_npk.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig_npk, width='stretch')

# ===== 3. Soil Health Score =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("### 💊 Soil Health Score")

health_score = result.get("health_score", 0)
health_category = result.get("health_category", "N/A")
health_color = "#4caf50" if health_category == "Excellent" else ("#2e7d32" if health_category == "Good" else ("#ff8f00" if health_category == "Moderate" else "#d32f2f"))

st.markdown(f"""
<div class="result-card health" style="border-top-color: {health_color};">
    <div class="result-title">Overall Soil Health Score</div>
    <div class="result-value" style="color: {health_color};">{health_score} / 100</div>
    <div class="card-label">Category: <span style="color: {health_color}; font-weight: 600;">{health_category}</span></div>
</div>
""", unsafe_allow_html=True)

# Health score breakdown
health_detail_col1, health_detail_col2 = st.columns(2)
components = result.get("health_components", {})
with health_detail_col1:
    score_data = pd.DataFrame({
        "Component": ["pH Score", "N Score", "P Score", "K Score"],
        "Score": [components.get("ph", {}).get("score", 0),
                  components.get("nitrogen", {}).get("score", 0),
                  components.get("phosphorus", {}).get("score", 0),
                  components.get("potassium", {}).get("score", 0)],
        "Weight": [components.get("ph", {}).get("weight", 0.3),
                   components.get("nitrogen", {}).get("weight", 0.25),
                   components.get("phosphorus", {}).get("weight", 0.25),
                   components.get("potassium", {}).get("weight", 0.2)],
    })
    st.dataframe(score_data, width='stretch', hide_index=True)

with health_detail_col2:
    fig_health = px.pie(
        pd.DataFrame({
            "Component": ["pH", "Nitrogen", "Phosphorus", "Potassium"],
            "Contribution": [components.get("ph", {}).get("contribution", 0),
                             components.get("nitrogen", {}).get("contribution", 0),
                             components.get("phosphorus", {}).get("contribution", 0),
                             components.get("potassium", {}).get("contribution", 0)],
        }),
        names="Component", values="Contribution",
        title="Health Score Breakdown",
        color_discrete_sequence=px.colors.sequential.Greens,
    )
    fig_health.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_health, width='stretch')

# ===== 4. Fertilizer Recommendations (PRIMARY) =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("### 🌾 Fertilizer Recommendations (Top 3 — Primary Feature)")

fertilizer_recs = result.get("fertilizer_recommendations", [])
if isinstance(fertilizer_recs, str):
    try:
        fertilizer_recs = json.loads(fertilizer_recs)
    except Exception:
        fertilizer_recs = []

for rec in fertilizer_recs:
    rank = rec.get("rank", "")
    name = rec.get("name", "N/A")
    score = rec.get("score", 0)
    composition = rec.get("composition", "")
    use = rec.get("use", "")
    application = rec.get("application", "")
    explanation = rec.get("explanation", "")

    border_color = "#2e7d32" if rank == 1 else ("#ff8f00" if rank == 2 else "#f57c00")
    st.markdown(f"""
    <div class="result-card fertilizer" style="border-top-color: {border_color};">
        <div class="result-title">#{rank} — {name} <span style="font-size: 0.9rem; color: {border_color};">(Match Score: {score})</span></div>
        <div class="card-label"><strong>Composition:</strong> {composition}</div>
        <div class="card-label"><strong>Use:</strong> {use}</div>
        <div class="card-label"><strong>Application:</strong> {application}</div>
        <div class="card-label" style="margin-top: 0.3rem; font-style: italic; color: #555;">💡 {explanation}</div>
    </div>
    """, unsafe_allow_html=True)

# ===== 5. Crop Suggestions (SECONDARY) =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("### 🌱 Crop Suggestions (Secondary Feature)")

crop_suggestions = result.get("crop_suggestions", [])
if isinstance(crop_suggestions, str):
    try:
        crop_suggestions = json.loads(crop_suggestions)
    except Exception:
        crop_suggestions = []

crop_col1, crop_col2 = st.columns(2)

with crop_col1:
    for sug in crop_suggestions:
        rank = sug.get("rank", "")
        crop = sug.get("crop", "N/A")
        suitability = sug.get("suitability", 0)
        explanation = sug.get("explanation", "")
        st.markdown(f"""
        <div class="result-card crop">
            <div class="result-title">#{rank} — {crop}</div>
            <div class="result-value">{suitability}%</div>
            <div class="card-label">{explanation}</div>
        </div>
        """, unsafe_allow_html=True)

with crop_col2:
    if crop_suggestions:
        crop_chart_data = pd.DataFrame({
            "Crop": [s["crop"] for s in crop_suggestions],
            "Suitability": [s["suitability"] for s in crop_suggestions],
        })
        fig_crop = px.bar(crop_chart_data, x="Crop", y="Suitability",
                          color="Suitability", color_continuous_scale="greens",
                          title="Crop Suitability Score")
        fig_crop.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", yaxis_range=[0, 100])
        st.plotly_chart(fig_crop, width='stretch')

# ===== Advisory Summary =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("### 📝 Advisory Summary")
advisory = result.get("advisory_summary", "No summary available.")
st.markdown(f'<div class="card"><p style="font-size: 1.1rem; line-height: 1.7;">{advisory}</p></div>', unsafe_allow_html=True)

# ===== Action Buttons =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("### ⚡ Next Steps")
action_col1, action_col2, action_col3 = st.columns(3)
with action_col1:
    if st.button("🧪 New Analysis", use_container_width=True):
        st.switch_page("pages/2_Soil_Analysis.py")
with action_col2:
    if st.button("📋 View History", use_container_width=True):
        st.switch_page("pages/4_History.py")
with action_col3:
    if st.button("📄 Generate Report", use_container_width=True):
        st.switch_page("pages/5_Reports.py")

# ===== Footer =====
st.markdown("""<div class="app-footer"><p>📈 Results | Soil pH Analyser | MCA Mini Project</p></div>""", unsafe_allow_html=True)