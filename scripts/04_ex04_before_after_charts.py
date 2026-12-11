"""
04_ex04_before_after_charts.py
Exercise 4 · Before/after charts of the cleaning (static PNG, matplotlib).

Reads cleaning/03_clean_summary.json and the final files in data/clean/ (written by
scripts/03_clean_data.py) and draws, for each dataset, one figure with three panels:
  A. rows in each file version (v1 raw -> final)
  B. geo codes before (v1) and after (final), by group
  C. coverage of the final file: country x year, value present or no data

Outputs: charts/ex04_before_after_mortality.png, charts/ex04_before_after_spending.png

Run from the repository root:
    python scripts/04_ex04_before_after_charts.py
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
SUMMARY = json.loads((REPO / "cleaning" / "03_clean_summary.json").read_text())
OUT = REPO / "charts"

# Colours by role (reference palette of the dataviz method, light mode)
TEXT, TEXT2, GRID = "#191919", "#666666", "#e3e3e3"
BEFORE, AFTER = "#a3a3a3", "#257de0"          # neutral grey = before, blue (slot 1) = after
MISSING = "#f1f1f1"
PRESENT = "#a8cbf3"                         # light step of the same blue, for large areas

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "text.color": TEXT,
    "axes.labelcolor": TEXT2, "xtick.color": TEXT2, "ytick.color": TEXT2,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False,
})

FIGS = {
    "hlth_cd_apr": {
        "file": "ex04_before_after_mortality.png",
        "title": "Mortality: 806,904 raw rows become 3,159 clean rows, "
                 "and all 27 EU countries have every year 2011–2023",
        "series": "Series kept: treatable, preventable and total avoidable mortality · rate (RT) · all causes (icd10 TOTAL) · F, M, T",
        "source": "Source: Eurostat, hlth_cd_apr (CC BY 4.0), downloaded 2026-12-11 · Tool: Python 3.13, pandas, matplotlib",
        "cell_note": "Each blue cell holds 9 values (3 types × 3 sexes); none is flagged.",
    },
    "hlth_sha11_hf": {
        "file": "ex04_before_after_spending.png",
        "title": "Spending: 109,276 raw rows become 337 clean rows; "
                 "7 countries have no value for some of 2011–2013",
        "series": "Series kept: health spending per inhabitant, PPS (PPS_HAB) · all financing schemes (TOT_HF)",
        "source": "Source: Eurostat, hlth_sha11_hf (CC BY 4.0), downloaded 2026-12-11 · Tool: Python 3.13, pandas, matplotlib",
        "cell_note": "Each blue cell holds 1 value; flagged values are kept and counted as present.",
    },
}


def panel_rows(ax, s):
    labels = ["v1 raw"] + [st["version"].split("->")[-1].strip().replace(" (column added)", "")
                           for st in s["steps"]]
    counts = [s["rows_v1"]] + [st["rows_after"] for st in s["steps"]]
    # merge consecutive identical versions (step 4 adds a column to v4, no new rows)
    rows, seen = [], set()
    for lab, n in zip(labels, counts):
        if lab not in seen:
            rows.append((lab, n))
            seen.add(lab)
    names = {"v1 raw": "v1 · raw", "v2": "v2 · typed", "v3": "v3 · no missing",
             "v4": "v4 · scoped", "final": "final · deduplicated"}
    y = range(len(rows))[::-1]
    vals = [n for _, n in rows]
    colors = [BEFORE] + [AFTER] * (len(rows) - 1)
    ax.barh(list(y), vals, height=0.55, color=colors, edgecolor="white", linewidth=2)
    ax.set_yticks(list(y), [names.get(l, l) for l, _ in rows])
    for yi, v in zip(y, vals):
        ax.text(v + max(vals) * 0.01, yi, f"{v:,}", va="center", color=TEXT, fontsize=9)
    ax.set_xlim(0, max(vals) * 1.22)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{x / 1000:,.0f}k"))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.set_title("A · Rows in each file version", loc="left", fontsize=10, fontweight="bold")
    small = [l for l, n in rows if n < max(vals) * 0.01]
    if small:
        ax.text(0, -0.2, f"{', '.join(names.get(l, l).split(' · ')[0] for l in small)}: too few rows to show as a bar "
                "at this scale (same axis for all versions).", transform=ax.transAxes, fontsize=7.5, color=TEXT2, va="top")


def panel_geo(ax, s):
    groups = ["EU member states", "Other countries", "Aggregates"]
    before = [len(s["geo_v1"][g]) for g in groups]
    after = [len(s["geo_final"][g]) for g in groups]
    x = range(len(groups))
    w = 0.36
    ax.bar([i - w / 2 for i in x], before, w, color=BEFORE, edgecolor="white", linewidth=2, label="Before (v1)")
    ax.bar([i + w / 2 for i in x], after, w, color=AFTER, edgecolor="white", linewidth=2, label="After (final)")
    for i, (b, a) in enumerate(zip(before, after)):
        ax.text(i - w / 2, b + 0.4, str(b), ha="center", color=TEXT)
        ax.text(i + w / 2, a + 0.4, str(a), ha="center", color=TEXT)
    ax.set_xticks(list(x), groups)
    ax.set_ylim(0, max(before) * 1.25)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", length=0)
    ax.legend(frameon=False, loc="upper right")
    ax.set_title("B · geo codes before and after", loc="left", fontsize=10, fontweight="bold")
    removed = s["geo_v1"]["Other countries"] + s["geo_v1"]["Aggregates"]
    ax.text(0, -0.2, "Removed: " + ", ".join(removed), transform=ax.transAxes, fontsize=7.5,
            color=TEXT2, va="top", wrap=True)


def draw_coverage(ax, s, note):
    years = list(range(2011, 2024))
    cov = s["coverage"]
    names = s["country_names"]
    geos = sorted(cov, key=lambda g: names[g])
    for r, g in enumerate(geos):
        for c, y in enumerate(years):
            present = y in cov[g]
            ax.add_patch(plt.Rectangle((c, r), 1, 1, facecolor=PRESENT if present else MISSING,
                                       edgecolor="white", linewidth=1.5,
                                       hatch=None if present else "////"))
            if not present:
                ax.text(c + 0.5, r + 0.5, "no data", ha="center", va="center", fontsize=5.5, color=TEXT2)
            flags = sorted(f for f in ("p", "b", "u", "d") if y in s["flagged_rows"].get(f"{f}|{g}", []))
            if flags:
                ax.text(c + 0.5, r + 0.5, ", ".join(flags), ha="center", va="center", fontsize=7.5,
                        color=TEXT, fontweight="bold")
    ax.set_xlim(0, len(years))
    ax.set_ylim(len(geos), 0)
    ax.set_xticks([i + 0.5 for i in range(len(years))], years)
    ax.set_yticks([i + 0.5 for i in range(len(geos))], [f"{names[g]} ({g})" for g in geos], fontsize=7.5)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    n_gap = sum(len(v) for v in s["steps"][2]["gaps_by_geo"].values()) if s["steps"][2]["gaps"] else 0
    ax.set_title(f"C · Coverage of the final file: country × year ({n_gap} country-years with no data)",
                 loc="left", fontsize=10, fontweight="bold")
    ax.legend(handles=[Patch(facecolor=PRESENT, label="value present (p = provisional, b = break in series)"),
                       Patch(facecolor=MISSING, hatch="////", edgecolor=TEXT2, label="no data (not filled)")],
              frameon=False, loc="lower left", bbox_to_anchor=(0, -0.09), ncol=2)
    ax.text(1, -0.075, note, transform=ax.transAxes, ha="right", fontsize=7.5, color=TEXT2)


def main():
    import pandas as pd
    for code, meta in FIGS.items():
        s = SUMMARY[code]
        final = pd.read_csv(REPO / "data" / "clean" / f"{code}_clean.csv", keep_default_na=False)
        s["country_names"] = dict(zip(final["geo"], final["country_name"]))

        fig = plt.figure(figsize=(12, 11.5), dpi=150)
        gs = fig.add_gridspec(2, 2, height_ratios=[1, 2.6], hspace=0.32, wspace=0.28,
                              left=0.14, right=0.97, top=0.88, bottom=0.07)
        panel_rows(fig.add_subplot(gs[0, 0]), s)
        panel_geo(fig.add_subplot(gs[0, 1]), s)
        draw_coverage(fig.add_subplot(gs[1, :]), s, meta["cell_note"])
        fig.text(0.02, 0.965, meta["title"], fontsize=13, fontweight="bold", color=TEXT)
        fig.text(0.02, 0.94, "Exercise 4 · effect of the cleaning in scripts/03_clean_data.py. " + meta["series"],
                 fontsize=8.5, color=TEXT2)
        fig.text(0.02, 0.015, meta["source"], fontsize=8, color=TEXT2)
        out = OUT / meta["file"]
        fig.savefig(out, facecolor="white")
        plt.close(fig)
        print(f"Saved {out.relative_to(REPO)}")


if __name__ == "__main__":
    main()
