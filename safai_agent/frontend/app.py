import streamlit as st

from citizen import show_complaint_form
from tracking import show_tracking_page
from dashboard import show_admin_dashboard


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Safai Agent | Smart Cleanliness Management",
    page_icon="🧹",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# --------------------------------------------------
# CUSTOM CSS
# NOTE: no blank lines inside the HTML/CSS strings,
# otherwise Streamlit's Markdown renders them as code.
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root {
    color-scheme: light;
}
.stApp {
    background-color: #F4F7F5;
    color: #172B22;
    font-family: 'DM Sans', sans-serif;
}
header[data-testid="stHeader"] {
    background: transparent;
}
footer {
    visibility: hidden;
}
.block-container {
    max-width: 1180px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}
/* Main heading */
.main-title {
    color: #145A3A;
    font-size: 38px;
    font-weight: 800;
    margin-bottom: 5px;
}
.subtitle {
    color: #60746A;
    font-size: 16px;
    line-height: 1.7;
}
/* Hero section */
.hero {
    background: linear-gradient(120deg, #103F2D, #145A3A, #23764F);
    padding: 55px 45px;
    border-radius: 16px;
    color: white;
    margin-top: 15px;
    margin-bottom: 35px;
}
.hero h1 {
    color: white !important;
    font-size: 44px;
    font-weight: 800;
    margin-bottom: 12px;
}
.hero p {
    color: #E1F0E6 !important;
    font-size: 17px;
    line-height: 1.8;
}
.hero-label {
    color: #D5EBDD;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-top: 20px;
}
/* Cards */
.card {
    background: white;
    padding: 24px;
    border: 1px solid #DCE7DF;
    border-radius: 12px;
    min-height: 145px;
    margin-bottom: 15px;
}
.card h3 {
    color: #145A3A !important;
    font-size: 19px;
    font-weight: 700;
}
.card p {
    color: #60746A !important;
    font-size: 14px;
    line-height: 1.6;
}
/* Section headings */
.section {
    color: #145A3A;
    font-size: 27px;
    font-weight: 800;
    margin-bottom: 12px;
}
/* General headings */
h1, h2, h3 {
    color: #145A3A;
}
/* Input fields */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background-color: white !important;
    color: #172B22 !important;
    border: 1px solid #CBD9CF !important;
    border-radius: 8px !important;
}
.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #89978F !important;
}
.stSelectbox div[data-baseweb="select"] {
    background-color: white !important;
}
.stSelectbox div[data-baseweb="select"] * {
    color: #172B22 !important;
}
/* Labels */
.stTextInput label,
.stTextArea label,
.stSelectbox label,
.stFileUploader label {
    color: #263D31 !important;
    font-weight: 600 !important;
}
/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background-color: #145A3A !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    padding: 10px 18px !important;
}
.stButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #0E432B !important;
    color: white !important;
}
/* File uploader */
[data-testid="stFileUploader"] {
    background: white;
    border: 1px dashed #A9BDAF;
    border-radius: 10px;
    padding: 12px;
}
/* Metrics */
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #DCE7DF;
    padding: 18px;
    border-radius: 10px;
}
[data-testid="stMetricValue"] {
    color: #145A3A;
}
/* Dataframe */
[data-testid="stDataFrame"] {
    background: white;
    border-radius: 10px;
}
/* Divider */
hr {
    border-color: #DCE7DF !important;
}
/* Footer */
.footer {
    text-align: center;
    color: #718278;
    font-size: 13px;
    padding-top: 30px;
    padding-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "page" not in st.session_state:
    st.session_state.page = "Home"


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div style="display:flex; align-items:center; gap:12px;">
<div style="font-size:35px;">🧹</div>
<div>
<div style="color:#145A3A; font-size:25px; font-weight:800;">Safai Agent</div>
<div style="color:#718278; font-size:12px; font-weight:600;">SMART CLEANLINESS MANAGEMENT</div>
</div>
</div>
""", unsafe_allow_html=True)

st.divider()


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

nav1, nav2, nav3, nav4 = st.columns(4)

with nav1:
    if st.button("🏠 Home", use_container_width=True):
        st.session_state.page = "Home"

with nav2:
    if st.button("📝 Report Issue", use_container_width=True):
        st.session_state.page = "Citizen"

with nav3:
    if st.button("🔎 Track Complaint", use_container_width=True):
        st.session_state.page = "Tracking"

with nav4:
    if st.button("📊 Admin Dashboard", use_container_width=True):
        st.session_state.page = "Dashboard"


st.divider()


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

if st.session_state.page == "Home":

    st.markdown("""
<div class="hero">
<h1>Cleaner Cities, Smarter Pakistan.</h1>
<p>Report cleanliness problems in your area, monitor complaint progress and help build healthier communities.</p>
<div class="hero-label">🇵🇰 SMART CLEANLINESS MANAGEMENT SYSTEM</div>
</div>
""", unsafe_allow_html=True)

    st.markdown("## How Safai Agent Works")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("""
<div class="card">
<h3>01 — Report</h3>
<p>Submit an issue with location and photo.</p>
</div>
""", unsafe_allow_html=True)

    with col2:
        st.markdown("""
<div class="card">
<h3>02 — Analyze</h3>
<p>Review and categorize reported issues.</p>
</div>
""", unsafe_allow_html=True)

    with col3:
        st.markdown("""
<div class="card">
<h3>03 — Resolve</h3>
<p>Cleaning teams address approved tasks.</p>
</div>
""", unsafe_allow_html=True)

    with col4:
        st.markdown("""
<div class="card">
<h3>04 — Verify</h3>
<p>Review cleaning evidence and confirm resolution.</p>
</div>
""", unsafe_allow_html=True)

    st.markdown("""
<div class="card" style="margin-top:20px;">
<h3>Our Mission</h3>
<p>Safai Agent transforms ordinary cleanliness complaints into actionable sanitation intelligence through AI-powered analysis, recurring issue detection and smarter decision-making.</p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# CITIZEN PAGE
# --------------------------------------------------

elif st.session_state.page == "Citizen":

    show_complaint_form()


# --------------------------------------------------
# TRACKING PAGE
# --------------------------------------------------

elif st.session_state.page == "Tracking":

    show_tracking_page()


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

elif st.session_state.page == "Dashboard":

    show_admin_dashboard()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="footer">
Safai Agent | Smart Cleanliness Management System<br>
Building Cleaner and Healthier Communities<br>
© 2026 Safai Agent
</div>
""", unsafe_allow_html=True)