"""
Page 2: Geospatial Explorer -- interactive maps of frequency, cost and harm.
"""

import os
import sys

import streamlit as st

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

st.set_page_config(page_title="Geospatial - Storm Events", page_icon=":world_map:", layout="wide")

from dashboard.utils import (  # noqa: E402
    apply_global_filters, guard_empty, inject_css, load_data,
)
from visualizations.viz_geospatial import (  # noqa: E402
    plot_choropleth_casualties, plot_choropleth_damage, plot_choropleth_events,
    plot_event_scatter_map,
)

inject_css()

df = apply_global_filters(load_data())

st.markdown("# Geospatial Explorer")
st.markdown(
    "Explore the geographic distribution of storm events across the United States. "
    "Compare the three maps: the states that see the *most* storms are not the "
    "states that pay the highest price."
)

guard_empty(df)

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Event Count Map", "Damage Map", "Casualty Map", "Event Locations"]
)
with tab1:
    st.plotly_chart(plot_choropleth_events(df), width="stretch")
    st.caption("Texas leads the country in raw event frequency.")
with tab2:
    st.plotly_chart(plot_choropleth_damage(df), width="stretch")
    st.caption(
        "Economic loss concentrates elsewhere -- New Mexico tops 2000 because "
        "of the Cerro Grande Fire."
    )
with tab3:
    st.plotly_chart(plot_choropleth_casualties(df), width="stretch")
    st.caption("Human harm follows yet another geography, driven by tornadoes and heat.")
with tab4:
    max_pts = st.slider("Max points to display", 500, 10000, 3000, 500)
    st.plotly_chart(
        plot_event_scatter_map(df, max_points=max_pts), width="stretch"
    )
    st.caption(
        "Only events with recorded coordinates are shown; roughly half of all "
        "records are logged at zone level and have no point location."
    )
