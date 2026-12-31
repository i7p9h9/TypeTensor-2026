#!/bin/sh
# Schematic, routing, panel, plates and checks of v0.15. Overwrites hardware/pcb-v15; the plates are drawn only if missing. Usage: build.sh [seeds]
set -e
cd "$(dirname "$0")/../.."
APP=${KICAD_APP:-/Applications/KiCad/KiCad.app/Contents}; CLI=$APP/MacOS/kicad-cli; PY=$APP/Frameworks/Python.framework/Versions/Current/bin/python3
export PYTHONDONTWRITEBYTECODE=1
if ls pcb-v15/~*.lck >/dev/null 2>&1; then echo "pcb-v15 is open in KiCad, close it first"; exit 1; fi
mkdir -p build; H=scripts/halves
python3 scripts/gen_lib.py; python3 $H/sch.py
$CLI sch export netlist pcb-v15/typetensor.kicad_sch -o build/net-v14.xml --format kicadxml >/dev/null 2>&1
$PY $H/build.py 2>build/py-err.txt || { cat build/py-err.txt; exit 1; }
[ "$1" = 0 ] || python3 $H/route.py ${1:-84}
sh $H/finish.sh
