import os
from textwrap import dedent

import streamlit as st


def _patch_markdown() -> None:
    original_markdown = st.markdown

    if getattr(original_markdown, "_cardwise_patched", False):
        return

    def wrapped_markdown(body, *args, **kwargs):
        if isinstance(body, str) and kwargs.get("unsafe_allow_html"):
            body = dedent(body)
        return original_markdown(body, *args, **kwargs)

    wrapped_markdown._cardwise_patched = True  # type: ignore[attr-defined]
    st.markdown = wrapped_markdown


def load_css():
    _patch_markdown()

    css_path = os.path.join(
        os.path.dirname(__file__),
        "assets",
        "styles.css"
    )

    if os.path.exists(css_path):
        with open(css_path, "r") as f:
            st.markdown(
                f"<style>{f.read()}</style>",
                unsafe_allow_html=True
            )

    st.markdown(
        """
        <style>
            html, body, [data-testid="stAppViewContainer"] {
                background: #0f172a;
                color: #f8fafc;
            }

            [data-testid="stHeader"] {
                background: transparent;
            }

            .glass-card {
                background: rgba(15, 23, 42, 0.82);
                border: 1px solid rgba(148, 163, 184, 0.18);
                border-radius: 18px;
                padding: 22px 24px;
                box-shadow: 0 18px 40px rgba(2, 6, 23, 0.24);
            }

            .glass-card h1,
            .glass-card h2,
            .glass-card h3,
            .glass-card h4,
            .glass-card p {
                color: #f8fafc;
            }

            div.stButton > button {
                border-radius: 12px;
                border: 1px solid rgba(59, 130, 246, 0.38);
                background: linear-gradient(135deg, #2563eb, #1d4ed8);
                color: white;
                font-weight: 600;
                white-space: nowrap;
                padding: 0.45rem 0.9rem;
                height: 2.5rem;
            }

            div.stButton > button:hover {
                opacity: 0.92;
                border-color: rgba(96, 165, 250, 0.65);
            }

            [data-testid="stMetric"] {
                background: rgba(15, 23, 42, 0.68);
                border: 1px solid rgba(148, 163, 184, 0.16);
                border-radius: 16px;
                padding: 12px 14px;
            }

            .topbar-title {
                font-size: 1.35rem;
                font-weight: 800;
                color: #f8fafc;
                letter-spacing: 0.2px;
            }

            .page-hero {
                text-align: center;
                padding-top: 28px;
                padding-bottom: 22px;
            }

            .page-hero h1 {
                font-size: 3.2rem;
                line-height: 1.08;
                margin: 0 0 14px 0;
                color: #f8fafc;
            }

            .page-hero p {
                font-size: 1.05rem;
                color: #cbd5e1;
                max-width: 860px;
                margin: 0 auto;
            }

            div[data-testid="stVerticalBlockBorderWrapper"] {
                background: rgba(15, 23, 42, 0.82);
                border: 1px solid rgba(148, 163, 184, 0.18);
                border-radius: 18px;
                box-shadow: 0 18px 40px rgba(2, 6, 23, 0.20);
                overflow: hidden;
            }

            div[data-testid="stVerticalBlockBorderWrapper"] > div {
                background: transparent;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )