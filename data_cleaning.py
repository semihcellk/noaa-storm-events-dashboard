"""
Phase 1 - Data Engineering & EDA
NOAA Storm Events Database - Data Cleaning & Feature Engineering

This script:
1. Reads raw NOAA Storm Events CSV data
2. Cleans and normalizes columns (damage values, dates, coordinates)
3. Engineers new features (duration, total casualties, total damage, season)
4. Produces cleaned Parquet output and pre-aggregated CSV tables

Run with:  python data_cleaning.py [--raw-dir DIR] [--output-dir DIR]
"""

import argparse
import glob
import os
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

# Resolve paths relative to this file so the script works from any working directory.
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RAW_DIR = PROJECT_ROOT
DEFAULT_OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data")


# ============================================================
# 1. Data Loading
# ============================================================

def load_raw_data(data_dir: str = DEFAULT_RAW_DIR) -> pd.DataFrame:
    """
    Load all NOAA Storm Events CSV files from the given directory.
    Supports both single-file and multi-file (multi-year) scenarios.
    """
    csv_files = glob.glob(os.path.join(data_dir, "StormEvents_details*.csv"))
    if not csv_files:
        raise FileNotFoundError(
            f"No StormEvents CSV files found in {data_dir}.\n"
            "Download the raw yearly file from "
            "https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/ "
            "and place it in the project root (see README)."
        )

    dfs = []
    for f in sorted(csv_files):
        print(f"  Loading: {os.path.basename(f)}")
        df = pd.read_csv(f, low_memory=False)
        dfs.append(df)

    combined = pd.concat(dfs, ignore_index=True)
    print(f"\n  Total records loaded: {len(combined):,}")
    print(f"  Year range: {combined['YEAR'].min()} - {combined['YEAR'].max()}")
    return combined


# ============================================================
# 2. Damage Column Normalization
# ============================================================

def parse_damage_value(val) -> float:
    """
    Convert NOAA damage strings to numeric values.
    Examples: '2K' → 2000, '1.5M' → 1500000, '0.5B' → 500000000
    """
    if pd.isna(val):
        return 0.0
    val = str(val).strip().upper()
    if val in ("", "0", "0.00"):
        return 0.0

    multipliers = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}
    for suffix, mult in multipliers.items():
        if val.endswith(suffix):
            try:
                return float(val[:-1]) * mult
            except ValueError:
                return 0.0
    try:
        return float(val)
    except ValueError:
        return 0.0


# ============================================================
# 3. Date & Time Parsing
# ============================================================

# NOAA segments long-running events (droughts, heat waves) at calendar-month
# boundaries, so no single event record can legitimately span more than one
# month. Anything longer indicates a typo in the source year/day fields.
MAX_PLAUSIBLE_DURATION_HOURS = 24 * 31


def build_datetime(yearmonth: pd.Series, day: pd.Series, time: pd.Series) -> pd.Series:
    """
    Build datetimes from NOAA's structured numeric columns.

    The textual ``BEGIN_DATE_TIME`` / ``END_DATE_TIME`` fields use a two-digit
    year ("31-DEC-00"), which is inherently ambiguous. The ``*_YEARMONTH``
    columns carry the full four-digit year, so we derive timestamps from those
    instead and avoid century-inference entirely.
    """
    combined = (
        yearmonth.astype("Int64").astype(str)
        + day.astype("Int64").astype(str).str.zfill(2)
        + time.astype("Int64").astype(str).str.zfill(4)
    )
    return pd.to_datetime(combined, format="%Y%m%d%H%M", errors="coerce")


# ============================================================
# 4. Main Cleaning Pipeline
# ============================================================

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Full cleaning pipeline:
    - Standardize column names
    - Parse damage columns
    - Parse date/time columns
    - Validate coordinates
    - Engineer new features
    """
    print("\n=== Data Cleaning Pipeline ===\n")
    original_rows = len(df)

    # --- Standardize state names ---
    df["STATE"] = df["STATE"].str.strip().str.title()

    # --- Parse damage columns ---
    print("  [1/6] Normalizing damage columns...")
    df["DAMAGE_PROPERTY_NUM"] = df["DAMAGE_PROPERTY"].apply(parse_damage_value)
    df["DAMAGE_CROPS_NUM"] = df["DAMAGE_CROPS"].apply(parse_damage_value)

    # --- Parse date/time ---
    print("  [2/6] Parsing date/time columns...")
    df["BEGIN_DATETIME"] = build_datetime(
        df["BEGIN_YEARMONTH"], df["BEGIN_DAY"], df["BEGIN_TIME"]
    )
    df["END_DATETIME"] = build_datetime(
        df["END_YEARMONTH"], df["END_DAY"], df["END_TIME"]
    )

    unparsed = df["BEGIN_DATETIME"].isna().sum()
    if unparsed:
        print(f"    [!] {unparsed} records have an unparseable begin timestamp")

    # --- Validate coordinates ---
    print("  [3/6] Validating geographic coordinates...")
    # US bounding box (approximate, including Alaska & Hawaii)
    lat_valid = (df["BEGIN_LAT"].between(17, 72)) | df["BEGIN_LAT"].isna()
    lon_valid = (df["BEGIN_LON"].between(-180, -60)) | df["BEGIN_LON"].isna()
    invalid_coords = ~lat_valid | ~lon_valid
    if invalid_coords.sum() > 0:
        print(f"    [!] Found {invalid_coords.sum()} records with invalid coordinates -- setting to NaN")
        df.loc[~lat_valid, ["BEGIN_LAT", "END_LAT"]] = np.nan
        df.loc[~lon_valid, ["BEGIN_LON", "END_LON"]] = np.nan

    # --- Feature Engineering ---
    print("  [4/6] Engineering new features...")

    # Event duration (hours). Records whose end precedes their start, or that
    # exceed one calendar month, carry a source-data error -- their duration is
    # set to NaN so it cannot skew averages, while the record itself is kept.
    duration = (df["END_DATETIME"] - df["BEGIN_DATETIME"]).dt.total_seconds() / 3600
    implausible = duration.notna() & (
        (duration < 0) | (duration > MAX_PLAUSIBLE_DURATION_HOURS)
    )
    if implausible.any():
        print(f"    [!] {implausible.sum()} records with implausible duration -- setting to NaN")
    df["EVENT_DURATION_HOURS"] = duration.mask(implausible)

    # Total casualties
    df["TOTAL_INJURIES"] = df["INJURIES_DIRECT"].fillna(0) + df["INJURIES_INDIRECT"].fillna(0)
    df["TOTAL_DEATHS"] = df["DEATHS_DIRECT"].fillna(0) + df["DEATHS_INDIRECT"].fillna(0)
    df["TOTAL_CASUALTIES"] = df["TOTAL_INJURIES"] + df["TOTAL_DEATHS"]

    # Total damage
    df["TOTAL_DAMAGE"] = df["DAMAGE_PROPERTY_NUM"] + df["DAMAGE_CROPS_NUM"]

    # Temporal features. BEGIN_YEARMONTH is always populated, so it is a safer
    # source for the month than the (occasionally missing) parsed timestamp.
    df["MONTH"] = (df["BEGIN_YEARMONTH"].astype(int) % 100).astype(int)

    # Season mapping
    season_map = {
        12: "Winter", 1: "Winter", 2: "Winter",
        3: "Spring", 4: "Spring", 5: "Spring",
        6: "Summer", 7: "Summer", 8: "Summer",
        9: "Fall", 10: "Fall", 11: "Fall",
    }
    df["SEASON"] = df["MONTH"].map(season_map)

    # --- Standardize event types ---
    print("  [5/6] Standardizing event types...")
    df["EVENT_TYPE"] = df["EVENT_TYPE"].str.strip().str.title()

    # --- Missing value report ---
    print("  [6/6] Missing value summary...")
    total_missing = df.isnull().sum()
    pct_missing = (total_missing / len(df) * 100).round(1)
    missing_report = pd.DataFrame({
        "missing_count": total_missing,
        "missing_pct": pct_missing
    })
    missing_report = missing_report[missing_report["missing_count"] > 0].sort_values(
        "missing_pct", ascending=False
    )
    print(missing_report.head(15).to_string())

    print(f"\n  [OK] Cleaning complete: {original_rows:,} -> {len(df):,} records")
    return df


# ============================================================
# 5. Pre-Aggregation Tables
# ============================================================

def create_aggregations(df: pd.DataFrame, output_dir: str = DEFAULT_OUTPUT_DIR):
    """Generate pre-aggregated tables for dashboard performance."""
    os.makedirs(output_dir, exist_ok=True)

    # --- State-level aggregation ---
    print("\n  Creating state-level aggregation...")
    state_agg = df.groupby("STATE").agg(
        total_events=("EVENT_ID", "count"),
        total_injuries=("TOTAL_INJURIES", "sum"),
        total_deaths=("TOTAL_DEATHS", "sum"),
        total_casualties=("TOTAL_CASUALTIES", "sum"),
        total_property_damage=("DAMAGE_PROPERTY_NUM", "sum"),
        total_crop_damage=("DAMAGE_CROPS_NUM", "sum"),
        total_damage=("TOTAL_DAMAGE", "sum"),
        unique_event_types=("EVENT_TYPE", "nunique"),
        avg_duration_hours=("EVENT_DURATION_HOURS", "mean"),
    ).reset_index()
    state_agg.to_csv(os.path.join(output_dir, "state_aggregations.csv"), index=False)
    print(f"    [OK] Saved state_aggregations.csv ({len(state_agg)} states)")

    # --- Monthly aggregation ---
    print("  Creating monthly aggregation...")
    monthly_agg = df.groupby(["YEAR", "MONTH", "MONTH_NAME"]).agg(
        total_events=("EVENT_ID", "count"),
        total_casualties=("TOTAL_CASUALTIES", "sum"),
        total_damage=("TOTAL_DAMAGE", "sum"),
        total_injuries=("TOTAL_INJURIES", "sum"),
        total_deaths=("TOTAL_DEATHS", "sum"),
    ).reset_index()
    monthly_agg.to_csv(os.path.join(output_dir, "monthly_aggregations.csv"), index=False)
    print(f"    [OK] Saved monthly_aggregations.csv ({len(monthly_agg)} months)")

    # --- Event type aggregation ---
    print("  Creating event type aggregation...")
    event_type_agg = df.groupby("EVENT_TYPE").agg(
        total_events=("EVENT_ID", "count"),
        total_casualties=("TOTAL_CASUALTIES", "sum"),
        total_damage=("TOTAL_DAMAGE", "sum"),
        total_injuries=("TOTAL_INJURIES", "sum"),
        total_deaths=("TOTAL_DEATHS", "sum"),
        avg_duration=("EVENT_DURATION_HOURS", "mean"),
    ).reset_index().sort_values("total_events", ascending=False)
    event_type_agg.to_csv(os.path.join(output_dir, "event_type_aggregations.csv"), index=False)
    print(f"    [OK] Saved event_type_aggregations.csv ({len(event_type_agg)} event types)")

    # --- State × Event Type aggregation ---
    print("  Creating state x event type aggregation...")
    state_event_agg = df.groupby(["STATE", "EVENT_TYPE"]).agg(
        total_events=("EVENT_ID", "count"),
        total_casualties=("TOTAL_CASUALTIES", "sum"),
        total_damage=("TOTAL_DAMAGE", "sum"),
    ).reset_index()
    state_event_agg.to_csv(os.path.join(output_dir, "state_event_aggregations.csv"), index=False)
    print(f"    [OK] Saved state_event_aggregations.csv ({len(state_event_agg)} rows)")

    # --- Monthly × Event Type aggregation ---
    print("  Creating monthly x event type aggregation...")
    monthly_event_agg = df.groupby(["YEAR", "MONTH", "EVENT_TYPE"]).agg(
        total_events=("EVENT_ID", "count"),
        total_casualties=("TOTAL_CASUALTIES", "sum"),
        total_damage=("TOTAL_DAMAGE", "sum"),
    ).reset_index()
    monthly_event_agg.to_csv(os.path.join(output_dir, "monthly_event_aggregations.csv"), index=False)
    print(f"    [OK] Saved monthly_event_aggregations.csv ({len(monthly_event_agg)} rows)")


# ============================================================
# 6. Main Entry Point
# ============================================================

def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--raw-dir", default=DEFAULT_RAW_DIR,
        help="Directory containing the raw StormEvents_details*.csv files.",
    )
    parser.add_argument(
        "--output-dir", default=DEFAULT_OUTPUT_DIR,
        help="Directory for the cleaned Parquet file and aggregated CSV tables.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    print("=" * 60)
    print("  NOAA Storm Events -- Data Cleaning Pipeline")
    print("=" * 60)

    # Load raw data
    print("\n[Step 1] Loading raw data...")
    df = load_raw_data(args.raw_dir)

    # Clean
    print("\n[Step 2] Cleaning data...")
    df_clean = clean_data(df)

    # Save cleaned parquet
    os.makedirs(args.output_dir, exist_ok=True)
    parquet_path = os.path.join(args.output_dir, "cleaned_storm_events.parquet")
    print(f"\n[Step 3] Saving cleaned data to {parquet_path}...")
    df_clean.to_parquet(parquet_path, index=False, engine="pyarrow")
    print(f"    [OK] Saved ({os.path.getsize(parquet_path) / 1024 / 1024:.1f} MB)")

    # Create aggregations
    print("\n[Step 4] Creating pre-aggregated tables...")
    create_aggregations(df_clean, args.output_dir)

    print("\n" + "=" * 60)
    print("  Pipeline complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
