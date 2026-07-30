"""
Phase 3 -- Shared dashboard helpers.

Centralises everything the Streamlit entry point and its sub-pages both need:
data loading, the global sidebar filters, and the CSS design system.

The filter widgets are bound to ``st.session_state`` keys, so a selection made
on one page stays applied when the user navigates to another.
"""

import os
import sys

import pandas as pd
import streamlit as st

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

PARQUET_PATH = os.path.join(PROJECT_ROOT, "data", "cleaned_storm_events.parquet")

SEASONS = ["Winter", "Spring", "Summer", "Fall"]

# Session-state keys for the global filters.
KEY_YEARS = "flt_year_range"
KEY_STATES = "flt_states"
KEY_TYPES = "flt_event_types"
KEY_SEASONS = "flt_seasons"


# ============================================================
# Data Loading
# ============================================================

@st.cache_data(ttl=3600, show_spinner="Loading storm events...")
def load_data() -> pd.DataFrame:
    """Load the cleaned Parquet dataset, cached across pages and reruns."""
    if not os.path.exists(PARQUET_PATH):
        st.error(
            "Cleaned dataset not found.\n\n"
            "Run `python data_cleaning.py` from the project root first "
            "(see the README for how to obtain the raw NOAA CSV)."
        )
        st.stop()
    return pd.read_parquet(PARQUET_PATH)


# ============================================================
# Global Sidebar Filters
# ============================================================

def apply_global_filters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Render the shared sidebar filters and return the filtered dataframe.

    Options are always derived from the *unfiltered* dataset so that the
    available choices do not collapse as the user narrows the selection.
    """
    st.sidebar.markdown("## Filters")

    # Snapshot the option lists before any filtering is applied, so choosing a
    # state does not remove the event types available in the next widget.
    state_options = sorted(df["STATE"].unique())
    type_options = sorted(df["EVENT_TYPE"].unique())

    years = sorted(df["YEAR"].unique())
    if len(years) > 1:
        low, high = st.sidebar.slider(
            "Year Range",
            min_value=int(min(years)), max_value=int(max(years)),
            value=(int(min(years)), int(max(years))),
            key=KEY_YEARS,
        )
        df = df[(df["YEAR"] >= low) & (df["YEAR"] <= high)]
    else:
        st.sidebar.caption(f"Data year: {years[0]}")

    selected_states = st.sidebar.multiselect(
        "States", options=state_options,
        placeholder="All states", key=KEY_STATES,
    )
    if selected_states:
        df = df[df["STATE"].isin(selected_states)]

    selected_types = st.sidebar.multiselect(
        "Event Types", options=type_options,
        placeholder="All event types", key=KEY_TYPES,
    )
    if selected_types:
        df = df[df["EVENT_TYPE"].isin(selected_types)]

    selected_seasons = st.sidebar.multiselect(
        "Seasons", options=SEASONS,
        placeholder="All seasons", key=KEY_SEASONS,
    )
    if selected_seasons:
        df = df[df["SEASON"].isin(selected_seasons)]

    st.sidebar.markdown("---")
    st.sidebar.metric("Filtered Records", f"{len(df):,}")
    if st.sidebar.button("Reset filters", width="stretch"):
        for key in (KEY_STATES, KEY_TYPES, KEY_SEASONS):
            st.session_state.pop(key, None)
        st.rerun()

    render_sidebar_footer()
    return df


def render_sidebar_footer() -> None:
    """Course / team attribution pinned to the bottom of the sidebar."""
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "<div style='text-align:center;color:#555;font-size:11px;'>"
        "Data Diggers<br>YZV 475E - Data Visualization<br>ITU, Fall 2025-2026</div>",
        unsafe_allow_html=True,
    )


def guard_empty(df: pd.DataFrame) -> None:
    """Stop rendering with a friendly message when the filters match nothing."""
    if df.empty:
        st.warning(
            "No storm events match the current filter combination. "
            "Widen the selection in the sidebar to see the charts again."
        )
        st.stop()


# ============================================================
# Design System
# ============================================================

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* Global styling */
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* KPI card styling */
.kpi-card {
    background: linear-gradient(135deg, #1e1e2e 0%, #2d2d44 100%);
    border-radius: 12px;
    padding: 20px 24px;
    border: 1px solid rgba(255,255,255,0.06);
    box-shadow: 0 4px 24px rgba(0,0,0,0.3);
    transition: transform 0.2s ease;
    height: 100%;
}
.kpi-card:hover {
    transform: translateY(-2px);
}
.kpi-label {
    font-size: 13px;
    color: #888;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 6px;
}
.kpi-value {
    font-size: 32px;
    font-weight: 700;
    background: linear-gradient(135deg, #1a73e8, #00acc1);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.2;
}
.kpi-detail {
    font-size: 12px;
    color: #666;
    margin-top: 4px;
}

/* Header styling */
.main-header {
    text-align: center;
    padding: 10px 0 20px 0;
}
.main-header h1 {
    font-size: 2.2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #1a73e8, #e53935, #fb8c00);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 4px;
}
.main-header p {
    font-size: 1rem;
    color: #888;
}

/* Section dividers */
.section-divider {
    border: none;
    border-top: 1px solid rgba(255,255,255,0.06);
    margin: 30px 0 20px 0;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0e1117 0%, #1a1a2e 100%);
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiselect label {
    font-weight: 500;
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* Chart containers */
.stPlotlyChart {
    border-radius: 12px;
    overflow: hidden;
}
</style>
"""


def inject_css() -> None:
    """Apply the shared stylesheet. Call once per page, after set_page_config."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def kpi_card(label: str, value: str, detail: str = "", value_size: str = "") -> str:
    """Return the HTML for a single gradient KPI card."""
    style = f' style="font-size:{value_size};"' if value_size else ""
    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value"{style}>{value}</div>
        <div class="kpi-detail">{detail}</div>
    </div>"""


def section_divider() -> None:
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
