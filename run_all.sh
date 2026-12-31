#!/bin/bash
# Rebuilds every result from the saved extractions. No network or AI needed.
#   ./run_all.sh           compare agents A and B, run the accounting checks
#   ./run_all.sh --fetch   also download the filings and render the page images first
set -e
cd "$(dirname "$0")"
PY=.venv/bin/python
[ -x "$PY" ] || ./setup.sh
if [ "$1" = "--fetch" ]; then
  $PY src/02_download_reports.py
  $PY src/03_render_pages.py {DBD,DHG,IMP,TRA}_{FY2025,FY2024,Q3_2026}
fi
$PY src/04_compare_agents.py
$PY src/06_make_check_files.py
$PY src/07_verify.py
$PY src/08_build_model.py
$PY src/09_check_model.py
$PY src/11_make_figures.py
$PY src/10_make_memo.py
$PY src/12_build_demo.py
