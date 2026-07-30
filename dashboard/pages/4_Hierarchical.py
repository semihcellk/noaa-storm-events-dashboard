"""
Page 4: Hierarchical Drill-Down -- sunburst and treemap visualizations.
"""

import os
import sys

import streamlit as st

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

st.set_page_config(page_title="Hierarchical - Storm Events", page_icon=":deciduous_tree:", layout="wide")

from dashboard.utils import (  # noqa: E402
    apply_global_filters, guard_empty, inject_css, load_data,
)
from visualizations.viz_hierarchical import (  # noqa: E402
    plot_damage_treemap, plot_sunburst, plot_treemap,
)

inject_css()

df = apply_global_filters(load_data())

st.markdown("# Hierarchical Drill-Down")
st.markdown("Explore the nested structure of storm events: State -> Event Type")

guard_empty(df)

top_n = st.slider("Number of top states to show", 5, 25, 15)

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["Sunburst Chart", "Event Treemap", "Damage Treemap"])

with tab1:
    st.plotly_chart(plot_sunburst(df, top_states=top_n), width="stretch")
    st.caption("Click on segments to drill down. Inner ring = State, outer ring = Event Type.")

with tab2:
    st.plotly_chart(plot_treemap(df, top_states=top_n), width="stretch")
    st.caption("Size = event count, color = total damage. Click to zoom in.")

with tab3:
    st.plotly_chart(plot_damage_treemap(df, top_states=top_n), width="stretch")
    st.caption("Size = total damage, color = event count. Shows economic impact hierarchy.")
