"""
Static Figure Export
Renders the headline charts to PNG so they can be embedded in the README and
in the written report without re-running the dashboard.

Run with:  python export_figures.py
Output:    docs/figures/*.png
"""

import os
import sys

import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from visualizations.viz_distribution import plot_damage_comparison_bar  # noqa: E402
from visualizations.viz_geospatial import (  # noqa: E402
    plot_choropleth_casualties, plot_choropleth_damage, plot_choropleth_events,
)
from visualizations.viz_heatmap import plot_event_count_heatmap  # noqa: E402
from visualizations.viz_hierarchical import plot_sunburst  # noqa: E402
from visualizations.viz_scatter import plot_damage_vs_casualties  # noqa: E402
from visualizations.viz_time_series import (  # noqa: E402
    plot_monthly_damage, plot_monthly_event_count,
)

PARQUET_PATH = os.path.join(PROJECT_ROOT, "data", "cleaned_storm_events.parquet")
FIGURE_DIR = os.path.join(PROJECT_ROOT, "docs", "figures")

# Rendered at 2x for crisp display on high-DPI screens.
SCALE = 2

# Charts are styled for the dashboard's dark canvas, so the exported PNGs get a
# matching opaque background instead of Plotly's transparent default.
EXPORT_BG = "#0e1117"

FIGURES = {
    "monthly_event_count": plot_monthly_event_count,
    "monthly_damage": plot_monthly_damage,
    "choropleth_events": plot_choropleth_events,
    "choropleth_damage": plot_choropleth_damage,
    "choropleth_casualties": plot_choropleth_casualties,
    "damage_vs_casualties": plot_damage_vs_casualties,
    "property_vs_crop_damage": plot_damage_comparison_bar,
    "event_count_heatmap": plot_event_count_heatmap,
    "sunburst_state_event": plot_sunburst,
}


def main():
    print("=" * 60)
    print("  Static Figure Export")
    print("=" * 60)

    if not os.path.exists(PARQUET_PATH):
        print("  ERROR: Cleaned parquet not found! Run data_cleaning.py first.")
        return 1

    df = pd.read_parquet(PARQUET_PATH)
    print(f"\n  Loaded {len(df):,} records")

    os.makedirs(FIGURE_DIR, exist_ok=True)
    print(f"  Writing to: {FIGURE_DIR}\n")

    for name, plot_fn in FIGURES.items():
        fig = plot_fn(df, fixed_width=True)
        fig.update_layout(paper_bgcolor=EXPORT_BG, plot_bgcolor=EXPORT_BG)
        out_path = os.path.join(FIGURE_DIR, f"{name}.png")
        fig.write_image(out_path, scale=SCALE)
        size_kb = os.path.getsize(out_path) / 1024
        print(f"    [OK] {name}.png ({size_kb:.0f} KB)")

    print(f"\n  [OK] Exported {len(FIGURES)} figures")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
