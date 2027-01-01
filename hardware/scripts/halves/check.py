"""Checks DRC cannot do, on the finished panel seen from above: KiCad Python, halves/check.py [board] [-v]"""
import math
import pcbnew
from model import *
from panel import W, Y2
args = [a for a in sys.argv[1:] if a != "-v"]; b = pcbnew.LoadBoard(args[0] if args else os.path.join(OUT, NAME + ".kicad_pcb")); mm = pcbnew.ToMM
fps = {f.GetReference(): f for f in b.GetFootprints()}; at = lambda v: (mm(v.x) - 100, mm(v.y) - 60); errors = []; gap = room_ = 99; NPTH = pcbnew.PAD_ATTRIB_NPTH; SMD_ = pcbnew.PAD_ATTRIB_SMD
layout = json.load(open(os.path.join(HW, "..", "layout", "layout-kle.json"), encoding="utf-8"))[1:]; keys = []
for y, row in enumerate(layout):                                     # the switches must be where the layout has its keys
    x, w, h = 0, 1, 1
    for k in row:
        if isinstance(k, dict): x += k.get("x", 0); w, h = k.get("w", 1), k.get("h", 1); continue
        right = x >= 8; X, Y = ((x - 10 + w/2)*PITCH, (y + h/2)*PITCH); keys.append((right, round((EDGE - PLATE_EDGE - .5 + X) if right else (x + w/2)*PITCH + 2.2, 2), round(Y - TOP + (Y2 if right else 0), 2), w, h)); x += w; w = h = 1
contour = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(contour, True) if SLIM else None
rects = [(at(d.GetStart()), at(d.GetEnd())) for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts and d.GetShape() == pcbnew.SHAPE_T_RECT]
rects = [(min(a[0], z[0]), min(a[1], z[1]), max(a[0], z[0]), max(a[1], z[1])) for a, z in rects]
sw = {r: f for r, f in fps.items() if r[:2] == "SW" and int(r[2:]) % 100 < 60}; seen = set()
for ref, f in sw.items():
    x, y = at(f.GetPosition()); ps = {p.GetNumber(): p for p in f.Pads() if p.GetNumber()}
    key = next((k for k in keys if abs(k[1] - x) < .02 and abs(k[2] - y) < .02), None)
    if not key: errors.append("%s: no key at %.2f, %.2f" % (ref, x, y)); continue
    seen.add(key); turned = key[4] == 2
    if f.IsFlipped(): errors.append(ref + " is on the lower side")
    a1, a2 = ((at(ps[n].GetPosition())[0] - x, at(ps[n].GetPosition())[1] - y) for n in "12")
    if not any(max(abs(p[0]-q[0]) + abs(p[1]-q[1]) for p, q in zip((a1, a2), t)) < .03 for t in (((0, 5.9), (-5, 3.8)), ((5.9, 0), (3.8, 5)), ((0, -5.9), (5, -3.8)), ((-5.9, 0), (-3.8, -5)))): errors.append(ref + ": pins do not match the switch")
    if (abs(a1[0]) > 1) != turned: errors.append(ref + " is turned the wrong way")
    side = math.copysign(1, a1[0]) if turned else 0
    if key[3] == 2 or turned:                                         # openings of the stabilizer: housings at 12 mm, wire on the pin side of tall keys and at the rear of wide ones
        for e in (-1, 1):
            for u, v, wu, wv in ((.45 if turned else -.45, 12, 5.5, 5.3), (7.25 if turned else -7.25, 12, 3.5, 4)):
                c = (x + side*u, y + e*v) if turned else (x + e*v, y + u); s = (wu, wv) if turned else (wv, wu)
                if min(c[0] - s[0]/2, abs(W[0] - c[0] - s[0]/2) if y < Y2 else 99) < .02:         # open to the inner edge
                    if contour.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(c[0] + 100), pcbnew.FromMM(c[1] + 60))): errors.append("%s: notch missing at %.2f, %.2f" % (ref, *c))
                    continue
                if not any(abs((q[0]+q[2])/2 - c[0]) < .03 and abs((q[1]+q[3])/2 - c[1]) < .03 and abs(q[2]-q[0]-s[0]) < .03 and abs(q[3]-q[1]-s[1]) < .03 for q in rects): errors.append("%s: stabilizer opening missing at %.2f, %.2f" % (ref, *c))
    for g in fps.values():
        for p in g.Pads():
            if p.GetAttribute() == SMD_: continue
            px, py = at(p.GetPosition()); rad = mm(p.GetSize().x)/2
            if g.GetReference() != ref and not (g.IsFlipped() and p.GetAttribute() == NPTH): gap = min(gap, math.hypot(max(0, abs(px-x) - 6.9), max(0, abs(py-y) - 6.9)) - rad)
if len(seen) != len(keys): errors.append("%d keys without a switch" % (len(keys) - len(seen)))
if gap < .3: errors.append("solder joint or screw too close to a switch body: %.2f mm" % gap)
smd = [p for f in fps.values() for p in f.Pads() if p.GetAttribute() == SMD_]
if any(p.HitTest(v.GetPosition()) for v in b.GetTracks() if v.Type() == pcbnew.PCB_VIA_T for p in smd): errors.append("via in an SMD pad")
table = {}
for h in HALVES:                                                      # controller, USB toward the outer edge
    u = {int(p.GetNumber()): (at(p.GetPosition()), str(p.GetNetname())) for p in fps[h.ref("U", 1)].Pads()}
    x1, y1 = u[1][0]; x12 = u[12][0][0]; y24 = u[24][0][1]
    # From above with USB up, pins 1-12 are on the left. USB to the left: they are nearer to the user. USB to the right: farther.
    # Chip down, the rows change places.
    if not (x1 < x12 if h.left else x1 > x12) or (y1 > y24) != (h.left != SUNK): errors.append(h.name + " controller is mirrored")
    if fps[h.ref("U", 1)].IsFlipped(): errors.append(h.name + " controller is on the lower side")
    for n, want in {24: "VBAT_SW", 23: "GND", 22: "RST", 4: "GND", 3: "GND"}.items():
        if u[n][1] != h.net(want): errors.append("%s controller pin %d is on %s" % (h.name, n, u[n][1]))
    table[h.name] = {v[1][2:]: PINS[n] for n, v in u.items() if n not in (3, 4, 21, 22, 23, 24)}
    if len(table[h.name]) != 18: errors.append(h.name + ": signal pins share a net")
    cells = {}
    for r, c in h.cells:
        n = h.number(r, c); s = {p.GetNumber(): p.GetNetname() for p in fps["SW%d" % n].Pads()}; d = {p.GetNumber(): p.GetNetname() for p in fps["D%d" % n].Pads()}
        if s["2"] != d["2"] or s["1"][:5] != h.pre + "COL" or d["1"][:5] != h.pre + "ROW": errors.append("SW%d wiring" % n)
        if cells.setdefault((s["1"], d["1"]), n) != n: errors.append("SW%d shares its matrix position" % n)
j = [[(p.GetNumber(), at(p.GetPosition()), str(p.GetNetname())) for p in fps[r].Pads()] for r in ("J4", "J104")]
for (n, a, u_), (m, c, v) in zip(*j):                                 # pushed together, the ports face each other
    if abs(a[1] - (c[1] - Y2)) > .01 or abs((W[0] - a[0]) - c[0]) > .01: errors.append("ports do not line up")
    if u_[2:] != v[2:] and "SDA" not in u_ and "SCL" not in u_: errors.append("port contact %s: %s meets %s" % (n, u_, v))
plate = os.path.join(PLATES, "plate.kicad_pcb")
if not args and os.path.exists(plate):                                # every switch, stabilizer and screw of the board has its opening in the plate
    p = pcbnew.LoadBoard(plate); seg = [(at(d.GetStart()), at(d.GetEnd())) for d in p.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
    near = lambda u, v: abs(u[0]-v[0]) + abs(u[1]-v[1]) < .02
    has = lambda u, v: any(near(a, u) and near(z, v) or near(a, v) and near(z, u) for a, z in seg)
    # Board to plate: the rear edge of the plate is 22 mm further in, the outer edges coincide.
    to = lambda x, y: (x, y + TOP) if y < Y2 else (x - (EDGE - PLATE_EDGE), y - Y2 + FRONT + 2 + TOP)
    for ref, f in sw.items():
        x, y = to(*at(f.GetPosition())); q = 13.95/2
        if not all(has((x + a*q, y + c*q), (x + d*q, y + e*q)) for a, c, d, e in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))): errors.append(ref + " has no opening in the plate")
    ph = {f.GetReference(): at(f.GetPosition()) for f in p.GetFootprints()}
    for r, f in fps.items():
        if r[0] == "H" and (r not in ph or not near(ph[r], to(*at(f.GetPosition())))): errors.append(r + " is not in the plate")
if "-v" in sys.argv:
    for h in HALVES:
        print("### %s half\n\n| Net | Pin |\n|---|---|" % h.name.capitalize()); [print("| %s | %s |" % q) for q in sorted(table[h.name].items())]
print("check: %s; %d keys, smallest gap to a switch body %.2f mm" % (errors or "ok", len(seen), gap)); sys.stdout.flush(); os._exit(bool(errors))
