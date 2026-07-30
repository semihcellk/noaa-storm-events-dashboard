# NOAA Storm Events Database - Data Dictionary

**Source:** [NOAA Storm Events Database](https://www.ncdc.noaa.gov/stormevents/)
**Time Scope:** Year 2000
**Total Records:** 52,007
**Total Columns:** 51 raw + 11 engineered
**Produced by:** `data_cleaning.py` → `data/cleaned_storm_events.parquet`

---

## Original Columns

| # | Column Name | Type | Description |
|---|---|---|---|
| 1 | BEGIN_YEARMONTH | int | Year-month of event start (YYYYMM) |
| 2 | BEGIN_DAY | int | Day of event start |
| 3 | BEGIN_TIME | int | Time of event start (HHMM, 24hr) |
| 4 | END_YEARMONTH | int | Year-month of event end (YYYYMM) |
| 5 | END_DAY | int | Day of event end |
| 6 | END_TIME | int | Time of event end (HHMM, 24hr) |
| 7 | EPISODE_ID | int | Unique episode identifier (groups related events) |
| 8 | EVENT_ID | int | Unique event identifier |
| 9 | STATE | str | US state name (title case after cleaning) |
| 10 | STATE_FIPS | int | FIPS code for the state |
| 11 | YEAR | int | Year of the event |
| 12 | MONTH_NAME | str | Month name (e.g., "January") |
| 13 | EVENT_TYPE | str | Type of storm event (e.g., "Thunderstorm Wind", "Hail") |
| 14 | CZ_TYPE | str | County/Zone type: C=County, Z=Zone, M=Marine |
| 15 | CZ_FIPS | int | FIPS code for the county/zone |
| 16 | CZ_NAME | str | Name of the county/zone |
| 17 | WFO | str | Weather Forecast Office code |
| 18 | BEGIN_DATE_TIME | str | Full begin date-time string (e.g., "31-DEC-00 06:00:00") |
| 19 | CZ_TIMEZONE | str | Timezone of the county/zone (e.g., "EST", "CST") |
| 20 | END_DATE_TIME | str | Full end date-time string |
| 21 | INJURIES_DIRECT | int | Number of direct injuries |
| 22 | INJURIES_INDIRECT | int | Number of indirect injuries |
| 23 | DEATHS_DIRECT | int | Number of direct deaths |
| 24 | DEATHS_INDIRECT | int | Number of indirect deaths |
| 25 | DAMAGE_PROPERTY | str | Property damage (raw string, e.g., "2K", "1.5M") |
| 26 | DAMAGE_CROPS | str | Crop damage (raw string, same format) |
| 27 | SOURCE | str | Data source (e.g., "Newspaper", "Law Enforcement") |
| 28 | MAGNITUDE | float | Magnitude of the event (wind speed in knots, hail size in inches) |
| 29 | MAGNITUDE_TYPE | str | Type of magnitude measurement |
| 30 | FLOOD_CAUSE | str | Cause of flooding (only for flood events) |
| 31 | CATEGORY | float | Hurricane category (Saffir-Simpson scale) |
| 32 | TOR_F_SCALE | str | Tornado Fujita/Enhanced Fujita scale rating |
| 33 | TOR_LENGTH | float | Tornado path length (miles) |
| 34 | TOR_WIDTH | float | Tornado path width (yards) |
| 35 | TOR_OTHER_WFO | str | Other WFO involved (multi-WFO tornadoes) |
| 36 | TOR_OTHER_CZ_STATE | str | Other state involved |
| 37 | TOR_OTHER_CZ_FIPS | int | FIPS of other county/zone involved |
| 38 | TOR_OTHER_CZ_NAME | str | Name of other county/zone involved |
| 39 | BEGIN_RANGE | float | Distance from reference point to event start |
| 40 | BEGIN_AZIMUTH | str | Direction from reference point to event start |
| 41 | BEGIN_LOCATION | str | Reference location for event start |
| 42 | END_RANGE | float | Distance from reference point to event end |
| 43 | END_AZIMUTH | str | Direction from reference point to event end |
| 44 | END_LOCATION | str | Reference location for event end |
| 45 | BEGIN_LAT | float | Latitude of event start |
| 46 | BEGIN_LON | float | Longitude of event start |
| 47 | END_LAT | float | Latitude of event end |
| 48 | END_LON | float | Longitude of event end |
| 49 | EPISODE_NARRATIVE | str | Text narrative for the episode |
| 50 | EVENT_NARRATIVE | str | Text narrative for the specific event |
| 51 | DATA_SOURCE | str | Data source code (e.g., "PDC", "CSV") |

---

## Engineered Features (added during cleaning)

| Column Name | Type | Description | Formula |
|---|---|---|---|
| DAMAGE_PROPERTY_NUM | float | Numeric property damage (USD) | Parsed from DAMAGE_PROPERTY (K=1000, M=1M, B=1B) |
| DAMAGE_CROPS_NUM | float | Numeric crop damage (USD) | Parsed from DAMAGE_CROPS |
| BEGIN_DATETIME | datetime | Parsed begin date-time | From BEGIN_DATE_TIME string |
| END_DATETIME | datetime | Parsed end date-time | From END_DATE_TIME string |
| EVENT_DURATION_HOURS | float | Duration in hours (NaN when implausible) | END_DATETIME - BEGIN_DATETIME |
| TOTAL_INJURIES | int | Total injuries (direct + indirect) | INJURIES_DIRECT + INJURIES_INDIRECT |
| TOTAL_DEATHS | int | Total deaths (direct + indirect) | DEATHS_DIRECT + DEATHS_INDIRECT |
| TOTAL_CASUALTIES | int | Total casualties | TOTAL_INJURIES + TOTAL_DEATHS |
| TOTAL_DAMAGE | float | Total monetary damage (USD) | DAMAGE_PROPERTY_NUM + DAMAGE_CROPS_NUM |
| MONTH | int | Month number (1-12) | BEGIN_YEARMONTH mod 100 |
| SEASON | str | Season name | Winter(12,1,2), Spring(3,4,5), Summer(6,7,8), Fall(9,10,11) |

---

## Data Quality Notes

**Timestamps.** `BEGIN_DATETIME` and `END_DATETIME` are constructed from the structured
`*_YEARMONTH`, `*_DAY` and `*_TIME` columns rather than parsed from the textual
`BEGIN_DATE_TIME` / `END_DATE_TIME` fields. Those strings use a two-digit year
(`"31-DEC-00"`), which cannot be disambiguated without an external rule; the numeric
columns carry the full four-digit year.

**Implausible durations.** NOAA segments long-running events (droughts, heat waves) at
calendar-month boundaries, so no single event record should span more than one month.
Records that end before they start, or that exceed 31 days, carry a source-data error —
their `EVENT_DURATION_HOURS` is set to `NaN` so it cannot skew averages, while the
record itself is retained for every other analysis.

In the year-2000 extract exactly **1 record** (EVENT_ID 5177641, a Nevada heavy-snow
event) is affected: its `END_YEARMONTH` reads `200101` against a `BEGIN_YEARMONTH` of
`200001`, implying a 366-day snowfall.

**Zero-valued damage.** A missing `DAMAGE_PROPERTY` / `DAMAGE_CROPS` entry means "no
damage reported", so it is parsed as `0` rather than `NaN`. 75.2% of all events carry
no recorded damage.

---

## Event Types (38 unique)

| Event Type | Count | % of Total |
|---|---|---|
| Thunderstorm Wind | 12,408 | 23.9% |
| Hail | 11,296 | 21.7% |
| Heavy Snow | 4,086 | 7.9% |
| Winter Storm | 4,070 | 7.8% |
| High Wind | 3,114 | 6.0% |
| Flash Flood | 2,757 | 5.3% |
| Drought | 2,332 | 4.5% |
| Extreme Cold/Wind Chill | 1,720 | 3.3% |
| Tornado | 1,169 | 2.2% |
| Flood | 1,135 | 2.2% |
| (28 more types) | ... | ... |

---

## Missing Value Summary

| Column | Missing Count | Missing % | Notes |
|---|---|---|---|
| CATEGORY | 52,007 | 100% | Only for hurricanes |
| FLOOD_CAUSE | 52,007 | 100% | Only for floods |
| TOR_* fields | 50,838 | 97.8% | Only for tornadoes |
| DAMAGE_CROPS | 47,049 | 90.5% | Most events have no crop damage |
| MAGNITUDE_TYPE | 42,455 | 81.6% | Only for wind/hail events |
| DAMAGE_PROPERTY | 37,330 | 71.8% | Missing treated as $0 |
| EVENT_NARRATIVE | 36,553 | 70.3% | Older records lack narratives |
| MAGNITUDE | 31,149 | 59.9% | Only for wind/hail events |
| Coordinate fields | 27,687 | 53.2% | Many zone-level events lack coordinates |
| EPISODE_NARRATIVE | 21,174 | 40.7% | Not every episode is described |

---

## Pre-aggregated Tables

| File | Granularity | Key Columns |
|---|---|---|
| `state_aggregations.csv` | State-level | STATE, total_events, total_damage, total_casualties |
| `monthly_aggregations.csv` | Month-level | YEAR, MONTH, total_events, total_damage |
| `event_type_aggregations.csv` | Event type-level | EVENT_TYPE, total_events, total_damage |
| `state_event_aggregations.csv` | State x Event type | STATE, EVENT_TYPE, total_events |
| `monthly_event_aggregations.csv` | Month x Event type | YEAR, MONTH, EVENT_TYPE, total_events |
