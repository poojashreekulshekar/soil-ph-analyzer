import streamlit as st
import pandas as pd
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from nav import render_top_nav
from backend import database as db
from backend.report_generator import generate_pdf_report, REPORTLAB_AVAILABLE

# ===== Page Configuration =====
st.set_page_config(
    page_title="Reports - Soil pH Analyser",
    page_icon="📄",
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
    <h1>📄 Reports</h1>
    <p>Generate & Download Soil Analysis Reports</p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="welcome-section">
    <h2>Report Generation Center 📑</h2>
    <p>Select a soil analysis record and generate a professional PDF report.</p>
</div>
""", unsafe_allow_html=True)

# ===== Report Configuration =====
st.markdown("### ⚙️ Report Configuration")

all_records = db.get_all_analyses()

config_col1, config_col2 = st.columns(2)
with config_col1:
    report_format = st.selectbox("Output Format", ["PDF Document", "HTML Report"], help="PDF generation uses ReportLab")
with config_col2:
    if all_records:
        record_options = [f"#{r['id']} — {r.get('timestamp', '')} | pH {r.get('soil_ph', '')} | {r.get('soil_classification', '')}" for r in all_records[:20]]
        selected_idx = st.selectbox("Select Analysis Record", range(len(record_options)), format_func=lambda i: record_options[i])
        selected_record = all_records[selected_idx]
    else:
        st.warning("No analysis records found. Run a soil analysis first.")
        selected_record = None

# ===== Report Actions =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("### 🚀 Generate Report")

action_col1, action_col2, action_col3 = st.columns(3)

with action_col1:
    if st.button("📄 Generate PDF", type="primary", use_container_width=True):
        if not REPORTLAB_AVAILABLE:
            st.error("❌ ReportLab is not installed. Run: `pip install reportlab`")
        elif not selected_record:
            st.warning("No record selected.")
        else:
            with st.spinner("🔄 Generating PDF report..."):
                pdf_path = generate_pdf_report(selected_record)
                if pdf_path:
                    st.success(f"✅ PDF report generated: {pdf_path}")
                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            label="📥 Download PDF Report",
                            data=f.read(),
                            file_name=os.path.basename(pdf_path),
                            mime="application/pdf",
                        )
                else:
                    st.error("❌ Failed to generate PDF.")

with action_col2:
    if st.button("📥 Download CSV", use_container_width=True):
        if all_records:
            df = pd.DataFrame(all_records)
            csv_path = "soil_analysis_export.csv"
            df.to_csv(csv_path, index=False)
            with open(csv_path, "rb") as f:
                st.download_button(
                    label="📥 Download CSV File",
                    data=f.read(),
                    file_name="soil_analysis_export.csv",
                    mime="text/csv",
                )
        else:
            st.info("No records to export.")

with action_col3:
    if st.button("📧 Share Report", use_container_width=True):
        st.info("Sharing functionality will be added in a future update.")

# ===== Report History =====
st.markdown("""<div class="section-divider"></div>""", unsafe_allow_html=True)
st.markdown("### 📚 Generated Reports")

reports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports")
if os.path.exists(reports_dir):
    pdf_files = [f for f in os.listdir(reports_dir) if f.endswith(".pdf")]
    if pdf_files:
        report_rows = []
        for i, fname in enumerate(sorted(pdf_files, reverse=True)[:10], 1):
            fpath = os.path.join(reports_dir, fname)
            fsize = os.path.getsize(fpath) / 1024
            report_rows.append({"#": i, "Filename": fname, "Size (KB)": f"{fsize:.1f}"})
        st.dataframe(pd.DataFrame(report_rows), width='stretch', hide_index=True)

        # Download any previous report
        selected_pdf = st.selectbox("Select a report to download", pdf_files)
        if selected_pdf:
            with open(os.path.join(reports_dir, selected_pdf), "rb") as f:
                st.download_button(
                    label=f"📥 Download {selected_pdf}",
                    data=f.read(),
                    file_name=selected_pdf,
                    mime="application/pdf",
                )
    else:
        st.info("No PDF reports generated yet. Click 'Generate PDF' above.")
else:
    st.info("No reports directory yet. Generate your first report above.")

# ===== Footer =====
st.markdown("""<div class="app-footer"><p>📄 Reports | Soil pH Analyser | MCA Mini Project</p></div>""", unsafe_allow_html=True)