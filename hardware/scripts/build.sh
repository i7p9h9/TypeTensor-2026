#!/bin/sh
# Regenerate everything from scratch and check it. Overwrites the schematic and the board.
set -e
cd "$(dirname "$0")/.."
APP=${KICAD_APP:-/Applications/KiCad/KiCad.app/Contents}
CLI=$APP/MacOS/kicad-cli
PY=$APP/Frameworks/Python.framework/Versions/Current/bin/python3
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build
python3 scripts/gen_lib.py
python3 scripts/gen_sch.py
"$CLI" sch erc pcb/split-ortho.kicad_sch -o build/erc.rpt --severity-all --exit-code-violations 2>/dev/null
"$CLI" sch export netlist pcb/split-ortho.kicad_sch -o build/net.xml --format kicadxml >/dev/null 2>&1
"$PY" scripts/gen_pcb.py build/net.xml
"$CLI" pcb drc pcb/split-ortho.kicad_pcb -o build/drc.rpt --severity-all --schematic-parity --refill-zones --save-board --exit-code-violations 2>/dev/null
# 1:1 paper template: print on A4 landscape at 100 % scale. The board outline must measure 150.5 x 102 mm.
"$CLI" pcb export pdf pcb/split-ortho.kicad_pcb -o build/print-1to1.pdf --layers Edge.Cuts,F.Mask,F.Fab,F.SilkS,Dwgs.User --black-and-white --mode-single --drill-shape-opt 2 >/dev/null 2>&1
