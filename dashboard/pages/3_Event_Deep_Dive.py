"""
Page 3: Event Deep Dive -- distribution, scatter, and heatmap analysis.
"""

import os
import sys

import streamlit as st

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

st.set_page_config(page_title="Event Deep Dive - Storm Events", page_icon=":mag:", layout="wide")

from dashboard.utils import (  # noqa: E402
    apply_global_filters, guard_empty, inject_css, load_data,
)
from visualizations.viz_distribution import (  # noqa: E402
    plot_casualty_distribution, plot_damage_comparison_bar, plot_damage_distribution,
)
from visualizations.viz_heatmap import (  # noqa: E402
    plot_damage_heatmap, plot_event_count_heatmap,
)
from visualizations.viz_scatter import (  # noqa: E402
    plot_damage_vs_casualties, plot_damage_vs_deaths,
)

inject_css()

df = apply_global_filters(load_data())

st.markdown("# Event Type Deep Dive")
st.markdown("Detailed analysis of damage and casualty distributions by event type.")

guard_empty(df)

st.markdown("---")

# Distribution section
st.markdown("### Damage & Casualty Distributions")
col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(plot_damage_distribution(df), width="stretch")
with col2:
    st.plotly_chart(plot_casualty_distribution(df), width="stretch")
st.caption(
    "Both distributions are extreme-value dominated: a handful of events "
    "account for most of the total, hence the logarithmic damage axis."
)

st.plotly_chart(plot_damage_comparison_bar(df), width="stretch")

st.markdown("---")

# Scatter section
st.markdown("### Damage vs Casualties Analysis")
tab_s1, tab_s2 = st.tabs(["Damage vs All Casualties", "Damage vs Deaths"])
with tab_s1:
    st.plotly_chart(plot_damage_vs_casualties(df), width="stretch")
with tab_s2:
    st.plotly_chart(plot_damage_vs_deaths(df), width="stretch")
st.caption(
    "Only events with both non-zero damage and non-zero casualties can appear "
    "on a log-log axis -- the deadliest event types (heat, lightning) are "
    "under-represented here precisely because they destroy little property."
)

st.markdown("---")

# Heatmap section
st.markdown("### Seasonal Patterns")
tab_h1, tab_h2 = st.tabs(["Event Count", "Average Damage"])
with tab_h1:
    st.plotly_chart(plot_event_count_heatmap(df), width="stretch")
with tab_h2:
    st.plotly_chart(plot_damage_heatmap(df), width="stretch")
