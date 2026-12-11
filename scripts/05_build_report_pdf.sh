#!/usr/bin/env bash
# 05_build_report_pdf.sh
# Build the Exercise 4 cleaning report PDF from cleaning/cleaning-report.md and write it to:
#   cleaning/cleaning-report.pdf        (next to its working files)
#   exercises/ex04-cleaning-report.pdf  (identical copy, in the index of exercises)
#
# In the Markdown, links are relative (they work on GitHub). For the PDF only, text links are
# rewritten to absolute GitHub URLs (branch main), so they work wherever the PDF is opened.
# Images (![...](...)) stay local and are embedded.
#
# Needs: python3, pandoc (Markdown -> self-contained HTML), Google Chrome / Chromium (HTML -> PDF).
# Run from anywhere:  bash scripts/05_build_report_pdf.sh
set -euo pipefail
cd "$(dirname "$0")/.."
REPO_URL="https://github.com/mosharif30/dataviz-project/blob/main"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

python3 -I - "$REPO_URL" cleaning/cleaning-report.md "$tmp/report.md" <<'PY'
import posixpath, re, sys
base, src, dst = sys.argv[1:4]
src_dir = posixpath.dirname(src)                       # "cleaning"
def fix(m):
    text, target = m.group(1), m.group(2)
    if re.match(r"[a-z]+:", target) or target.startswith("#"):
        return m.group(0)
    return f"[{text}]({base}/{posixpath.normpath(posixpath.join(src_dir, target))})"
md = open(src, encoding="utf-8").read()
md = re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)", fix, md)
open(dst, "w", encoding="utf-8").write(md)
PY

pandoc "$tmp/report.md" -s --embed-resources --resource-path=cleaning \
  -c cleaning/report.css -o "$tmp/cleaning-report.html"
"${CHROME:-google-chrome}" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$PWD/cleaning/cleaning-report.pdf" "$tmp/cleaning-report.html" 2>/dev/null
mkdir -p exercises
cp cleaning/cleaning-report.pdf exercises/ex04-cleaning-report.pdf
echo "Wrote cleaning/cleaning-report.pdf and exercises/ex04-cleaning-report.pdf"
