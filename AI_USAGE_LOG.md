# AI Usage Log

Master log of every use of generative AI in this project, kept as the course Learning Agreement requires.
It is the source for **Appendix A · Generative AI Usage** of the project work.

- Full conversations: [`ai-conversations/`](ai-conversations/), exported as one file per conversation, as stated in my Exercise 1 (Personal Statement on the Use of AI, section 3).
- How transcripts are made: [`scripts/export_transcript.py`](scripts/export_transcript.py) converts the Claude Code session file to Markdown.
  It keeps every message, command, file written and tool output (outputs cut at 4,000 characters).
  It leaves out software-injected context (`<system-reminder>` blocks, which include my e-mail address).
  The raw session files (`*.jsonl`) stay on my computer and are excluded in `.gitignore`.
- Levels used below (Encouraged / Allowed / Restricted) are those of the Learning Agreement for each phase.

**Rule for the "Verified by me" column:** only I (the student) tick these boxes, after checking myself. The AI never marks anything as verified.

---

## Summary table (draft rows for Appendix A)

| # | Phase and date | Tool, model, purpose | Prompt and iterations | Verification, outcome and reason | Conversation |
|---|---|---|---|---|---|
| 1 | Find + Clean (look and plan only) · 2026-12-11 | Claude Code (CLI), Claude Opus 5.5 (`claude-opus-5-5`). Set up the repository folders; write and run a script to download the raw Eurostat files; write and run a read-only inspection script. Level: **Allowed** (AI writes code; I must be able to explain every step). No data was cleaned or changed. | One kickoff prompt with the project plan and course rules (in the transcript). Claude made 2 small display fixes to the inspection script during the session. | *To be filled in by me after checking (see session 1 below).* | [Session 1](ai-conversations/2026-12-11_session-01_kickoff.md) |
| 2 | Clean (Exercise 4) · 2026-12-11 | Claude Code (CLI), Claude Opus 5.5 (`claude-opus-5-5`). Write the cleaning plan from my criteria; write and run the cleaning script, the before/after charts and the cleaning report. Level: **Allowed** (AI suggests steps and writes code; I check the result on the data, before and after; every step is repeatable from the repository). The AI did not change any data by hand: every change is in `scripts/03_clean_data.py`. | My criteria for the plan were given in one prompt (in the transcript). Claude added 5 points to the plan, marked «added by Claude, for my review» until I approved them, and made 2 rounds of fixes to the charts. | I reviewed the summary counts, the 10-row before/after samples and the findings. I approved the plan additions. **Accepted**; decisions: Q1 uses 2023 alone, Q2 shows 2020–2023 with and without COVID-19. Some checks are still open (see Exercise 4 below). | [Session 1](ai-conversations/2026-12-11_session-01_kickoff.md) |

---

## Session 1 · 2026-12-11, about 17:34–17:45 (CET) · Kickoff, setup and raw inspection

**Tool:** Claude Code (CLI) · **Model:** Claude Opus 5.5 (`claude-opus-5-5`)
**Phase:** Find (download) and Clean, step "Look and plan" (inspection only)
**Level in the Learning Agreement:** Allowed (AI writes code; results checked by me; transformations repeatable from the repository)

### What I asked
Set up the project structure, download the two raw Eurostat datasets (`hlth_cd_apr`, `hlth_sha11_hf`) with a reproducible script,
inspect them read-only (schema, dimensions, years, geo codes, missing symbols, flags, 5 random rows), and start this log and the transcript.
Explicit constraints: never touch `data/raw/`, no cleaning, no silent changes to data.

### What the AI did
1. Checked the working folder: it held course materials, not the repository. Checked that `github.com/mosharif30/dataviz-project` exists, and
   cloned it into `Visual/dataviz-project/` (it held `README.md` and the Exercise 1 PDF; 2 commits; clean working tree).
2. Read the course rules (`00-rules/rules.txt`, `01-project/rules.txt`), the Exercise 1 statement and the Exercise 4 instructions, to align the workflow.
3. Created the folders `data/raw/`, `data/clean/`, `scripts/`, `cleaning/`, `charts/`, `docs/`, `ai-log/transcripts/` (empty ones hold a `.gitkeep`). `ai-log/transcripts/` was replaced by `ai-conversations/` in task 1b.
4. Wrote and ran `scripts/01_fetch_raw_data.py`: downloads both datasets from the Eurostat SDMX 2.1 API in two formats (TSV and SDMX-CSV, gzip, byte-for-byte as served)
   and records URL, time, size and SHA-256 in `data/raw/MANIFEST.json`. It refuses to overwrite an existing raw file.
5. Wrote and ran `scripts/02_inspect_raw.py` (read-only: all cells read as text, no file written by the script); its output is saved in `docs/02_raw_inspection_output.txt`.
   After the first run, Claude changed only how the output is printed (one heading, and plain integers in the flag counts), then re-ran it.
6. Wrote a transcript exporter (now `scripts/export_transcript.py`) and exported this session's transcript.

### Files created or modified
| File | Status |
|---|---|
| `scripts/01_fetch_raw_data.py` | created |
| `scripts/02_inspect_raw.py` | created |
| `data/raw/hlth_cd_apr_2026-12-11.tsv.gz`, `…sdmx.csv.gz` | downloaded (untouched) |
| `data/raw/hlth_sha11_hf_2026-12-11.tsv.gz`, `…sdmx.csv.gz` | downloaded (untouched) |
| `data/raw/MANIFEST.json` | created (download record) |
| `docs/02_raw_inspection_output.txt` | created (output of the inspection script) |
| `scripts/export_transcript.py` | created (first saved as `ai-log/export_transcript.py`, moved in task 1b) |
| `ai-conversations/2026-12-11_session-01_kickoff.md` | created (first saved in `ai-log/transcripts/`, moved in task 1b) |
| `.gitignore` | created |
| `AI_USAGE_LOG.md` | created |
| `data/clean/.gitkeep`, `cleaning/.gitkeep`, `charts/.gitkeep`, `docs/.gitkeep` | created (empty placeholders) |
| Existing files (`README.md`, Exercise 1 PDF) | not modified |

### What I verified (to be filled in by me)
- [x] I reviewed the SHA-256 checksums and the 5 random sample rows of each dataset in `docs/02_raw_inspection_output.txt`; everything matches the untouched raw files. *(2026-12-11. My statement in the chat; Claude ticked this box at my request.)*
- [ ] I read `scripts/01_fetch_raw_data.py` and can explain each step.
- [ ] I read `scripts/02_inspect_raw.py` and can explain each step.
- [ ] I re-ran both scripts myself and got the same output (the SHA-256 check in section 1 of the output says `OK`).
- [ ] I checked the 5 random rows of each file against the Eurostat Data Browser.
- [ ] I opened the transcript and checked it matches the session.
- Outcome (accepted / modified / rejected) and reason: **Accepted**: the raw files and the inspection output match (see the ticked box above). Raw baseline committed to `main` as a checkpoint before any cleaning.

### Task 1b (same session) · Align the conversation folder with Exercise 1; show the inspection output

**What I asked:** check the folder rule in my Exercise 1 PDF, rename `ai-log/transcripts/` to `ai-conversations/`, update this log and `.gitignore`,
and show me `docs/02_raw_inspection_output.txt` (especially the 5 random rows of each file) so I can check them myself.

**What the AI did:** re-read section 3 of the Exercise 1 PDF («As exports saved in my repository … the folder ai-conversations, saved as one file for each conversation»);
moved the transcript to `ai-conversations/`; moved the exporter to `scripts/export_transcript.py` and updated its paths; removed the now-empty `ai-log/`;
added `*.jsonl` to `.gitignore` (raw session files stay local); updated this log; re-exported the transcript; printed the inspection output in the chat.
No data file was opened for writing.

**Files:** `ai-conversations/2026-12-11_session-01_kickoff.md` (moved, re-exported), `scripts/export_transcript.py` (moved, paths updated), `.gitignore` (modified), `AI_USAGE_LOG.md` (modified).

**What I verified:**
- [x] I reviewed the inspection output and the 5 random rows of each file shown in the chat; they match the untouched raw files. *(2026-12-11. My statement in the chat; Claude ticked this box at my request.)*
- [ ] I checked that `ai-conversations/` holds the transcript and that `.gitignore` excludes only `*.jsonl` (plus Python caches).
- Outcome: **Accepted**.

### Open points from this session
- ~~Exercise 1 names the folder `ai-conversations`, but this session first used `ai-log/transcripts/`.~~ Resolved in task 1b.

---

## Session 1, continued · 2026-12-11, about 17:46–18:00 (CET) · Exercise 4: quality assessment and cleaning

**Tool:** Claude Code (CLI) · **Model:** Claude Opus 5.5 (`claude-opus-5-5`)
**Phase:** Clean · **Level in the Learning Agreement:** Allowed (AI suggests cleaning steps and writes code; I check the result on the data, before and after; the transformations are repeatable from my repository).
No data was cleaned, recoded or reclassified directly by the AI: every change is made by `scripts/03_clean_data.py`, which I can re-run.
No dataset was uploaded to an external AI service: the data stayed on my computer, and Claude read it through the scripts.

### What I asked
1. Tick my verification of session 1, re-export the transcript, and commit and push the raw baseline. Done: commit `7aed103` on `main`.
   To push, Claude changed the remote of my local copy from HTTPS to SSH (`git@github.com:mosharif30/dataviz-project.git`).
2. Do Exercise 4 with my cleaning criteria:
   - types (zeros kept);
   - missing values (`: m` vs bare `:`);
   - scope: EU27, 2011–2023, `RT` + `icd10 TOTAL`, `PPS_HAB` + `TOT_HF`;
   - `country_name`, with the flags kept;
   - duplicates last;
   - versions v2, v3, v4 and final, with 10 random rows before and after each step;
   - before/after charts, a cleaning report (MD + PDF) and this log entry.

   Stop before committing.

### What the AI did
1. **Session 1 boxes.** Claude ticked only the boxes that match what I said I checked: the checksums and the 5 sample rows. It added a box with my own words. The boxes for checks I had not described stay unticked.
2. **Instructions read.** Claude read the Module 5 slides (8-item checklist; keep each column before transforming it; duplicates last; missing data) and the example report of Exercise 4, to follow their structure.
3. **Cleaning plan.** Claude wrote `cleaning/cleaning-plan.md` **before** writing or running the cleaning script. It added 5 points, marked «added by Claude, for my review».
   (In the chat Claude first said 4; the fifth is listed last.)
   - keep `OBS_VALUE_raw` next to the number;
   - a bare `:` is not always a discontinued series;
   - list the gaps after the scope filter, and do not fill them;
   - keep a `raw_line` column in every version, for traceability;
   - check-only disambiguation checks: `mortalit` TOTAL = PRVT + TRT, and the fractional death counts.
4. **Cleaning script.** Claude wrote and ran `scripts/03_clean_data.py`; the output is in `cleaning/03_clean_data_output.txt`.
5. **Charts.** Claude wrote and ran `scripts/04_ex04_before_after_charts.py`, which draws the two PNG charts.
   After looking at them, Claude made 2 rounds of fixes:
   - removed a broken placeholder function;
   - added a note for the bars too small to see;
   - made the coverage cells lighter;
   - marked the `p`/`b` flags in their cells.
6. **Two read-only checks on the raw file, done while writing the limits** (no data changed):
   - COVID-19 (`U_COV19`) is counted in preventable mortality from 2020: EU27 2021, 207,209 of 861,702 preventable deaths.
   - The fractional death counts are causes split between preventable and treatable.
7. **Report.** Claude wrote `cleaning/cleaning-report.md` and built `cleaning/cleaning-report.pdf` with `scripts/05_build_report_pdf.sh` (pandoc + Chrome).

### Files created or modified
| File | Status |
|---|---|
| `AI_USAGE_LOG.md` | modified (session 1 boxes, this entry) |
| `ai-conversations/2026-12-11_session-01_kickoff.md` | re-exported |
| `cleaning/cleaning-plan.md` | created (before cleaning) |
| `scripts/03_clean_data.py` | created |
| `scripts/04_ex04_before_after_charts.py` | created |
| `scripts/05_build_report_pdf.sh`, `cleaning/report.css` | created |
| `data/clean/hlth_cd_apr_v2_typed.csv.gz`, `…_v3_no_missing.csv.gz`, `…_v4_scoped.csv`, `…_clean.csv` | created by the script |
| `data/clean/hlth_sha11_hf_v2_typed.csv.gz`, `…_v3_no_missing.csv.gz`, `…_v4_scoped.csv`, `…_clean.csv` | created by the script |
| `cleaning/03_clean_data_output.txt`, `cleaning/03_clean_summary.json` | created by the script |
| `charts/ex04_before_after_mortality.png`, `charts/ex04_before_after_spending.png` | created by the script |
| `cleaning/cleaning-report.md`, `cleaning/cleaning-report.pdf` | created |
| `data/raw/*` | **not modified** (SHA-256 still matches `MANIFEST.json`) |

### What I verified (to be filled in by me)
- [x] I reviewed the summary counts, the 10-row before/after samples and the findings shown in the chat; they are clear, accurate and traceable to the raw files. *(2026-12-11. My statement in the chat; Claude ticked this box at my request.)*
- [x] I approve the four additions to the cleaning plan: `OBS_VALUE_raw`, `raw_line`, the gaps listed and not filled, and the wording on bare `:`. *(2026-12-11. My statement in the chat; Claude ticked this box at my request.)*
- [ ] I approve the fifth addition: the check-only disambiguation checks of task 7. I reviewed their results (first ticked box), but I have not yet said that I approve the step itself.
- [ ] I read `scripts/03_clean_data.py` and can explain each step.
- [ ] I re-ran `python scripts/03_clean_data.py` myself and got the same counts.
- [ ] I checked the 10 random rows before and after each step in `cleaning/03_clean_data_output.txt` (both datasets, steps 1–4). How many rows I checked against the raw file: …
- [ ] I checked the 3 rows per dataset that the script follows back to their line in the v1 file.
- [ ] I opened both charts in `charts/` and they match the counts in the output.
- [ ] I read the **finalized** `cleaning/cleaning-report.md` / `exercises/ex04-cleaning-report.pdf` (version 1.0) and every sentence describes what was really done; I checked its numbers against the output file.
- [x] I reviewed the two read-only findings of point 6 (COVID-19 in preventable mortality; split causes). *(2026-12-11. Included in my statement above.)*
- Outcome (accepted / modified / rejected) and reason: **Accepted**. The cleaning is clear and traceable to the raw files; the plan additions are approved. The boxes still open above are checks I have not done myself yet.

### Decisions (2026-12-11, mine)
- **Q1** uses **2023 alone**: all 27 countries have both values in 2023.
- **Q2** shows 2020–2023 **with and without COVID-19**. The series without COVID-19 needs one more logged step from v3 (subtract `U_COV19`), still to be done.
- **Exercise 5:** verify the metadata items listed at the end of the cleaning report.

### Task 4b (same session) · Organize the exercises, finalize the plan and the report, commit

**What I asked:**
- create `exercises/`, move the Exercise 1 PDF into it, and put a copy of the Exercise 4 report PDF there;
- add an index of the exercises to `README.md`;
- remove the review tags from the plan, record my decisions, and rebuild the PDFs;
- tick the boxes for what I reviewed, re-export the transcript, then commit and push to `main`.

**What the AI did:**
- Moved the Exercise 1 PDF with `git mv` (name unchanged). No file linked to its old path; it is only mentioned in text.
- Removed the 5 review tags from `cleaning/cleaning-plan.md`. A sentence in its header still says which points Claude proposed and which I approved.
- Updated the report: "Version 1.0", the two decisions, and an AI-assistance note that points to this log. The report had no review tags.
- Changed `scripts/05_build_report_pdf.sh` in two ways:
  - text links in the PDF now point to the files on GitHub (`main`); before, they pointed to a temporary folder;
  - it writes `cleaning/cleaning-report.pdf` and an identical copy at `exercises/ex04-cleaning-report.pdf`.
- Rewrote `README.md`: the exercise index, the repository structure, and how to reproduce.
- Ticked only the boxes that match my statements. Re-exported the transcript, committed and pushed.

**Files:**
- moved: `exercises/Exercise 1 - Personal Statement on the Use of AI.pdf`
- created: `exercises/ex04-cleaning-report.pdf`
- modified: `README.md`, `cleaning/cleaning-plan.md`, `cleaning/cleaning-report.md`, `cleaning/cleaning-report.pdf`, `scripts/05_build_report_pdf.sh`, `AI_USAGE_LOG.md`, `ai-conversations/2026-12-11_session-01_kickoff.md`
