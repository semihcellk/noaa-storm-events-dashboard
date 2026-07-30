"""
Export Power BI-Ready Dataset
Reads the cleaned parquet and produces a multi-sheet Excel file
optimized for direct import into Power BI Desktop.

Run with:  python export_powerbi_data.py
Output:    data/powerbi_storm_events.xlsx
"""

import os
import sys

import pandas as pd

# Import the shared state lookup rather than duplicating it here.
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from visualizations.viz_geospatial import STATE_ABBR_MAP  # noqa: E402
from visualizations.viz_style_guide import MONTH_ORDER  # noqa: E402

# ============================================================
# Configuration
# ============================================================

DATA_DIR = os.path.join(PROJECT_ROOT, "data")
PARQUET_PATH = os.path.join(DATA_DIR, "cleaned_storm_events.parquet")
OUTPUT_PATH = os.path.join(DATA_DIR, "powerbi_storm_events.xlsx")

MONTH_NAMES = MONTH_ORDER


# ============================================================
# Sheet 1: KPI Summary (single row — for KPI cards)
# ============================================================

def build_kpi_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Single-row KPI table for Power BI card visuals."""
    top_event = df["EVENT_TYPE"].value_counts().index[0]
    top_state = df["STATE"].value_counts().index[0]

    kpi = pd.DataFrame([{
        "Total Events":          len(df),
        "Total Property Damage": df["DAMAGE_PROPERTY_NUM"].sum(),
        "Total Crop Damage":     df["DAMAGE_CROPS_NUM"].sum(),
        "Total Damage":          df["TOTAL_DAMAGE"].sum(),
        "Total Injuries":        df["TOTAL_INJURIES"].sum(),
        "Total Deaths":          df["TOTAL_DEATHS"].sum(),
        "Total Casualties":      df["TOTAL_CASUALTIES"].sum(),
        "Unique Event Types":    df["EVENT_TYPE"].nunique(),
        "States Covered":        df["STATE"].nunique(),
        "Most Common Event":     top_event,
        "Most Affected State":   top_state,
        "Year":                  int(df["YEAR"].iloc[0]) if df["YEAR"].nunique() == 1 else f"{int(df['YEAR'].min())}–{int(df['YEAR'].max())}",
    }])
    return kpi


# ============================================================
# Sheet 2: State Summary (for choropleth map & bar charts)
# ============================================================

def build_state_summary(df: pd.DataFrame) -> pd.DataFrame:
    """State-level aggregation with US state codes for Power BI map."""
    state_agg = df.groupby("STATE").agg(
        Total_Events=("EVENT_TYPE", "size"),
        Property_Damage=("DAMAGE_PROPERTY_NUM", "sum"),
        Crop_Damage=("DAMAGE_CROPS_NUM", "sum"),
        Total_Damage=("TOTAL_DAMAGE", "sum"),
        Total_Injuries=("TOTAL_INJURIES", "sum"),
        Total_Deaths=("TOTAL_DEATHS", "sum"),
        Total_Casualties=("TOTAL_CASUALTIES", "sum"),
        Unique_Event_Types=("EVENT_TYPE", "nunique"),
        Avg_Duration_Hours=("EVENT_DURATION_HOURS", "mean"),
    ).reset_index()

    state_agg["State_Abbr"] = state_agg["STATE"].map(STATE_ABBR_MAP)
    state_agg["Avg_Duration_Hours"] = state_agg["Avg_Duration_Hours"].round(2)

    # Filter to mappable states only (drops marine zones such as "Gulf Of
    # Mexico" or "Lake Erie", which appear in multi-year NOAA extracts)
    unmapped = state_agg.loc[state_agg["State_Abbr"].isna(), "STATE"].tolist()
    if unmapped:
        print(f"    [!] Dropping {len(unmapped)} non-mappable zones: {', '.join(unmapped)}")
    state_agg = state_agg[state_agg["State_Abbr"].notna()].copy()

    # Sort by total events descending
    state_agg = state_agg.sort_values("Total_Events", ascending=False)

    return state_agg


# ============================================================
# Sheet 3: Monthly Trends (for line/area charts)
# ============================================================

def build_monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Monthly aggregation for time-series visuals."""
    monthly = df.groupby(["YEAR", "MONTH"]).agg(
        Total_Events=("EVENT_TYPE", "size"),
        Property_Damage=("DAMAGE_PROPERTY_NUM", "sum"),
        Crop_Damage=("DAMAGE_CROPS_NUM", "sum"),
        Total_Damage=("TOTAL_DAMAGE", "sum"),
        Total_Injuries=("TOTAL_INJURIES", "sum"),
        Total_Deaths=("TOTAL_DEATHS", "sum"),
        Total_Casualties=("TOTAL_CASUALTIES", "sum"),
    ).reset_index()

    monthly["Month_Name"] = monthly["MONTH"].apply(lambda m: MONTH_NAMES[int(m) - 1])

    # Create a proper date column for Power BI time axis
    monthly["Date"] = pd.to_datetime(
        monthly["YEAR"].astype(int).astype(str) + "-" +
        monthly["MONTH"].astype(int).astype(str).str.zfill(2) + "-01"
    )

    monthly = monthly.sort_values("Date")
    return monthly


# ============================================================
# Sheet 4: Event Type Summary (for bar/treemap/donut)
# ============================================================

def build_event_type_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Event-type-level aggregation."""
    evt = df.groupby("EVENT_TYPE").agg(
        Total_Events=("EVENT_TYPE", "size"),
        Property_Damage=("DAMAGE_PROPERTY_NUM", "sum"),
        Crop_Damage=("DAMAGE_CROPS_NUM", "sum"),
        Total_Damage=("TOTAL_DAMAGE", "sum"),
        Total_Injuries=("TOTAL_INJURIES", "sum"),
        Total_Deaths=("TOTAL_DEATHS", "sum"),
        Total_Casualties=("TOTAL_CASUALTIES", "sum"),
        Avg_Duration_Hours=("EVENT_DURATION_HOURS", "mean"),
    ).reset_index()

    evt["Avg_Duration_Hours"] = evt["Avg_Duration_Hours"].round(2)
    evt["Pct_of_Total_Events"] = (evt["Total_Events"] / evt["Total_Events"].sum() * 100).round(2)
    evt = evt.sort_values("Total_Events", ascending=False)

    return evt


# ============================================================
# Sheet 5: Seasonal Heatmap (Month × Event Type matrix)
# ============================================================

def build_seasonal_heatmap(df: pd.DataFrame) -> pd.DataFrame:
    """Month × Event Type pivot for heatmap / matrix visual."""
    # Get top 15 event types to keep the matrix readable
    top_types = df["EVENT_TYPE"].value_counts().head(15).index.tolist()
    filtered = df[df["EVENT_TYPE"].isin(top_types)]

    heatmap = filtered.groupby(["MONTH", "EVENT_TYPE"]).agg(
        Event_Count=("EVENT_TYPE", "size"),
        Total_Damage=("TOTAL_DAMAGE", "sum"),
    ).reset_index()

    heatmap["Month_Name"] = heatmap["MONTH"].apply(lambda m: MONTH_NAMES[int(m) - 1])

    return heatmap


# ============================================================
# Main Export
# ============================================================

def main():
    print("=" * 60)
    print("  Power BI Data Export")
    print("=" * 60)

    # Load cleaned data
    print(f"\n  Loading: {PARQUET_PATH}")
    if not os.path.exists(PARQUET_PATH):
        print("  ERROR: Cleaned parquet not found! Run data_cleaning.py first.")
        return
    df = pd.read_parquet(PARQUET_PATH)
    print(f"  Loaded {len(df):,} records")

    # Build sheets
    print("\n  Building sheets...")
    sheets = {
        "KPI Summary":       build_kpi_summary(df),
        "State Summary":     build_state_summary(df),
        "Monthly Trends":    build_monthly_trends(df),
        "Event Types":       build_event_type_summary(df),
        "Seasonal Heatmap":  build_seasonal_heatmap(df),
    }

    # Write to Excel
    print(f"\n  Writing to: {OUTPUT_PATH}")
    with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:
        for sheet_name, sheet_df in sheets.items():
            sheet_df.to_excel(writer, sheet_name=sheet_name, index=False)
            print(f"    [OK] {sheet_name}: {len(sheet_df)} rows x {len(sheet_df.columns)} cols")

    file_size_kb = os.path.getsize(OUTPUT_PATH) / 1024
    size_str = f"{file_size_kb / 1024:.1f} MB" if file_size_kb >= 1024 else f"{file_size_kb:.0f} KB"
    print(f"\n  [OK] Export complete: {size_str}")
    print(f"  File: {OUTPUT_PATH}")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
