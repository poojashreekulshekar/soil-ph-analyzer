import streamlit as st
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from nav import render_top_nav
from backend.orchestrator import run_full_analysis
from backend.dataset_loader import get_loader

# ===== Page Configuration =====
st.set_page_config(
    page_title="Soil Analysis - Soil pH Analyser",
    page_icon="🧪",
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
    <h1>🧪 Soil Analysis</h1>
    <p>Enter Soil Parameters for Analysis</p>
</div>
""", unsafe_allow_html=True)

# ===== Welcome Section =====
st.markdown("""
<div class="welcome-section">
    <h2>Input Your Soil Data 🌱</h2>
    <p>
        Provide the soil parameters below to analyze soil health. The system will
        classify your soil, assess nutrient levels, calculate a health score,
        recommend fertilizers, and suggest suitable crops — all from our datasets.
    </p>
</div>
""", unsafe_allow_html=True)

# ===== All Inputs in One Unified Section =====
st.markdown("""
<div class="input-section">
    <h3>📝 Soil Parameters Input</h3>
    <p style="color: #555; font-size: 1.1rem; margin-bottom: 0.5rem;">Fill in all the required soil data below, then review your summary and start the analysis.</p>
</div>
""", unsafe_allow_html=True)

# --- Soil pH Input ---
st.markdown("""
<div class="input-group-label">🌍 Soil pH Level</div>
""", unsafe_allow_html=True)

ph_col1, ph_col2 = st.columns([2, 1])

with ph_col1:
    soil_ph = st.number_input(
        "Enter Soil pH Value",
        min_value=0.0, max_value=14.0, value=6.5, step=0.1, format="%.1f",
        help="pH scale: 0-14. Neutral = 7.0, Acidic < 7.0, Alkaline > 7.0",
    )

with ph_col2:
    ph_status = "Neutral" if soil_ph == 7.0 else ("Acidic" if soil_ph < 7.0 else "Alkaline")
    ph_color = "#4caf50" if 6.0 <= soil_ph <= 7.5 else ("#ff8f00" if 5.0 <= soil_ph < 6.0 or 7.5 < soil_ph <= 8.5 else "#d32f2f")
    st.markdown(f"""
    <div class="metric-card" style="border-left-color: {ph_color};">
        <div class="metric-label">Current pH</div>
        <div class="metric-value">{soil_ph}</div>
        <div class="metric-label" style="color: {ph_color}; font-weight: 600;">{ph_status}</div>
    </div>
    """, unsafe_allow_html=True)

# pH validation
if soil_ph < 4.0:
    st.markdown("""<div class="badge danger" style="font-size: 1.05rem;">⚠️ Very Acidic — May require lime treatment</div>""", unsafe_allow_html=True)
elif soil_ph > 9.0:
    st.markdown("""<div class="badge danger" style="font-size: 1.05rem;">⚠️ Very Alkaline — May require sulfur treatment</div>""", unsafe_allow_html=True)
elif 6.0 <= soil_ph <= 7.5:
    st.markdown("""<div class="badge success" style="font-size: 1.05rem;">✅ Optimal pH range for most crops</div>""", unsafe_allow_html=True)

# --- Nutrient Inputs ---
st.markdown("""
<div class="input-group-divider"></div>
<div class="input-group-label">🧬 Nutrient Levels (NPK)</div>
""", unsafe_allow_html=True)

n_col, p_col, k_col = st.columns(3)

with n_col:
    nitrogen = st.number_input("Nitrogen (N) — kg/ha", min_value=0.0, max_value=500.0, value=40.0, step=1.0, format="%.1f", help="Typical range: 20-80 kg/ha")
    if nitrogen < 20:
        st.markdown("""<div class="badge warning" style="font-size: 1rem;">⚠️ Low Nitrogen</div>""", unsafe_allow_html=True)
    elif nitrogen > 80:
        st.markdown("""<div class="badge warning" style="font-size: 1rem;">⚠️ High Nitrogen</div>""", unsafe_allow_html=True)
    else:
        st.markdown("""<div class="badge success" style="font-size: 1rem;">✅ Optimal Nitrogen</div>""", unsafe_allow_html=True)

with p_col:
    phosphorus = st.number_input("Phosphorus (P) — kg/ha", min_value=0.0, max_value=200.0, value=35.0, step=1.0, format="%.1f", help="Typical range: 15-60 kg/ha")
    if phosphorus < 15:
        st.markdown("""<div class="badge warning" style="font-size: 1rem;">⚠️ Low Phosphorus</div>""", unsafe_allow_html=True)
    elif phosphorus > 60:
        st.markdown("""<div class="badge warning" style="font-size: 1rem;">⚠️ High Phosphorus</div>""", unsafe_allow_html=True)
    else:
        st.markdown("""<div class="badge success" style="font-size: 1rem;">✅ Optimal Phosphorus</div>""", unsafe_allow_html=True)

with k_col:
    potassium = st.number_input("Potassium (K) — kg/ha", min_value=0.0, max_value=500.0, value=45.0, step=1.0, format="%.1f", help="Typical range: 25-80 kg/ha")
    if potassium < 25:
        st.markdown("""<div class="badge warning" style="font-size: 1rem;">⚠️ Low Potassium</div>""", unsafe_allow_html=True)
    elif potassium > 80:
        st.markdown("""<div class="badge warning" style="font-size: 1rem;">⚠️ High Potassium</div>""", unsafe_allow_html=True)
    else:
        st.markdown("""<div class="badge success" style="font-size: 1rem;">✅ Optimal Potassium</div>""", unsafe_allow_html=True)

# --- Additional Info ---
st.markdown("""
<div class="input-group-divider"></div>
<div class="input-group-label">📝 Additional Information (Optional)</div>
""", unsafe_allow_html=True)

add_col1, add_col2 = st.columns(2)
with add_col1:
    location = st.text_input("Location / Farm Name", placeholder="Enter farm location...")
    sample_date = st.date_input("Sample Collection Date")

# Use soil types from dataset
loader = get_loader()
dataset_soil_types = loader.get_soil_types()
soil_type_options = dataset_soil_types if dataset_soil_types else ["Clay", "Sandy", "Loamy", "Silt", "Peaty", "Chalky"]

with add_col2:
    soil_type = st.selectbox("Soil Type", soil_type_options, help="Soil texture classification")
    previous_crop = st.text_input("Previous Crop Grown", placeholder="Enter previous crop...")

# ===== Input Summary =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("""
<div class="input-section">
    <h3>📊 Input Summary</h3>
    <p style="color: #555; font-size: 1.1rem;">Review your entered values before starting the analysis.</p>
</div>
""", unsafe_allow_html=True)

summary_col1, summary_col2, summary_col3, summary_col4 = st.columns(4)
with summary_col1:
    st.markdown(f"""<div class="metric-card"><div class="metric-label">Soil pH</div><div class="metric-value">{soil_ph}</div><div class="metric-label">{ph_status}</div></div>""", unsafe_allow_html=True)
with summary_col2:
    st.markdown(f"""<div class="metric-card"><div class="metric-label">Nitrogen</div><div class="metric-value">{nitrogen}</div><div class="metric-label">kg/ha</div></div>""", unsafe_allow_html=True)
with summary_col3:
    st.markdown(f"""<div class="metric-card"><div class="metric-label">Phosphorus</div><div class="metric-value">{phosphorus}</div><div class="metric-label">kg/ha</div></div>""", unsafe_allow_html=True)
with summary_col4:
    st.markdown(f"""<div class="metric-card"><div class="metric-label">Potassium</div><div class="metric-value">{potassium}</div><div class="metric-label">kg/ha</div></div>""", unsafe_allow_html=True)

# Additional info summary
add_summary_col1, add_summary_col2, add_summary_col3, add_summary_col4 = st.columns(4)
with add_summary_col1:
    st.markdown(f"""<div class="metric-card info"><div class="metric-label">Location</div><div class="metric-value" style="font-size: 1.4rem;">{location or 'Not set'}</div></div>""", unsafe_allow_html=True)
with add_summary_col2:
    st.markdown(f"""<div class="metric-card info"><div class="metric-label">Date</div><div class="metric-value" style="font-size: 1.4rem;">{sample_date}</div></div>""", unsafe_allow_html=True)
with add_summary_col3:
    st.markdown(f"""<div class="metric-card info"><div class="metric-label">Soil Type</div><div class="metric-value" style="font-size: 1.4rem;">{soil_type}</div></div>""", unsafe_allow_html=True)
with add_summary_col4:
    st.markdown(f"""<div class="metric-card info"><div class="metric-label">Previous Crop</div><div class="metric-value" style="font-size: 1.4rem;">{previous_crop or 'Not set'}</div></div>""", unsafe_allow_html=True)

# ===== Analyze Button + View Results Button =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)

btn_col1, btn_col2, btn_col3 = st.columns([1, 2, 1])
with btn_col2:
    if st.button("🔍 Analyze Soil Data", type="primary", use_container_width=True):
        with st.spinner("🔄 Running analysis pipeline..."):
            try:
                result = run_full_analysis(
                    soil_ph=soil_ph,
                    nitrogen=nitrogen,
                    phosphorus=phosphorus,
                    potassium=potassium,
                    location=location,
                    sample_date=str(sample_date),
                    soil_type=soil_type,
                    previous_crop=previous_crop,
                )
                # Store result in session state for Results page
                st.session_state["analysis_result"] = result
                st.session_state["analysis_done"] = True
                st.success("✅ Analysis complete! View your results below or click the View Results button.")
            except Exception as e:
                st.error(f"❌ Analysis failed: {e}")

# View Results button (always visible, navigates to Results page)
view_btn_col1, view_btn_col2, view_btn_col3 = st.columns([1, 2, 1])
with view_btn_col2:
    if st.button("📈 View Results", type="primary", use_container_width=True):
        if st.session_state.get("analysis_done", False):
            st.switch_page("pages/3_Results.py")
        else:
            st.warning("⚠️ Please run the analysis first before viewing results.")

# ===== pH Reference Guide =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("### 📖 pH Reference Guide")
st.markdown("""
<div class="card">
    <table style="width: 100%; border-collapse: collapse; font-size: 1.05rem;">
        <tr style="background-color: #fbe9e7;"><td style="padding: 0.5rem; font-weight: 600; color: #d32f2f;">0 - 4.5</td><td style="padding: 0.5rem;">Very Acidic</td><td style="padding: 0.5rem;">Needs significant lime treatment</td></tr>
        <tr style="background-color: #fff3e0;"><td style="padding: 0.5rem; font-weight: 600; color: #f57c00;">4.5 - 5.5</td><td style="padding: 0.5rem;">Acidic</td><td style="padding: 0.5rem;">Suitable for tea, blueberries</td></tr>
        <tr style="background-color: #ffe0b2;"><td style="padding: 0.5rem; font-weight: 600; color: #ff8f00;">5.5 - 6.5</td><td style="padding: 0.5rem;">Moderately Acidic</td><td style="padding: 0.5rem;">Suitable for rice, potato, tobacco</td></tr>
        <tr style="background-color: #e8f5e9;"><td style="padding: 0.5rem; font-weight: 600; color: #2e7d32;">6.5 - 7.5</td><td style="padding: 0.5rem;">Neutral (Optimal)</td><td style="padding: 0.5rem;">Best for most crops</td></tr>
        <tr style="background-color: #ffe0b2;"><td style="padding: 0.5rem; font-weight: 600; color: #ff8f00;">7.5 - 8.5</td><td style="padding: 0.5rem;">Alkaline</td><td style="padding: 0.5rem;">Suitable for barley, sugarbeet</td></tr>
        <tr style="background-color: #fbe9e7;"><td style="padding: 0.5rem; font-weight: 600; color: #d32f2f;">8.5 - 14</td><td style="padding: 0.5rem;">Very Alkaline</td><td style="padding: 0.5rem;">Needs sulfur/gypsum treatment</td></tr>
    </table>
</div>
""", unsafe_allow_html=True)

# ===== Footer =====
st.markdown("""<div class="app-footer"><p>🧪 Soil Analysis | Soil pH Analyser | MCA Mini Project</p></div>""", unsafe_allow_html=True)