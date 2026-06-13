import streamlit as st


st.set_page_config(
    page_title="Results",
    page_icon="💳",
    layout="wide"
)

from load_css import load_css

load_css()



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
        st.switch_page("pages/2_Profile.py")

with nav4:
    if st.button("Results", use_container_width=True):
        pass

st.divider()


recommendations = st.session_state.get(
    "recommendations",
    []
)

if not recommendations:

    st.warning(
        "No recommendations found. Please complete your profile first."
    )

    if st.button("Go To Profile"):
        st.switch_page("pages/2_Profile.py")

    st.stop()


monthly_total = (
    st.session_state.get("groceries", 0)
    + st.session_state.get("fuel", 0)
    + st.session_state.get("dining", 0)
    + st.session_state.get("travel", 0)
    + st.session_state.get("online", 0)
    + st.session_state.get("utilities", 0)
    + st.session_state.get("others", 0)
)

st.markdown(
    f"""
    <h2>
        Your Top Credit Card Matches
    </h2>

    <p style='color:#9CA3AF;'>
        Based on monthly spending of ₹{monthly_total:,.0f}
    </p>
    """,
    unsafe_allow_html=True
)

st.markdown("<br>", unsafe_allow_html=True)


for idx, card in enumerate(recommendations, start=1):

    score_percent = int(card["final_fused_score"] * 100)

    stars = min(
        5,
        max(
            1,
            round(score_percent / 20)
        )
    )

    match_bar = "🟩" * stars + "⬜" * (5 - stars)

    categories = ", ".join(
        [
            x.title()
            for x in card["top_categories"]
        ]
    )

    st.markdown(
        f"""
        <div class="glass-card">

            <h3>
                {'🏆 BEST MATCH' if idx == 1 else f'#{idx} Recommendation'}
            </h3>

            <h2>
                {card['card_name']}
            </h2>

            <p style="color:#9CA3AF;">
                {card['bank']}
            </p>

            <br>

            <b>Match Score</b><br>
            {match_bar}
            &nbsp;&nbsp;
            {score_percent}%

            <br><br>

            <span style="color:#34D399;font-size:22px;font-weight:bold;">
                ₹{card['net_benefit_inr']:,.0f}
            </span>

            <span style="color:#9CA3AF;">
                estimated annual value
            </span>

        </div>
        """,
        unsafe_allow_html=True
    )


    m1, m2, m3 = st.columns(3)

    with m1:
        st.metric(
            "Reward Income",
            f"₹{card['annual_reward_inr']:,.0f}"
        )

    with m2:
        st.metric(
            "Perk Value",
            f"₹{card['perk_income_inr']:,.0f}"
        )

    with m3:
        st.metric(
            "Annual Fee",
            f"₹{card['annual_fee']:,.0f}"
        )

    with st.expander("View Detailed Breakdown"):

        st.markdown(
            f"""
            ### Top Categories

            {categories}

            ---
            """
        )

        d1, d2, d3 = st.columns(3)

        with d1:
            st.metric(
                "Content Match",
                f"{card['cosine_score'] * 100:.1f}%"
            )

        with d2:
            st.metric(
                "Collaborative Match",
                f"{card['collaborative_score'] * 100:.1f}%"
            )

        with d3:
            st.metric(
                "Hybrid Score",
                f"{card['final_fused_score']:.3f}"
            )

        if card["collab_boost"]:
            st.success(
                "Popular among users with similar spending behavior."
            )

    st.markdown("<br>", unsafe_allow_html=True)


st.markdown("---")

summary1, summary2, summary3 = st.columns(3)

summary1.metric(
    "Cards Recommended",
    len(recommendations)
)

summary2.metric(
    "Best Estimated Value",
    f"₹{max(x['net_benefit_inr'] for x in recommendations):,.0f}"
)

summary3.metric(
    "Average Match Score",
    f"{sum(x['final_fused_score'] for x in recommendations)/len(recommendations)*100:.0f}%"
)


st.markdown("<br><br>", unsafe_allow_html=True)

left, center, right = st.columns([1, 4, 1])

with left:

    if st.button(
        "⬅ Back",
        use_container_width=True
    ):
        st.switch_page("pages/2_Profile.py")

with right:

    if st.button(
        "🔄 Start Over",
        use_container_width=True
    ):

        st.session_state.recommendations = []

        st.switch_page(
            "pages/1_About.py"
        )