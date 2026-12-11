# Exercise 4 · Cleaning plan (written before changing anything)

- **Written:** 2026-12-11, after the read-only inspection (`docs/02_raw_inspection_output.txt`) and **before** `scripts/03_clean_data.py` was written or run.
- **Criteria:** decided by me (the student) in the chat of session 1 ([transcript](../ai-conversations/2026-12-11_session-01_kickoff.md)).
  Claude (Claude Code, Opus 5.5) wrote them up and proposed five additions:
  - the column `OBS_VALUE_raw`;
  - the column `raw_line`;
  - listing the gaps after the scope filter, without filling them;
  - the wording on bare `:`;
  - the check-only disambiguation checks of task 7.

  I approved the first four on 2026-12-11. For the fifth, I reviewed its results (no data is changed by it).
- **My question:** Q1: which EU countries have the highest treatable mortality rates, and is treatable mortality lower where health spending per person is higher?
  Q2: how treatable and preventable mortality changed from 2011 to the latest year. Q3: whether the gap between men and women is the same in every country.

## What I looked at

The two raw files (v1) were opened read-only. Every cell was read as text, and I did random checks on 5 entire rows of each file.

| Dataset (v1, untouched) | Rows × columns | Years | geo codes | Empty values | Flags |
|---|---|---|---|---|---|
| `data/raw/hlth_cd_apr_2026-12-11.sdmx.csv.gz` | 806,904 × 12 | 2011–2023 | 38 (36 countries + EU27_2020, EU28) | 245,968 rows, all flagged `m` | `m` 245,968 · `u` 732 |
| `data/raw/hlth_sha11_hf_2026-12-11.sdmx.csv.gz` | 109,276 × 10 | 1992–2025 | 44 (37 countries + 7 aggregates) | 0 (gaps are absent rows) | `p` 4,094 · `b` 1,504 · `d` 1,194 |

**Structure.** One row per observation, one column per variable. The key columns have no duplicates.
**Fit for the question.** Both files have what the questions need: treatable and preventable mortality by sex, country and year; and total health spending per inhabitant in PPS.
They overlap for 2011–2023. Each file holds many series we do not need: 98 causes of death, 2 units, 14 spending units and 16 financing schemes.
**Format chosen.** SDMX-CSV, not TSV: the TSV puts the value and its flag in the same cell (e.g. `832.25 p`), and that breaks checklist item 5.

## Problems, tasks and priorities

| # | Problem | Task (checklist item) | Priority |
|---|---|---|---|
| 1 | All cells are text. `TIME_PERIOD` and `OBS_VALUE` must be numbers. Genuine `0.00` values exist (e.g. NO `HF31`, SI `HF32` 2025). | **Type and format (2):** `TIME_PERIOD` → integer, `OBS_VALUE` → float. Zeros stay values, never missing. Check that the number of zeros is the same before and after. Keep the original text in a column `OBS_VALUE_raw` next to the number (Module 5, M5.06: keep each column before you transform it). | 1 |
| 2 | Conventions not yet checked: decimal sign, units, the date format of `LAST UPDATE`. | **Measuring conventions (3):** check that every decimal is a point, that the units are those chosen (`RT` and `PPS_HAB`), and that `LAST UPDATE` is day-first (`dd/mm/yy`). Check only, no change. | 1 |
| 3 | Missing values are written in two ways. In SDMX-CSV a missing value flagged `m` is an empty `OBS_VALUE` (TSV `: m`). A bare `:` in the TSV has **no row at all** in SDMX-CSV. | **NULL values (4):** log, then drop the rows with an empty `OBS_VALUE`, counted by flag. Count the bare `:` cells in the v1 TSV for comparison. A bare `:` means "no value published, no flag". It covers series that ended (EU28 after 2017, UK after 2018), series not yet started (e.g. IT spending before 2012), and other gaps, so it is not always a discontinued series. | 2 |
| 4 | Each file holds many series we do not use, and also aggregates and non-EU countries. | **Scope (fit for the question, M5.07):** `geo` = the 27 EU member states only. Remove aggregates (`EU27_2020`, `EU28`, `EA19`, `EA20`, `EA21`, `EU15`, `EU27_2007`) and non-EU countries (`CH`, `IS`, `LI`, `NO`, `UK`, `TR`, `RS`, `BA`, `ME`, `GE`, `MD`). Years 2011–2023. Mortality: `unit = RT`, `icd10 = TOTAL`, `sex` F/M/T, `mortalit` TRT/PRVT/TOTAL kept apart. Spending: `unit = PPS_HAB`, `icha11_hf = TOT_HF`. After the filter, list every country × year (× sex × type) with no value: these are gaps to mark on the charts, not to fill. | 3 |
| 5 | Value and flag in the same cell (TSV only). | **Multiple values in one cell (5):** check that no SDMX-CSV cell holds more than one value. Check only. | 3 |
| 6 | `geo` is a code only (e.g. `EL` = Greece, not `GR`). | **Spelling and wording (6):** add a column `country_name` from a fixed list of the 27 EU members in Eurostat's names. Every code must find a name. Keep `OBS_FLAG` (`p`, `b`, `u`, `d`) as a column: no flagged row is dropped. | 4 |
| 7 | `TOTAL` means two different things: in `mortalit` it is "preventable + treatable"; in `icd10` it is "all causes of the list". Some counts of deaths are fractional (SI, PRVT, `I70_I739`, 2019: 16.5). | **Disambiguation (7):** state the meaning of each `TOTAL`. Check, without changing data, that `mortalit = TOTAL` equals PRVT + TRT, and that the 16.5 is half of a cause shared between PRVT and TRT. | 4 |
| 8 | Possible duplicate rows. | **Duplicates (8), last:** check the keys (`geo`, `TIME_PERIOD`, `sex`, `mortalit` for mortality; `geo`, `TIME_PERIOD` for spending). Check that each pair is really the same thing (identical in every column). Remove only true duplicates, as the last step. | Last |

## Files and versions

- **v1:** the raw files in `data/raw/`. Never modified.
- **v2:** typed (after task 1). Saved because the next step drops rows.
- **v3:** missing values removed (after task 3). Saved because the next step filters rows.
- **v4:** scoped and standardized (after tasks 4–7). Saved because the next step removes duplicates.
- **final:** after task 8.
- Every version has a column `raw_line`: the line number of the row in the v1 file (line 1 is the header). It lets anyone follow a number back to the raw data.
  v2 and v3 are saved gzip-compressed (`.csv.gz`) because of their size.
- All steps are in `scripts/03_clean_data.py`. Its full output is in `cleaning/03_clean_data_output.txt`. It prints the counts, and 10 random rows before and after each step.
