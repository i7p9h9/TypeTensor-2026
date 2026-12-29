#!/bin/sh
# Regenerate everything from scratch and check it. Overwrites the schematic and the board.
set -e
: "${PCB_OUT:?set PCB_OUT to a new folder next to pcb, for example PCB_OUT=pcb-test. Existing boards are edited by hand}"
export PCB_OUT
cd "$(dirname "$0")/.."
APP=${KICAD_APP:-/Applications/KiCad/KiCad.app/Contents}
CLI=$APP/MacOS/kicad-cli
PY=$APP/Frameworks/Python.framework/Versions/Current/bin/python3
export PYTHONDONTWRITEBYTECODE=1
if ls "$PCB_OUT"/~*.lck >/dev/null 2>&1; then echo "$PCB_OUT is open in KiCad, close it first"; exit 1; fi
mkdir -p build
python3 scripts/gen_lib.py
python3 scripts/gen_sch.py
"$CLI" sch erc $PCB_OUT/split-ortho.kicad_sch -o build/erc.rpt --severity-all --exit-code-violations 2>/dev/null
"$CLI" sch export netlist $PCB_OUT/split-ortho.kicad_sch -o build/net.xml --format kicadxml >/dev/null 2>&1
"$PY" scripts/gen_pcb.py build/net.xml
"$CLI" pcb drc $PCB_OUT/split-ortho.kicad_pcb -o build/drc.rpt --severity-all --schematic-parity --refill-zones --save-board --exit-code-violations 2>/dev/null
"$PY" scripts/check.py 2>/dev/null
"$PY" scripts/gen_plate.py 2>/dev/null
for p in left right; do
  "$CLI" pcb drc plate/plate-$p.kicad_pcb -o build/drc-plate-$p.rpt --severity-all --exit-code-violations 2>/dev/null
  "$CLI" pcb export dxf plate/plate-$p.kicad_pcb -o build/plate-$p.dxf --layers Edge.Cuts --output-units mm --mode-single >/dev/null 2>&1
  "$CLI" pcb export stl plate/plate-$p.kicad_pcb -o build/plate-$p.stl --force --board-only >/dev/null 2>&1
  python3 scripts/fix_stl.py build/plate-$p.stl 1.2
done
# 1:1 paper template: print on A4 landscape at 100 % scale. The board outline must measure 150.5 x 108 mm.
"$CLI" pcb export pdf $PCB_OUT/split-ortho.kicad_pcb -o build/print-1to1.pdf --layers Edge.Cuts,F.Mask,F.Fab,F.SilkS,Dwgs.User --black-and-white --mode-single --drill-shape-opt 2 >/dev/null 2>&1
