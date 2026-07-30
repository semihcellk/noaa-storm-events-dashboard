"""
Smoke tests for the visualization modules.

Every chart is built against a synthetic frame plus a set of awkward subsets
(empty, single state, a type with no casualties, a type with no damage) to make
sure sidebar filter combinations cannot crash the dashboard.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import pytest

from visualizations.viz_distribution import (
    plot_casualty_distribution, plot_damage_comparison_bar, plot_damage_distribution,
)
from visualizations.viz_geospatial import (
    STATE_ABBR_MAP, plot_choropleth_casualties, plot_choropleth_damage,
    plot_choropleth_events, plot_event_scatter_map,
)
from visualizations.viz_heatmap import plot_damage_heatmap, plot_event_count_heatmap
from visualizations.viz_hierarchical import (
    plot_damage_treemap, plot_sunburst, plot_treemap,
)
from visualizations.viz_scatter import plot_damage_vs_casualties, plot_damage_vs_deaths
from visualizations.viz_style_guide import format_damage, get_plotly_layout
from visualizations.viz_time_series import (
    plot_monthly_damage, plot_monthly_event_count, plot_top_event_types_trend,
)

ALL_PLOTS = [
    plot_monthly_event_count, plot_monthly_damage, plot_top_event_types_trend,
    plot_choropleth_events, plot_choropleth_damage, plot_choropleth_casualties,
    plot_event_scatter_map,
    plot_damage_distribution, plot_casualty_distribution, plot_damage_comparison_bar,
    plot_sunburst, plot_treemap, plot_damage_treemap,
    plot_damage_vs_casualties, plot_damage_vs_deaths,
    plot_event_count_heatmap, plot_damage_heatmap,
]


@pytest.fixture(scope="module")
def sample_df() -> pd.DataFrame:
    """Synthetic dataset shaped like the cleaned Parquet output."""
    rng = np.random.default_rng(42)
    n = 600
    states = ["Texas", "Kansas", "Georgia", "Iowa", "New Mexico", "Florida"]
    types = ["Tornado", "Hail", "Drought", "Heat", "Flash Flood", "Winter Storm"]
    months = rng.integers(1, 13, n)
    season_map = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Spring", 4: "Spring",
                  5: "Spring", 6: "Summer", 7: "Summer", 8: "Summer", 9: "Fall",
                  10: "Fall", 11: "Fall"}
    df = pd.DataFrame({
        "EVENT_ID": np.arange(n),
        "YEAR": 2000,
        "MONTH": months,
        "SEASON": [season_map[m] for m in months],
        "STATE": rng.choice(states, n),
        "EVENT_TYPE": rng.choice(types, n),
        "DAMAGE_PROPERTY_NUM": rng.choice([0.0, 1e3, 1e5, 1e7], n),
        "DAMAGE_CROPS_NUM": rng.choice([0.0, 5e2, 1e4], n),
        "TOTAL_INJURIES": rng.integers(0, 5, n),
        "TOTAL_DEATHS": rng.integers(0, 3, n),
        "EVENT_DURATION_HOURS": rng.random(n) * 48,
        "BEGIN_LAT": rng.uniform(25, 48, n),
        "BEGIN_LON": rng.uniform(-120, -70, n),
    })
    df["TOTAL_DAMAGE"] = df["DAMAGE_PROPERTY_NUM"] + df["DAMAGE_CROPS_NUM"]
    df["TOTAL_CASUALTIES"] = df["TOTAL_INJURIES"] + df["TOTAL_DEATHS"]
    # Deterministic edge cases the real data also contains.
    df.loc[df["EVENT_TYPE"] == "Drought", ["TOTAL_CASUALTIES", "TOTAL_DEATHS"]] = 0
    df.loc[df["EVENT_TYPE"] == "Heat", ["TOTAL_DAMAGE", "DAMAGE_PROPERTY_NUM",
                                        "DAMAGE_CROPS_NUM"]] = 0.0
    return df


@pytest.mark.parametrize("plot_fn", ALL_PLOTS, ids=lambda f: f.__name__)
def test_plot_returns_a_figure(plot_fn, sample_df):
    assert isinstance(plot_fn(sample_df), go.Figure)


@pytest.mark.parametrize("plot_fn", ALL_PLOTS, ids=lambda f: f.__name__)
def test_plot_survives_awkward_filter_subsets(plot_fn, sample_df):
    subsets = {
        "empty": sample_df.iloc[0:0],
        "single_state": sample_df[sample_df["STATE"] == "Iowa"],
        "no_casualties": sample_df[sample_df["EVENT_TYPE"] == "Drought"],
        "no_damage": sample_df[sample_df["EVENT_TYPE"] == "Heat"],
        "single_row": sample_df.head(1),
    }
    for label, subset in subsets.items():
        assert isinstance(plot_fn(subset), go.Figure), f"{plot_fn.__name__} on {label}"


@pytest.mark.parametrize("plot_fn", ALL_PLOTS, ids=lambda f: f.__name__)
def test_charts_are_responsive_by_default(plot_fn, sample_df):
    """
    The dashboard stretches charts to their container, so no figure may pin a
    width unless static export explicitly asks for one.
    """
    assert plot_fn(sample_df).layout.width is None
    assert plot_fn(sample_df, fixed_width=True).layout.width is not None


# ============================================================
# Style guide
# ============================================================

@pytest.mark.parametrize("value, expected", [
    (0, "$0"),
    (999, "$999"),
    (1_500, "$1.5K"),
    (2_400_000, "$2.4M"),
    (8_950_574_760, "$9.0B"),
])
def test_format_damage(value, expected):
    assert format_damage(value) == expected


def test_get_plotly_layout_overrides_win():
    layout = get_plotly_layout("Title", "square", height=123)
    assert layout["height"] == 123
    assert layout["title"]["text"] == "Title"


# ============================================================
# Geographic lookup
# ============================================================

def test_state_abbr_map_covers_all_states_and_territories():
    assert len(STATE_ABBR_MAP) == 55
    for name, abbr in STATE_ABBR_MAP.items():
        assert isinstance(abbr, str) and len(abbr) == 2, name


def test_unmappable_zones_are_dropped_from_choropleths():
    """Marine zones in multi-year extracts must not break the USA-states map."""
    df = pd.DataFrame({
        "EVENT_ID": [1, 2],
        "STATE": ["Texas", "Gulf Of Mexico"],
        "TOTAL_DAMAGE": [100.0, 500.0],
        "TOTAL_CASUALTIES": [1, 2],
    })
    fig = plot_choropleth_events(df)
    assert list(fig.data[0].locations) == ["TX"]
