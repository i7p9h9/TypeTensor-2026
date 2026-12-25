"""Generate, route and fill the board. Run with KiCad's bundled Python (see build.sh).

Overwrites the .kicad_pcb file: once the board is edited by hand, stop using this script.
"""
import heapq, math, sys
import xml.etree.ElementTree as ET
import pcbnew
from common import *

mm = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))
F, B = pcbnew.F_Cu, pcbnew.B_Cu
OX, OY = 50.0, 40.0                      # board origin on the sheet
P = lambda x, y: V(OX + x, OY + y)
TRACK, CLEAR, VIA, DRILL = .25, .2, .6, .3
netlist = ET.parse(sys.argv[1]).getroot()
out = os.path.join(PCB_DIR, NAME + ".kicad_pcb")
if os.path.exists(out): os.remove(out)
board = pcbnew.NewBoard(out)
ds = board.GetDesignSettings()
ds.m_TrackMinWidth, ds.m_MinClearance, ds.m_ViasMinSize = mm(.2), mm(.15), mm(.6)
ds.m_MinThroughDrill, ds.m_CopperEdgeClearance, ds.m_HoleToHoleMin = mm(.3), mm(.3), mm(.25)
ds.m_MinResolvedSpokes = 1               # the only tight pad, J2.1, also has a track

# --- nets and footprints from the schematic netlist ---------------------------
pin_net = {}
for n in netlist.find("nets"):
    item = pcbnew.NETINFO_ITEM(board, n.get("name")); board.Add(item)
    for node in n.findall("node"): pin_net[node.get("ref"), node.get("pin")] = item

def place(ref, x, y, rot=0, back=False):
    c = next(c for c in netlist.find("components") if c.get("ref") == ref)
    lib, name = c.find("footprint").text.split(":")
    fp = pcbnew.FootprintLoad(FP_LIB if lib == LIB else os.path.join(KICAD, "footprints", lib + ".pretty"), name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name)); fp.SetReference(ref); fp.SetValue(c.find("value").text)
    fp.SetPath(pcbnew.KIID_PATH("/" + c.find("tstamps").text))
    board.Add(fp); fp.SetPosition(P(x, y))
    if back: fp.Flip(P(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    for p in fp.Pads():
        if (ref, p.GetNumber()) in pin_net: p.SetNet(pin_net[ref, p.GetNumber()])
    return fp
def pad_xy(fp, num):
    p = fp.FindPadByNumber(num).GetPosition()
    return round(pcbnew.ToMM(p.x) - OX, 3), round(pcbnew.ToMM(p.y) - OY, 3)

for r in range(ROWS):
    for c in range(COLS):
        n, (x, y) = r * COLS + c + 1, key_xy(r, c)
        place("SW%d" % n, x, y)
        # Diode sits in the gap between switch bodies, cathode toward the rear.
        for rot in (90, 270):
            d = place("D%d" % n, x - 9, y - 3.81, rot, back=True)
            if pad_xy(d, "2") == (round(x - 9, 3), round(y + 3.81, 3)): break
            board.Remove(d)
        assert pad_xy(d, "1") == (round(x - 9, 3), round(y - 3.81, 3)), pad_xy(d, "1")
NX, NY = 12.8, .5
place("U1", NX, NY)
place("J2", 1.6, 8); place("J1", 10, 45, 90); place("J3", 17, 45, 90)
sw = place("SW43", 2.0, 47, 270); assert pad_xy(sw, "2")[0] > 2
for i, (x, y) in enumerate([(43, 17), (133, 17), (25, 51), (97, 51), (43, 85), (133, 85)]):
    fp = pcbnew.FootprintLoad(os.path.join(KICAD, "footprints/MountingHole.pretty"), "MountingHole_2.2mm_M2")
    fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_2.2mm_M2")); fp.SetReference("H%d" % (i + 1))
    fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    board.Add(fp); fp.SetPosition(P(x, y))
for fp in board.GetFootprints():
    fp.Reference().SetVisible(False); fp.Value().SetVisible(False)

# --- outline, silkscreen -------------------------------------------------------
def shape(kind, x0, y0, x1, y1, layer, w):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(kind); s.SetStart(P(x0, y0)); s.SetEnd(P(x1, y1))
    s.SetLayer(layer); s.SetWidth(mm(w)); board.Add(s); return s
R = 2
E_ = pcbnew.Edge_Cuts; SEG = pcbnew.SHAPE_T_SEGMENT
for a in ((R, 0, BOARD_W-R, 0), (BOARD_W, R, BOARD_W, BOARD_H-R), (BOARD_W-R, BOARD_H, R, BOARD_H), (0, BOARD_H-R, 0, R)):
    shape(SEG, *a, E_, .1)
k = R * (1 - math.sqrt(.5))
for s, m, e in (((0, R), (k, k), (R, 0)), ((BOARD_W-R, 0), (BOARD_W-k, k), (BOARD_W, R)),
                ((BOARD_W, BOARD_H-R), (BOARD_W-k, BOARD_H-k), (BOARD_W-R, BOARD_H)), ((R, BOARD_H), (k, BOARD_H-k), (0, BOARD_H-R))):
    a = pcbnew.PCB_SHAPE(board); a.SetShape(pcbnew.SHAPE_T_ARC); a.SetArcGeometry(P(*s), P(*m), P(*e)); a.SetLayer(E_); a.SetWidth(mm(.1)); board.Add(a)
BAT = (2.2, 55.5, 22.2, 100.5)
def text(s, x, y, back, size=1, rot=0):
    t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(P(x, y)); t.SetTextSize(V(size, size)); t.SetTextThickness(mm(size*.15))
    t.SetLayer(pcbnew.B_SilkS if back else pcbnew.F_SilkS); t.SetMirrored(back); t.SetTextAngleDegrees(rot); board.Add(t)
for back in (False, True):
    shape(pcbnew.SHAPE_T_RECT, *BAT, pcbnew.B_SilkS if back else pcbnew.F_SilkS, .15)
    text("RIGHT HALF" if back else "LEFT HALF", 13, 62, back, 1.5)
    text("THIS SIDE UP", 13, 65, back, 1.2)
    text("Li-Po 602045", 13, 78, back, 1.2); text("PROTECTED CELL ONLY", 13, 80.5, back)
    text("SplitOrthoBoard v0.1", 13, 92, back, 1.1); text("MIT", 13, 94.5, back)
    text("+", 10, 42.8, back, 1.4); text("-", 12.54, 42.8, back, 1.4); text("BAT", 11.27, 47.4, back)
    text("RST", 18.27, 47.4, back); text("PWR", 6.8, 49.5, back)
    for i, s in enumerate(("GND", "3V3", "SDA", "SCL", "INT", "DET")): text(s, 1.6, 5.4 if i == 0 else 23.4, back, .8) if i in (0, 5) else None

# --- keepout under and in front of the antenna ----------------------------------
KEEP = [(7, 27, 18.6, 34), (4, 34, 21.8, 40.5)]
def zone(rects_or_pts, layers, net=None, keep=False):
    z = pcbnew.ZONE(board); ls = pcbnew.LSET()
    for l in layers: ls.AddLayer(l)
    z.SetLayerSet(ls); o = z.Outline(); o.NewOutline()
    for x, y in rects_or_pts: o.Append(P(x, y))
    if keep:
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetZoneName("antenna")
    else:
        z.SetNet(net); z.SetLocalClearance(mm(.25)); z.SetMinThickness(mm(.25)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.4))
    board.Add(z); return z
corners = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
for k in KEEP: zone(corners(*k), (F, B), keep=True)

# --- grid router ------------------------------------------------------------------
G = .25; NXG, NYG = int(BOARD_W / G) + 1, int(BOARD_H / G) + 1
FREE, BLOCK = 0, -1
own = [[FREE] * (NXG * NYG) for _ in range(2)]; ownv = [FREE] * (NXG * NYG)
def mark(arr, x, y, hx, hy, rad, net):
    """Claim cells closer than rad to a rounded box with half sizes hx, hy."""
    for j in range(max(0, int((y-hy-rad)/G)), min(NYG, int((y+hy+rad)/G) + 2)):
        dy = max(0, abs(j*G - y) - hy)
        for i in range(max(0, int((x-hx-rad)/G)), min(NXG, int((x+hx+rad)/G) + 2)):
            dx = max(0, abs(i*G - x) - hx)
            if dx*dx + dy*dy < rad*rad:
                q = j*NXG + i; arr[q] = net if arr[q] in (FREE, net) else BLOCK
M = .04                                   # diagonal steps cut corners slightly
RT, RV = TRACK/2 + CLEAR + M, VIA/2 + CLEAR + M
def claim(layers, x, y, hx, hy, net):
    for l in layers: mark(own[l], x, y, hx, hy, RT, net)
    mark(ownv, x, y, hx, hy, RV, net)
terms = {}
for fp in board.GetFootprints():
    for p in fp.Pads():
        q = p.GetPosition(); x, y = pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY
        bb = p.GetBoundingBox(); hx, hy = pcbnew.ToMM(bb.GetWidth())/2, pcbnew.ToMM(bb.GetHeight())/2
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: claim((0, 1), x, y, 0, 0, BLOCK) or mark(own[0], x, y, 0, 0, hx+RT+.05, BLOCK) or mark(own[1], x, y, 0, 0, hx+RT+.05, BLOCK) or mark(ownv, x, y, 0, 0, hx+RV+.05, BLOCK); continue
        layers = [i for i, l in enumerate((F, B)) if p.IsOnLayer(l)]
        code = p.GetNetCode() or BLOCK
        if min(hx, hy) == max(hx, hy) and p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE:
            for l in layers: mark(own[l], x, y, 0, 0, hx + RT, code)
            mark(ownv, x, y, 0, 0, hx + RV, code)
        else: claim(layers, x, y, hx, hy, code)
        if code > 0: terms.setdefault(code, []).append((x, y, layers))
edge = .3 + TRACK/2
for j in range(NYG):
    for i in range(NXG):
        x, y, q = i*G, j*G, j*NXG + i
        d = min(x, y, BOARD_W - x, BOARD_H - y)
        keep = any(a - .25 < x < c + .25 and b - .25 < y < e + .25 for a, b, c, e in KEEP)
        if d < edge or keep: own[0][q] = own[1][q] = BLOCK
        if d < edge + .2 or keep: ownv[q] = BLOCK
STEP = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
N = NXG * NYG
def search(net, src, dst):
    xs = [q % N % NXG for q in dst]; ys = [q % N // NXG for q in dst]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    h = lambda i, j: max(x0-i, i-x1, 0, y0-j, j-y1)
    dist = {q: 0 for q in src}; prev = {}; heap = [(h(q % N % NXG, q % N // NXG), q) for q in src]; heapq.heapify(heap); done = set()
    while heap:
        _, q = heapq.heappop(heap)
        if q in done: continue
        done.add(q)
        if q in dst:
            path = [q]
            while q in prev: q = prev[q]; path.append(q)
            return path[::-1]
        l, c = divmod(q, N); j, i = divmod(c, NXG); d = dist[q]
        for di, dj, w in STEP:
            a, b_ = i + di, j + dj
            if not (0 <= a < NXG and 0 <= b_ < NYG): continue
            t = b_*NXG + a
            if own[l][t] not in (FREE, net): continue
            w *= 1 if (dj == 0) == (l == 0) or (di and dj) else 1.6      # F horizontal, B vertical
            nq = l*N + t
            if d + w < dist.get(nq, 1e9): dist[nq] = d + w; prev[nq] = q; heapq.heappush(heap, (d + w + h(a, b_), nq))
        if ownv[c] in (FREE, net):
            nq = (1-l)*N + c
            if own[1-l][c] in (FREE, net) and d + 10 < dist.get(nq, 1e9):
                dist[nq] = d + 10; prev[nq] = q; heapq.heappush(heap, (d + 10 + h(i, j), nq))
def add_track(x0, y0, x1, y1, l, net):
    if (x0, y0) == (x1, y1): return
    t = pcbnew.PCB_TRACK(board); t.SetStart(P(x0, y0)); t.SetEnd(P(x1, y1)); t.SetWidth(mm(TRACK)); t.SetLayer((F, B)[l]); t.SetNetCode(net); board.Add(t)
failed = []
def route(net):
    pts = list(terms[net]); cell = lambda t, l: l*N + round(t[1]/G)*NXG + round(t[0]/G)
    tht = {(round(t[0]/G), round(t[1]/G)) for t in pts if len(t[2]) == 2}
    first = pts.pop(0); tree = {cell(first, l) for l in first[2]}
    stub = {}
    for t in terms[net]:
        for l in t[2]: stub[cell(t, l)] = t
    while pts:
        goal = {cell(t, l): t for t in pts for l in t[2]}
        path = search(net, tree, goal)
        if not path: failed.append((board.FindNet(net).GetNetname(), pts)); return
        pts.remove(goal[path[-1]])
        for end in (path[0], path[-1]):
            if end in stub: t = stub[end]; add_track(t[0], t[1], end % N % NXG * G, end % N // NXG * G, end // N, net)
        run = path[0]
        for a, b_, c in zip(path, path[1:], path[2:] + [None]):
            if a // N != b_ // N:
                i, j = a % N % NXG, a % N // NXG
                if (i, j) not in tht:
                    v = pcbnew.PCB_VIA(board); v.SetPosition(P(i*G, j*G)); v.SetWidth(mm(VIA)); v.SetDrill(mm(DRILL)); v.SetNetCode(net); board.Add(v)
                    for l in (0, 1): mark(own[l], i*G, j*G, 0, 0, VIA/2 + RT, net)
                    mark(ownv, i*G, j*G, 0, 0, VIA/2 + RV, net)
                run = b_
            elif c is None or c // N != b_ // N or c - b_ != b_ - a:
                add_track(run % N % NXG * G, run % N // NXG * G, b_ % N % NXG * G, b_ % N // NXG * G, b_ // N, net); run = b_
        for q in path:
            l, c = divmod(q, N); mark(own[l], c % NXG * G, c // NXG * G, 0, 0, TRACK/2 + RT, net); mark(ownv, c % NXG * G, c // NXG * G, 0, 0, TRACK/2 + RV, net)
        tree |= set(path) | {cell(t, l) for t in terms[net] if t not in pts for l in t[2]}
code = {n: board.FindNet(n).GetNetCode() for n in map(str, board.GetNetsByName())}
def rank(n):
    if n.startswith("Net-("): return 0
    if n in ("SDA", "SCL", "INT", "DET", "VCC"): return 1
    if n.startswith("COL"): return 2
    if n.startswith("ROW"): return 3
    return 4
for n in sorted((n for n in code if len(terms.get(code[n], [])) > 1), key=lambda n: (rank(n), n)): route(code[n])

gnd = board.FindNet("GND")
for l in (F, B): zone(corners(.4, .4, BOARD_W - .4, BOARD_H - .4), (l,), gnd)
# Zones are filled by kicad-cli in build.sh: filling here ignores holes and the outline.
tb = board.GetTitleBlock(); tb.SetTitle("SplitOrthoBoard"); tb.SetRevision("0.1"); tb.SetComment(0, "MIT License")
pcbnew.SaveBoard(out, board)
vias = sum(isinstance(t, pcbnew.PCB_VIA) for t in board.GetTracks())
print("board %.1f x %.1f mm, %d footprints, %d vias, unrouted: %s" % (BOARD_W, BOARD_H, len(board.GetFootprints()), vias, failed or "none"))
sys.exit(bool(failed))
