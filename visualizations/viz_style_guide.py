"""
Phase 2 -- Visualization Style Guide
Defines consistent styling constants for all visualizations.
Used by all viz modules and the Streamlit dashboard.
"""

# ============================================================
# Color Palette
# ============================================================

# Primary color palette (curated for storm/weather theme)
COLOR_PALETTE = [
    "#1a73e8",  # Blue (primary)
    "#e53935",  # Red
    "#43a047",  # Green
    "#fb8c00",  # Orange
    "#8e24aa",  # Purple
    "#00acc1",  # Cyan
    "#d81b60",  # Pink
    "#6d4c41",  # Brown
    "#546e7a",  # Blue-grey
    "#fdd835",  # Yellow
    "#7cb342",  # Light green
    "#f4511e",  # Deep orange
]

# Sequential colorscales for choropleths and heatmaps.
#
# These run DARK -> BRIGHT on purpose. The dashboard renders on a near-black
# canvas, so a conventional light-to-dark ramp (YlOrRd, Reds, Purples) inverts
# the visual hierarchy: the palest cells -- the *lowest* values -- glow against
# the background while the highest values sink into it. Every scale below is
# perceptually uniform and colourblind-safe, and puts the visual emphasis where
# the data is largest.
SEQUENTIAL_COLORSCALE = "Viridis"      # Dark blue -> green -> yellow (counts)
DAMAGE_COLORSCALE = "Inferno"          # Black -> red -> bright yellow (cost)
CASUALTY_COLORSCALE = "Plasma"         # Deep purple -> pink -> yellow (harm)
DIVERGING_COLORSCALE = "RdBu"          # Red -> Blue (signed comparisons)

# Background colors
BG_COLOR = "#0e1117"                   # Dark background (Streamlit dark theme)
CARD_BG = "#1e1e2e"                    # Card background
GRID_COLOR = "rgba(128, 128, 128, 0.2)"
TEXT_COLOR = "#fafafa"
MUTED_TEXT = "#888888"

# ============================================================
# Typography
# ============================================================

FONT_FAMILY = "Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif"
TITLE_FONT_SIZE = 20
SUBTITLE_FONT_SIZE = 14
AXIS_FONT_SIZE = 12
TICK_FONT_SIZE = 10

# ============================================================
# Figure Dimensions
# ============================================================

# Widths are only applied for static export (see export_figures.py). Inside the
# Streamlit dashboard charts stretch to their container, so pinning a width
# there would fight the responsive layout.
FIGURE_SIZES = {
    "full_width": {"width": 1100, "height": 500},
    "half_width": {"width": 550, "height": 400},
    "square": {"width": 600, "height": 600},
    "tall": {"width": 800, "height": 700},
    "wide": {"width": 1200, "height": 400},
    "map": {"width": 1100, "height": 600},
}


# ============================================================
# Plotly Layout Builder
# ============================================================

def get_plotly_layout(
    title: str = "",
    size_key: str = "full_width",
    fixed_width: bool = False,
    **kwargs,
) -> dict:
    """
    Build a Plotly layout dict with consistent styling.

    Args:
        title: Chart title.
        size_key: Key from the FIGURE_SIZES dict.
        fixed_width: Pin the figure width for static image export. Left False
            for the dashboard so charts fill their Streamlit container.
        **kwargs: Additional layout overrides.

    Returns:
        dict: Plotly layout configuration.
    """
    size = FIGURE_SIZES.get(size_key, FIGURE_SIZES["full_width"])
    layout = {
        "font": {"family": FONT_FAMILY, "color": TEXT_COLOR, "size": AXIS_FONT_SIZE},
        "title": {
            "text": title,
            "font": {"size": TITLE_FONT_SIZE, "color": TEXT_COLOR},
            "x": 0.5,
            "xanchor": "center",
        },
        "height": size["height"],
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "xaxis": {
            "gridcolor": GRID_COLOR,
            "zerolinecolor": GRID_COLOR,
            "tickfont": {"size": TICK_FONT_SIZE},
        },
        "yaxis": {
            "gridcolor": GRID_COLOR,
            "zerolinecolor": GRID_COLOR,
            "tickfont": {"size": TICK_FONT_SIZE},
        },
        "colorway": COLOR_PALETTE,
        "margin": {"l": 60, "r": 30, "t": 60, "b": 60},
        "hoverlabel": {
            "bgcolor": CARD_BG,
            "font_size": 12,
            "font_family": FONT_FAMILY,
        },
        "legend": {
            "bgcolor": "rgba(0,0,0,0)",
            "font": {"size": 11},
        },
    }
    if fixed_width:
        layout["width"] = size["width"]
    layout.update(kwargs)
    return layout


# ============================================================
# Matplotlib / Seaborn Style
# ============================================================

MATPLOTLIB_STYLE = {
    "figure.facecolor": BG_COLOR,
    "axes.facecolor": BG_COLOR,
    "axes.edgecolor": GRID_COLOR,
    "axes.labelcolor": TEXT_COLOR,
    "text.color": TEXT_COLOR,
    "xtick.color": TEXT_COLOR,
    "ytick.color": TEXT_COLOR,
    "grid.color": GRID_COLOR,
    "grid.alpha": 0.3,
    "font.family": "sans-serif",
    "font.size": 12,
    "axes.titlesize": 16,
    "axes.labelsize": 13,
    "figure.figsize": (12, 6),
}

# Month ordering for consistent axes
MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]
MONTH_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Season ordering
SEASON_ORDER = ["Winter", "Spring", "Summer", "Fall"]


def format_damage(value: float) -> str:
    """Format damage value into human-readable string."""
    if value >= 1_000_000_000:
        return f"${value / 1_000_000_000:.1f}B"
    elif value >= 1_000_000:
        return f"${value / 1_000_000:.1f}M"
    elif value >= 1_000:
        return f"${value / 1_000:.1f}K"
    else:
        return f"${value:.0f}"
