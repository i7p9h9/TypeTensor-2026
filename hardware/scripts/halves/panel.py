"""Put both routed halves on one panel: KiCad Python, halves/panel.py [left result] [right result] [output board]

The left half is at the top as drawn, the right one below it, turned over so that both show their upper side.
"""
import math, pickle
from build import *
from router import VIA, DRILL, d_pt
W = [EDGE - h.ox for h in HALVES]; H = FRONT - TOP; Y2 = H + GAP
def split(segs):
    """Cut a slanted track where a branch ends in its middle, a rounding error beside it: DRC would call that end loose."""
    segs = [list(s) for s in segs]
    for l, e in [(s[0], e) for s in segs for e in (s[1], s[2])]:
        for s in segs:
            a, z = s[1], s[2]
            if s[0] == l and a[0] != z[0] and a[1] != z[1] and min(math.dist(e, a), math.dist(e, z)) > .02 and d_pt(e, a, z) < .005: s[2] = e; segs.append([l, e, z, s[3]]); break
    return segs
def outline(edge):
    """Contour of two stacked boards with corner radius 2 joined by the tabs; edge(points) draws a segment or, with a middle point, an arc."""
    k = 2 - 2**.5
    def board(w, y0, y1, open_top, half):
        for y in (y0, y1):
            i = 1 if y == y0 else -1
            for x, j in ((0, 1), (w, -1)): edge((x + 2*j, y), (x, y + 2*i), (x + k*j, y + k*i))
        left, right, front, rear = [y0 + 2, y1 - 2], [y0 + 2, y1 - 2], [2, w - 2], [2, w - 2]; tabs = [v for t in TABS for v in (t - TAB/2, t + TAB/2)]
        (rear if open_top else front)[1:1] = tabs
        if SUNK:                                                      # both openings, with corners a 2 mm cutter can make
            q = 1; m = q*(1 - .5**.5); to = (lambda x: x - half.ox) if half.left else (lambda x: EDGE - x); s = 1 if half.left else -1
            (_, a, x, z), (u, _, v, d) = half.openings(); a, z, d = a - TOP + y0, z - TOP + y0, d - TOP + y0; out, x = to(half.ox), to(x)
            side = left if half.left else right; side[1:1] = [a, z]
            edge((out, a), (x - q*s, a)); edge((x - q*s, a), (x, a + q), (x - m*s, a + m)); edge((x, a + q), (x, z - q)); edge((x, z - q), (x - q*s, z), (x - m*s, z - m)); edge((x - q*s, z), (out, z))
            u, v = sorted((to(u), to(v))); rear[:] = sorted(rear + [u, v]); y = y0
            edge((u, y), (u, d - q)); edge((u, d - q), (u + q, d), (u + m, d - m)); edge((u + q, d), (v - q, d)); edge((v - q, d), (v, d - q), (v - m, d - m)); edge((v, d - q), (v, y))
        for xs, y in ((rear, y0), (front, y1)):
            for a, z in zip(xs[::2], xs[1::2]): edge((a, y), (z, y))
        for ys, x in ((left, 0), (right, w)):
            for a, z in zip(ys[::2], ys[1::2]): edge((x, a), (x, z))
    board(W[0], 0, H, False, HALVES[0]); board(W[1], Y2, Y2 + H, True, HALVES[1])
    for t in TABS:
        for x in (t - TAB/2, t + TAB/2): edge((x, H), (x, Y2))
def drawer(b):
    P0 = lambda p: vec(p[0] + 100, p[1] + 60)
    def edge(a, z, m=None):
        e = pcbnew.PCB_SHAPE(b); e.SetLayer(pcbnew.Edge_Cuts); e.SetWidth(mm(.1))
        if m: e.SetShape(pcbnew.SHAPE_T_ARC); e.SetArcGeometry(P0(a), P0(m), P0(z))
        else: e.SetShape(pcbnew.SHAPE_T_SEGMENT); e.SetStart(P0(a)); e.SetEnd(P0(z))
        b.Add(e)
    return edge
def bites(b):
    for i, t in enumerate(TABS):
        for j, y in enumerate((H + .15, Y2 - .15)): f = load(LIB + ":MouseBites_5mm"); board_only(f, "MB%d" % (2*i + j + 1)); b.Add(f); f.SetPosition(vec(t + 100, y + 60))
def new_board(path):
    b = pcbnew.NewBoard(path); t = b.GetTitleBlock(); t.SetTitle("TypeTensor-2026"); t.SetRevision(VERSION); t.SetComment(0, "CC BY-NC-ND 4.0"); return b
def save(path, b):
    pcbnew.SaveBoard(path, b); t = open(path).read(); assert '(paper "A4")' in t; open(path, "w").write(t.replace('(paper "A4")', '(paper "A2")', 1))
if __name__ == "__main__":
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(OUT, NAME + ".kicad_pcb"); b = new_board(out)
    for i, half in enumerate(HALVES):
        pl = Placed(b, half); segs, vias = pickle.load(open(os.path.join(BUILD, "routes-half-%s.pkl" % half.name), "rb"))[int(sys.argv[1 + i]) if len(sys.argv) > 1 + i else 0][3]
        ox, oy = half.ox, TOP; un = lambda p: (p[0] + ox, p[1] + oy)
        for net, s in tracks(half).items():
            if str(pl.node(net).GetNetname()) not in segs:
                for l, a, z, w in split(s): pl.track(pl.node(net), l, a, z, 2*w)
        for net, s in segs.items():
            for l, a, z, w in split(s): pl.track(b.FindNet(net), l, un(a), un(z), 2*w)
        for net, vs in vias.items():
            for v in vs: pl.via(b.FindNet(net), un(v), VIA, DRILL)
        for it in pl.items:
            if half.left: it.Move(vec(-ox, -TOP))
            else: it.Flip(P(0, 0), LR); it.Move(vec(EDGE, Y2 - TOP))
    outline(drawer(b)); bites(b); save(out, b); print("panel %.2f x %.2f mm" % (max(W), Y2 + H)); sys.stdout.flush(); os._exit(0)
