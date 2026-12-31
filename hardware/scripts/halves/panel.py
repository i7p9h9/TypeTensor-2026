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
    def board(w, y0, y1, open_top):
        far = y0 if open_top else y1; near = y1 if open_top else y0
        for y in (y0, y1):
            i = 1 if y == y0 else -1
            for x, j in ((0, 1), (w, -1)): edge((x + 2*j, y), (x, y + 2*i), (x + k*j, y + k*i))
        edge((0, y0 + 2), (0, y1 - 2)); edge((w, y0 + 2), (w, y1 - 2)); edge((2, near), (w - 2, near))
        xs = [2] + [v for t in TABS for v in (t - TAB/2, t + TAB/2)] + [w - 2]
        for a, z in zip(xs[::2], xs[1::2]): edge((a, far), (z, far))
    board(W[0], 0, H, False); board(W[1], Y2, Y2 + H, True)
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
