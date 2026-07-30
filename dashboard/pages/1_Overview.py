"""
Page 1: Overview -- temporal trends in event frequency and damage.
"""

import os
import sys

import streamlit as st

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

st.set_page_config(page_title="Overview - Storm Events", page_icon=":bar_chart:", layout="wide")

from dashboard.utils import (  # noqa: E402
    apply_global_filters, guard_empty, inject_css, load_data,
)
from visualizations.viz_style_guide import format_damage  # noqa: E402
from visualizations.viz_time_series import (  # noqa: E402
    plot_monthly_damage, plot_monthly_event_count, plot_top_event_types_trend,
)

inject_css()

df = apply_global_filters(load_data())

st.markdown("# Overview & Time Series")
st.markdown("Monthly and seasonal trends in storm events across the United States.")

guard_empty(df)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Events", f"{len(df):,}")
c2.metric("Total Damage", format_damage(df["TOTAL_DAMAGE"].sum()))
c3.metric("Total Casualties", f"{int(df['TOTAL_CASUALTIES'].sum()):,}")
c4.metric("States Covered", f"{df['STATE'].nunique()}")

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["Monthly Events", "Monthly Damage", "Top Event Type Trends"])
with tab1:
    st.plotly_chart(plot_monthly_event_count(df), width="stretch")
    st.caption(
        "Event frequency is bimodal: a spring convective peak (May) and a "
        "winter peak (December) driven by snow and winter storms."
    )
with tab2:
    st.plotly_chart(plot_monthly_damage(df), width="stretch")
    st.caption(
        "Property damage spikes in May, while crop damage builds through the "
        "late summer and fall drought season."
    )
with tab3:
    n = st.slider("Number of top event types", 3, 10, 5)
    st.plotly_chart(plot_top_event_types_trend(df, top_n=n), width="stretch")
    st.caption("Convective events (thunderstorm wind, hail) drive the summer peak.")
