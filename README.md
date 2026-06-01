# TfL Passenger Journey Analysis (London, 2010–2026)

## Overview
Analysis of Transport for London (TfL) passenger journey data across six transport modes — Bus, Underground, DLR, Tram, Overground, and Cable Car — covering April 2010 to March 2026 across 208 reporting periods.

**Data Source:** [London Datastore — Public Transport Journeys by Type of Transport](https://data.london.gov.uk/dataset/public-transport-journeys-type-transport/)
**Publisher:** Transport for London / Greater London Authority
**File:** tfl-journeys-type.xlsx (Journeys sheet)

## Questions Answered
- How have TfL journey volumes changed across 16 years?
- Which mode was most impacted by COVID-19?
- How far has each mode recovered post-COVID?
- Is there a seasonal pattern in journey volumes?
- How has mode share shifted over time?
- Which reporting periods had the highest and lowest Underground usage?

## Dataset
- **208 rows** — one row per TfL reporting period
- **6 transport modes:** Bus, Underground, DLR, Tram, Overground, Cable Car
- **Period:** April 2010 → March 2026
- Journeys measured in millions per reporting period (28–31 days)

## Project Structure
```
tfl-python-matplotlib-seaborn/
│
├── data/
│   └── tfl-journeys-type.xlsx
│
├── outputs/                  ← 35 charts generated on run
│
├── tfl_analysis.py
├── requirements.txt
└── README.md
```

## How to Run
```bash
pip install -r requirements.txt
python tfl_analysis.py
```
All 35 charts are saved automatically to the `outputs/` folder.

## Key Findings

### 1. COVID-19 caused the most severe ridership collapse in TfL history
At peak lockdown (April–May 2020), journey volumes collapsed across every mode:

| Mode | Max % Drop from Pre-COVID Average |
|------|----------------------------------|
| Underground | **-94.2%** |
| Overground | -91.6% |
| DLR | -85.4% |
| Bus | -82.9% |
| Tram | -80.3% |

The three lowest Underground periods on record are all from the first COVID lockdown (Apr–Jun 2020), with the worst period recording just **5.7 million journeys** against a pre-COVID average of ~95 million.

### 2. Post-COVID recovery is uneven across modes
As of 2025/26, modes have recovered to the following share of their pre-COVID average:

| Mode | Recovery Level |
|------|---------------|
| Overground | **109.8%** — above pre-COVID levels |
| Underground | 86.4% |
| DLR | 86.4% |
| Bus | 77.6% |
| Tram | 66.9% — slowest recovery |

Overground is the only mode to have exceeded its pre-COVID journey volumes, likely driven by network expansion (Elizabeth line integration) and changing commuter patterns.

### 3. Underground peaked in 2018/19 and has not recovered
The highest single reporting period for Underground journeys was **Period 9 of 2018/19 at 118.2 million journeys**. The best financial year overall was **2018/19 with 1,385 million annual journeys**. Post-COVID the Underground averages around 86% of that level.

### 4. Bus ridership has been in long-term decline since 2014
Annual bus journeys peaked around 2013/14 at ~2,400 million and declined steadily to ~2,180 million by 2019, before collapsing in 2020. Recovery has reached ~1,850 million (2023/24) — still well below pre-COVID levels.

### 5. Seasonal patterns vary by mode
Underground shows a clear autumn peak and winter dip:

| Season | Avg Underground Journeys per Period |
|--------|-------------------------------------|
| Autumn | **97.3m** — highest |
| Spring | 87.6m |
| Summer | 87.4m |
| Winter | 85.9m — lowest |

Summer is lower than expected for the Underground, likely due to tourist patterns being offset by reduced commuter journeys during school holidays.

### 6. Mode share has shifted — Overground growing, Bus declining
| Mode | Pre-COVID Share | Post-COVID Share |
|------|----------------|-----------------|
| Bus | 59.3% | 56.0% |
| Underground | 33.4% | 35.1% |
| Overground | 3.8% | **5.4%** |
| DLR | 2.8% | 2.9% |
| Tram | 0.8% | 0.6% |

Bus remains dominant but its share has fallen. Overground's share has grown the most, reflecting network growth and changing travel behaviour post-pandemic.

### 7. Bus and Underground journey volumes are strongly correlated (r = 0.875)
Despite being independent modes, Bus and Underground journeys move together — both driven by the same underlying demand patterns (commuting, events, tourism). The correlation breaks down during COVID when Underground dropped far more sharply than Bus, which remained partially active for key workers.

## Charts Generated (35 total)

| # | Chart | Type |
|---|-------|------|
| 01 | All modes — time series | Line |
| 02 | Annual journeys by financial year | Stacked bar |
| 03 | COVID impact — max % drop | Horizontal bar |
| 04 | Post-COVID recovery index | Line (indexed) |
| 05 | Underground by month & year | Seaborn heatmap |
| 06 | Seasonal distribution by mode | Seaborn boxplot |
| 07 | Mode share pre vs post COVID | Pie |
| 08 | Bus journeys by season | Seaborn lineplot |
| 09 | Each mode individually | Subplots (2×3) |
| 10 | Pre vs post COVID by mode | Seaborn violinplot |
| 11 | Bus vs Underground by era | Scatter + regression |
| 12 | Average journeys pre vs post | Seaborn barplot |
| 13 | Underground with event annotations | Annotated line |
| 14 | Mode correlations | Seaborn pairplot |
| 15 | Pearson correlation matrix | Seaborn heatmap |
| 16 | Bus vs Underground | Dual y-axis |
| 17 | Best and worst Underground periods | Horizontal bar |
| 18 | Seasonal boxplot per mode | Seaborn FacetGrid |
| 19 | Mode share over time | Stacked area |
| 20 | Summary dashboard | 4-panel GridSpec |
| 21 | Bus and Underground distributions | Histogram |
| 22 | Journey density by era | Seaborn KDE |
| 23 | Underground KDE + rug | Rug plot |
| 24 | DLR and Overground by season | Strip + swarm |
| 25 | Bus vs Underground fit | Regplot + residplot |
| 26 | Cumulative distribution | ECDF |
| 27 | Mode × financial year | Clustermap |
| 28 | Bus vs Underground joint | Jointplot |
| 29 | Underground annual avg | Step + errorbar |
| 30 | Period-over-period change | Stem plot |
| 31 | Style and spine control | plt.style + spines |
| 32 | Custom legend + zoom panel | inset_axes + mpatches |
| 33 | Four seaborn styles | Style comparison |
| 34 | Scatter coloured by year | colorbar + margins |
| 35 | Underground calendar | ax.imshow() |

## Author
**Tanvir Ahmed Ifti**
BSc (Hons) Data Science & Artificial Intelligence
University of East London
