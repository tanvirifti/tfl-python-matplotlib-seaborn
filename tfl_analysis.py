import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import matplotlib.dates as mdates
import seaborn as sns
from matplotlib.lines import Line2D
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
import warnings
import os

warnings.filterwarnings("ignore")

XLSX_PATH  = "data/tfl-journeys-type.xlsx"
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Global style
sns.set_theme(style="whitegrid", font_scale=1.05)
plt.rcParams.update({
    "figure.dpi"       : 150,
    "figure.facecolor" : "white",
    "axes.facecolor"   : "white",
    "axes.spines.top"  : False,
    "axes.spines.right": False,
    "font.family"      : "DejaVu Sans",
    "axes.titlepad"    : 12,
})

# Load TfL journeys sheet
df_raw = pd.read_excel(XLSX_PATH, sheet_name="Journeys", header=0)
df_raw.columns = [
    "Period_FY", "Reporting_Period", "Days", "Period_Start", "Period_End",
    "Bus_m", "Underground_m", "DLR_m", "Tram_m",
    "Overground_m", "CableCar_m", "TfL_Rail_m"
]

df = df_raw.dropna(subset=["Period_Start"]).copy()
df["Period_Start"] = pd.to_datetime(df["Period_Start"])
df["Period_End"]   = pd.to_datetime(df["Period_End"])

# Mid-point date for plotting
df["Mid_Date"] = df["Period_Start"] + (df["Period_End"] - df["Period_Start"]) / 2

# Extract financial year in readable format
df["FY"]      = df["Period_FY"].str.extract(r"(\d{2}/\d{2})$")
df["FY_Full"] = "20" + df["FY"].str[:2] + "/" + df["FY"].str[3:]

df["Year"]  = df["Period_Start"].dt.year
df["Month"] = df["Period_Start"].dt.month

# Normalise journey volumes by days in period for fair comparison
for col in ["Bus_m", "Underground_m", "DLR_m", "Tram_m",
            "Overground_m", "CableCar_m", "TfL_Rail_m"]:
    df[f"{col.replace('_m', '')}_daily"] = df[col] / df["Days"]

df["Total_m"] = df[["Bus_m", "Underground_m", "DLR_m", "Tram_m"]].sum(axis=1)

# Era classification
df["Era"] = "Pre-COVID"
df.loc[(df["Period_Start"] >= "2020-03-01") &
       (df["Period_Start"] <  "2021-07-01"), "Era"] = "COVID"
df.loc[df["Period_Start"] >= "2021-07-01", "Era"] = "Post-COVID"

# Season classification
df["Season"] = df["Month"].map({
    12: "Winter", 1: "Winter",  2: "Winter",
    3:  "Spring", 4: "Spring",  5: "Spring",
    6:  "Summer", 7: "Summer",  8: "Summer",
    9:  "Autumn", 10: "Autumn", 11: "Autumn"
})

# Annual totals by financial year
fy_annual = df.groupby("FY_Full")[
    ["Bus_m", "Underground_m", "DLR_m", "Tram_m", "Overground_m"]
].sum().round(2)

# Consistent colours and labels for each mode
MODE_COLORS = {
    "Bus_m"         : "#E63946",
    "Underground_m" : "#003B6F",
    "DLR_m"         : "#00AFAD",
    "Tram_m"        : "#84BD00",
    "Overground_m"  : "#EE7C0E",
    "CableCar_m"    : "#9B59B6",
    "TfL_Rail_m"    : "#6B2F8A",
}

MODE_LABELS = {
    "Bus_m"         : "Bus",
    "Underground_m" : "Underground",
    "DLR_m"         : "DLR",
    "Tram_m"        : "Tram",
    "Overground_m"  : "Overground",
    "CableCar_m"    : "Cable Car",
    "TfL_Rail_m"    : "TfL Rail",
}

core_modes   = ["Bus_m", "Underground_m", "DLR_m", "Tram_m", "Overground_m"]
season_order = ["Spring", "Summer", "Autumn", "Winter"]
season_pal   = ["#84BD00", "#F4A261", "#E76F51", "#457B9D"]

print(f"Loaded {len(df)} reporting periods — Apr 2010 to Mar 2026")


# Chart 1 — All modes time series
fig, ax = plt.subplots(figsize=(14, 6))
for mode in core_modes:
    ax.plot(df["Mid_Date"], df[mode],
            color=MODE_COLORS[mode], label=MODE_LABELS[mode],
            linewidth=1.5, alpha=0.9)
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-07-01"),
           color="#F44336", alpha=0.08, label="COVID period")
ax.axvline(pd.Timestamp("2020-03-01"), color="#F44336", linewidth=0.8, linestyle="--", alpha=0.5)
ax.axvline(pd.Timestamp("2021-07-01"), color="#F44336", linewidth=0.8, linestyle="--", alpha=0.5)
ax.set_title("TfL Passenger Journeys by Mode (2010–2026)", fontsize=14, fontweight="bold")
ax.set_xlabel("Period", fontsize=11)
ax.set_ylabel("Journeys (millions)", fontsize=11)
ax.legend(loc="lower left", fontsize=9)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
ax.xaxis.set_major_locator(mdates.YearLocator())
plt.xticks(rotation=45, ha="right")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}m"))
ax.grid(axis="y", alpha=0.3, linestyle="--")
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/01_all_modes_timeseries.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 2 — Annual stacked bar by financial year
fig, ax = plt.subplots(figsize=(14, 6))
bottom = np.zeros(len(fy_annual))
for mode in ["Bus_m", "Underground_m", "DLR_m", "Tram_m", "Overground_m"]:
    ax.bar(range(len(fy_annual)), fy_annual[mode],
           bottom=bottom, color=MODE_COLORS[mode],
           label=MODE_LABELS[mode], width=0.7, alpha=0.9)
    bottom += fy_annual[mode].values
ax.set_xticks(range(len(fy_annual)))
ax.set_xticklabels(fy_annual.index, rotation=45, ha="right", fontsize=9)
ax.set_title("Annual TfL Journeys by Mode — Financial Year", fontsize=13, fontweight="bold")
ax.set_xlabel("Financial Year", fontsize=11)
ax.set_ylabel("Total Journeys (millions)", fontsize=11)
ax.legend(loc="upper right", fontsize=9)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}m"))
ax.grid(axis="y", alpha=0.3, linestyle="--")
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/02_annual_stacked_bar.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 3 — COVID impact: max % drop from pre-COVID average
pre_covid_avg = df[df["Era"] == "Pre-COVID"][core_modes].mean()
covid_min     = df[df["Era"] == "COVID"][core_modes].min()
pct_drop      = ((covid_min - pre_covid_avg) / pre_covid_avg * 100).round(1)

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh([MODE_LABELS[m] for m in core_modes],
               pct_drop[[m for m in core_modes]].values,
               color=[MODE_COLORS[m] for m in core_modes],
               alpha=0.85, edgecolor="white")
for bar, val in zip(bars, pct_drop.values):
    ax.text(val - 1, bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}%", va="center", ha="right",
            color="white", fontsize=10, fontweight="bold")
ax.axvline(0, color="black", linewidth=0.8)
ax.set_title("COVID-19 Impact — Max % Drop from Pre-COVID Average", fontsize=13, fontweight="bold")
ax.set_xlabel("% Change from Pre-COVID Average", fontsize=11)
ax.grid(axis="x", alpha=0.3, linestyle="--")
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/03_covid_impact_pct_drop.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 4 — Recovery index (pre-COVID avg = 100)
baseline = df[df["Era"] == "Pre-COVID"][core_modes].mean()
df_idx   = df[df["Mid_Date"] >= "2019-01-01"].copy()
fig, ax  = plt.subplots(figsize=(13, 6))
for mode in core_modes:
    ax.plot(df_idx["Mid_Date"], df_idx[mode] / baseline[mode] * 100,
            color=MODE_COLORS[mode], label=MODE_LABELS[mode],
            linewidth=1.8, alpha=0.9)
ax.axhline(100, color="black", linewidth=1, linestyle="--", alpha=0.5, label="Pre-COVID baseline")
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-07-01"),
           color="#F44336", alpha=0.07)
ax.set_title("Post-COVID Recovery Index (Pre-COVID avg = 100)", fontsize=13, fontweight="bold")
ax.set_xlabel("Period", fontsize=11)
ax.set_ylabel("Index", fontsize=11)
ax.legend(loc="lower right", fontsize=9)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
plt.xticks(rotation=45, ha="right")
ax.grid(axis="y", alpha=0.3, linestyle="--")
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/04_recovery_index.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 5 — Seaborn heatmap: Underground journeys by month and year
df_ug     = df.groupby(["Year", "Month"])["Underground_m"].mean().reset_index()
pivot_ug  = df_ug.pivot(index="Month", columns="Year", values="Underground_m")
pivot_ug.index = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
fig, ax   = plt.subplots(figsize=(14, 6))
sns.heatmap(pivot_ug, ax=ax, cmap="YlOrRd", annot=True, fmt=".0f",
            linewidths=0.4, linecolor="white",
            cbar_kws={"label": "Millions of Journeys"},
            annot_kws={"size": 7})
ax.set_title("London Underground — Journeys by Month & Year (millions)", fontsize=13, fontweight="bold")
ax.set_xlabel("Year", fontsize=11)
ax.set_ylabel("Month", fontsize=11)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/05_underground_heatmap.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 6 — Seaborn boxplot: seasonal journey distribution by mode (pre-COVID)
df_melt = df[df["Era"] == "Pre-COVID"][["Season"] + core_modes].melt(
    id_vars="Season", var_name="Mode", value_name="Journeys_m"
)
df_melt["Mode"] = df_melt["Mode"].map(MODE_LABELS)
fig, ax  = plt.subplots(figsize=(13, 6))
sns.boxplot(data=df_melt, x="Mode", y="Journeys_m",
            hue="Season", hue_order=season_order,
            palette=season_pal, ax=ax, width=0.6, linewidth=0.8, fliersize=3)
ax.set_title("Seasonal Journey Distribution by Mode — Pre-COVID", fontsize=13, fontweight="bold")
ax.set_xlabel("Transport Mode", fontsize=11)
ax.set_ylabel("Journeys per Period (millions)", fontsize=11)
ax.legend(title="Season", fontsize=9)
ax.grid(axis="y", alpha=0.3, linestyle="--")
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/06_seasonal_boxplot.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 7 — Mode share pie: pre vs post COVID
fig, axes = plt.subplots(1, 2, figsize=(13, 6))
for ax, era, title in zip(axes,
    ["Pre-COVID", "Post-COVID"],
    ["Pre-COVID (2010–2020)", "Post-COVID (2021–2026)"]):
    totals = df[df["Era"] == era][core_modes].sum()
    ax.pie(totals, labels=[MODE_LABELS[m] for m in core_modes],
           autopct="%1.1f%%", colors=[MODE_COLORS[m] for m in core_modes],
           startangle=90, pctdistance=0.75,
           wedgeprops={"edgecolor": "white", "linewidth": 1.5})
    ax.set_title(title, fontsize=12, fontweight="bold")
fig.suptitle("TfL Mode Share — Pre vs Post COVID", fontsize=14, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/07_mode_share_pie.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 8 — Seaborn lineplot: bus journeys by season (pre-COVID trend)
df_bus = df[df["Year"].between(2012, 2019)][["Season", "Year", "Bus_m"]].copy()
fig, ax = plt.subplots(figsize=(10, 5))
sns.lineplot(data=df_bus, x="Year", y="Bus_m",
             hue="Season", hue_order=season_order,
             palette=dict(zip(season_order, season_pal)),
             ax=ax, marker="o", markersize=5, linewidth=2)
ax.set_title("Bus Journeys by Season — Pre-COVID Trend (2012–2019)", fontsize=13, fontweight="bold")
ax.set_xlabel("Year", fontsize=11)
ax.set_ylabel("Journeys per Period (millions)", fontsize=11)
ax.legend(title="Season", fontsize=9)
ax.grid(alpha=0.3, linestyle="--")
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/08_bus_seasonal_lineplot.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 9 — Subplots grid: each mode individually
fig, axes = plt.subplots(2, 3, figsize=(16, 9), sharex=True)
axes = axes.flatten()
for i, mode in enumerate(core_modes):
    ax = axes[i]
    ax.fill_between(df["Mid_Date"], df[mode],
                    alpha=0.25, color=MODE_COLORS[mode])
    ax.plot(df["Mid_Date"], df[mode],
            color=MODE_COLORS[mode], linewidth=1.5)
    ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-07-01"),
               color="#F44336", alpha=0.1)
    ax.set_title(MODE_LABELS[mode], fontsize=11, fontweight="bold",
                 color=MODE_COLORS[mode])
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}m"))
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("'%y"))
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    sns.despine(ax=ax)
fig.suptitle("TfL Journeys per Reporting Period — All Modes (2010–2026)",
             fontsize=14, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/09_subplots_all_modes.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 10 — Seaborn violinplot: pre vs post COVID by mode
df_era_melt = df[df["Era"].isin(["Pre-COVID", "Post-COVID"])][["Era"] + core_modes].melt(
    id_vars="Era", var_name="Mode", value_name="Journeys_m"
)
df_era_melt["Mode"] = df_era_melt["Mode"].map(MODE_LABELS)
fig, ax = plt.subplots(figsize=(13, 6))
sns.violinplot(data=df_era_melt, x="Mode", y="Journeys_m",
               hue="Era", hue_order=["Pre-COVID", "Post-COVID"],
               palette={"Pre-COVID": "#2196F3", "Post-COVID": "#FF7043"},
               split=True, inner="quart", ax=ax, linewidth=0.8)
ax.set_title("Journey Distribution — Pre-COVID vs Post-COVID by Mode", fontsize=13, fontweight="bold")
ax.set_xlabel("Transport Mode", fontsize=11)
ax.set_ylabel("Journeys per Period (millions)", fontsize=11)
ax.legend(title="Era", fontsize=9)
ax.grid(axis="y", alpha=0.3, linestyle="--")
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/10_violinplot_era_comparison.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 11 — Scatter: bus vs underground coloured by era
fig, ax = plt.subplots(figsize=(9, 7))
era_palette = {"Pre-COVID": "#2196F3", "COVID": "#F44336", "Post-COVID": "#4CAF50"}
for era, group in df.groupby("Era"):
    ax.scatter(group["Bus_m"], group["Underground_m"],
               color=era_palette[era], label=era,
               alpha=0.65, s=40, edgecolors="white", linewidth=0.3)
z      = np.polyfit(df["Bus_m"].dropna(), df["Underground_m"].dropna(), 1)
p      = np.poly1d(z)
x_line = np.linspace(df["Bus_m"].min(), df["Bus_m"].max(), 100)
ax.plot(x_line, p(x_line), "k--", linewidth=1.2, alpha=0.5, label="Overall trend")
corr   = df[["Bus_m", "Underground_m"]].corr().iloc[0, 1]
ax.text(0.05, 0.95, f"r = {corr:.3f}", transform=ax.transAxes,
        fontsize=11, va="top", fontweight="bold",
        bbox=dict(boxstyle="round", facecolor="white", alpha=0.7))
ax.set_title("Bus vs Underground — Correlation by Era", fontsize=13, fontweight="bold")
ax.set_xlabel("Bus Journeys (millions)", fontsize=11)
ax.set_ylabel("Underground Journeys (millions)", fontsize=11)
ax.legend(fontsize=9)
ax.grid(alpha=0.3, linestyle="--")
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/11_scatter_bus_vs_underground.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 12 — Seaborn barplot: average journeys pre vs post COVID
df_era_avg = df[df["Era"] != "COVID"].groupby("Era")[core_modes].mean().reset_index()
df_era_avg_melt = df_era_avg.melt(id_vars="Era", var_name="Mode", value_name="Avg_Journeys_m")
df_era_avg_melt["Mode"] = df_era_avg_melt["Mode"].map(MODE_LABELS)
fig, ax = plt.subplots(figsize=(13, 6))
sns.barplot(data=df_era_avg_melt, x="Mode", y="Avg_Journeys_m",
            hue="Era", hue_order=["Pre-COVID", "Post-COVID"],
            palette={"Pre-COVID": "#2196F3", "Post-COVID": "#FF7043"},
            ax=ax, width=0.6, edgecolor="white")
ax.set_title("Average Journeys per Period — Pre-COVID vs Post-COVID", fontsize=13, fontweight="bold")
ax.set_xlabel("Transport Mode", fontsize=11)
ax.set_ylabel("Avg Journeys per Period (millions)", fontsize=11)
ax.legend(title="Era", fontsize=9)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}m"))
ax.grid(axis="y", alpha=0.3, linestyle="--")
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/12_barplot_era_avg.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 13 — Annotated Underground trend with key events
fig, ax = plt.subplots(figsize=(14, 6))
ax.fill_between(df["Mid_Date"], df["Underground_m"],
                alpha=0.15, color=MODE_COLORS["Underground_m"])
ax.plot(df["Mid_Date"], df["Underground_m"],
        color=MODE_COLORS["Underground_m"], linewidth=2)
rolling = df.set_index("Mid_Date")["Underground_m"].rolling("365D").mean()
ax.plot(rolling.index, rolling.values,
        color="black", linewidth=1.5, linestyle="--", alpha=0.6, label="12-month rolling avg")
events = [
    ("2020-04-01",  5.75, "COVID\nlockdown", -30),
    ("2021-07-19", 60,    "Freedom\nDay",     15),
    ("2022-06-01", 95,    "Return to\noffice",15),
]
for date, y, label, yoff in events:
    ax.annotate(label, xy=(pd.Timestamp(date), y),
                xytext=(pd.Timestamp(date), y + yoff),
                fontsize=8, ha="center",
                arrowprops=dict(arrowstyle="->", color="#555", lw=0.8))
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-07-01"),
           color="#F44336", alpha=0.07)
ax.set_title("London Underground — Journey Trend with Key Events (2010–2026)",
             fontsize=13, fontweight="bold")
ax.set_xlabel("Period", fontsize=11)
ax.set_ylabel("Journeys (millions)", fontsize=11)
ax.legend(fontsize=9)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.xaxis.set_major_locator(mdates.YearLocator())
plt.xticks(rotation=45, ha="right")
ax.grid(axis="y", alpha=0.3, linestyle="--")
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/13_underground_annotated.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 14 — Seaborn pairplot: mode correlations pre vs post COVID
df_pair = df[["Bus_m","Underground_m","DLR_m","Tram_m","Overground_m","Era"]].copy()
df_pair = df_pair[df_pair["Era"].isin(["Pre-COVID","Post-COVID"])]
df_pair.columns = ["Bus","Underground","DLR","Tram","Overground","Era"]
g = sns.pairplot(df_pair, hue="Era",
                 hue_order=["Pre-COVID","Post-COVID"],
                 palette={"Pre-COVID":"#2196F3","Post-COVID":"#FF7043"},
                 plot_kws={"alpha":0.5,"s":15},
                 diag_kind="kde", corner=True)
g.figure.suptitle("Mode Correlations — Pre vs Post COVID",
                   fontsize=13, fontweight="bold", y=1.01)
plt.savefig(f"{OUTPUT_DIR}/14_pairplot_mode_correlations.png", dpi=120, bbox_inches="tight")
plt.close()


# Chart 15 — Correlation matrix heatmap
corr_matrix = df[["Bus_m","Underground_m","DLR_m","Tram_m","Overground_m"]].corr().round(3)
corr_matrix.index   = [MODE_LABELS[m] for m in corr_matrix.index]
corr_matrix.columns = [MODE_LABELS[m] for m in corr_matrix.columns]
fig, ax = plt.subplots(figsize=(8, 6))
mask    = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(corr_matrix, ax=ax, mask=mask, cmap="coolwarm",
            annot=True, fmt=".3f", vmin=-1, vmax=1, center=0,
            square=True, linewidths=0.5, cbar_kws={"shrink": 0.8})
ax.set_title("Pearson Correlation — TfL Journey Modes", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/15_correlation_heatmap.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 16 — Dual y-axis: bus vs underground
fig, ax1 = plt.subplots(figsize=(14, 6))
ax2 = ax1.twinx()
ax1.plot(df["Mid_Date"], df["Bus_m"],
         color=MODE_COLORS["Bus_m"], linewidth=1.8, label="Bus")
ax2.plot(df["Mid_Date"], df["Underground_m"],
         color=MODE_COLORS["Underground_m"], linewidth=1.8, label="Underground")
ax1.set_ylabel("Bus Journeys (millions)", color=MODE_COLORS["Bus_m"], fontsize=11)
ax2.set_ylabel("Underground Journeys (millions)", color=MODE_COLORS["Underground_m"], fontsize=11)
ax1.tick_params(axis="y", colors=MODE_COLORS["Bus_m"])
ax2.tick_params(axis="y", colors=MODE_COLORS["Underground_m"])
ax1.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-07-01"),
            color="#F44336", alpha=0.08)
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="lower left", fontsize=9)
ax1.set_title("Bus vs Underground — Dual Axis (2010–2026)", fontsize=13, fontweight="bold")
ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax1.xaxis.set_major_locator(mdates.YearLocator())
plt.xticks(rotation=45, ha="right")
ax1.grid(axis="y", alpha=0.2, linestyle="--")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/16_dual_axis_bus_underground.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 17 — Horizontal bar: top 10 and bottom 10 Underground periods
ug_sorted = df[["Mid_Date","Period_FY","Underground_m"]].copy()
top10     = ug_sorted.nlargest(10, "Underground_m")
bottom10  = ug_sorted.nsmallest(10, "Underground_m")
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
for ax, data, title, color in zip(
    axes, [top10, bottom10],
    ["Top 10 Periods", "Bottom 10 Periods"],
    [MODE_COLORS["Underground_m"], "#E63946"]
):
    bars = ax.barh(data["Period_FY"].astype(str), data["Underground_m"],
                   color=color, alpha=0.85, edgecolor="white")
    for bar, val in zip(bars, data["Underground_m"]):
        ax.text(bar.get_width() - 1, bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}m", va="center", ha="right",
                color="white", fontsize=9, fontweight="bold")
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel("Journeys (millions)", fontsize=10)
    ax.grid(axis="x", alpha=0.3, linestyle="--")
    sns.despine(ax=ax)
fig.suptitle("London Underground — Best and Worst Reporting Periods",
             fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/17_top_bottom_underground.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 18 — FacetGrid: seasonal boxplot per mode
df_facet = df[df["Era"] == "Pre-COVID"][["Season","Year"] + core_modes].copy()
df_facet = df_facet.melt(id_vars=["Season","Year"], var_name="Mode", value_name="Journeys_m")
df_facet["Mode"] = df_facet["Mode"].map(MODE_LABELS)
g = sns.FacetGrid(df_facet, col="Mode", col_wrap=3,
                  height=3.5, aspect=1.3, sharey=False)
g.map_dataframe(sns.boxplot, x="Season", y="Journeys_m",
                order=season_order,
                palette=dict(zip(season_order, season_pal)),
                width=0.6, linewidth=0.8, fliersize=2)
g.set_axis_labels("Season", "Journeys (m)")
g.set_titles(col_template="{col_name}")
g.figure.suptitle("Seasonal Journey Distribution by Mode — Pre-COVID",
                   fontsize=13, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/18_facetgrid_seasonal.png", dpi=130, bbox_inches="tight")
plt.close()


# Chart 19 — Stacked area: mode share over time
df_area     = df[["Mid_Date"] + core_modes].copy().set_index("Mid_Date")
df_area_pct = df_area.div(df_area.sum(axis=1), axis=0) * 100
fig, ax     = plt.subplots(figsize=(14, 6))
ax.stackplot(df_area_pct.index,
             [df_area_pct[m] for m in core_modes],
             labels=[MODE_LABELS[m] for m in core_modes],
             colors=[MODE_COLORS[m] for m in core_modes], alpha=0.85)
ax.axvline(pd.Timestamp("2020-03-01"), color="black", linewidth=1, linestyle="--", alpha=0.5)
ax.text(pd.Timestamp("2020-06-01"), 95, "COVID", fontsize=8)
ax.set_title("TfL Mode Share Over Time — % of Total (2010–2026)",
             fontsize=13, fontweight="bold")
ax.set_xlabel("Period", fontsize=11)
ax.set_ylabel("Share (%)", fontsize=11)
ax.set_ylim(0, 100)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
ax.legend(loc="upper right", fontsize=9)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.xaxis.set_major_locator(mdates.YearLocator())
plt.xticks(rotation=45, ha="right")
ax.grid(axis="y", alpha=0.2, linestyle="--")
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/19_area_mode_share.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 20 — 4-panel summary dashboard
fig = plt.figure(figsize=(16, 10))
gs  = gridspec.GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.35)

ax_a = fig.add_subplot(gs[0, 0])
ax_a.plot(df["Mid_Date"], df["Underground_m"],
          color=MODE_COLORS["Underground_m"], linewidth=1.5)
ax_a.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-07-01"),
             color="#F44336", alpha=0.1)
ax_a.set_title("A — Underground Journeys", fontsize=11, fontweight="bold")
ax_a.set_ylabel("Millions", fontsize=9)
ax_a.xaxis.set_major_formatter(mdates.DateFormatter("'%y"))
ax_a.xaxis.set_major_locator(mdates.YearLocator(2))
ax_a.grid(axis="y", alpha=0.3, linestyle="--")
sns.despine(ax=ax_a)

ax_b = fig.add_subplot(gs[0, 1])
ax_b.barh([MODE_LABELS[m] for m in core_modes],
          pct_drop[[m for m in core_modes]].values,
          color=[MODE_COLORS[m] for m in core_modes], alpha=0.85)
ax_b.axvline(0, color="black", linewidth=0.8)
ax_b.set_title("B — COVID Impact (% Drop)", fontsize=11, fontweight="bold")
ax_b.set_xlabel("% change", fontsize=9)
ax_b.grid(axis="x", alpha=0.3, linestyle="--")
sns.despine(ax=ax_b)

ax_c = fig.add_subplot(gs[1, 0])
ax_c.bar(range(len(fy_annual)), fy_annual["Bus_m"],
         color=MODE_COLORS["Bus_m"], alpha=0.8, width=0.7)
ax_c.set_xticks(range(len(fy_annual)))
ax_c.set_xticklabels(fy_annual.index, rotation=90, fontsize=7)
ax_c.set_title("C — Annual Bus Journeys", fontsize=11, fontweight="bold")
ax_c.set_ylabel("Millions", fontsize=9)
ax_c.grid(axis="y", alpha=0.3, linestyle="--")
sns.despine(ax=ax_c)

ax_d = fig.add_subplot(gs[1, 1])
totals = df[df["Era"] == "Post-COVID"][core_modes].sum()
ax_d.pie(totals, labels=[MODE_LABELS[m] for m in core_modes],
         autopct="%1.0f%%", colors=[MODE_COLORS[m] for m in core_modes],
         startangle=90, pctdistance=0.75,
         wedgeprops={"edgecolor": "white", "linewidth": 1.2},
         textprops={"fontsize": 8})
ax_d.set_title("D — Post-COVID Mode Share", fontsize=11, fontweight="bold")

fig.suptitle("TfL Journey Analysis — Summary Dashboard (2010–2026)",
             fontsize=14, fontweight="bold", y=1.01)
plt.savefig(f"{OUTPUT_DIR}/20_dashboard.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 21 — Histogram: bus and underground journey distributions
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.histplot(df["Bus_m"], bins=30, kde=True, ax=axes[0],
             color=MODE_COLORS["Bus_m"], alpha=0.7,
             edgecolor="white", linewidth=0.4)
axes[0].axvline(df["Bus_m"].mean(), color="black", linewidth=1.2, linestyle="--",
                label=f"Mean: {df['Bus_m'].mean():.1f}m")
axes[0].axvline(df["Bus_m"].median(), color="grey", linewidth=1.2, linestyle=":",
                label=f"Median: {df['Bus_m'].median():.1f}m")
axes[0].set_title("Bus Journey Distribution", fontsize=11, fontweight="bold")
axes[0].set_xlabel("Journeys per Period (millions)", fontsize=10)
axes[0].set_ylabel("Count", fontsize=10)
axes[0].legend(fontsize=9)

axes[1].hist(df["Underground_m"], bins=30,
             color=MODE_COLORS["Underground_m"], alpha=0.75,
             edgecolor="white", linewidth=0.4)
axes[1].axvline(df["Underground_m"].mean(), color="black", linewidth=1.2, linestyle="--",
                label=f"Mean: {df['Underground_m'].mean():.1f}m")
axes[1].set_title("Underground Journey Distribution", fontsize=11, fontweight="bold")
axes[1].set_xlabel("Journeys per Period (millions)", fontsize=10)
axes[1].set_ylabel("Count", fontsize=10)
axes[1].legend(fontsize=9)
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/21_histogram_distributions.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 22 — KDE: journey density by era
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for era, color in [("Pre-COVID","#2196F3"), ("Post-COVID","#FF7043")]:
    subset = df[df["Era"] == era]
    sns.kdeplot(subset["Bus_m"], ax=axes[0], fill=True,
                alpha=0.35, color=color, label=era, linewidth=1.8)
    sns.kdeplot(subset["Underground_m"], ax=axes[1], fill=True,
                alpha=0.35, color=color, label=era, linewidth=1.8)
for ax, title, xlabel in zip(axes,
    ["Bus Journey Density — Pre vs Post COVID",
     "Underground Journey Density — Pre vs Post COVID"],
    ["Bus Journeys (millions)", "Underground Journeys (millions)"]):
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel("Density", fontsize=10)
    ax.legend(fontsize=9)
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/22_kdeplot_era_density.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 23 — Rug plot + KDE: Underground
fig, ax = plt.subplots(figsize=(12, 5))
sns.kdeplot(df["Underground_m"], ax=ax, fill=True,
            color=MODE_COLORS["Underground_m"], alpha=0.3,
            linewidth=2, label="KDE")
sns.rugplot(df["Underground_m"], ax=ax,
            color=MODE_COLORS["Underground_m"], alpha=0.4,
            height=0.04, label="Individual periods")
ax.set_title("Underground Journeys — KDE + Rug Plot", fontsize=12, fontweight="bold")
ax.set_xlabel("Journeys per Period (millions)", fontsize=11)
ax.set_ylabel("Density", fontsize=11)
ax.legend(fontsize=9)
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/23_rugplot_underground.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 24 — Strip + Swarm: DLR and Overground by season
df_strip = df[df["Era"] == "Pre-COVID"][["Season","DLR_m","Overground_m"]].copy()
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.stripplot(data=df_strip, x="Season", y="DLR_m",
              order=season_order, palette=dict(zip(season_order, season_pal)),
              ax=axes[0], jitter=True, alpha=0.7, s=6)
axes[0].set_title("DLR Journeys by Season — stripplot()", fontsize=11, fontweight="bold")
axes[0].set_xlabel("Season", fontsize=10)
axes[0].set_ylabel("DLR Journeys (millions)", fontsize=10)
sns.swarmplot(data=df_strip, x="Season", y="Overground_m",
              order=season_order, palette=dict(zip(season_order, season_pal)),
              ax=axes[1], size=5, alpha=0.8)
axes[1].set_title("Overground Journeys by Season — swarmplot()", fontsize=11, fontweight="bold")
axes[1].set_xlabel("Season", fontsize=10)
axes[1].set_ylabel("Overground Journeys (millions)", fontsize=10)
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/24_strip_swarm_seasonal.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 25 — Regression + residuals: bus vs underground
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.regplot(data=df, x="Bus_m", y="Underground_m", ax=axes[0],
            scatter_kws={"alpha":0.4,"s":20,"color":"#2196F3"},
            line_kws={"color":"#E63946","linewidth":2}, ci=95)
axes[0].set_title("Bus vs Underground — regplot() with 95% CI", fontsize=11, fontweight="bold")
axes[0].set_xlabel("Bus Journeys (millions)", fontsize=10)
axes[0].set_ylabel("Underground Journeys (millions)", fontsize=10)
sns.residplot(data=df, x="Bus_m", y="Underground_m", ax=axes[1],
              scatter_kws={"alpha":0.4,"s":20},
              color="#4CAF50", lowess=True)
axes[1].axhline(0, color="black", linewidth=1, linestyle="--", alpha=0.5)
axes[1].set_title("Residuals — Bus vs Underground", fontsize=11, fontweight="bold")
axes[1].set_xlabel("Bus Journeys (millions)", fontsize=10)
axes[1].set_ylabel("Residuals", fontsize=10)
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/25_regplot_residplot.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 26 — ECDF: cumulative distribution by mode
fig, ax = plt.subplots(figsize=(10, 6))
for mode in ["Bus_m","Underground_m","DLR_m","Overground_m"]:
    sns.ecdfplot(df[mode].dropna(), ax=ax,
                 color=MODE_COLORS[mode], label=MODE_LABELS[mode], linewidth=2)
ax.axhline(0.5, color="grey", linewidth=0.8, linestyle="--", alpha=0.6, label="50th percentile")
ax.axhline(0.9, color="grey", linewidth=0.8, linestyle=":",  alpha=0.6, label="90th percentile")
ax.set_title("Empirical Cumulative Distribution — TfL Modes", fontsize=12, fontweight="bold")
ax.set_xlabel("Journeys per Period (millions)", fontsize=11)
ax.set_ylabel("Cumulative Proportion", fontsize=11)
ax.legend(fontsize=9)
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/26_ecdfplot_modes.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 27 — Clustermap: mode × financial year
cluster_data = df.groupby("FY_Full")[["Bus_m","Underground_m","DLR_m",
                                       "Tram_m","Overground_m"]].mean()
cluster_data.columns = [MODE_LABELS[m] for m in cluster_data.columns]
g = sns.clustermap(cluster_data.T, cmap="YlOrRd", annot=False,
                   figsize=(16, 5), linewidths=0.2, linecolor="white",
                   standard_scale=1,
                   cbar_kws={"label":"Normalised avg journeys"},
                   dendrogram_ratio=(0.15, 0.05))
g.ax_heatmap.set_title("Mode × Financial Year — Clustermap",
                        fontsize=12, fontweight="bold", pad=12)
g.ax_heatmap.set_xlabel("Financial Year", fontsize=10)
g.ax_heatmap.set_ylabel("Mode", fontsize=10)
plt.setp(g.ax_heatmap.get_xticklabels(), rotation=45, ha="right", fontsize=8)
plt.savefig(f"{OUTPUT_DIR}/27_clustermap_mode_fy.png", dpi=130, bbox_inches="tight")
plt.close()


# Chart 28 — Jointplot: bus vs underground (pre-COVID)
pre = df[df["Era"] == "Pre-COVID"][["Bus_m","Underground_m"]].dropna()
g   = sns.jointplot(data=pre, x="Bus_m", y="Underground_m",
                    kind="reg", height=7,
                    scatter_kws={"alpha":0.4,"s":25,"color":"#2196F3"},
                    line_kws={"color":"#E63946","linewidth":2},
                    marginal_kws={"bins":20,"fill":True,"color":"#2196F3","alpha":0.5})
g.set_axis_labels("Bus Journeys (millions)", "Underground Journeys (millions)", fontsize=11)
g.figure.suptitle("Bus vs Underground — Joint Distribution (Pre-COVID)",
                   fontsize=12, fontweight="bold", y=1.01)
plt.savefig(f"{OUTPUT_DIR}/28_jointplot_bus_underground.png", dpi=130, bbox_inches="tight")
plt.close()


# Chart 29 — Step chart + error bars: Underground annual average
fy_stats = df.groupby("FY_Full")["Underground_m"].agg(["mean","std"]).reset_index()
fy_stats.columns = ["FY","Mean","Std"]
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].step(range(len(fy_stats)), fy_stats["Mean"],
             where="mid", color=MODE_COLORS["Underground_m"], linewidth=2)
axes[0].fill_between(range(len(fy_stats)),
                     fy_stats["Mean"] - fy_stats["Std"],
                     fy_stats["Mean"] + fy_stats["Std"],
                     alpha=0.2, color=MODE_COLORS["Underground_m"], step="mid")
axes[0].set_xticks(range(len(fy_stats)))
axes[0].set_xticklabels(fy_stats["FY"], rotation=90, fontsize=7)
axes[0].set_title("Underground Annual Avg — step()", fontsize=11, fontweight="bold")
axes[0].set_ylabel("Journeys (millions)", fontsize=10)
sns.despine(ax=axes[0])

axes[1].errorbar(range(len(fy_stats)), fy_stats["Mean"],
                 yerr=fy_stats["Std"], fmt="o-",
                 color=MODE_COLORS["Underground_m"],
                 ecolor="grey", elinewidth=1.2, capsize=4,
                 markersize=5, linewidth=1.5, label="Mean ± 1 std")
axes[1].set_xticks(range(len(fy_stats)))
axes[1].set_xticklabels(fy_stats["FY"], rotation=90, fontsize=7)
axes[1].set_title("Underground Annual Avg — errorbar()", fontsize=11, fontweight="bold")
axes[1].set_ylabel("Journeys (millions)", fontsize=10)
axes[1].legend(fontsize=9)
sns.despine(ax=axes[1])
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/29_step_errorbar.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 30 — Stem plot: period-over-period Underground change
df_stem  = df[df["Mid_Date"] >= "2019-01-01"].copy()
ug_diff  = df_stem["Underground_m"].diff().dropna()
x_vals   = range(len(ug_diff))
fig, ax  = plt.subplots(figsize=(13, 5))
markerline, stemlines, baseline = ax.stem(
    x_vals, ug_diff.values,
    linefmt="grey", markerfmt="o", basefmt="k-"
)
plt.setp(stemlines, linewidth=0.8, alpha=0.5)
plt.setp(markerline, markersize=4, color="steelblue")
ax.axhline(0, color="black", linewidth=0.8)
ax.set_title("Underground — Period-over-Period Change (2019–2026)", fontsize=12, fontweight="bold")
ax.set_xlabel("Reporting Period (2019 onwards)", fontsize=11)
ax.set_ylabel("Change in Journeys (millions)", fontsize=11)
red_patch   = mpatches.Patch(color="#E63946", label="Decline")
green_patch = mpatches.Patch(color="#4CAF50", label="Increase")
ax.legend(handles=[green_patch, red_patch], fontsize=9)
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/30_stem_plot_ug_change.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 31 — plt.style + spine control + ax.set_facecolor
with plt.style.context("seaborn-v0_8-darkgrid"):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    axes[0].plot(df["Mid_Date"], df["Bus_m"],
                 color=MODE_COLORS["Bus_m"], linewidth=1.8)
    axes[0].set_title("plt.style: seaborn-v0_8-darkgrid", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Period", fontsize=10)
    axes[0].set_ylabel("Bus Journeys (millions)", fontsize=10)
    axes[0].xaxis.set_major_formatter(mdates.DateFormatter("'%y"))
    axes[0].xaxis.set_major_locator(mdates.YearLocator(2))

    axes[1].plot(df["Mid_Date"], df["Underground_m"],
                 color=MODE_COLORS["Underground_m"], linewidth=1.8)
    axes[1].set_title("Custom spines + ax.set_facecolor()", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("Period", fontsize=10)
    axes[1].set_ylabel("Underground Journeys (millions)", fontsize=10)
    axes[1].set_facecolor("#f8f9fa")
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)
    axes[1].spines["left"].set_color("#999")
    axes[1].spines["bottom"].set_color("#999")
    axes[1].xaxis.set_major_formatter(mdates.DateFormatter("'%y"))
    axes[1].xaxis.set_major_locator(mdates.YearLocator(2))
    fig.suptitle("Style Control — plt.style + spines + facecolor",
                 fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/31_style_spine_facecolor.png", dpi=150, bbox_inches="tight")
    plt.close()


# Chart 32 — ax.text + inset_axes + custom mpatches legend
fig, ax = plt.subplots(figsize=(13, 6))
for mode in core_modes:
    ax.plot(df["Mid_Date"], df[mode],
            color=MODE_COLORS[mode], linewidth=1.4, alpha=0.85)
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-07-01"),
           color="#F44336", alpha=0.08)
for mode in core_modes:
    last_val  = df[mode].dropna().iloc[-1]
    last_date = df.loc[df[mode].notna(), "Mid_Date"].iloc[-1]
    ax.text(last_date + pd.Timedelta(days=20), last_val,
            MODE_LABELS[mode], fontsize=8,
            color=MODE_COLORS[mode], va="center", fontweight="bold")
legend_handles = [
    mpatches.Patch(color=MODE_COLORS[m], label=MODE_LABELS[m], alpha=0.85)
    for m in core_modes
]
legend_handles.append(mpatches.Patch(color="#F44336", alpha=0.2, label="COVID period"))
ax.legend(handles=legend_handles, fontsize=8, loc="lower left",
          framealpha=0.9, title="Mode", title_fontsize=9)
ax_inset = ax.inset_axes([0.35, 0.55, 0.30, 0.38])
covid_df = df[(df["Mid_Date"] >= "2019-10-01") & (df["Mid_Date"] <= "2021-10-01")]
for mode in ["Bus_m","Underground_m"]:
    ax_inset.plot(covid_df["Mid_Date"], covid_df[mode],
                  color=MODE_COLORS[mode], linewidth=1.2)
ax_inset.set_title("COVID closeup", fontsize=7, fontweight="bold")
ax_inset.xaxis.set_major_formatter(mdates.DateFormatter("'%y"))
ax_inset.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
ax_inset.tick_params(labelsize=6)
ax_inset.set_facecolor("#fafafa")
ax.indicate_inset_zoom(ax_inset, edgecolor="grey", alpha=0.5)
ax.set_title("All Modes — ax.text() + inset_axes() + Custom Legend Handles",
             fontsize=12, fontweight="bold")
ax.set_xlabel("Period", fontsize=11)
ax.set_ylabel("Journeys (millions)", fontsize=11)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.xaxis.set_major_locator(mdates.YearLocator())
plt.xticks(rotation=45, ha="right")
ax.set_xlim(df["Mid_Date"].min(), df["Mid_Date"].max() + pd.Timedelta(days=180))
sns.despine()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/32_custom_legend_text_inset.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 33 — Four seaborn styles compared
styles = ["whitegrid","darkgrid","white","ticks"]
fig, axes = plt.subplots(2, 2, figsize=(13, 9))
axes = axes.flatten()
for ax, style in zip(axes, styles):
    with sns.axes_style(style):
        ax.plot(df["Mid_Date"], df["Underground_m"],
                color=MODE_COLORS["Underground_m"], linewidth=1.5)
        ax.set_title(f"sns.axes_style('{style}')", fontsize=10, fontweight="bold")
        ax.set_ylabel("Underground (m)", fontsize=9)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("'%y"))
        ax.xaxis.set_major_locator(mdates.YearLocator(3))
        if style == "ticks":
            sns.despine(ax=ax, offset=5, trim=True)
fig.suptitle("sns.set_style() — Four Styles Compared", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/33_seaborn_styles.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 34 — fig.colorbar + ax.margins + ax.set_aspect
years_norm = Normalize(vmin=df["Year"].min(), vmax=df["Year"].max())
cmap       = plt.cm.viridis
fig, axes  = plt.subplots(1, 2, figsize=(14, 6))
sc = axes[0].scatter(df["Bus_m"], df["Underground_m"],
                     c=df["Year"], cmap=cmap, norm=years_norm,
                     alpha=0.65, s=30, edgecolors="white", linewidth=0.3)
fig.colorbar(ScalarMappable(norm=years_norm, cmap=cmap),
             ax=axes[0], shrink=0.85, label="Year")
axes[0].set_title("Bus vs Underground — Coloured by Year\nfig.colorbar() standalone",
                  fontsize=10, fontweight="bold")
axes[0].set_xlabel("Bus (millions)", fontsize=10)
axes[0].set_ylabel("Underground (millions)", fontsize=10)
axes[0].margins(x=0.05, y=0.08)
sns.despine(ax=axes[0])

axes[1].scatter(df["DLR_m"], df["Tram_m"],
                color=MODE_COLORS["DLR_m"], alpha=0.6, s=30)
axes[1].set_aspect("equal")
axes[1].margins(0.1)
axes[1].set_title("DLR vs Tram\nax.set_aspect('equal') + ax.margins()",
                  fontsize=10, fontweight="bold")
axes[1].set_xlabel("DLR (millions)", fontsize=10)
axes[1].set_ylabel("Tram (millions)", fontsize=10)
sns.despine(ax=axes[1])
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/34_colorbar_margins_aspect.png", dpi=150, bbox_inches="tight")
plt.close()


# Chart 35 — ax.imshow: Underground calendar heatmap
df_cal = df.groupby(["Year","Month"])["Underground_m"].mean().unstack()
df_cal.columns = ["Jan","Feb","Mar","Apr","May","Jun",
                  "Jul","Aug","Sep","Oct","Nov","Dec"]
fig, ax = plt.subplots(figsize=(14, 6))
im = ax.imshow(df_cal.values, cmap="YlOrRd", aspect="auto")
ax.set_xticks(range(12))
ax.set_xticklabels(df_cal.columns, fontsize=9)
ax.set_yticks(range(len(df_cal)))
ax.set_yticklabels(df_cal.index, fontsize=9)
for i in range(len(df_cal)):
    for j in range(12):
        val = df_cal.values[i, j]
        if not np.isnan(val):
            ax.text(j, i, f"{val:.0f}", ha="center", va="center",
                    fontsize=7, color="black" if val < 90 else "white")
fig.colorbar(im, ax=ax, label="Avg Journeys (millions)", shrink=0.85)
ax.set_title("Underground Journeys — Calendar Heatmap (ax.imshow())",
             fontsize=12, fontweight="bold")
ax.set_xlabel("Month", fontsize=11)
ax.set_ylabel("Year", fontsize=11)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/35_imshow_calendar_heatmap.png", dpi=150, bbox_inches="tight")
plt.close()

print(f"All 35 charts saved to {OUTPUT_DIR}/")
