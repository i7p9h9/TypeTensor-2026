#!/bin/sh
# Schematic, routing, panel, plates and checks. Overwrites hardware/pcb-$BOARD; the plates are drawn only if missing. Usage: BOARD=v16 build.sh [seeds]
set -e
cd "$(dirname "$0")/../.."
APP=${KICAD_APP:-/Applications/KiCad/KiCad.app/Contents}; CLI=$APP/MacOS/kicad-cli; PY=$APP/Frameworks/Python.framework/Versions/Current/bin/python3
export PYTHONDONTWRITEBYTECODE=1 BOARD=${BOARD:-v15}; O=build; [ $BOARD = v15 ] || O=build/$BOARD
if ls pcb-$BOARD/~*.lck >/dev/null 2>&1; then echo "pcb-$BOARD is open in KiCad, close it first"; exit 1; fi
mkdir -p $O; H=scripts/halves
[ -e pcb-$BOARD/typetensor.kicad_pro ] || { mkdir -p pcb-$BOARD; cp pcb-v15/typetensor.kicad_pro pcb-$BOARD/; }      # the design rules
python3 scripts/gen_lib.py; python3 $H/sch.py
$CLI sch export netlist pcb-$BOARD/typetensor.kicad_sch -o $O/net-v14.xml --format kicadxml >/dev/null 2>&1
$PY $H/build.py 2>$O/py-err.txt || { cat $O/py-err.txt; exit 1; }
[ "$1" = 0 ] || python3 $H/route.py ${1:-84}
sh $H/finish.sh
