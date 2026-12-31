"""Read the finished board (read only) and write what the case has to clear to hardware/build/case-board.json: KiCad Python.

Everything is put back into the frame of hardware/scripts/halves/model.py: outer edge on the left, y toward the user.
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "scripts", "halves"))
from model import *
import pcbnew
b = pcbnew.LoadBoard(os.path.join(OUT, NAME + ".kicad_pcb")); mm = pcbnew.ToMM; H = FRONT - TOP; res = {h.name: {"parts": {}, "pads": [], "holes": []} for h in HALVES}
def frame(p):
    x, y = mm(p.x) - 100, mm(p.y) - 60
    return ("left", x + HALVES[0].ox, y + TOP) if y < H + GAP/2 else ("right", EDGE - x, y - H - GAP + TOP)
for f in b.GetFootprints():
    name, x, y = frame(f.GetPosition()); half = res[name]; ref = f.GetReference()
    if ref.startswith("MB"): continue
    half["parts"][ref] = [round(x, 3), round(y, 3), not f.IsFlipped()]          # True: drawn on the upper side; the panel shows both halves from above
    for p in f.Pads():
        _, x, y = frame(p.GetPosition()); box = p.GetBoundingBox(); w, h = mm(box.GetWidth())/2, mm(box.GetHeight())/2
        through = p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH); low = through or p.IsOnLayer(pcbnew.B_Cu)
        if low and not ref.startswith("H"): half["pads"].append([ref, round(x, 3), round(y, 3), round(w, 3), round(h, 3), through])
        if ref.startswith("H") or p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH and mm(p.GetDrillSizeX()) < 2.5 and mm(p.GetDrillSizeX()) > 2: half["holes"].append([round(x, 3), round(y, 3), mm(p.GetDrillSizeX())])
os.makedirs(BUILD, exist_ok=True); json.dump(res, open(os.path.join(BUILD, "case-board.json"), "w"), indent=0)
for n, h in res.items(): print(n, len(h["parts"]), "parts", len(h["pads"]), "pads", len(h["holes"]), "screw holes")
sys.stdout.flush(); os._exit(0)
