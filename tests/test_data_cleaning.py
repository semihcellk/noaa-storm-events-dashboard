"""Unit tests for the data cleaning pipeline."""

import numpy as np
import pandas as pd
import pytest

from data_cleaning import (
    MAX_PLAUSIBLE_DURATION_HOURS, build_datetime, clean_data, parse_damage_value,
)


# ============================================================
# Damage parsing
# ============================================================

@pytest.mark.parametrize("raw, expected", [
    ("2K", 2_000),
    ("1.5M", 1_500_000),
    ("0.5B", 500_000_000),
    ("250", 250),
    ("0", 0),
    ("0.00", 0),
    ("", 0),
    ("   3k  ", 3_000),          # whitespace and lower case
    (None, 0),
    (np.nan, 0),
    ("not-a-number", 0),         # unparseable input degrades to zero
    ("12X", 0),                  # unknown suffix
])
def test_parse_damage_value(raw, expected):
    assert parse_damage_value(raw) == expected


# ============================================================
# Datetime construction
# ============================================================

def test_build_datetime_uses_four_digit_year():
    """The structured columns carry the full year, so no century guessing."""
    result = build_datetime(
        pd.Series([200001, 199512]),
        pd.Series([10, 31]),
        pd.Series([2000, 5]),
    )
    assert result.iloc[0] == pd.Timestamp("2000-01-10 20:00")
    assert result.iloc[1] == pd.Timestamp("1995-12-31 00:05")


def test_build_datetime_returns_nat_for_invalid_dates():
    result = build_datetime(pd.Series([200002]), pd.Series([31]), pd.Series([0]))
    assert pd.isna(result.iloc[0])


# ============================================================
# Full cleaning pipeline
# ============================================================

def _raw_frame() -> pd.DataFrame:
    """Minimal raw frame with the columns clean_data touches."""
    return pd.DataFrame({
        "BEGIN_YEARMONTH": [200005, 200001, 200007],
        "BEGIN_DAY": [12, 10, 4],
        "BEGIN_TIME": [1430, 2000, 900],
        "END_YEARMONTH": [200005, 200101, 200007],   # row 1 has NOAA's year typo
        "END_DAY": [12, 11, 4],
        "END_TIME": [1630, 800, 1200],
        "EVENT_ID": [1, 2, 3],
        "STATE": ["  texas ", "NEVADA", "new mexico"],
        "YEAR": [2000, 2000, 2000],
        "MONTH_NAME": ["May", "January", "July"],
        "EVENT_TYPE": [" tornado ", "HEAVY SNOW", "hail"],
        "DAMAGE_PROPERTY": ["10K", None, "1.5M"],
        "DAMAGE_CROPS": [None, "2K", "0"],
        "INJURIES_DIRECT": [3, 0, 1],
        "INJURIES_INDIRECT": [1, 0, 0],
        "DEATHS_DIRECT": [2, 0, 0],
        "DEATHS_INDIRECT": [0, 1, 0],
        "BEGIN_LAT": [31.5, 39.0, 999.0],            # row 2 is out of range
        "BEGIN_LON": [-97.1, -119.8, -105.0],
        "END_LAT": [31.6, 39.1, 998.0],
        "END_LON": [-97.0, -119.7, -105.1],
    })


@pytest.fixture(scope="module")
def cleaned() -> pd.DataFrame:
    return clean_data(_raw_frame())


def test_clean_data_keeps_every_record(cleaned):
    assert len(cleaned) == 3


def test_state_and_event_type_are_normalised(cleaned):
    assert list(cleaned["STATE"]) == ["Texas", "Nevada", "New Mexico"]
    assert list(cleaned["EVENT_TYPE"]) == ["Tornado", "Heavy Snow", "Hail"]


def test_damage_columns_are_numeric(cleaned):
    assert list(cleaned["DAMAGE_PROPERTY_NUM"]) == [10_000, 0, 1_500_000]
    assert list(cleaned["DAMAGE_CROPS_NUM"]) == [0, 2_000, 0]
    assert list(cleaned["TOTAL_DAMAGE"]) == [10_000, 2_000, 1_500_000]


def test_casualty_totals(cleaned):
    assert list(cleaned["TOTAL_INJURIES"]) == [4, 0, 1]
    assert list(cleaned["TOTAL_DEATHS"]) == [2, 1, 0]
    assert list(cleaned["TOTAL_CASUALTIES"]) == [6, 1, 1]


def test_out_of_range_coordinates_become_nan(cleaned):
    assert pd.isna(cleaned.loc[2, "BEGIN_LAT"])
    assert cleaned.loc[0, "BEGIN_LAT"] == pytest.approx(31.5)


def test_no_timestamp_is_thrown_into_the_wrong_century(cleaned):
    """Regression: a naive 2-digit-year fix used to push dates back to 1901."""
    assert (cleaned["BEGIN_DATETIME"].dt.year == 2000).all()
    assert cleaned["END_DATETIME"].dt.year.min() >= 2000


def test_implausible_duration_is_nulled_not_clipped(cleaned):
    """Row 1 ends a year after it starts -- a source typo, not a real duration."""
    assert cleaned.loc[0, "EVENT_DURATION_HOURS"] == pytest.approx(2.0)
    assert pd.isna(cleaned.loc[1, "EVENT_DURATION_HOURS"])
    valid = cleaned["EVENT_DURATION_HOURS"].dropna()
    assert (valid <= MAX_PLAUSIBLE_DURATION_HOURS).all()
    assert (valid >= 0).all()


def test_month_and_season_are_derived(cleaned):
    assert list(cleaned["MONTH"]) == [5, 1, 7]
    assert list(cleaned["SEASON"]) == ["Spring", "Winter", "Summer"]
