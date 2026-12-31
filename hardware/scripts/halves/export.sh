#!/bin/sh
# 1:1 paper templates (A4), plate DXF and trial STL files into hardware/build
cd "$(dirname "$0")/../.."
APP=${KICAD_APP:-/Applications/KiCad/KiCad.app/Contents}; CLI=$APP/MacOS/kicad-cli; PY=$APP/Frameworks/Python.framework/Versions/Current/bin/python3
"$PY" - <<'P' 2>/dev/null
import pcbnew, os, sys
b = pcbnew.LoadBoard("pcb-v15/typetensor.kicad_pcb"); d = pcbnew.VECTOR2I(pcbnew.FromMM(15.5 - 100), pcbnew.FromMM(11.5 - 60))
for i in list(b.GetFootprints()) + list(b.GetDrawings()) + list(b.GetTracks()) + list(b.Zones()): i.Move(d)
pcbnew.SaveBoard("build/print-v15.kicad_pcb", b); t = open("build/print-v15.kicad_pcb").read()
open("build/print-v15.kicad_pcb", "w").write(t.replace('(paper "A2")', '(paper "A4" portrait)', 1)); sys.stdout.flush(); os._exit(0)
P
"$CLI" pcb export pdf build/print-v15.kicad_pcb -o build/print-1to1-v15.pdf --layers Edge.Cuts,F.Mask,F.Fab,F.SilkS,Dwgs.User --black-and-white --mode-single --drill-shape-opt 2 >/dev/null 2>&1
"$CLI" pcb export dxf plate-v14/plate.kicad_pcb -o build/plate-v14.dxf --layers Edge.Cuts --output-units mm --mode-single >/dev/null 2>&1
"$CLI" pcb export stl plate-v14/plate.kicad_pcb -o build/plate-v14.stl --force --board-only >/dev/null 2>&1
python3 scripts/fix_stl.py build/plate-v14.stl 1.2
ls -la build/print-1to1-v15.pdf build/plate-v14.dxf build/plate-v14.stl
