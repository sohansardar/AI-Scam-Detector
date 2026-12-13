from components.privacy_settings import render_privacy_settings
from components.dashboard import render_dashboard
from components.scanner import render_scanner
import streamlit as st
from components.history import render_history
from components.performance import render_performance
from pathlib import Path



# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(

    page_title="AI Scam Detector",

    page_icon="🛡️",

    layout="wide",

    initial_sidebar_state="expanded"

)


# Load professional CSS theme

CSS_FILE = (
    Path(__file__).resolve().parent
    / "assets"
    / "style.css"
)

if CSS_FILE.is_file():

    st.markdown(
        f"<style>{CSS_FILE.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True
    )


# Application navigation

with st.sidebar:

    st.markdown("## Navigation")

    selected_page = st.radio(

        "Select Page",

        ['Dashboard', 'Scam Scanner', 'Analysis History', 'Model Performance', 'Privacy & Safety', 'About'],

        label_visibility="collapsed"

    )

    st.divider()


# Dashboard page

if selected_page == "Dashboard":

    st.title("🛡️ AI Scam Detector")

    render_dashboard()

    st.stop()

# Dedicated Scam Scanner page

if selected_page == "Scam Scanner":

    st.title("🛡️ AI Scam Detector")

    render_scanner()

    st.stop()

# Model Performance placeholder

if selected_page == "Analysis History":
    render_history()
    st.stop()

if selected_page == "Model Performance":
    render_performance()
    st.stop()


# About page


if selected_page == "Privacy & Safety":

    render_privacy_settings()

    st.stop()


if selected_page == "About":

    st.title("About AI Scam Detector")

    st.write(
        "Intelligent Fraud Detection System"
    )

    st.write("Version: 1.0")

    st.write("Developer: Sohan Sardar")

    st.write(
        "Technology: Python, Machine Learning, "
        "Streamlit and Explainable AI"
    )

    st.warning(
        "Research prototype. "
        "Not a verified fraud prevention service."
    )

    st.stop()

st.error("Unknown application page.")
st.stop()
