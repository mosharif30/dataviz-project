"""
02_inspect_raw.py
READ-ONLY inspection of the raw Eurostat files in data/raw/ (Exercise 4, step "Look and plan").

This script changes nothing: it opens the raw .gz files for reading only, keeps every
cell as text (dtype=str, no automatic NA conversion), writes no files, and prints
what we need to draft the cleaning plan:

  1. file integrity (SHA-256 against data/raw/MANIFEST.json)
  2. schema: columns, dimensions (rows x columns), data types
  3. distinct values of every dimension, with counts
  4. year coverage
  5. distinct geo codes, split into 2-letter countries and aggregates (EU27_2020, EA20...)
  6. missing-value symbols (":" in TSV, empty OBS_VALUE in SDMX-CSV)
  7. Eurostat flags (b, p, e, d, u, c, z ... in TSV cells and in OBS_FLAG)
  8. possible duplicate keys (counted only, never removed)
  9. TSV vs SDMX-CSV consistency (same number of observations?)
 10. fit for our questions: coverage of the series we plan to use
 11. 5 random full rows per file (fixed seed, so the same rows every run)

Run from the repository root, saving the output for the cleaning report:
    python scripts/02_inspect_raw.py | tee docs/02_raw_inspection_output.txt
"""

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
MANIFEST = RAW_DIR / "MANIFEST.json"
SEED = 42
N_SAMPLE = 5

# TSV cell: a number or ":" optionally followed by a space and flag letters, e.g. "12.3 p", ": c"
TSV_CELL = re.compile(r"^\s*(?P<value>:|-?\d+(?:\.\d+)?)\s*(?P<flag>[a-z]*)\s*$")

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", None)


def counts(series):
    return {k: int(v) for k, v in series.value_counts().items()}


def h1(title):
    print("\n" + "=" * 100 + f"\n{title}\n" + "=" * 100)


def h2(title):
    print(f"\n--- {title} ---")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def latest(code, ext):
    files = sorted(RAW_DIR.glob(f"{code}_*.{ext}"))
    if not files:
        sys.exit(f"No raw file for {code} (*.{ext}). Run scripts/01_fetch_raw_data.py first.")
    return files[-1]


def split_geo(codes):
    countries = sorted(c for c in codes if re.fullmatch(r"[A-Z]{2}", c))
    aggregates = sorted(c for c in codes if c not in countries)
    return countries, aggregates


def check_integrity(paths):
    h1("1. FILE INTEGRITY (raw files must be identical to the downloaded bytes)")
    manifest = {r["file"]: r for r in json.loads(MANIFEST.read_text())} if MANIFEST.exists() else {}
    for p in paths:
        rel = f"data/raw/{p.name}"
        actual = sha256(p)
        expected = manifest.get(rel, {}).get("sha256")
        status = "OK (matches manifest)" if actual == expected else (
            "NOT IN MANIFEST" if expected is None else "MISMATCH: file changed since download!")
        print(f"{p.name:45s} {p.stat().st_size:>12,} bytes  sha256={actual[:16]}...  {status}")


def inspect_sdmx_csv(code, path, dims):
    h1(f"{code}  |  SDMX-CSV (long format)  |  {path.name}")
    df = pd.read_csv(path, dtype=str, keep_default_na=False, compression="gzip")

    h2("2. Schema")
    print(f"Dimensions: {df.shape[0]:,} rows x {df.shape[1]} columns")
    print(f"Columns: {list(df.columns)}")
    print("All columns read as text (dtype=str) on purpose: nothing is converted at this stage.")
    print(f"DATAFLOW values: {sorted(df['DATAFLOW'].unique())}")
    print(f"LAST UPDATE values (as published by Eurostat): {sorted(df['LAST UPDATE'].unique())}")

    h2("3. Distinct values of each dimension (code: rows)")
    for d in dims:
        vc = df[d].value_counts().sort_index()
        print(f"\n[{d}] {len(vc)} distinct")
        print(", ".join(f"{k}: {v:,}" for k, v in vc.items()))

    h2("4. Year coverage (TIME_PERIOD)")
    years = sorted(df["TIME_PERIOD"].unique())
    print(f"{len(years)} years: {years[0]} -> {years[-1]}")
    print("Rows per year:", ", ".join(f"{y}: {n:,}" for y, n in df["TIME_PERIOD"].value_counts().sort_index().items()))
    non_empty = df[df["OBS_VALUE"] != ""]
    print("Rows with a value per year:",
          ", ".join(f"{y}: {n:,}" for y, n in non_empty["TIME_PERIOD"].value_counts().sort_index().items()))

    h2("5. geo codes")
    countries, aggregates = split_geo(df["geo"].unique())
    print(f"{len(countries)} two-letter codes (countries): {countries}")
    print(f"{len(aggregates)} other codes (aggregates or special): {aggregates}")

    h2("6. Missing values (OBS_VALUE)")
    empty = (df["OBS_VALUE"] == "").sum()
    print(f"Empty OBS_VALUE: {empty:,} of {len(df):,} rows ({empty / len(df):.1%})")
    non_numeric = df.loc[(df["OBS_VALUE"] != "") & ~df["OBS_VALUE"].str.fullmatch(r"-?\d+(\.\d+)?"), "OBS_VALUE"]
    print(f"Non-empty but non-numeric OBS_VALUE: {len(non_numeric):,}"
          + (f" -> examples: {non_numeric.unique()[:10].tolist()}" if len(non_numeric) else ""))
    neg = df.loc[df["OBS_VALUE"].str.startswith("-"), "OBS_VALUE"]
    print(f"Negative values: {len(neg):,}")

    h2("7. Flags (OBS_FLAG) and confidentiality (CONF_STATUS)")
    print("OBS_FLAG:", counts(df["OBS_FLAG"].replace("", "<none>")))
    print("OBS_FLAG on rows with empty OBS_VALUE:",
          counts(df.loc[df["OBS_VALUE"] == "", "OBS_FLAG"].replace("", "<none>")))
    print("CONF_STATUS:", counts(df["CONF_STATUS"].replace("", "<none>")))
    flagged = df[df["OBS_FLAG"] != ""]
    if len(flagged):
        print("Flagged rows by year and flag:")
        print(pd.crosstab(flagged["TIME_PERIOD"], flagged["OBS_FLAG"]).to_string())

    h2("8. Duplicate keys (counted only, nothing removed)")
    key = dims + ["TIME_PERIOD"]
    print(f"Key: {key}")
    print(f"Fully identical rows: {df.duplicated().sum():,}")
    print(f"Rows sharing the same key: {df.duplicated(subset=key, keep=False).sum():,}")

    h2(f"11. {N_SAMPLE} random full rows (seed={SEED})")
    print(df.sample(N_SAMPLE, random_state=SEED).to_string())
    return df


def inspect_tsv(code, path):
    h1(f"{code}  |  TSV (classic bulk format, wide)  |  {path.name}")
    df = pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False, compression="gzip")

    h2("2. Schema")
    first = df.columns[0]
    print(f"Dimensions: {df.shape[0]:,} rows x {df.shape[1]} columns")
    print(f"First column (dimensions packed in one, comma-separated): {first!r}")
    year_cols = list(df.columns[1:])
    print(f"Year columns (note the trailing spaces in the raw header): {year_cols}")

    h2("6-7. Cell contents: missing symbol and flags")
    values, flags, symbols, unparsed = Counter(), Counter(), Counter(), []
    for col in year_cols:
        for cell in df[col]:
            m = TSV_CELL.match(cell)
            if not m:
                unparsed.append(cell)
                continue
            values["missing (:)" if m["value"] == ":" else "numeric"] += 1
            for ch in m["flag"]:
                flags[ch] += 1
            symbols[(m["value"] == ":", m["flag"] or "<none>")] += 1
    total = sum(values.values()) + len(unparsed)
    print(f"Cells: {total:,}  ->  {dict(values)}")
    print(f"Single flag letters found: {dict(flags)}")
    print("Combinations (is_missing, flag):", {f"{'missing' if k[0] else 'value'}|{k[1]}": v for k, v in symbols.items()})
    print(f"Cells that do not match 'number|: + optional flags': {len(unparsed):,}"
          + (f" -> examples: {sorted(set(unparsed))[:15]}" if unparsed else ""))

    h2(f"11. {N_SAMPLE} random full rows (seed={SEED})")
    print(df.sample(N_SAMPLE, random_state=SEED).to_string())
    return df, values["numeric"]


def fit_for_questions(apr, hf):
    h1("10. FIT FOR OUR QUESTIONS (coverage of the series we plan to use; nothing is changed)")
    country = lambda s: s.str.fullmatch(r"[A-Z]{2}")

    h2("hlth_cd_apr: which mortalit x unit x icd10 combinations exist?")
    print(apr.groupby(["mortalit", "unit"])["icd10"].nunique().rename("n_icd10_codes").to_string())
    tot_icd = [c for c in apr["icd10"].unique() if c.upper() in ("TOTAL", "A-R_V-Y", "ALL")]
    print(f"icd10 codes that look like a 'total of all causes': {tot_icd}")

    h2("hlth_cd_apr: years with a value, per geo (treatable, sex=T, icd10=TOTAL, for each unit: NR=number, RT=rate)")
    sub = apr[(apr["OBS_VALUE"] != "") & (apr["mortalit"].str.startswith("TRT"))]
    if tot_icd:
        sub = sub[sub["icd10"].isin(tot_icd)]
    sub = sub[sub["sex"] == "T"] if "T" in set(apr["sex"]) else sub
    for unit, g in sub.groupby("unit"):
        cov = g.groupby("geo")["TIME_PERIOD"].agg(["min", "max", "nunique"])
        print(f"\nunit={unit}: {len(cov)} geo codes")
        print(cov.to_string())

    h2("hlth_sha11_hf: years with a value, per geo (unit=PPS_HAB, icha11_hf=TOT_HF)")
    sub = hf[(hf["OBS_VALUE"] != "") & (hf["unit"] == "PPS_HAB") & (hf["icha11_hf"] == "TOT_HF")]
    if sub.empty:
        print("No rows for PPS_HAB x TOT_HF: check the unit and icha11_hf codes listed above.")
    else:
        cov = sub.groupby("geo")["TIME_PERIOD"].agg(["min", "max", "nunique"])
        print(f"{len(cov)} geo codes")
        print(cov.to_string())

    h2("Join key check: geo codes in one dataset but not in the other (all codes, before any filter)")
    a, b = set(apr["geo"]), set(hf["geo"])
    print(f"Only in hlth_cd_apr:   {sorted(a - b)}")
    print(f"Only in hlth_sha11_hf: {sorted(b - a)}")
    print(f"In both:               {len(a & b)} codes")
    ya, yb = set(apr["TIME_PERIOD"]), set(hf["TIME_PERIOD"])
    print(f"Years in both: {sorted(ya & yb)}")


def main():
    files = {
        "hlth_cd_apr": (latest("hlth_cd_apr", "sdmx.csv.gz"), latest("hlth_cd_apr", "tsv.gz"),
                        ["freq", "mortalit", "sex", "icd10", "unit", "geo"]),
        "hlth_sha11_hf": (latest("hlth_sha11_hf", "sdmx.csv.gz"), latest("hlth_sha11_hf", "tsv.gz"),
                          ["freq", "unit", "icha11_hf", "geo"]),
    }
    check_integrity([p for c, t, _ in files.values() for p in (c, t)])

    frames = {}
    for code, (csv_path, tsv_path, dims) in files.items():
        df = inspect_sdmx_csv(code, csv_path, dims)
        _, n_numeric = inspect_tsv(code, tsv_path)
        h2(f"9. Consistency TSV vs SDMX-CSV for {code}")
        n_csv = (df["OBS_VALUE"] != "").sum()
        print(f"Observations with a value: SDMX-CSV={n_csv:,}  TSV={n_numeric:,}  "
              f"-> {'SAME' if n_csv == n_numeric else 'DIFFERENT (to investigate)'}")
        frames[code] = df

    fit_for_questions(frames["hlth_cd_apr"], frames["hlth_sha11_hf"])
    print("\nDone. Nothing was written or modified.")


if __name__ == "__main__":
    main()
