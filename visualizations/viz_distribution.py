"""
Phase 2 -- Visualization Module 3: Distribution
Produces box/violin plots for damage and casualty distributions.
"""

import pandas as pd
import plotly.graph_objects as go

from visualizations.viz_style_guide import COLOR_PALETTE, get_plotly_layout


def plot_damage_distribution(df: pd.DataFrame, top_n: int = 10, **layout_kwargs) -> go.Figure:
    """
    Box plot of damage distribution by event type.
    Uses log scale due to extreme outliers.
    Shows only top N event types by total damage.
    """
    # Select top N by total damage
    top_by_damage = (
        df.groupby("EVENT_TYPE")["TOTAL_DAMAGE"]
        .sum()
        .nlargest(top_n)
        .index.tolist()
    )

    filtered = df[
        (df["EVENT_TYPE"].isin(top_by_damage)) & (df["TOTAL_DAMAGE"] > 0)
    ].copy()

    fig = go.Figure()

    for i, etype in enumerate(top_by_damage):
        data = filtered[filtered["EVENT_TYPE"] == etype]["TOTAL_DAMAGE"]
        fig.add_trace(go.Box(
            y=data,
            name=etype,
            marker_color=COLOR_PALETTE[i % len(COLOR_PALETTE)],
            boxpoints="outliers",
            jitter=0.3,
            whiskerwidth=0.2,
            marker_size=3,
            line_width=1.5,
        ))

    layout = get_plotly_layout("Damage Distribution by Event Type", "tall", **layout_kwargs)
    layout["yaxis"]["title"] = "Total Damage (USD, log scale)"
    layout["yaxis"]["type"] = "log"
    layout["xaxis"]["tickangle"] = -45
    layout["showlegend"] = False
    layout["margin"]["b"] = 120
    fig.update_layout(**layout)
    return fig


def plot_casualty_distribution(df: pd.DataFrame, top_n: int = 10, **layout_kwargs) -> go.Figure:
    """
    Violin plot of casualty distribution by event type.
    Shows only event types that have casualties.
    """
    # Select top N by total casualties
    top_by_casualties = (
        df.groupby("EVENT_TYPE")["TOTAL_CASUALTIES"]
        .sum()
        .nlargest(top_n)
        .index.tolist()
    )

    filtered = df[
        (df["EVENT_TYPE"].isin(top_by_casualties)) & (df["TOTAL_CASUALTIES"] > 0)
    ].copy()

    fig = go.Figure()

    for i, etype in enumerate(top_by_casualties):
        data = filtered[filtered["EVENT_TYPE"] == etype]["TOTAL_CASUALTIES"]
        fig.add_trace(go.Violin(
            y=data,
            name=etype,
            box_visible=True,
            meanline_visible=True,
            fillcolor=COLOR_PALETTE[i % len(COLOR_PALETTE)],
            opacity=0.7,
            line_color="white",
            line_width=1,
        ))

    layout = get_plotly_layout("Casualty Distribution by Event Type", "tall", **layout_kwargs)
    layout["yaxis"]["title"] = "Total Casualties (per event)"
    layout["xaxis"]["tickangle"] = -45
    layout["showlegend"] = False
    layout["margin"]["b"] = 120
    fig.update_layout(**layout)
    return fig


def plot_damage_comparison_bar(df: pd.DataFrame, top_n: int = 10, **layout_kwargs) -> go.Figure:
    """
    Horizontal bar chart comparing property vs crop damage by event type.
    """
    agg = df.groupby("EVENT_TYPE").agg(
        property=("DAMAGE_PROPERTY_NUM", "sum"),
        crop=("DAMAGE_CROPS_NUM", "sum"),
    ).reset_index()
    agg["total"] = agg["property"] + agg["crop"]
    agg = agg.nlargest(top_n, "total").sort_values("total")

    fig = go.Figure()

    fig.add_trace(go.Bar(
        y=agg["EVENT_TYPE"],
        x=agg["property"],
        name="Property Damage",
        orientation="h",
        marker_color=COLOR_PALETTE[0],
        hovertemplate="%{y}<br>Property: $%{x:,.0f}<extra></extra>",
    ))

    fig.add_trace(go.Bar(
        y=agg["EVENT_TYPE"],
        x=agg["crop"],
        name="Crop Damage",
        orientation="h",
        marker_color=COLOR_PALETTE[2],
        hovertemplate="%{y}<br>Crop: $%{x:,.0f}<extra></extra>",
    ))

    layout = get_plotly_layout("Property vs Crop Damage by Event Type", "tall", **layout_kwargs)
    layout["barmode"] = "stack"
    layout["xaxis"]["title"] = "Total Damage (USD)"
    layout["yaxis"]["title"] = ""
    layout["legend"] = {
        "bgcolor": "rgba(0,0,0,0)",
        "font": {"size": 11},
        "orientation": "h",
        "yanchor": "bottom",
        "y": 1.02,
        "xanchor": "center",
        "x": 0.5,
    }
    fig.update_layout(**layout)
    return fig
