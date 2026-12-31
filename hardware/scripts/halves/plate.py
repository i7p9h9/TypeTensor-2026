"""Switch plates of both halves on one panel, FR4 1.2 mm, seen from above: KiCad Python, halves/plate.py"""
from panel import *
CUT, HOUSING = 13.95/2, [(-3.05, 8.85), (3.8, 8.85), (3.8, 10.2), (8.45, 10.2), (8.45, 13.8), (3.8, 13.8), (3.8, 15.15), (-3.05, 15.15)]
os.makedirs(PLATES, exist_ok=True); path = os.path.join(PLATES, "plate.kicad_pcb"); b = new_board(path); b.GetDesignSettings().SetBoardThickness(mm(1.2)); edge = drawer(b); PH = FRONT
for half in HALVES:
    y0 = 0 if half.left else PH + GAP; w = PLATE_EDGE - half.ox
    to = (lambda p: (p[0] - half.ox, p[1])) if half.left else (lambda p: (PLATE_EDGE - p[0], p[1] + y0))
    line = lambda pts, close=True: [edge(to(a), to(z)) for a, z in zip(pts, pts[1:] + (pts[:1] if close else []))]
    side = []                                                        # the inner edge, with the channels that open to it
    for r, c in half.cells:
        x, y = half.key_xy(r, c); k = half.kind(r, c); line([(x-CUT, y-CUT), (x+CUT, y-CUT), (x+CUT, y+CUT), (x-CUT, y+CUT)])
        for e in (-1, 1) if k != "1u" else ():
            if k == "wide": line([(x + e*q, y - a) for a, q in HOUSING]); continue
            pts = [(x + k*a, y + e*q) for a, q in HOUSING]
            if k > 0 and x + 8.45 + .8 > PLATE_EDGE:
                pts[3], pts[4] = (PLATE_EDGE, pts[3][1]), (PLATE_EDGE, pts[4][1]); loop = pts[4:] + pts[:4]; side.append(loop if loop[0][1] < loop[-1][1] else loop[::-1])
            else: line(pts)
    side.sort(key=lambda l: l[0][1]); line([(PLATE_EDGE, 0)] + [p for l in side for p in l] + [(PLATE_EDGE, PH)], False)
    line([(half.ox, 0), (half.ox, PH)], False)
    far = PH if half.left else 0; near = 0 if half.left else PH; line([(half.ox, near), (PLATE_EDGE, near)], False)
    xs = [0] + [v for t in PLATE_TABS for v in (t - TAB/2, t + TAB/2)] + [w]
    for a, z in zip(xs[::2], xs[1::2]): edge((a, y0 + far), (z, y0 + far))
    for i, q in enumerate(half.screws):
        f = load("MountingHole:MountingHole_2.2mm_M2"); board_only(f, "H%d" % (half.base + i + 1)); b.Add(f); x, y = to(q); f.SetPosition(vec(x + 100, y + 60))
for i, t in enumerate(PLATE_TABS):
    for x in (t - TAB/2, t + TAB/2): edge((x, PH), (x, PH + GAP))
    for j, y in enumerate((PH + .15, PH + GAP - .15)): f = load(LIB + ":MouseBites_5mm"); board_only(f, "MB%d" % (2*i + j + 1)); b.Add(f); f.SetPosition(vec(t + 100, y + 60))
save(path, b); print("plates %.2f x %.2f mm" % (max(PLATE_EDGE - h.ox for h in HALVES), 2*PH + GAP)); sys.stdout.flush(); os._exit(0)
