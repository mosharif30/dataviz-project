"""
01_fetch_raw_data.py
Download the untouched raw Eurostat datasets into data/raw/.

Datasets (Eurostat, licence CC BY 4.0):
  - hlth_cd_apr    Preventable and treatable mortality (by sex, country, year)
  - hlth_sha11_hf  Health care expenditure by financing scheme

Source: Eurostat SDMX 2.1 dissemination API (bulk download of a full dataset)
  https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{CODE}?format=...&compressed=true

Two formats are saved for each dataset, byte-for-byte as served (gzip):
  - TSV       the classic Eurostat bulk format: wide, one column per year,
              value and flag in the same cell (e.g. "123.4 p"), ":" for missing.
  - SDMX-CSV  long format: one row per observation, with separate
              TIME_PERIOD, OBS_VALUE and OBS_FLAG columns.

The script never modifies, decompresses or overwrites files in data/raw/.
If a file for today already exists, it stops for that file instead of overwriting.
Each run appends one record per file to data/raw/MANIFEST.json
(URL, download time in UTC, size, SHA-256, HTTP Last-Modified).

Run from the repository root:
    python scripts/01_fetch_raw_data.py
"""

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

import requests

BASE_URL = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{code}"
DATASETS = ["hlth_cd_apr", "hlth_sha11_hf"]
FORMATS = {
    # format parameter -> file extension
    "TSV": "tsv.gz",
    "SDMX-CSV": "sdmx.csv.gz",
}

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
MANIFEST = RAW_DIR / "MANIFEST.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else []
    errors = 0

    for code in DATASETS:
        for fmt, ext in FORMATS.items():
            url = BASE_URL.format(code=code)
            params = {"format": fmt, "compressed": "true"}
            out = RAW_DIR / f"{code}_{today}.{ext}"

            if out.exists():
                print(f"SKIP  {out.name} already exists: raw files are never overwritten.")
                continue

            print(f"GET   {code} ({fmt}) ...", flush=True)
            r = requests.get(url, params=params, timeout=300, stream=True)
            if r.status_code != 200:
                print(f"ERROR {code} ({fmt}): HTTP {r.status_code} {r.text[:300]}")
                errors += 1
                continue

            tmp = out.with_suffix(out.suffix + ".part")
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(chunk_size=1 << 20):
                    f.write(chunk)
            tmp.rename(out)

            record = {
                "dataset": code,
                "format": fmt,
                "file": f"data/raw/{out.name}",
                "url": r.url,
                "downloaded_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "bytes": out.stat().st_size,
                "sha256": sha256(out),
                "http_last_modified": r.headers.get("Last-Modified"),
                "http_content_type": r.headers.get("Content-Type"),
                "licence": "CC BY 4.0 (Eurostat copyright notice)",
            }
            manifest.append(record)
            print(f"OK    {out.name}  {record['bytes']:,} bytes  sha256={record['sha256'][:16]}...")

    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Manifest: {MANIFEST.relative_to(REPO_ROOT)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
