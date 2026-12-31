#!/bin/sh
# Panel, plates and checks from the routing results: finish.sh [left result] [right result]
cd "$(dirname "$0")/../.."
APP=${KICAD_APP:-/Applications/KiCad/KiCad.app/Contents}; CLI=$APP/MacOS/kicad-cli; PY=$APP/Frameworks/Python.framework/Versions/Current/bin/python3
export PYTHONDONTWRITEBYTECODE=1; H=scripts/halves
py() { "$PY" "$@" 2>build/py-err.txt || { grep -v 'assert ""traits' build/py-err.txt; echo "FAILED: $1"; exit 1; }; }
B=pcb-v15/typetensor; cp $B.kicad_pro build/v15.kicad_pro; py $H/panel.py ${1:-0} ${2:-0}; cp build/v15.kicad_pro $B.kicad_pro
$CLI sch erc $B.kicad_sch -o build/erc-v15.rpt --severity-all 2>/dev/null | grep Found
$CLI pcb drc $B.kicad_pcb -o build/drc-v15.rpt --severity-all --schematic-parity --refill-zones --save-board 2>/dev/null | grep Found
[ -e plate-v14/plate.kicad_pcb ] || { py $H/plate.py; cp pcb-v15/fp-lib-table plate-v14/; };  $CLI pcb drc plate-v14/plate.kicad_pcb -o build/drc-plate-v14.rpt --severity-all 2>/dev/null | grep Found
py $H/check.py
