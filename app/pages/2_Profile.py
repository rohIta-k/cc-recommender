import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="Your Profile",
    page_icon="💳",
    layout="wide"
)

from load_css import load_css

load_css()

API_URL = "http://localhost:8000/recommend"

nav1, nav2, nav3, nav4 = st.columns([7.5, 1.7, 1.7, 1.7])

with nav1:
    st.markdown(
        """
        <div class="topbar-title">CardWise</div>
        """,
        unsafe_allow_html=True
    )

with nav2:
    if st.button("About", use_container_width=True):
        st.switch_page("pages/1_About.py")

with nav3:
    if st.button("Profile", use_container_width=True):
        pass

with nav4:
    if st.button("Results", use_container_width=True):
        st.switch_page("pages/3_Results.py")

st.divider()


income = st.session_state.get("monthly_income", 125000)
age = st.session_state.get("age", 28)
credit_score = st.session_state.get("credit_score", 780)

employment = st.session_state.get(
    "employment_type",
    "salaried"
)

city_tier = st.session_state.get(
    "city_tier",
    "1"
)

archetype = st.session_state.get(
    "archetype",
    "foodie"
)

left, right = st.columns(2)

with left:

    st.markdown("## About You")
    st.caption("Tell us a bit about yourself to find the best match.")

    income = st.number_input(
        "Monthly Income (₹)",
        min_value=0,
        value=income,
        step=5000
    )

    age = st.slider(
        "Age",
        min_value=18,
        max_value=80,
        value=age
    )

    employment = st.radio(
        "Employment Type",
        ["salaried", "self_employed"],
        horizontal=True,
        index=0 if employment == "salaried" else 1
    )

    credit_score = st.slider(
        "Credit Score (CIBIL)",
        min_value=300,
        max_value=900,
        value=credit_score
    )

    city_tier = st.radio(
        "City Type",
        ["1", "2", "3"],
        horizontal=True,
        format_func=lambda x:
        {
            "1": "Metro",
            "2": "Tier 2",
            "3": "Tier 3"
        }[x]
    )

    archetype = st.selectbox(
        "Lifestyle",
        [
            "homebody",
            "foodie",
            "online shopper",
            "road warrior",
            "frequent flyer",
            "hni"
        ]
    )

with right:

    st.markdown("## Monthly Spending")
    st.caption("Adjust your monthly expenses.")

    groceries = st.slider(
        "Groceries",
        0, 50000,
        st.session_state.get("groceries", 8000),
        500
    )

    fuel = st.slider(
        "Fuel",
        0, 50000,
        st.session_state.get("fuel", 4500),
        500
    )

    dining = st.slider(
        "Dining",
        0, 50000,
        st.session_state.get("dining", 12000),
        500
    )

    travel = st.slider(
        "Travel",
        0, 50000,
        st.session_state.get("travel", 5000),
        500
    )

    online = st.slider(
        "Online",
        0, 50000,
        st.session_state.get("online", 15000),
        500
    )

    utilities = st.slider(
        "Utilities",
        0, 50000,
        st.session_state.get("utilities", 6200),
        500
    )

    others = st.slider(
        "Others",
        0, 50000,
        st.session_state.get("others", 10000),
        500
    )

    total_spend = (
        groceries +
        fuel +
        dining +
        travel +
        online +
        utilities +
        others
    )

    labels = [
        "Groceries",
        "Dining",
        "Online",
        "Fuel",
        "Travel"
    ]

    values = [
        groceries,
        dining,
        online,
        fuel,
        travel
    ]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.70
            )
        ]
    )

    fig.update_layout(
        height=350,
        margin=dict(
            l=0,
            r=0,
            t=0,
            b=0
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown(
        f"""
        <h2 style='text-align:center'>
            ₹{total_spend:,.0f}
        </h2>
        """,
        unsafe_allow_html=True
    )


st.session_state.monthly_income = income
st.session_state.age = age
st.session_state.credit_score = credit_score
st.session_state.employment_type = employment
st.session_state.city_tier = city_tier
st.session_state.archetype = archetype

st.session_state.groceries = groceries
st.session_state.fuel = fuel
st.session_state.dining = dining
st.session_state.travel = travel
st.session_state.online = online
st.session_state.utilities = utilities
st.session_state.others = others


st.markdown("<br><br>", unsafe_allow_html=True)

back_col, middle_col, next_col = st.columns([1, 4, 1])

with back_col:

    if st.button(
        "⬅ Back",
        use_container_width=True
    ):
        st.switch_page("pages/1_About.py")

with next_col:

    if st.button(
        "Get Recommendations ➜",
        use_container_width=True
    ):

        payload = {
            "spend_dict": {
                "groceries": groceries,
                "fuel": fuel,
                "dining": dining,
                "travel": travel,
                "online": online,
                "utilities": utilities,
                "others": others
            },
            "user_profile": {
                "monthly_income": income,
                "credit_score": credit_score,
                "employment_type": employment,
                "age": age,
                "city_tier": city_tier,
                "archetype": archetype,
                "include_invite_only": False
            },
            "alpha": 0.7,
            "top_n": 5
        }

        try:

            response = requests.post(
                API_URL,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:

                data = response.json()

                st.session_state.recommendations = (
                    data.get("data", [])
                )

                st.session_state.profile_completed = True

                st.switch_page(
                    "pages/3_Results.py"
                )

            else:
                st.error(
                    "Recommendation engine returned an error."
                )

        except Exception as e:

            st.error(
                f"Cannot connect to FastAPI server.\n\n{e}"
            )