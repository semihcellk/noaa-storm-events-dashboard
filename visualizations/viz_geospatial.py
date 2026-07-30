"""
Phase 2 -- Visualization Module 2: Geospatial
Produces choropleth maps and geographic scatter plots.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from visualizations.viz_style_guide import (
    CASUALTY_COLORSCALE, COLOR_PALETTE, DAMAGE_COLORSCALE,
    SEQUENTIAL_COLORSCALE, format_damage, get_plotly_layout,
)

# Shared basemap styling for every `scope="usa"` figure in this module.
GEO_LAYOUT = dict(
    scope="usa",
    bgcolor="rgba(0,0,0,0)",
    lakecolor="rgba(0,0,0,0)",
    landcolor="rgba(30,30,46,1)",
    showlakes=True,
    showland=True,
)

# NOAA state names to US state abbreviations mapping
STATE_ABBR_MAP = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR",
    "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
    "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID",
    "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS",
    "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
    "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
    "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV",
    "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY",
    "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
    "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC",
    "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT",
    "Vermont": "VT", "Virginia": "VA", "Washington": "WA", "West Virginia": "WV",
    "Wisconsin": "WI", "Wyoming": "WY", "District Of Columbia": "DC",
    "Puerto Rico": "PR", "Virgin Islands": "VI", "Guam": "GU",
    "American Samoa": "AS",
}


def _state_choropleth(
    df: pd.DataFrame,
    value_col: str,
    agg: str,
    title: str,
    colorbar_title: str,
    colorscale: str,
    hover_label: str,
    value_formatter=None,
    **layout_kwargs,
) -> go.Figure:
    """
    Shared builder for the US state choropleth maps.

    Aggregates `value_col` per state, maps state names to the two-letter codes
    Plotly's ``USA-states`` mode expects, and applies the project basemap style.
    """
    state_agg = df.groupby("STATE").agg(value=(value_col, agg)).reset_index()
    state_agg["STATE_ABBR"] = state_agg["STATE"].map(STATE_ABBR_MAP)
    state_agg = state_agg.dropna(subset=["STATE_ABBR"])

    if value_formatter is not None:
        customdata = state_agg["value"].apply(value_formatter)
        hovertemplate = f"<b>%{{text}}</b><br>{hover_label}: %{{customdata}}<extra></extra>"
    else:
        customdata = None
        hovertemplate = f"<b>%{{text}}</b><br>{hover_label}: %{{z:,}}<extra></extra>"

    fig = go.Figure(go.Choropleth(
        locations=state_agg["STATE_ABBR"],
        z=state_agg["value"],
        locationmode="USA-states",
        colorscale=colorscale,
        colorbar=dict(
            title=dict(text=colorbar_title, font=dict(size=12)),
            thickness=15,
            len=0.7,
        ),
        hovertemplate=hovertemplate,
        text=state_agg["STATE"],
        customdata=customdata,
        marker_line_color="rgba(255,255,255,0.3)",
        marker_line_width=0.5,
    ))

    layout = get_plotly_layout(title, "map", **layout_kwargs)
    layout["geo"] = dict(GEO_LAYOUT)
    fig.update_layout(**layout)
    return fig


def plot_choropleth_events(df: pd.DataFrame, **layout_kwargs) -> go.Figure:
    """US state choropleth -- total event count per state."""
    return _state_choropleth(
        df,
        value_col="EVENT_ID", agg="count",
        title="Storm Events by State",
        colorbar_title="Events",
        colorscale=SEQUENTIAL_COLORSCALE,
        hover_label="Total Events",
        **layout_kwargs,
    )


def plot_choropleth_damage(df: pd.DataFrame, **layout_kwargs) -> go.Figure:
    """US state choropleth -- total damage per state."""
    return _state_choropleth(
        df,
        value_col="TOTAL_DAMAGE", agg="sum",
        title="Total Storm Damage by State (USD)",
        colorbar_title="Damage ($)",
        colorscale=DAMAGE_COLORSCALE,
        hover_label="Total Damage",
        value_formatter=format_damage,
        **layout_kwargs,
    )


def plot_choropleth_casualties(df: pd.DataFrame, **layout_kwargs) -> go.Figure:
    """
    US state choropleth -- total casualties per state.

    Complements the damage map: economic loss and human harm concentrate in
    different states, which is one of the project's headline findings.
    """
    return _state_choropleth(
        df,
        value_col="TOTAL_CASUALTIES", agg="sum",
        title="Total Storm Casualties by State",
        colorbar_title="Casualties",
        colorscale=CASUALTY_COLORSCALE,
        hover_label="Total Casualties",
        **layout_kwargs,
    )


# Marker symbol mapping for weather event types
EVENT_SYMBOL_MAP = {
    "Thunderstorm Wind": "star",
    "Hail":              "diamond",
    "Heavy Snow":        "hexagon",
    "Winter Storm":      "hexagon2",
    "High Wind":         "triangle-up",
    "Flash Flood":       "triangle-down",
    "Tornado":           "star-triangle-up",
    "Flood":             "triangle-down-open",
    "Drought":           "square",
    "Extreme Cold/Wind Chill": "bowtie",
    "Other":             "circle",
}


def plot_event_scatter_map(df: pd.DataFrame, max_points: int = 5000, **layout_kwargs) -> go.Figure:
    """
    Scatter map of individual event locations.
    Each event type gets a distinct marker symbol AND color for easy identification.
    Limits to max_points for performance.
    """
    geo_df = df.dropna(subset=["BEGIN_LAT", "BEGIN_LON"]).copy()
    if len(geo_df) > max_points:
        geo_df = geo_df.sample(max_points, random_state=42)

    # Keep top 8 event types, group rest as "Other"
    top_types = geo_df["EVENT_TYPE"].value_counts().head(8).index.tolist()
    geo_df["EVENT_TYPE_DISPLAY"] = geo_df["EVENT_TYPE"].where(
        geo_df["EVENT_TYPE"].isin(top_types), "Other"
    )

    # Build symbol map for the types actually present
    all_display_types = top_types + (["Other"] if "Other" in geo_df["EVENT_TYPE_DISPLAY"].values else [])
    symbol_map = {t: EVENT_SYMBOL_MAP.get(t, "circle") for t in all_display_types}

    fig = px.scatter_geo(
        geo_df,
        lat="BEGIN_LAT",
        lon="BEGIN_LON",
        color="EVENT_TYPE_DISPLAY",
        symbol="EVENT_TYPE_DISPLAY",
        symbol_map=symbol_map,
        hover_name="EVENT_TYPE",
        hover_data={
            "STATE": True,
            "BEGIN_LAT": ":.2f",
            "BEGIN_LON": ":.2f",
            "EVENT_TYPE_DISPLAY": False,
        },
        color_discrete_sequence=COLOR_PALETTE,
        category_orders={"EVENT_TYPE_DISPLAY": all_display_types},
        opacity=0.7,
    )

    fig.update_traces(marker=dict(size=7, line=dict(width=0.5, color="rgba(255,255,255,0.3)")))

    layout = get_plotly_layout("Storm Event Locations", "map", **layout_kwargs)
    layout["geo"] = dict(GEO_LAYOUT)
    layout["legend"] = {
        "bgcolor": "rgba(0,0,0,0)",
        "font": {"size": 10},
        "title": {"text": "Event Type"},
        "orientation": "v",
    }
    fig.update_layout(**layout)
    return fig
