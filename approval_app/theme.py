from pathlib import Path
import streamlit as st

CSS_PATH = Path(__file__).with_name("styles.css")

def apply_admin_theme():
    """Inject the Admin-only stylesheet after Streamlit page configuration."""
    css = CSS_PATH.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
