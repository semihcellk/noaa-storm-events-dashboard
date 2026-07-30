"""
Phase 2 -- Visualization Module 5: Scatter
Produces scatter plots for damage vs casualty analysis.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from visualizations.viz_style_guide import COLOR_PALETTE, get_plotly_layout


def plot_damage_vs_casualties(df: pd.DataFrame, **layout_kwargs) -> go.Figure:
    """
    Scatter: Property damage (x) vs Total casualties (y).
    Color = event type, size = duration. Log-log scale.
    """
    scatter_df = df[
        (df["TOTAL_DAMAGE"] > 0) & (df["TOTAL_CASUALTIES"] > 0)
    ].copy()

    top_types = scatter_df["EVENT_TYPE"].value_counts().head(8).index.tolist()
    scatter_df["EVENT_TYPE_DISPLAY"] = scatter_df["EVENT_TYPE"].where(
        scatter_df["EVENT_TYPE"].isin(top_types), "Other"
    )

    # Clip duration for size scaling
    scatter_df["DURATION_CLIPPED"] = scatter_df["EVENT_DURATION_HOURS"].clip(0.1, 100)

    fig = px.scatter(
        scatter_df,
        x="TOTAL_DAMAGE",
        y="TOTAL_CASUALTIES",
        color="EVENT_TYPE_DISPLAY",
        size="DURATION_CLIPPED",
        hover_name="EVENT_TYPE",
        hover_data={"STATE": True, "TOTAL_DAMAGE": ":$,.0f",
                    "TOTAL_CASUALTIES": True, "EVENT_TYPE_DISPLAY": False,
                    "DURATION_CLIPPED": False, "EVENT_DURATION_HOURS": ":.1f"},
        color_discrete_sequence=COLOR_PALETTE,
        log_x=True, log_y=True,
        opacity=0.7,
        size_max=20,
    )

    layout = get_plotly_layout("Property Damage vs Casualties (log-log)", "full_width", **layout_kwargs)
    layout["xaxis"]["title"] = "Total Damage (USD, log scale)"
    layout["yaxis"]["title"] = "Total Casualties (log scale)"
    layout["legend"] = {"bgcolor": "rgba(0,0,0,0)", "font": {"size": 10},
                        "title": {"text": "Event Type"}}
    fig.update_layout(**layout)
    return fig


def plot_damage_vs_deaths(df: pd.DataFrame, **layout_kwargs) -> go.Figure:
    """Scatter: Total damage vs Deaths only."""
    scatter_df = df[(df["TOTAL_DAMAGE"] > 0) & (df["TOTAL_DEATHS"] > 0)].copy()
    top_types = scatter_df["EVENT_TYPE"].value_counts().head(6).index.tolist()
    scatter_df["EVENT_TYPE_DISPLAY"] = scatter_df["EVENT_TYPE"].where(
        scatter_df["EVENT_TYPE"].isin(top_types), "Other")

    fig = px.scatter(scatter_df, x="TOTAL_DAMAGE", y="TOTAL_DEATHS",
                     color="EVENT_TYPE_DISPLAY", hover_name="EVENT_TYPE",
                     hover_data={"STATE": True, "TOTAL_DAMAGE": ":$,.0f",
                                 "EVENT_TYPE_DISPLAY": False},
                     color_discrete_sequence=COLOR_PALETTE,
                     log_x=True, opacity=0.7)

    layout = get_plotly_layout("Damage vs Fatalities", "full_width", **layout_kwargs)
    layout["xaxis"]["title"] = "Total Damage (USD, log scale)"
    layout["yaxis"]["title"] = "Total Deaths"
    layout["legend"] = {"bgcolor": "rgba(0,0,0,0)", "font": {"size": 10},
                        "title": {"text": "Event Type"}}
    fig.update_layout(**layout)
    return fig
