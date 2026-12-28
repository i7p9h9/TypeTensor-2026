"""Switch plates for FR4, 1.2 mm. Coordinates match the PCB seen from the front (F) side.

Both have the 2u space bar; only the left one has the tall 2u openings. The right one is flipped like its PCB.
"""
import pcbnew, sys
from common import *
mm = pcbnew.FromMM
P = lambda x, y: pcbnew.VECTOR2I(mm(50 + x), mm(40 + y))
X0, CUT, R = 22.8, 13.95 / 2, .5
PLATE_DIR = os.path.join(HW, "plate"); os.makedirs(PLATE_DIR, exist_ok=True)

def build(name, tall):
    path = os.path.join(PLATE_DIR, name + ".kicad_pcb")
    if os.path.exists(path): os.remove(path)
    b = pcbnew.NewBoard(path); b.GetDesignSettings().SetBoardThickness(mm(1.2))
    def seg(x0, y0, x1, y1):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(x0, y0)); s.SetEnd(P(x1, y1)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
    def poly(pts):
        for a, c in zip(pts, pts[1:] + pts[:1]): seg(*a, *c)
    outline = [(X0, 0), (BOARD_W, 0)]
    for r in range(ROWS):
        for c in range(COLS):
            if (r, c) not in SKIP and not (tall and (r, c) in TALL_CELLS):
                x, y = key_xy(r, c); poly([(x-CUT, y-CUT), (x+CUT, y-CUT), (x+CUT, y+CUT), (x-CUT, y+CUT)])
    # Stabilizer housing 6.3 x 6.85 at 12 mm from the centre with a 3.6 mm channel for the wire.
    HOUSING = [(-3.05, 8.85), (3.8, 8.85), (3.8, 10.2), (8.45, 10.2), (8.45, 13.8), (3.8, 13.8), (3.8, 15.15), (-3.05, 15.15)]
    x, y = key_xy(WIDE[1], WIDE[0])
    for e in (-1, 1): poly([(x + e*q, y - a) for a, q in HOUSING])
    for c, r, side in TALL if tall else []:
        x, y = tall_xy(c, r); poly([(x-CUT, y-CUT), (x+CUT, y-CUT), (x+CUT, y+CUT), (x-CUT, y+CUT)])
        for e in (-1, 1):
            pts = [(x + side*a, y + e*q) for a, q in HOUSING]
            if x + 8.45 + .8 > BOARD_W and side > 0:      # too close to the edge: open the channel outward
                pts[3] = (BOARD_W, pts[3][1]); pts[4] = (BOARD_W, pts[4][1])
                loop = pts[4:] + pts[:4]                  # from one channel corner round the housing to the other
                outline += loop if loop[0][1] < loop[-1][1] else loop[::-1]
            else: poly(pts)
    poly(outline + [(BOARD_W, BOARD_H), (X0, BOARD_H)])
    for i, (x, y) in enumerate(SCREWS):
        fp = pcbnew.FootprintLoad(os.path.join(KICAD, "footprints/MountingHole.pretty"), "MountingHole_2.2mm_M2")
        fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_2.2mm_M2")); fp.SetReference("H%d" % (i+1))
        fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        fp.Reference().SetVisible(False); fp.Value().SetVisible(False); b.Add(fp); fp.SetPosition(P(x, y))
    pcbnew.SaveBoard(path, b); print("plate", name)
build("plate-left", True)
build("plate-right", False)
