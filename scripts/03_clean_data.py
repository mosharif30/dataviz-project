"""
03_clean_data.py
Exercise 4 · Cleaning of the two Eurostat datasets, following cleaning/cleaning-plan.md
and the eight items of the Module 5 cleaning checklist, in order.

Input (v1, never modified):  data/raw/<dataset>_<date>.sdmx.csv.gz
Outputs in data/clean/:
  <dataset>_v2_typed.csv.gz       after step 1 (types; saved before rows are dropped)
  <dataset>_v3_no_missing.csv.gz  after step 2 (missing values removed; saved before the scope filter)
  <dataset>_v4_scoped.csv         after steps 3-4 (scope, names, checks; saved before deduplication)
  <dataset>_clean.csv             final, after step 5 (duplicates)
Plus cleaning/03_clean_summary.json (counts, used by the charts and the report).

Every version keeps `raw_line`: the line number of the row in the v1 file (line 1 = header),
so any number can be followed back to the raw data.
For every step the script prints the counts and 10 random rows before and after (fixed seeds).

Run from the repository root:
    python scripts/03_clean_data.py | tee cleaning/03_clean_data_output.txt
"""

import gzip
import json
import re
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
RAW = REPO / "data" / "raw"
CLEAN = REPO / "data" / "clean"
SUMMARY = REPO / "cleaning" / "03_clean_summary.json"
N = 10
YEARS = (2011, 2023)

# The 27 EU member states (since 1 February 2020), Eurostat codes and names.
EU27 = {
    "BE": "Belgium", "BG": "Bulgaria", "CZ": "Czechia", "DK": "Denmark", "DE": "Germany",
    "EE": "Estonia", "IE": "Ireland", "EL": "Greece", "ES": "Spain", "FR": "France",
    "HR": "Croatia", "IT": "Italy", "CY": "Cyprus", "LV": "Latvia", "LT": "Lithuania",
    "LU": "Luxembourg", "HU": "Hungary", "MT": "Malta", "NL": "Netherlands", "AT": "Austria",
    "PL": "Poland", "PT": "Portugal", "RO": "Romania", "SI": "Slovenia", "SK": "Slovakia",
    "FI": "Finland", "SE": "Sweden",
}

DATASETS = {
    "hlth_cd_apr": {
        "dims": ["mortalit", "sex", "icd10", "unit", "geo"],
        "scope": [("unit", ["RT"]), ("icd10", ["TOTAL"]), ("sex", ["F", "M", "T"]),
                  ("mortalit", ["TRT", "PRVT", "TOTAL"])],
        "key": ["geo", "TIME_PERIOD", "sex", "mortalit"],
    },
    "hlth_sha11_hf": {
        "dims": ["unit", "icha11_hf", "geo"],
        "scope": [("unit", ["PPS_HAB"]), ("icha11_hf", ["TOT_HF"])],
        "key": ["geo", "TIME_PERIOD"],
    },
}

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", 200)


def h1(t):
    print("\n" + "=" * 100 + f"\n{t}\n" + "=" * 100)


def h2(t):
    print(f"\n--- {t} ---")


def latest(code):
    files = sorted(RAW.glob(f"{code}_*.sdmx.csv.gz"))
    if not files:
        sys.exit(f"No raw SDMX-CSV file for {code}: run scripts/01_fetch_raw_data.py first.")
    return files[-1]


def show_cols(df, dims):
    extra = [c for c in ("country_name",) if c in df.columns]
    vals = [c for c in ("OBS_VALUE_raw", "OBS_VALUE") if c in df.columns]
    return ["raw_line"] + dims + extra + ["TIME_PERIOD"] + vals + ["OBS_FLAG"]


def before_after(before, after, dims, seed, label):
    """10 random input rows and what became of them; if most rows were dropped,
    also 10 random output rows and what they were before."""
    b = before.set_index("raw_line", drop=False)
    a = after.set_index("raw_line", drop=False)
    ids = before.sample(min(N, len(before)), random_state=seed)["raw_line"].tolist()
    print(f"\n[{label}] BEFORE: {len(ids)} random rows of the input (seed={seed}); "
          "the constant columns DATAFLOW, LAST UPDATE, freq, CONF_STATUS are not shown")
    print(b.loc[ids, show_cols(before, dims)].to_string(index=False))
    kept = [i for i in ids if i in a.index]
    dropped = [i for i in ids if i not in a.index]
    print(f"\n[{label}] AFTER: the same rows in the output ({len(kept)} kept, {len(dropped)} removed)")
    if kept:
        print(a.loc[kept, show_cols(after, dims)].to_string(index=False))
    if dropped:
        print(f"Removed (raw_line): {dropped}")
    if len(kept) < N and len(after):
        ids2 = after.sample(min(N, len(after)), random_state=seed)["raw_line"].tolist()
        print(f"\n[{label}] AFTER: {len(ids2)} random rows of the output (seed={seed})")
        print(a.loc[ids2, show_cols(after, dims)].to_string(index=False))
        print(f"\n[{label}] ... and the same rows BEFORE this step")
        print(b.loc[ids2, show_cols(before, dims)].to_string(index=False))


def geo_groups(codes):
    codes = set(codes)
    return {
        "EU member states": sorted(codes & set(EU27)),
        "Other countries": sorted(c for c in codes - set(EU27) if re.fullmatch(r"[A-Z]{2}", c)),
        "Aggregates": sorted(c for c in codes if not re.fullmatch(r"[A-Z]{2}", c)),
    }


def tsv_missing_counts(code):
    """Read-only: count ': m' and bare ':' cells in the v1 TSV file of the same download."""
    tsv = sorted(RAW.glob(f"{code}_*.tsv.gz"))[-1]
    t = pd.read_csv(tsv, sep="\t", dtype=str, keep_default_na=False, compression="gzip")
    cells = t.iloc[:, 1:].stack().str.strip()
    return tsv.name, int((cells == ":").sum()), int((cells == ": m").sum())


def clean(code, cfg, summary):
    dims = cfg["dims"]
    src = latest(code)
    s = summary[code] = {"source_v1": f"data/raw/{src.name}", "steps": []}

    # ------------------------------------------------------------------ v1 + item 1
    h1(f"{code}  ·  v1 = {src.relative_to(REPO)} (read-only)")
    v1 = pd.read_csv(src, dtype=str, keep_default_na=False, compression="gzip")
    v1.insert(0, "raw_line", range(2, len(v1) + 2))
    print(f"v1: {len(v1):,} rows x {v1.shape[1] - 1} columns (+ raw_line)")
    s["rows_v1"] = len(v1)
    s["geo_v1"] = geo_groups(v1["geo"])

    h2("Checklist item 1 · Structure (check only)")
    key_all = ["freq"] + dims + ["TIME_PERIOD"]
    print(f"One row per observation: key {key_all} unique? {not v1.duplicated(subset=key_all).any()}")
    const = [c for c in v1.columns if c != "raw_line" and v1[c].nunique() == 1]
    print(f"Columns with one single value (kept, not used): {const}")

    # ------------------------------------------------------------------ step 1: items 2 + 3
    h1(f"{code}  ·  STEP 1 · Type and format (item 2) + measuring conventions (item 3)  ·  v1 -> v2")
    assert v1["TIME_PERIOD"].str.fullmatch(r"\d{4}").all(), "TIME_PERIOD not always 4 digits"
    non_empty = v1["OBS_VALUE"] != ""
    num_re = r"-?\d+(\.\d+)?"
    bad = v1.loc[non_empty & ~v1["OBS_VALUE"].str.fullmatch(num_re), "OBS_VALUE"]
    assert bad.empty, f"non-numeric OBS_VALUE: {bad.unique()[:10]}"
    commas = int(v1["OBS_VALUE"].str.contains(",").sum())
    zeros_raw = int(v1["OBS_VALUE"].str.fullmatch(r"-?0+(\.0+)?").sum())

    v2 = v1.copy()
    v2.insert(v2.columns.get_loc("OBS_VALUE") + 1, "OBS_VALUE_raw", v1["OBS_VALUE"])
    v2["TIME_PERIOD"] = v1["TIME_PERIOD"].astype(int)
    v2["OBS_VALUE"] = pd.to_numeric(v1["OBS_VALUE"].replace("", None), errors="raise").astype(float)
    zeros_after = int((v2["OBS_VALUE"] == 0).sum())
    assert zeros_raw == zeros_after, "zeros changed!"
    assert v2["OBS_VALUE"].isna().sum() == (~non_empty).sum()

    print(f"TIME_PERIOD: text -> integer ({v2['TIME_PERIOD'].min()}-{v2['TIME_PERIOD'].max()}), {len(v2):,} cells")
    print(f"OBS_VALUE: text -> float, {int(non_empty.sum()):,} cells with a value; "
          f"{int((~non_empty).sum()):,} empty cells -> NaN (not removed yet)")
    print(f"OBS_VALUE_raw: the original text, kept next to the number")
    print(f"Genuine zeros: {zeros_raw:,} in v1 text, {zeros_after:,} in v2 numbers -> {'SAME' if zeros_raw == zeros_after else 'DIFFERENT'}")
    print(f"Item 3 · decimal commas in OBS_VALUE: {commas} (all decimals use a point)")
    print(f"Item 3 · units present: {sorted(v1['unit'].unique())}")
    lu = sorted(v1["LAST UPDATE"].unique())
    print(f"Item 3 · LAST UPDATE values: {lu}; pattern dd/mm/yy hh:mm:ss: "
          f"{all(re.fullmatch(r'\d{2}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}', x) for x in lu)} (kept as text)")
    out = CLEAN / f"{code}_v2_typed.csv.gz"
    v2.to_csv(out, index=False, compression="gzip")
    print(f"Saved v2: {out.relative_to(REPO)}  ({len(v2):,} rows)")
    s["steps"].append({"step": 1, "item": "2-3 Type, format, conventions", "version": "v1 -> v2",
                       "rows_before": len(v1), "rows_after": len(v2),
                       "cells_changed": int(len(v2) + non_empty.sum()), "zeros": zeros_after,
                       "file": str(out.relative_to(REPO))})
    before_after(v1, v2, dims, 1, "step 1")

    # ------------------------------------------------------------------ step 2: item 4
    h1(f"{code}  ·  STEP 2 · NULL values (item 4)  ·  v2 -> v3")
    miss = v2["OBS_VALUE"].isna()
    flag_counts = v2.loc[miss, "OBS_FLAG"].replace("", "<none>").value_counts().to_dict()
    print(f"Rows with an empty OBS_VALUE: {int(miss.sum()):,}  by flag: {flag_counts}")
    print("Empty rows by year:", v2.loc[miss, "TIME_PERIOD"].value_counts().sort_index().to_dict())
    m_with_value = int(((v2["OBS_FLAG"] == "m") & ~miss).sum())
    print(f"Rows flagged m that DO have a value: {m_with_value}")
    tsv_name, bare, flagged_m = tsv_missing_counts(code)
    print(f"For comparison, the v1 TSV of the same download ({tsv_name}): "
          f"': m' cells = {flagged_m:,} (= the empty rows above), bare ':' cells = {bare:,}. "
          "Bare ':' cells have no row in SDMX-CSV: nothing to drop, they are absent.")
    v3 = v2[~miss].copy()
    out = CLEAN / f"{code}_v3_no_missing.csv.gz"
    v3.to_csv(out, index=False, compression="gzip")
    print(f"Removed {int(miss.sum()):,} rows: {len(v2):,} -> {len(v3):,}")
    print(f"Saved v3: {out.relative_to(REPO)}")
    s["steps"].append({"step": 2, "item": "4 NULL values", "version": "v2 -> v3",
                       "rows_before": len(v2), "rows_after": len(v3), "removed_by_flag": flag_counts,
                       "tsv_bare_colon": bare, "tsv_colon_m": flagged_m, "file": str(out.relative_to(REPO))})
    before_after(v2, v3, dims, 2, "step 2")

    # ------------------------------------------------------------------ step 3: scope + item 5
    h1(f"{code}  ·  STEP 3 · Scope, fit for the question (M5.07) + multiple values (item 5)  ·  v3 -> v4")
    cur = v3
    removed = []
    filters = [("geo", sorted(EU27))] + [("TIME_PERIOD", list(range(YEARS[0], YEARS[1] + 1)))] + cfg["scope"]
    for col, keep in filters:
        n0 = len(cur)
        dropped_vals = sorted(map(str, set(cur[col]) - set(keep)))
        cur = cur[cur[col].isin(keep)]
        removed.append({"filter": col, "rows_removed": n0 - len(cur), "rows_left": len(cur),
                        "values_removed": dropped_vals})
        print(f"{col:12s} keep {keep if len(keep) < 15 else f'{keep[0]}..{keep[-1]} ({len(keep)} values)'}: "
              f"-{n0 - len(cur):,} rows -> {len(cur):,}"
              + (f"   removed values: {dropped_vals}" if len(dropped_vals) <= 20 else f"   removed {len(dropped_vals)} values"))
    v4 = cur.copy()

    h2("Item 5 · Multiple values in one cell (check only)")
    multi = {c: int(v4[c].astype(str).str.contains(r"[,;|]").sum()) for c in dims + ["OBS_FLAG", "OBS_VALUE_raw"]}
    print(f"Cells containing , ; or | : {multi}")
    print(f"OBS_FLAG values: {sorted(v4['OBS_FLAG'].unique())} (one flag at most per cell)")

    h2("Coverage after the scope filter: combinations with no value (gaps to mark on charts, not filled)")
    keyvals = {k: sorted(v4[k].unique()) if k not in ("geo", "TIME_PERIOD") else None for k in cfg["key"]}
    keyvals["geo"] = sorted(EU27)
    keyvals["TIME_PERIOD"] = list(range(YEARS[0], YEARS[1] + 1))
    grid = pd.MultiIndex.from_product([keyvals[k] for k in cfg["key"]], names=cfg["key"]).to_frame(index=False)
    gaps = grid.merge(v4[cfg["key"]], how="left", indicator=True).query("_merge == 'left_only'").drop(columns="_merge")
    print(f"Expected combinations: {len(grid):,}; present: {len(v4):,}; missing: {len(gaps):,}")
    if len(gaps):
        print(gaps.groupby("geo")["TIME_PERIOD"].apply(lambda y: sorted(set(y))).to_string())
    s["steps"].append({"step": 3, "item": "Scope (M5.07) + 5 multiple values", "version": "v3 -> v4",
                       "rows_before": len(v3), "rows_after": len(v4), "filters": removed,
                       "expected_combinations": len(grid), "gaps": len(gaps),
                       "gaps_by_geo": {g: sorted(set(map(int, y))) for g, y in gaps.groupby("geo")["TIME_PERIOD"]}})
    s["geo_final"] = geo_groups(v4["geo"])
    s["coverage"] = {g: sorted(map(int, y)) for g, y in v4.groupby("geo")["TIME_PERIOD"].unique().items()}
    before_after(v3, v4, dims, 3, "step 3")

    # ------------------------------------------------------------------ step 4: items 6 + 7
    h1(f"{code}  ·  STEP 4 · Spelling and wording (item 6) + disambiguation (item 7)  ·  still v4")
    v4.insert(v4.columns.get_loc("geo") + 1, "country_name", v4["geo"].map(EU27))
    assert v4["country_name"].notna().all(), "a geo code has no name"
    print(f"country_name added: {v4['country_name'].nunique()} names for {v4['geo'].nunique()} codes, 0 unmatched "
          "(e.g. EL -> Greece)")
    fl = v4["OBS_FLAG"].replace("", "<none>")
    print(f"OBS_FLAG kept as a column; flags in scope: {fl.value_counts().to_dict()}")
    flagged = v4[v4["OBS_FLAG"] != ""]
    if len(flagged):
        print("Flagged rows in scope (country: years):")
        print(flagged.groupby(["OBS_FLAG", "geo"])["TIME_PERIOD"].apply(lambda y: sorted(y)).to_string())
    s["flags_final"] = {k: int(v) for k, v in fl.value_counts().items()}
    s["flagged_rows"] = {f"{f}|{g}": sorted(map(int, y)) for (f, g), y in flagged.groupby(["OBS_FLAG", "geo"])["TIME_PERIOD"]}

    if code == "hlth_cd_apr":
        h2("Item 7 · Disambiguation checks (no data changed)")
        print("'TOTAL' in mortalit = preventable + treatable (avoidable mortality); "
              "'TOTAL' in icd10 = all causes of the list.")
        w = v4.pivot_table(index=["geo", "TIME_PERIOD", "sex"], columns="mortalit", values="OBS_VALUE")
        d = (w["TOTAL"] - (w["PRVT"] + w["TRT"])).abs()
        print(f"RT, in scope: |TOTAL - (PRVT + TRT)| over {d.notna().sum():,} cases: "
              f"max {d.max():.2f}, mean {d.mean():.3f}, cases > 0.05: {int((d > 0.05).sum())}")
        nr = v3[(v3["unit"] == "NR")]
        frac = nr[nr["OBS_VALUE"] % 1 != 0]
        print(f"NR (number of deaths), all of v3: {len(frac):,} fractional values of {len(nr):,}; "
              f"by mortalit: {frac['mortalit'].value_counts().to_dict()}")
        print(f"icd10 causes with fractional NR values: {sorted(frac['icd10'].unique())}")
        k = ["sex", "icd10", "geo", "TIME_PERIOD"]
        pr = nr.pivot_table(index=k, columns="mortalit", values="OBS_VALUE")
        fr = pr[(pr["PRVT"] % 1 != 0) | (pr["TRT"] % 1 != 0)].dropna()
        print(f"Cases with a fractional PRVT or TRT: {len(fr):,}; of these PRVT == TRT: {int((fr['PRVT'] == fr['TRT']).sum()):,}; "
              f"TOTAL == PRVT + TRT: {int(((fr['TOTAL'] - fr['PRVT'] - fr['TRT']).abs() < 1e-6).sum()):,}")
        ex = nr[(nr["geo"] == "SI") & (nr["TIME_PERIOD"] == 2019) & (nr["icd10"] == "I70_I739") & (nr["sex"] == "T")]
        print("Example from the inspection, SI 2019 I70_I739 sex T NR:")
        print(ex[show_cols(ex, dims)].to_string(index=False))
        s["disambiguation"] = {"rt_total_minus_sum_max": round(float(d.max()), 4),
                               "nr_fractional": len(frac), "nr_rows": len(nr),
                               "fractional_cases": len(fr), "prvt_eq_trt": int((fr['PRVT'] == fr['TRT']).sum()),
                               "fractional_icd10": sorted(frac["icd10"].unique())}

    out = CLEAN / f"{code}_v4_scoped.csv"
    v4.to_csv(out, index=False)
    print(f"\nSaved v4: {out.relative_to(REPO)}  ({len(v4):,} rows)")
    s["steps"].append({"step": 4, "item": "6 spelling/wording + 7 disambiguation", "version": "v4 (column added)",
                       "rows_before": len(v4), "rows_after": len(v4), "cells_changed": len(v4),
                       "file": str(out.relative_to(REPO))})
    before_after(v3[v3["raw_line"].isin(v4["raw_line"])], v4, dims, 4, "step 4")

    # ------------------------------------------------------------------ step 5: item 8
    h1(f"{code}  ·  STEP 5 · Duplicates (item 8, last)  ·  v4 -> final")
    key = cfg["key"]
    key_dup = v4.duplicated(subset=key, keep=False)
    data_cols = [c for c in v4.columns if c != "raw_line"]
    exact_dup = v4.duplicated(subset=data_cols, keep=False)
    print(f"Key {key}: rows sharing a key with another row: {int(key_dup.sum())}")
    print(f"Rows identical in every column (raw_line excluded): {int(exact_dup.sum())}")
    if key_dup.any() and not (key_dup == exact_dup).all():
        sys.exit("Some rows share a key but differ in other columns: NOT true duplicates. Stopping for review.")
    final = v4.drop_duplicates(subset=data_cols, keep="first")
    out = CLEAN / f"{code}_clean.csv"
    final.to_csv(out, index=False)
    print(f"Removed {len(v4) - len(final)} true duplicates: {len(v4):,} -> {len(final):,}")
    print(f"Saved final: {out.relative_to(REPO)}")
    s["steps"].append({"step": 5, "item": "8 duplicates", "version": "v4 -> final", "rows_before": len(v4),
                       "rows_after": len(final), "key_duplicates": int(key_dup.sum()), "file": str(out.relative_to(REPO))})
    s["rows_final"] = len(final)

    # ------------------------------------------------------------------ verification
    h2("Verification: final file re-read, and 3 rows followed back to their line in the v1 file")
    back = pd.read_csv(out, dtype={"OBS_FLAG": str}, keep_default_na=False)
    print(f"Re-read: {len(back):,} rows; sum of OBS_VALUE {back['OBS_VALUE'].sum():.4f} vs in memory {final['OBS_VALUE'].sum():.4f}")
    pick = final.sample(3, random_state=5)
    wanted = set(pick["raw_line"])
    with gzip.open(src, "rt", encoding="utf-8") as f:
        raw_lines = {i: line.rstrip("\n") for i, line in enumerate(f, start=1) if i in wanted}
    for _, r in pick.iterrows():
        print(f"final: {r['geo']} {r['country_name']} {r['TIME_PERIOD']} "
              + " ".join(str(r[c]) for c in dims if c != "geo") + f" = {r['OBS_VALUE']} {r['OBS_FLAG']}")
        print(f"   v1 line {r['raw_line']}: {raw_lines[r['raw_line']]}")
    return final


def main():
    CLEAN.mkdir(parents=True, exist_ok=True)
    summary = {}
    for code, cfg in DATASETS.items():
        clean(code, cfg, summary)
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"\nSummary: {SUMMARY.relative_to(REPO)}\nDone. data/raw/ was only read.")


if __name__ == "__main__":
    main()
