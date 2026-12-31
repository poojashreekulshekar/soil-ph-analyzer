import streamlit as st


def render_top_nav():
    """Render the top navigation bar used across all pages."""
    st.markdown("""
    <div class="top-nav">
        <div class="top-nav-brand">🌱 Soil pH Analyser</div>
        <div class="top-nav-tagline">MCA Mini Project</div>
    </div>
    """, unsafe_allow_html=True)

    nav_col1, nav_col2, nav_col3, nav_col4, nav_col5 = st.columns(5)
    with nav_col1:
        if st.button("📊 Dashboard", key="nav_dash", use_container_width=True):
            st.switch_page("app.py")
    with nav_col2:
        if st.button("🧪 Soil Analysis", key="nav_analysis", use_container_width=True):
            st.switch_page("pages/2_Soil_Analysis.py")
    with nav_col3:
        if st.button("📈 Results", key="nav_results", use_container_width=True):
            st.switch_page("pages/3_Results.py")
    with nav_col4:
        if st.button("📋 History", key="nav_history", use_container_width=True):
            st.switch_page("pages/4_History.py")
    with nav_col5:
        if st.button("📄 Reports", key="nav_reports", use_container_width=True):
            st.switch_page("pages/5_Reports.py")
