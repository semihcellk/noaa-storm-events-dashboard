"""
Phase 3 -- NOAA Storm Events Dashboard
Main Streamlit entry point: headline KPIs and a guide to the analysis pages.

The file is named Home.py rather than app.py because Streamlit derives the
first sidebar navigation label from the entry point's filename.

Run with: streamlit run dashboard/Home.py
"""

import os
import sys

import streamlit as st

# Add project root to path so visualization modules can be imported
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

st.set_page_config(
    page_title="NOAA Storm Events Dashboard",
    page_icon=":cloud:",
    layout="wide",
    initial_sidebar_state="expanded",
)

from dashboard.utils import (  # noqa: E402
    apply_global_filters, guard_empty, inject_css, kpi_card, load_data,
    section_divider,
)
from visualizations.viz_geospatial import plot_choropleth_events  # noqa: E402
from visualizations.viz_style_guide import format_damage  # noqa: E402


def main():
    inject_css()

    df = load_data()
    filtered_df = apply_global_filters(df)

    st.markdown("""
    <div class="main-header">
        <h1>NOAA Storm Events Dashboard</h1>
        <p>Explore storm event patterns, damage, and casualties across the United States</p>
    </div>
    """, unsafe_allow_html=True)

    guard_empty(filtered_df)

    # ---------- KPI row ----------
    total_events = len(filtered_df)
    total_damage = filtered_df["TOTAL_DAMAGE"].sum()
    total_casualties = int(filtered_df["TOTAL_CASUALTIES"].sum())
    total_deaths = int(filtered_df["TOTAL_DEATHS"].sum())
    unique_types = filtered_df["EVENT_TYPE"].nunique()
    top_event = filtered_df["EVENT_TYPE"].value_counts().index[0]

    cards = [
        kpi_card("Total Events", f"{total_events:,}", f"{unique_types} event types"),
        kpi_card("Total Damage", format_damage(total_damage), "Property + Crop"),
        kpi_card("Total Casualties", f"{total_casualties:,}", "Injuries + Deaths"),
        kpi_card("Fatalities", f"{total_deaths:,}", "Direct + Indirect"),
        kpi_card("Most Common", top_event, "Most frequent event type", value_size="18px"),
    ]
    for column, card in zip(st.columns(5), cards):
        column.markdown(card, unsafe_allow_html=True)

    section_divider()

    # ---------- Orientation ----------
    left, right = st.columns([3, 2], gap="large")

    with left:
        st.markdown("### Where the storms hit")
        st.plotly_chart(plot_choropleth_events(filtered_df), width="stretch")

    with right:
        st.markdown("### What's inside")
        st.markdown(
            """
Use the sidebar to filter by **state**, **event type** and **season** — every
page below reacts to the same selection.

| Page | What it answers |
| --- | --- |
| **Overview** | When do storms happen, and when is the damage worst? |
| **Geospatial Explorer** | Which states carry the frequency, cost and casualty burden? |
| **Event Deep Dive** | How are damage and casualties distributed per event type? |
| **Hierarchical Drill-Down** | How does each state's risk break down by event type? |
            """
        )
        st.caption(
            "Source: NOAA Storm Events Database, year 2000 — "
            f"{len(df):,} records, {df['STATE'].nunique()} states and territories, "
            f"{df['EVENT_TYPE'].nunique()} event types."
        )

    # ---------- Highlights ----------
    section_divider()
    st.markdown("### Headline findings")

    col1, col2, col3 = st.columns(3)
    state_damage = filtered_df.groupby("STATE")["TOTAL_DAMAGE"].sum()
    state_events = filtered_df["STATE"].value_counts()
    type_casualties = filtered_df.groupby("EVENT_TYPE")["TOTAL_CASUALTIES"].sum()

    col1.metric(
        "Most events", state_events.index[0], f"{int(state_events.iloc[0]):,} events"
    )
    if state_damage.max() > 0:
        col2.metric(
            "Costliest state", state_damage.idxmax(), format_damage(state_damage.max())
        )
    else:
        col2.metric("Costliest state", "N/A", "no recorded damage")
    if type_casualties.max() > 0:
        col3.metric(
            "Deadliest event type", type_casualties.idxmax(),
            f"{int(type_casualties.max()):,} casualties",
        )
    else:
        col3.metric("Deadliest event type", "N/A", "no recorded casualties")

    st.caption(
        "Frequency, cost and human harm peak in different places — the core "
        "argument this dashboard is built to make."
    )


if __name__ == "__main__":
    main()
