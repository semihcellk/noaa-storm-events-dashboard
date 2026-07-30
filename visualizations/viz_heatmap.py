"""
Phase 2 -- Visualization Module 6: Heatmap
Produces annotated heatmaps for temporal x event type patterns.
"""

import pandas as pd
import plotly.graph_objects as go

from visualizations.viz_style_guide import (
    DAMAGE_COLORSCALE, MONTH_ABBR, SEQUENTIAL_COLORSCALE, get_plotly_layout,
)


def plot_event_count_heatmap(df: pd.DataFrame, top_n: int = 12, **layout_kwargs) -> go.Figure:
    """
    Heatmap: Month (y) x Event Type (x), cell = event count.
    Annotated with values.
    """
    top_types = df["EVENT_TYPE"].value_counts().head(top_n).index.tolist()
    filtered = df[df["EVENT_TYPE"].isin(top_types)]

    pivot = filtered.groupby(["MONTH", "EVENT_TYPE"]).size().unstack(fill_value=0)
    pivot = pivot[top_types]  # order by frequency
    pivot.index = [MONTH_ABBR[m - 1] for m in pivot.index]

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=SEQUENTIAL_COLORSCALE,
        text=pivot.values,
        texttemplate="%{text}",
        textfont={"size": 9},
        hovertemplate="<b>%{y} - %{x}</b><br>Events: %{z:,}<extra></extra>",
        colorbar=dict(title=dict(text="Count", font=dict(size=12)),
                      thickness=15, len=0.7),
    ))

    layout = get_plotly_layout("Event Count Heatmap: Month x Event Type", "wide", **layout_kwargs)
    layout["xaxis"]["tickangle"] = -45
    layout["margin"]["b"] = 120
    layout["height"] = 500
    fig.update_layout(**layout)
    return fig


def plot_damage_heatmap(df: pd.DataFrame, top_n: int = 12, **layout_kwargs) -> go.Figure:
    """
    Heatmap: Month (y) x Event Type (x), cell = average damage.
    """
    top_types = (df.groupby("EVENT_TYPE")["TOTAL_DAMAGE"].sum()
                 .nlargest(top_n).index.tolist())
    filtered = df[df["EVENT_TYPE"].isin(top_types)]

    pivot = (filtered.groupby(["MONTH", "EVENT_TYPE"])["TOTAL_DAMAGE"]
             .mean().unstack(fill_value=0))
    pivot = pivot.reindex(columns=top_types, fill_value=0)
    pivot.index = [MONTH_ABBR[m - 1] for m in pivot.index]

    # Format text
    def fmt(v):
        if v >= 1_000_000:
            return f"${v/1e6:.1f}M"
        elif v >= 1_000:
            return f"${v/1e3:.0f}K"
        elif v > 0:
            return f"${v:.0f}"
        return ""

    text_vals = [[fmt(v) for v in row] for row in pivot.values]

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=DAMAGE_COLORSCALE,
        text=text_vals,
        texttemplate="%{text}",
        textfont={"size": 8},
        hovertemplate="<b>%{y} - %{x}</b><br>Avg Damage: $%{z:,.0f}<extra></extra>",
        colorbar=dict(title=dict(text="Avg Damage ($)", font=dict(size=12)),
                      thickness=15, len=0.7),
    ))

    layout = get_plotly_layout("Average Damage Heatmap: Month x Event Type", "wide", **layout_kwargs)
    layout["xaxis"]["tickangle"] = -45
    layout["margin"]["b"] = 120
    layout["height"] = 500
    fig.update_layout(**layout)
    return fig
