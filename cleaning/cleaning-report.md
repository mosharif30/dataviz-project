---
title: "Exercise 4 · Quality assessment and cleaning of my data"
subtitle: "Avoidable mortality and health spending in the EU (Eurostat hlth_cd_apr, hlth_sha11_hf)"
date: "2026-12-11 · Version 1.0"
---

**My questions.** Q1: which EU countries have the highest treatable mortality rates, and is treatable mortality lower where health spending per person is higher?
Q2: how treatable and preventable mortality changed from 2011 to the latest year. Q3: whether the gap between men and women is the same in every country.

**My data.** Two Eurostat datasets (licence CC BY 4.0), downloaded on 2026-12-11 with `scripts/01_fetch_raw_data.py`:

- `hlth_cd_apr`, preventable and treatable mortality: 806,904 rows × 12 columns.
- `hlth_sha11_hf`, health care expenditure by financing scheme: 109,276 rows × 10 columns.

**Tool.** Python 3.13 with pandas 2.3 (code: transparent and reproducible, as Module 5 notes).
The code was written with the help of Claude Code (Claude Opus 5.5); every use is declared in `AI_USAGE_LOG.md`.

# 1. Cleaning plan (before changing anything)

The full plan, as written before the cleaning script existed, is in [`cleaning/cleaning-plan.md`](cleaning-plan.md). Summary:

**What I looked at.** I opened both raw files read-only, with every cell read as text (`scripts/02_inspect_raw.py`, output in `docs/02_raw_inspection_output.txt`), and did random checks on 5 entire rows of each.
The structure is right: one row per observation, one column per variable, no duplicate keys.
The files fit my questions: they have treatable and preventable mortality by sex, country and year, and spending per inhabitant in PPS. They overlap for 2011–2023.
But each file holds far more than I need: 98 causes and 2 units of mortality; 14 units and 16 financing schemes of spending; aggregates and non-EU countries.
I chose the SDMX-CSV format because the TSV puts value and flag in one cell (`832.25 p`).

| Problem | Task (checklist item) | Priority |
|---|---|---|
| All cells are text; `TIME_PERIOD` and `OBS_VALUE` must be numbers; genuine `0.00` values exist | Type and format (2): year → integer, value → float; zeros stay values; keep the original text in `OBS_VALUE_raw` | 1 |
| Decimal sign, units and date format not checked | Measuring conventions (3): check only | 1 |
| Missing values written two ways: `: m` (an empty row with flag `m`) and a bare `:` (no row at all in SDMX-CSV) | NULL values (4): log and drop the empty rows; count the bare `:` in the TSV | 2 |
| Many series, aggregates and non-EU countries that my questions do not use | Scope, fit for the question (M5.07): EU27, 2011–2023, `RT` + `icd10 TOTAL` (mortality), `PPS_HAB` + `TOT_HF` (spending); list the gaps | 3 |
| Value and flag in one cell (TSV only) | Multiple values (5): check only | 3 |
| `geo` is only a code (`EL` = Greece) | Spelling and wording (6): add `country_name`; keep `OBS_FLAG` | 4 |
| `TOTAL` means two things; fractional counts of deaths (16.5) | Disambiguation (7): state the meanings, check the sums (no change) | 4 |
| Possible duplicates | Duplicates (8): check that each pair is identical, then remove | Last |

# 2. Cleaning log

All steps are in [`scripts/03_clean_data.py`](../scripts/03_clean_data.py). The full output is in [`cleaning/03_clean_data_output.txt`](03_clean_data_output.txt).
That output has the counts and **10 random rows before and after every step**, for both datasets.
v1 (the raw file) is untouched. A copy is saved before every irreversible step: v2 before rows are dropped, v3 before the scope filter, v4 before deduplication.
Every version has a column `raw_line`: the line of the row in the v1 file.

| Step | What changed | Rows or cells affected | File version |
|---|---|---|---|
| 0 | **Structure (1)**, check only: one row per observation, key unique; 4 columns hold one single value (`DATAFLOW`, `LAST UPDATE`, `freq`, `CONF_STATUS`), kept | none | v1 |
| 1 | **Type and format (2):** `TIME_PERIOD` text → integer; `OBS_VALUE` text → float, with the empty cells as NaN; original text kept in `OBS_VALUE_raw`. Genuine zeros checked: same number before and after. **Conventions (3)**, check only: 0 decimal commas; units as expected; `LAST UPDATE` is `dd/mm/yy` (`17/03/26` proves day-first) | Mortality: 806,904 years + 560,936 values (245,968 empty → NaN); zeros 137,792 = 137,792. Spending: 109,276 + 109,276; zeros 22,905 = 22,905 | v1 → v2 |
| 2 | **NULL values (4):** rows with an empty `OBS_VALUE` removed, all of them flagged `m` (`: m` in the TSV). Bare `:` cells have no row in SDMX-CSV, so there is nothing to remove: they are counted from the v1 TSV | Mortality: 245,968 rows out (806,904 → 560,936); 64,278 bare `:` absent. Spending: 0 rows out; 140,386 bare `:` absent | v2 → v3 |
| 3 | **Scope (M5.07)**, filters applied in this order. Mortality: `geo` EU27 (−132,878: CH, EU27_2020, EU28, GE, IS, LI, MD, NO, RS, TR, UK); years 2011–2023 (−0); `unit` RT (−214,029, NR); `icd10` TOTAL (−210,870, 97 causes); `sex` F/M/T and `mortalit` TRT/PRVT/TOTAL (−0). Spending: `geo` EU27 (−19,054: 10 countries, 7 aggregates); years 2011–2023 (−28,578: 1992–2010, 2024, 2025); `unit` PPS_HAB (−57,240, 13 units); `icha11_hf` TOT_HF (−4,067, 15 schemes). **Multiple values (5)**, check only: no cell holds more than one value | Mortality: 560,936 → 3,159 rows. Spending: 109,276 → 337 rows. Gaps: mortality 0 of 3,159 combinations; spending 14 of 351 country-years (see section 3) | v3 → v4 |
| 4 | **Spelling and wording (6):** column `country_name` added from a fixed list of the 27 EU members (all codes matched). `OBS_FLAG` kept: no flagged row removed. **Disambiguation (7)**, check only: `mortalit = TOTAL` is preventable + treatable (RT: largest difference 0.01, rounding); `icd10 = TOTAL` is all causes of the list; fractional death counts explained in section 4 | Mortality: 3,159 cells added, 0 flags. Spending: 337 cells added; flags kept: `p` 8, `b` 3 | v4 (column added) |
| 5 | **Duplicates (8), last:** keys checked (`geo`, `TIME_PERIOD`, `sex`, `mortalit` / `geo`, `TIME_PERIOD`); no row shares a key; no row identical to another | 0 rows out (3,159 → 3,159; 337 → 337) | v4 → final |
| 6 | **Verification:** final files re-read (same row count and sum of values); 3 random final rows per dataset followed back to their exact line in the v1 file (in the output file) | none | final |

# 3. Before and after

**Files in my repository.**

- Originals (v1): `data/raw/hlth_cd_apr_2026-12-11.sdmx.csv.gz`, `data/raw/hlth_sha11_hf_2026-12-11.sdmx.csv.gz`. The SHA-256 of each is in `data/raw/MANIFEST.json`.
- Versions in `data/clean/`:
  - `<dataset>_v2_typed.csv.gz`
  - `<dataset>_v3_no_missing.csv.gz`
  - `<dataset>_v4_scoped.csv`
  - final `<dataset>_clean.csv`
- Plan, log, script output and summary: `cleaning/`. Charts: `charts/`.

| | Mortality before (v1) | Mortality after (final) | Spending before (v1) | Spending after (final) |
|---|---|---|---|---|
| Rows | 806,904 | 3,159 | 109,276 | 337 |
| geo codes | 38 (27 EU, 9 other, 2 aggregates) | 27 EU | 44 (27 EU, 10 other, 7 aggregates) | 27 EU |
| Years | 2011–2023 | 2011–2023 | 1992–2025 | 2011–2023 |
| Series | 3 types × 3 sexes × 98 causes × 2 units | 3 types × 3 sexes, rate, all causes | 14 units × 16 schemes | PPS per inhabitant, all schemes |
| Empty values (`: m`) | 245,968 | 0 | 0 | 0 |
| Flags | `m` 245,968 · `u` 732 | none | `p` 4,094 · `b` 1,504 · `d` 1,194 | `p` 8 · `b` 3 |
| Genuine zeros | 137,792 | 0 (none in the series kept) | 22,905 | 0 (none in the series kept) |
| Combinations with no value | — | 0 of 3,159 | — | 14 of 351 |
| Range of values | — | 44.84–1,000.63 deaths per 100,000 | — | 633.04–5,414.36 PPS per inhabitant |

**What changed in the charts.** [`charts/ex04_before_after_mortality.png`](../charts/ex04_before_after_mortality.png) and [`charts/ex04_before_after_spending.png`](../charts/ex04_before_after_spending.png) show three things: the rows in each version (A), the geo codes before and after (B), and the coverage of the final files, country × year (C).
Mortality is complete: all 27 countries have all 13 years.
Spending has **14 country-years with no value**, all at the start of the period:

| Country | Years with no value |
|---|---|
| Croatia, Latvia, Poland | 2011–2012 |
| Italy, Slovakia | 2011 |
| Malta, Slovenia | 2011–2013 |

A chart or a correlation that uses spending in 2011–2013 has fewer than 27 countries. I will mark these years as "no data" and not fill them (M5.08).
**Decision:** Q1 uses **2023 alone**: in 2023 all 27 countries have both a mortality rate and a spending value.

![Mortality: before and after](../charts/ex04_before_after_mortality.png)

![Spending: before and after](../charts/ex04_before_after_spending.png)

# 4. Limits of my data

- **Reporting lag.** The latest mortality year is 2023 (Eurostat update of 17/03/2026). Spending goes to 2024–2025, but I cut it at 2023, the latest common year.
  So "the latest year" in Q1 and Q2 is 2023, about 3 years before this report. Spending for 2025 was almost all provisional (`p`).
- **COVID-19 (2020–2022).** The cause list of `hlth_cd_apr` includes COVID-19 (`U_COV19`), counted in **preventable** mortality from 2020. It is not counted in treatable mortality.
  In the EU27 total (raw file, `RT`, sex `T`), COVID-19 adds 26.38 deaths per 100,000 to preventable mortality in 2020, 48.11 in 2021, 16.58 in 2022 and 4 in 2023.
  In counts, the 98 causes add up exactly to the all-causes total: 861,702 preventable deaths in the EU27 in 2021, of which 207,209 were COVID-19.
  Preventable mortality was 154.00 in 2019 and 200.83 in 2021. So part of the rise in Q2 comes from a new cause, not from a change in the other causes.
  Health spending also changed in 2020–2021 (e.g. a break `b` for NL in 2021). Trends over 2020–2022 must be read with this in mind.
  **Decision:** Q2 shows 2020–2023 **with and without COVID-19**. The series without COVID-19 will be preventable (and total) mortality minus the `U_COV19` rows.
  `U_COV19` is not in the final files (it was outside the scope), so this will be a new, logged step from v3.
- **Flags in the final files.**
  - Mortality: none.
  - Spending, provisional (`p`): FI 2021–2023, MT 2020, 2021 and 2023, PL 2020–2021.
  - Spending, break in series (`b`): FI 2015, LU 2012, NL 2021.
  - The `d` (definition differs) and `u` (low reliability) flags of the raw files are all in series I did not keep.
  - The flagged values are kept, with their flag. Provisional values may still be revised.
- **Three kinds of "no value".**
  - A genuine `0` is a value. It is kept in v2 and v3; no zero is left in the series I kept.
  - `: m` is a missing value: an empty row in SDMX-CSV, removed in step 2.
  - A bare `:` means no value was published and no flag given. It has no row in SDMX-CSV. It is not always a discontinued series: EU28 after 2017 and UK after 2018 ended, but Italy's spending before 2012 had not started.
- **Fractional numbers of deaths.** In `NR` (number of deaths), 11,620 of 280,468 values are fractional.
  They occur only in preventable and treatable mortality, for 8 causes (e.g. `I20-I25` ischaemic heart diseases, `I60-I69` cerebrovascular diseases, `E10-E14` diabetes) and for their all-causes `TOTAL`.
  In all 5,810 cases, preventable + treatable equals `mortalit = TOTAL`.
  Example: SI 2019, `I70_I739`, both sexes: 16.5 preventable + 16.5 treatable = 33 avoidable deaths. Some causes are therefore split between the two types, 50/50 in this example.
  So a country's preventable and treatable rates share part of the same deaths' causes. My final files use rates (`RT`), not counts.
- **Rates and money units.**
  - I have to confirm in the metadata that `RT` is an age-standardised death rate per 100,000 inhabitants, and for which ages. Avoidable mortality usually covers deaths under 75.
  - PPS per inhabitant is in current prices: it removes price-level differences between countries, but not inflation over time. So a rise from 2011 to 2023 is not all "more care".
- **Scope I chose.**
  - Only the 27 EU members. Aggregates are out, so there is no EU average in the final files. If I need one as a reference line, I will take `EU27_2020` from v3, and say so.
  - Only all causes together, so no cause-level detail.
  - No age groups.
  - Country-level data cannot say anything about individuals, and a link between spending and mortality is not a cause (Q1).
- **To verify in Exercise 5 (metadata of the source):**
  1. The exact definition of `RT` (standard population, age limit).
  2. The list of preventable and treatable causes, which causes are split, and how.
  3. From which year COVID-19 is in the list.
  4. The meaning of the breaks (`b`) for FI, LU and NL in the spending series.
  5. The SHA 2011 method changes for HR, LV, MT, PL, SI, SK, which have no data for 2011–2013.
  6. The revision policy for provisional values.

*Prepared with AI assistance (Claude Code), declared in `AI_USAGE_LOG.md`. The numbers are copied from `cleaning/03_clean_data_output.txt` and `cleaning/03_clean_summary.json`. What I checked myself is recorded in `AI_USAGE_LOG.md`.*
