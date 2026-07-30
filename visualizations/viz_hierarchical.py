"""
Phase 2 -- Visualization Module 4: Hierarchical
Produces sunburst and treemap charts for drill-down exploration.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from visualizations.viz_style_guide import (
    DAMAGE_COLORSCALE, SEQUENTIAL_COLORSCALE, get_plotly_layout,
)


def plot_sunburst(df: pd.DataFrame, top_states: int = 15, **layout_kwargs) -> go.Figure:
    """Sunburst chart: State -> Event Type drill-down."""
    top_state_list = df["STATE"].value_counts().head(top_states).index.tolist()
    top_events = df["EVENT_TYPE"].value_counts().head(10).index.tolist()
    filtered = df[df["EVENT_TYPE"].isin(top_events) & df["STATE"].isin(top_state_list)]
    agg = filtered.groupby(["STATE", "EVENT_TYPE"]).agg(count=("EVENT_ID", "count")).reset_index()

    fig = px.sunburst(agg, path=["STATE", "EVENT_TYPE"], values="count",
                      color="count", color_continuous_scale=SEQUENTIAL_COLORSCALE)
    layout = get_plotly_layout(f"Event Distribution: Top {top_states} States", "square", **layout_kwargs)
    layout["margin"] = {"l": 10, "r": 10, "t": 60, "b": 10}
    fig.update_layout(**layout)
    fig.update_traces(textinfo="label+percent parent", insidetextorientation="radial",
                      hovertemplate="<b>%{label}</b><br>Events: %{value:,}<extra></extra>")
    return fig


def plot_treemap(df: pd.DataFrame, top_states: int = 15, **layout_kwargs) -> go.Figure:
    """Treemap chart: State -> Event Type, color = damage."""
    top_state_list = df["STATE"].value_counts().head(top_states).index.tolist()
    top_events = df["EVENT_TYPE"].value_counts().head(8).index.tolist()
    filtered = df[df["STATE"].isin(top_state_list) & df["EVENT_TYPE"].isin(top_events)]
    agg = filtered.groupby(["STATE", "EVENT_TYPE"]).agg(
        count=("EVENT_ID", "count"), total_damage=("TOTAL_DAMAGE", "sum")).reset_index()

    fig = px.treemap(agg, path=["STATE", "EVENT_TYPE"], values="count",
                     color="total_damage", color_continuous_scale=DAMAGE_COLORSCALE)
    layout = get_plotly_layout(f"Event Treemap: Top {top_states} States", "square", **layout_kwargs)
    layout["margin"] = {"l": 10, "r": 10, "t": 60, "b": 10}
    fig.update_layout(**layout)
    fig.update_traces(hovertemplate="<b>%{label}</b><br>Events: %{value:,}<extra></extra>",
                      textinfo="label+value")
    return fig


def plot_damage_treemap(df: pd.DataFrame, top_states: int = 15, **layout_kwargs) -> go.Figure:
    """Treemap sized by total damage."""
    top_state_list = df.groupby("STATE")["TOTAL_DAMAGE"].sum().nlargest(top_states).index.tolist()
    filtered = df[df["STATE"].isin(top_state_list) & (df["TOTAL_DAMAGE"] > 0)]
    agg = filtered.groupby(["STATE", "EVENT_TYPE"]).agg(
        total_damage=("TOTAL_DAMAGE", "sum"), count=("EVENT_ID", "count")).reset_index()
    agg = agg[agg["total_damage"] > 0]

    fig = px.treemap(agg, path=["STATE", "EVENT_TYPE"], values="total_damage",
                     color="count", color_continuous_scale=SEQUENTIAL_COLORSCALE)
    layout = get_plotly_layout("Damage Distribution Treemap", "square", **layout_kwargs)
    layout["margin"] = {"l": 10, "r": 10, "t": 60, "b": 10}
    fig.update_layout(**layout)
    fig.update_traces(textinfo="label+value")
    return fig
