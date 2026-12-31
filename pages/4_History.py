import streamlit as st
import pandas as pd
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from nav import render_top_nav
from backend import database as db

# ===== Page Configuration =====
st.set_page_config(
    page_title="History - Soil pH Analyser",
    page_icon="📋",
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
    <h1>📋 History</h1>
    <p>Past Soil Analysis Records & Search</p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="welcome-section">
    <h2>Analysis History 📚</h2>
    <p>Browse through your past soil analyses. Use the search box and filters below to find specific records.</p>
</div>
""", unsafe_allow_html=True)

# ===== Search & Filters =====
st.markdown("### 🔍 Search & Filter")

search_col1, search_col2, search_col3 = st.columns([3, 1, 1])
with search_col1:
    search_query = st.text_input("Search by Location or Classification", placeholder="Type to search...", key="history_search")
with search_col2:
    status_filter = st.selectbox("Status Filter", ["All", "Healthy", "Attention", "Critical"], key="status_filter")
with search_col3:
    date_sort = st.selectbox("Sort Order", ["Latest First", "Oldest First"], key="date_sort")

filter_col1, filter_col2, filter_col3, filter_col4 = st.columns(4)
with filter_col1:
    ph_range_filter = st.slider("pH Range", min_value=0.0, max_value=14.0, value=(0.0, 14.0), step=0.5)
with filter_col2:
    soil_type_filter = st.multiselect("Soil Type", ["Sandy", "Loamy", "Black", "Red", "Clayey", "Silt", "Peaty", "Chalky"], default=["Sandy", "Loamy", "Black", "Red", "Clayey"], key="soil_type_filter")
with filter_col3:
    health_filter = st.selectbox("Health Score", ["All", "Excellent (80+)", "Good (60-80)", "Moderate (40-60)", "Poor (<40)"])
with filter_col4:
    crop_filter = st.text_input("Crop Filter", placeholder="Enter crop name...", key="crop_filter")

# Parse health filter
health_min, health_max = 0.0, 100.0
if health_filter == "Excellent (80+)":
    health_min, health_max = 80, 100
elif health_filter == "Good (60-80)":
    health_min, health_max = 60, 80
elif health_filter == "Moderate (40-60)":
    health_min, health_max = 40, 60
elif health_filter == "Poor (<40)":
    health_min, health_max = 0, 40

# ===== Query Database =====
soil_type_str = ", ".join(soil_type_filter) if soil_type_filter else ""
all_records = db.search_analyses(
    query=search_query,
    status=status_filter,
    ph_min=ph_range_filter[0],
    ph_max=ph_range_filter[1],
    health_min=health_min,
    health_max=health_max,
    soil_type=soil_type_str if len(soil_type_filter) == 1 else "",
)

# Additional client-side filter for soil type (multi-select)
if soil_type_filter and len(soil_type_filter) > 0:
    all_records = [r for r in all_records if r.get("soil_type", "") in soil_type_filter or not r.get("soil_type")]

# Sort
if date_sort == "Oldest First":
    all_records = list(reversed(all_records))

# ===== Stats Bar =====
st.markdown("### 📊 Filtered Results Summary")

if all_records:
    avg_ph = sum(r.get("soil_ph", 0) for r in all_records) / len(all_records)
    avg_health = sum(r.get("health_score", 0) for r in all_records) / len(all_records)
    healthy_count = sum(1 for r in all_records if r.get("health_score", 0) >= 70)

    stats_col1, stats_col2, stats_col3, stats_col4 = st.columns(4)
    with stats_col1:
        st.markdown(f"""<div class="metric-card"><div class="metric-label">Records Found</div><div class="metric-value">{len(all_records)}</div></div>""", unsafe_allow_html=True)
    with stats_col2:
        st.markdown(f"""<div class="metric-card"><div class="metric-label">Avg pH</div><div class="metric-value">{avg_ph:.1f}</div></div>""", unsafe_allow_html=True)
    with stats_col3:
        st.markdown(f"""<div class="metric-card"><div class="metric-label">Avg Health Score</div><div class="metric-value">{avg_health:.0f}</div></div>""", unsafe_allow_html=True)
    with stats_col4:
        st.markdown(f"""<div class="metric-card success"><div class="metric-label">Healthy Samples</div><div class="metric-value">{healthy_count}</div></div>""", unsafe_allow_html=True)
else:
    st.warning("No records match your search criteria. Try adjusting the filters.")

# ===== Data Table =====
st.markdown("### 📋 Analysis Records")

if all_records:
    # Build display dataframe
    display_rows = []
    for r in all_records:
        # Parse crop suggestions for display
        crops_str = ""
        try:
            crops = json.loads(r.get("crop_suggestions", "[]")) if isinstance(r.get("crop_suggestions"), str) else r.get("crop_suggestions", [])
            if isinstance(crops, list):
                crops_str = ", ".join(c.get("crop", "") for c in crops[:3])
        except Exception:
            crops_str = str(r.get("crop_suggestions", ""))

        # Parse fertilizer for display
        fert_str = ""
        try:
            ferts = json.loads(r.get("fertilizer_recommendations", "[]")) if isinstance(r.get("fertilizer_recommendations"), str) else r.get("fertilizer_recommendations", [])
            if isinstance(ferts, list):
                fert_str = ", ".join(f.get("name", "") for f in ferts[:3])
        except Exception:
            fert_str = str(r.get("fertilizer_recommendations", ""))

        status = "Healthy" if r.get("health_score", 0) >= 70 else ("Attention" if r.get("health_score", 0) >= 40 else "Critical")

        display_rows.append({
            "ID": r.get("id", ""),
            "Date": r.get("timestamp", ""),
            "Location": r.get("location", ""),
            "pH": r.get("soil_ph", ""),
            "N": r.get("nitrogen", ""),
            "P": r.get("phosphorus", ""),
            "K": r.get("potassium", ""),
            "Soil Type": r.get("soil_type", ""),
            "Health": r.get("health_score", ""),
            "Status": status,
            "Classification": r.get("soil_classification", ""),
            "Top Fertilizers": fert_str,
            "Top Crops": crops_str,
        })

    display_df = pd.DataFrame(display_rows)
    st.dataframe(display_df, width='stretch', hide_index=True)
else:
    st.info("No records to display. Run a soil analysis first!")

# ===== Detailed View =====
if all_records:
    st.markdown("### 🔎 Detailed Record View")
    selected_id = st.selectbox("Select a Record ID to view details",
                               [r.get("id", "") for r in all_records],
                               key="detail_select")

    selected = db.get_analysis_by_id(selected_id)
    if selected:
        det_col1, det_col2 = st.columns(2)
        with det_col1:
            st.markdown(f"""
            <div class="card">
                <div class="card-title">📍 Basic Information</div>
                <p><strong>ID:</strong> {selected.get('id', '')}</p>
                <p><strong>Date:</strong> {selected.get('timestamp', '')}</p>
                <p><strong>Location:</strong> {selected.get('location', 'N/A')}</p>
                <p><strong>Soil Type:</strong> {selected.get('soil_type', 'N/A')}</p>
                <p><strong>Classification:</strong> {selected.get('soil_classification', '')}</p>
                <p><strong>Health Score:</strong> {selected.get('health_score', 0)}/100 ({selected.get('health_category', '')})</p>
            </div>
            """, unsafe_allow_html=True)

        with det_col2:
            # Parse and display fertilizers
            fert_text = ""
            try:
                ferts = json.loads(selected.get("fertilizer_recommendations", "[]")) if isinstance(selected.get("fertilizer_recommendations"), str) else selected.get("fertilizer_recommendations", [])
                for f in ferts:
                    fert_text += f"#{f.get('rank', '')} {f.get('name', '')} ({f.get('composition', '')})\n"
            except Exception:
                fert_text = str(selected.get("fertilizer_recommendations", ""))

            crop_text = ""
            try:
                crops = json.loads(selected.get("crop_suggestions", "[]")) if isinstance(selected.get("crop_suggestions"), str) else selected.get("crop_suggestions", [])
                for c in crops:
                    crop_text += f"#{c.get('rank', '')} {c.get('crop', '')} ({c.get('suitability', '')}%)\n"
            except Exception:
                crop_text = str(selected.get("crop_suggestions", ""))

            st.markdown(f"""
            <div class="card">
                <div class="card-title">📊 Analysis Results</div>
                <p><strong>pH:</strong> {selected.get('soil_ph', '')} | <strong>N:</strong> {selected.get('nitrogen', '')} | <strong>P:</strong> {selected.get('phosphorus', '')} | <strong>K:</strong> {selected.get('potassium', '')}</p>
                <p><strong>Top Fertilizers:</strong> {fert_text.strip()}</p>
                <p><strong>Top Crops:</strong> {crop_text.strip()}</p>
            </div>
            """, unsafe_allow_html=True)

        # Delete button
        if st.button(f"🗑️ Delete Record #{selected_id}", key="delete_btn"):
            db.delete_analysis(selected_id)
            st.success(f"Record #{selected_id} deleted.")
            st.rerun()

# ===== Export =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("### 📥 Export Options")

export_col1, export_col2 = st.columns(2)
with export_col1:
    if st.button("📥 Export to CSV", use_container_width=True) and all_records:
        display_df.to_csv("soil_analysis_history.csv", index=False)
        st.success("✅ Exported to soil_analysis_history.csv")
    elif not all_records:
        st.info("No data to export.")
with export_col2:
    if st.button("📄 Export to PDF", use_container_width=True):
        st.switch_page("pages/5_Reports.py")

# ===== Footer =====
st.markdown("""<div class="app-footer"><p>📋 History | Soil pH Analyser | MCA Mini Project</p></div>""", unsafe_allow_html=True)