# dataviz-project
Data Visualization project work and mandatory exercises

**Topic:** avoidable mortality in the EU. Treatable and preventable mortality, and how they relate to health spending per person.
**Data:** Eurostat `hlth_cd_apr` and `hlth_sha11_hf` (CC BY 4.0).

## Exercises

| # | Exercise | Proof | Working files |
|---|---|---|---|
| 1 | Your Learning Agreement: personal statement on the use of AI | [`exercises/Exercise 1 - Personal Statement on the Use of AI.pdf`](<exercises/Exercise 1 - Personal Statement on the Use of AI.pdf>) | — |
| 4 | Quality assessment and cleaning of your data | [`exercises/ex04-cleaning-report.pdf`](exercises/ex04-cleaning-report.pdf) | [`cleaning/`](cleaning/) (plan, report source, log output), [`charts/`](charts/) (`ex04_*`), [`data/clean/`](data/clean/) |

## Repository structure

| Folder / file | What it holds |
|---|---|
| `data/raw/` | Raw Eurostat files, untouched, with `MANIFEST.json` (URL, download time, SHA-256) |
| `data/clean/` | Cleaned versions: `v2`, `v3`, `v4` (saved before each irreversible step) and final `*_clean.csv` |
| `scripts/` | Every step, in order: `01` download · `02` read-only inspection · `03` cleaning · `04` Exercise 4 charts · `05` report PDF |
| `cleaning/` | Exercise 4: cleaning plan, cleaning report (Markdown source + PDF), full output of the cleaning script |
| `charts/` | Charts (PNG) |
| `docs/` | Notes and the output of the raw inspection |
| `exercises/` | Proofs of the course exercises (PDF) |
| `ai-conversations/` | Exports of my conversations with AI tools, one file per conversation |
| `AI_USAGE_LOG.md` | Log of every use of generative AI (source of Appendix A of the project work) |

## Reproduce

From the repository root, with Python 3 (pandas, requests, matplotlib), pandoc and Google Chrome:

```bash
python scripts/01_fetch_raw_data.py      # downloads new raw files dated today (never overwrites)
python scripts/02_inspect_raw.py | tee docs/02_raw_inspection_output.txt
python scripts/03_clean_data.py  | tee cleaning/03_clean_data_output.txt
python scripts/04_ex04_before_after_charts.py
bash   scripts/05_build_report_pdf.sh
```

Scripts `02`–`04` use the latest raw files in `data/raw/`. To get exactly the numbers of the report, use the files of 2026-12-11.
