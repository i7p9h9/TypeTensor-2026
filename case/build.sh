#!/bin/sh
# Read the board, make STEP and STL files, check them, draw docs/img/case.png and docs/case.html. The first run installs build123d into hardware/build/case-venv (needs uv).
set -e
cd "$(dirname "$0")/.."
APP=${KICAD_APP:-/Applications/KiCad/KiCad.app/Contents}; KPY=$APP/Frameworks/Python.framework/Versions/Current/bin/python3; ENV=hardware/build/case-venv; PY=$ENV/bin/python
[ -x "$PY" ] || { uv venv -q --python 3.13 "$ENV"; uv pip install -q --python "$PY" build123d==0.15.0 vtk; }
for B in v15 v16 v19; do BOARD=$B "$KPY" case/board.py 2>/dev/null; done
for CASE in ${1:-flush sockets sunk slim}; do
export CASE; echo "== $CASE"
"$PY" case/case.py
"$PY" case/check.py
"$PY" case/render.py
done
unset CASE; "$PY" case/viewer.py; CASE=sunk "$PY" case/viewer.py; CASE=slim "$PY" case/viewer.py
