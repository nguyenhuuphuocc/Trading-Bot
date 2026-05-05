from __future__ import annotations

import streamlit as st

from dashboard import backtest_page, chart_page, live_page, overview, settings_page
from database.db import init_db


def main() -> None:
    st.set_page_config(
        page_title="ICT Trading Bot",
        page_icon=None,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    init_db()
    _apply_style()

    pages = {
        "Overview": overview.render,
        "Backtest": backtest_page.render,
        "Chart Analysis": chart_page.render,
        "Live / Paper Trading": live_page.render,
        "Settings": settings_page.render,
    }

    with st.sidebar:
        st.title("ICT Bot")
        page = st.radio("Navigation", list(pages.keys()), label_visibility="collapsed")
        st.divider()
        st.caption("Default mode: paper. Live orders require .env opt-in.")

    pages[page]()


def _apply_style() -> None:
    st.markdown(
        """
        <style>
        :root {
            --accent: #2f5f98;
            --success: #168a63;
            --danger: #c2413b;
            --surface: #f8fafc;
            --border: #d9e1ea;
        }
        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 2rem;
        }
        [data-testid="stSidebar"] {
            background: #f3f6fa;
            border-right: 1px solid var(--border);
        }
        [data-testid="stMetricValue"] {
            color: #172033;
            font-weight: 700;
        }
        div[data-testid="stAlert"] {
            border-radius: 8px;
        }
        .stButton > button {
            border-radius: 6px;
            border: 1px solid #c7d2de;
            font-weight: 600;
        }
        .stButton > button[kind="primary"] {
            background: var(--accent);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
