import os
import streamlit as st

st.set_page_config(
    page_title="CardWise",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="collapsed"
)

CSS_PATH = os.path.join(
    os.path.dirname(__file__),
    "assets",
    "styles.css"
)

if os.path.exists(CSS_PATH):
    with open(CSS_PATH, "r") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

if "recommendations" not in st.session_state:
    st.session_state.recommendations = []

if "eligible_count" not in st.session_state:
    st.session_state.eligible_count = 0

if "profile_completed" not in st.session_state:
    st.session_state.profile_completed = False

if "user_profile" not in st.session_state:
    st.session_state.user_profile = {}

if "spend_dict" not in st.session_state:
    st.session_state.spend_dict = {}


st.switch_page("pages/1_About.py");