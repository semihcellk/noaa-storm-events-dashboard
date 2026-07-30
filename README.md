# NOAA Storm Events — Interactive Visualization Dashboard

> **Academic Note:** *Developed as the final project for **YZV 475E — Data Visualization** at **Istanbul Technical University (ITU)**, Fall 2025–2026.*

<p>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-1.49%2B-FF4B4B?logo=streamlit&logoColor=white">
  <img alt="Plotly" src="https://img.shields.io/badge/Plotly-5.18%2B-3F4F75?logo=plotly&logoColor=white">
  <img alt="Power BI" src="https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi&logoColor=black">
  <img alt="Tests" src="https://img.shields.io/badge/tests-81%20passing-brightgreen">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-blue">
</p>

An interactive dashboard exploring the **NOAA Storm Events Database** for the year 2000 —
52,007 records covering 55 US states and territories and 38 event types.

The project's central argument is that **counting storms is not enough**: event
frequency, economic cost, and human harm each peak in different months, different
states, and different event types. Every view in the dashboard is built to make that
divergence visible.

![NOAA Storm Events Dashboard — home page](docs/figures/dashboard_home.png)

---

## Key Findings

| | Frequency | Economic cost | Human harm |
| --- | --- | --- | --- |
| **Top state** | Texas — 4,288 events | New Mexico — $1.50B | — |
| **Top event type** | Thunderstorm Wind — 12,408 | Drought — $2.44B | Tornado — 923 casualties |
| **Peak month** | December — 6,333 | May — $2.15B | — |

- **Frequency is bimodal.** Events peak twice a year: May (6,233) from spring
  convective storms and December (6,333) from winter weather.
- **Cost and frequency decouple geographically.** Texas leads the country in event
  count, but New Mexico is the costliest state of 2000 — driven almost entirely by the
  Cerro Grande Fire. The five costliest states absorb **53.5%** of all financial loss
  while producing just **14.6%** of the events.
- **Damage is driven by rare extremes.** 75.2% of all events record no damage at all,
  and the costliest 1% of events account for **92.5%** of total reported losses.
- **Money and lives are different problems.** Drought and wildfire dominate the damage
  ranking but caused *zero* and *3* deaths respectively. Meanwhile Heat killed 158
  people with **no recorded property damage** at all. Planning for one risk does not
  cover the other.

![Total storm damage by state](docs/figures/choropleth_damage.png)

*Cost concentrates where the storms aren't: New Mexico (bright) leads on damage while
Texas leads on frequency.*

<p align="center">
  <img src="docs/figures/monthly_damage.png" width="49%" alt="Monthly damage, property vs crop">
  <img src="docs/figures/event_count_heatmap.png" width="49%" alt="Month by event type heatmap">
</p>

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch the dashboard (the cleaned dataset ships with the repo)
streamlit run dashboard/Home.py
```

The dashboard opens at `http://localhost:8501`.

### Rebuilding the dataset from source

The cleaned Parquet file is committed, so the dashboard runs out of the box. To
regenerate it from the raw NOAA extract:

1. Download `StormEvents_details-ftp_v1.0_d2000_c20250520.csv.gz` from the
   [NOAA NCEI archive](https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/),
   unzip it, and place the CSV in the project root.
   *(The 41 MB raw file is deliberately not committed.)*
2. Run the pipeline:

```bash
python data_cleaning.py        # -> data/cleaned_storm_events.parquet + 5 aggregate tables
python export_powerbi_data.py  # -> data/powerbi_storm_events.xlsx  (for Storms.pbix)
python export_figures.py       # -> docs/figures/*.png              (the charts above)
```

### Running the tests

```bash
pip install -r requirements-dev.txt
pytest
```

---

## Dashboard

| Page | What it answers |
| --- | --- |
| **Home** | Headline KPIs and where the storms hit |
| **Overview** | When do storms happen, and when is the damage worst? |
| **Geospatial Explorer** | Which states carry the frequency, cost, and casualty burden? |
| **Event Deep Dive** | How are damage and casualties distributed per event type? |
| **Hierarchical Drill-Down** | How does each state's risk break down by event type? |

Sidebar filters for **state**, **event type**, and **season** are held in
`st.session_state`, so a selection made on one page stays applied across all of them.

![Hierarchical drill-down page](docs/figures/dashboard_sunburst.png)

*Hierarchical Drill-Down: a State → Event Type sunburst, with the shared filters and
record count in the sidebar.*

<p align="center">
  <img src="docs/figures/choropleth_events.png" width="49%" alt="Events by state">
  <img src="docs/figures/choropleth_casualties.png" width="49%" alt="Casualties by state">
</p>

*The same country, three different stories: frequency (left), casualties (right), and
cost (top of this README).*

---

## Visualization Modules

Six independent chart families, all sharing one style guide
(`visualizations/viz_style_guide.py`) for colour, typography, and layout.

| # | Module | Charts | Encoding notes |
| --- | --- | --- | --- |
| 1 | `viz_time_series` | Monthly counts, stacked damage area, top-N type trends | Bar + line overlay; stacked area so the upper edge reads as the total |
| 2 | `viz_geospatial` | Choropleths (events / damage / casualties), event scatter map | `USA-states` mode; per-type marker symbols *and* colour |
| 3 | `viz_distribution` | Damage box plots, casualty violins, property-vs-crop bars | Log damage axis — the distribution spans six orders of magnitude |
| 4 | `viz_hierarchical` | State → event type sunburst, two treemaps | Size and colour encode different measures for cross-reference |
| 5 | `viz_scatter` | Damage vs casualties, damage vs fatalities | Log-log; bubble size encodes duration |
| 6 | `viz_heatmap` | Month × event type, by count and by average damage | Annotated cells with automatic text contrast |

### A note on colour

The dashboard renders on a near-black canvas, so the sequential scales run
**dark → bright** (`Viridis`, `Inferno`, `Plasma`) rather than the conventional
light → dark. On a dark background a light-to-dark ramp inverts the visual hierarchy:
the palest cells — the *lowest* values — glow, while the highest values sink into the
page. All three scales are perceptually uniform and colourblind-safe.

---

## Project Structure

```text
noaa-storm-events-dashboard/
├── dashboard/                   # Streamlit application
│   ├── Home.py                  #   Entry point: KPIs + navigation
│   ├── utils.py                 #   Shared data loading, filters, design system
│   └── pages/                   #   1_Overview · 2_Geospatial · 3_Event_Deep_Dive · 4_Hierarchical
├── visualizations/              # Six reusable chart modules + style guide
├── notebooks/
│   └── eda_summary.ipynb        # Exploratory data analysis
├── tests/                       # Pytest suite (cleaning logic + chart smoke tests)
├── docs/
│   ├── data_dictionary.md       # All 51 raw columns + 11 engineered features
│   └── figures/                 # Static PNG exports used above
├── data/                        # Cleaned Parquet + 5 pre-aggregated tables + Power BI workbook
├── data_cleaning.py             # Raw CSV -> cleaned Parquet pipeline
├── export_powerbi_data.py       # Cleaned Parquet -> multi-sheet Excel for Power BI
├── export_figures.py            # Cleaned Parquet -> static PNG figures
├── Storms.pbix                  # Power BI dashboard
└── requirements.txt
```

---

## Data Pipeline

`data_cleaning.py` turns the raw NOAA CSV into an analysis-ready Parquet file:

- **Damage normalisation** — NOAA stores damage as suffixed strings (`"2K"`, `"1.5M"`,
  `"0.5B"`); these are parsed to numeric USD, with missing values treated as zero.
- **Timestamp construction** — built from the structured `*_YEARMONTH` / `*_DAY` /
  `*_TIME` columns rather than the textual `"31-DEC-00"` fields, whose two-digit year
  is ambiguous.
- **Coordinate validation** — latitudes and longitudes outside the US bounding box are
  set to `NaN` rather than dropped, preserving the record for non-spatial analysis.
- **Data-quality guards** — records whose end precedes their start, or that exceed one
  calendar month (NOAA segments long events at month boundaries), have their duration
  nulled instead of silently clamped.
- **Feature engineering** — 11 derived columns: duration, injury/death/casualty totals,
  total damage, month, and season.

Output: `data/cleaned_storm_events.parquet` (8.7 MB, down from a 41 MB CSV) plus five
pre-aggregated CSV tables. Full column reference in
[`docs/data_dictionary.md`](docs/data_dictionary.md).

---

## Power BI Companion

`export_powerbi_data.py` produces a five-sheet Excel workbook (KPI summary, state
summary, monthly trends, event types, seasonal heatmap) that feeds `Storms.pbix` — an
alternative business-intelligence view of the same analysis.

---

## Dataset

| | |
| --- | --- |
| **Source** | [NOAA Storm Events Database](https://www.ncdc.noaa.gov/stormevents/) |
| **Year** | 2000 |
| **Records** | 52,007 |
| **States / territories** | 55 |
| **Event types** | 38 |
| **Raw columns** | 51 (+11 engineered) |

---

## Tech Stack

**Python 3.10+** · **pandas** + **PyArrow** (processing) · **Plotly** (interactive
charts) · **Streamlit** (dashboard) · **matplotlib** / **seaborn** (EDA notebook) ·
**Kaleido** (static export) · **Power BI** (BI companion) · **pytest** (tests)

---

## Team

**Data Diggers** — Istanbul Technical University

| Member | Contribution |
| --- | --- |
| **Furkan Kırteke** | Data acquisition, cleaning pipeline, feature engineering, EDA, data dictionary |
| **Semih Çelik** | Six visualization modules, centralized style guide, chart design |
| **Emre Aydoğmuş** | Streamlit architecture, multi-page integration, filters, Power BI export, UI |

---

## License

Released under the [MIT License](LICENSE). The underlying NOAA Storm Events Database is
in the public domain as a work of the U.S. federal government.
