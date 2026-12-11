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
