"""
Phase 2 -- Visualization Module 1: Time Series
Produces time-series visualizations of storm event trends.
"""

import pandas as pd
import plotly.graph_objects as go

from visualizations.viz_style_guide import (
    COLOR_PALETTE, MONTH_ABBR, get_plotly_layout,
)


def plot_monthly_event_count(df: pd.DataFrame, **layout_kwargs) -> go.Figure:
    """
    Monthly event count as a bar + line chart.
    Shows total events per month for the selected data.
    """
    monthly = df.groupby("MONTH").agg(
        total_events=("EVENT_ID", "count")
    ).reset_index()
    monthly = monthly.sort_values("MONTH")
    monthly["MONTH_LABEL"] = monthly["MONTH"].apply(lambda m: MONTH_ABBR[m - 1])

    fig = go.Figure()

    # Bar chart
    fig.add_trace(go.Bar(
        x=monthly["MONTH_LABEL"],
        y=monthly["total_events"],
        marker_color=COLOR_PALETTE[0],
        marker_line_width=0,
        opacity=0.7,
        name="Event Count",
        hovertemplate="<b>%{x}</b><br>Events: %{y:,}<extra></extra>",
    ))

    # Line overlay
    fig.add_trace(go.Scatter(
        x=monthly["MONTH_LABEL"],
        y=monthly["total_events"],
        mode="lines+markers",
        line=dict(color=COLOR_PALETTE[1], width=2.5),
        marker=dict(size=7),
        name="Trend",
        hoverinfo="skip",
    ))

    layout = get_plotly_layout("Monthly Storm Event Count", "full_width", **layout_kwargs)
    layout["xaxis"]["title"] = "Month"
    layout["yaxis"]["title"] = "Number of Events"
    layout["showlegend"] = False
    fig.update_layout(**layout)
    return fig


def plot_monthly_damage(df: pd.DataFrame, **layout_kwargs) -> go.Figure:
    """
    Monthly total damage as a stacked area chart.

    Property and crop damage share a stack group, so the upper edge of the
    filled region reads as total monthly damage. Drawing both series to zero
    instead would let the larger one occlude the smaller.
    """
    monthly = df.groupby("MONTH").agg(
        property_damage=("DAMAGE_PROPERTY_NUM", "sum"),
        crop_damage=("DAMAGE_CROPS_NUM", "sum"),
    ).reset_index()
    monthly = monthly.sort_values("MONTH")
    monthly["MONTH_LABEL"] = monthly["MONTH"].apply(lambda m: MONTH_ABBR[m - 1])

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=monthly["MONTH_LABEL"],
        y=monthly["property_damage"],
        stackgroup="damage",
        name="Property Damage",
        line=dict(color=COLOR_PALETTE[1], width=2),
        hovertemplate="<b>%{x}</b><br>Property: $%{y:,.0f}<extra></extra>",
    ))

    fig.add_trace(go.Scatter(
        x=monthly["MONTH_LABEL"],
        y=monthly["crop_damage"],
        stackgroup="damage",
        name="Crop Damage",
        line=dict(color=COLOR_PALETTE[2], width=2),
        hovertemplate="<b>%{x}</b><br>Crop: $%{y:,.0f}<extra></extra>",
    ))

    layout = get_plotly_layout("Monthly Total Damage (USD)", "full_width", **layout_kwargs)
    layout["xaxis"]["title"] = "Month"
    layout["yaxis"]["title"] = "Total Damage (USD)"
    fig.update_layout(**layout)
    return fig


def plot_top_event_types_trend(df: pd.DataFrame, top_n: int = 5, **layout_kwargs) -> go.Figure:
    """
    Multi-line chart: monthly trend for the top N event types.
    """
    top_types = df["EVENT_TYPE"].value_counts().head(top_n).index.tolist()
    filtered = df[df["EVENT_TYPE"].isin(top_types)]

    monthly = filtered.groupby(["MONTH", "EVENT_TYPE"]).agg(
        count=("EVENT_ID", "count")
    ).reset_index()
    monthly = monthly.sort_values("MONTH")
    monthly["MONTH_LABEL"] = monthly["MONTH"].apply(lambda m: MONTH_ABBR[m - 1])

    fig = go.Figure()

    for i, etype in enumerate(top_types):
        data = monthly[monthly["EVENT_TYPE"] == etype]
        fig.add_trace(go.Scatter(
            x=data["MONTH_LABEL"],
            y=data["count"],
            mode="lines+markers",
            name=etype,
            line=dict(color=COLOR_PALETTE[i % len(COLOR_PALETTE)], width=2.5),
            marker=dict(size=6),
            hovertemplate=f"<b>{etype}</b><br>" + "%{x}: %{y:,} events<extra></extra>",
        ))

    layout = get_plotly_layout(f"Monthly Trend: Top {top_n} Event Types", "full_width", **layout_kwargs)
    layout["xaxis"]["title"] = "Month"
    layout["yaxis"]["title"] = "Number of Events"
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
