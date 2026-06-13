import streamlit as st

st.set_page_config(
    page_title="CardWise",
    page_icon="💳",
    layout="wide"
)

from load_css import load_css

load_css()

nav1, nav2, nav3, nav4 = st.columns([7.5, 1.7, 1.7, 1.7])

with nav1:
    st.markdown("### CardWise")

with nav2:
    if st.button("About", use_container_width=True):
        st.switch_page("pages/1_About.py")

with nav3:
    if st.button("Profile", use_container_width=True):
        st.switch_page("pages/2_Profile.py")

with nav4:
    if st.button("Results", use_container_width=True):
        st.switch_page("pages/3_Results.py")

st.divider()

st.markdown("## Find the credit card that actually fits you")
st.caption(
    "Stop guessing. CardWise analyzes your unique spending patterns, lifestyle, and eligibility across 50+ Indian credit cards to recommend the cards that deliver the most value for you."
)

st.markdown("<br>", unsafe_allow_html=True)


c1, c2, c3 = st.columns(3)

with c1:
    with st.container(border=True):
        st.markdown("### 🎯 Smart Matching")
        st.write(
            "Personalized recommendations built around your spending habits, financial profile, and reward preferences."
        )

with c2:
    with st.container(border=True):
        st.markdown("### ₹ Real Benefit Estimates")
        st.write(
            "See estimated yearly value, rewards, perks, and fee impact before choosing a credit card."
        )

with c3:
    with st.container(border=True):
        st.markdown("### 💳 50+ Indian Cards")
        st.write("Compare cards from major banks and fintech providers in one place.")

st.markdown("<br><br>", unsafe_allow_html=True)


with st.container(border=True):
    st.markdown("### THE PROCESS")
    st.markdown("\n")

p1, p2, p3 = st.columns(3)

with p1:
    with st.container(border=True):
        st.markdown("### 1. Enter Your Profile")
        st.caption("Tell us about your income, spending habits, and lifestyle.")

with p2:
    with st.container(border=True):
        st.markdown("### 2. Analyze 50+ Cards")
        st.caption("CardWise evaluates rewards, fees, perks, and eligibility.")

with p3:
    with st.container(border=True):
        st.markdown("### 3. Get Your Best Matches")
        st.caption("Receive personalized recommendations ranked by value and fit.")

st.markdown("<br><br>", unsafe_allow_html=True)


with st.container(border=True):
    st.markdown("### Why CardWise?")
    st.write(
        "Most people choose a credit card because of advertisements, influencer recommendations, or generic online rankings."
    )
    st.write("CardWise takes a different approach.")
    st.write(
        "Instead of asking which card is the most popular, we ask which card creates the most value for you."
    )
    st.write(
        "Whether you spend more on dining, travel, groceries, fuel, online shopping, or utilities, CardWise helps identify the cards that maximize rewards while minimizing unnecessary costs."
    )

st.markdown("<br>", unsafe_allow_html=True)

st.info(
    "🚀 Ready to find your best card? Continue to Your Profile and get personalized recommendations."
)

st.markdown("<br><br>", unsafe_allow_html=True)

left, middle, right = st.columns([4, 2, 1])

with right:
    if st.button("Next ➜", use_container_width=True):
        st.switch_page("pages/2_Profile.py")