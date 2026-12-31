"""Check the case against stand-ins for the real parts: nothing may overlap, at rest, with the keys pressed or during assembly.

It proves only that the case fits the numbers in params.py and on the board, not that those numbers are right.
"""
import sys
from case import *
bad = []
def common(a, b):
    r = a & b
    return 0 if r is None else sum(s.volume for s in r.solids()) if hasattr(r, "solids") else sum(s.volume for q in r for s in q.solids())
def test(what, a, b, limit=.01):
    v = common(a, b)
    if v > limit: bad.append(what); print("OVERLAP  %-48s %.2f mm3" % (what, v))
def gap(a, b): return a.distance_to(b)
def thinnest(part, name):
    """Walls and floor or roof probed with straight lines every millimetre or two: the thinnest plastic met."""
    import tempfile, vtk
    f = tempfile.NamedTemporaryFile(suffix=".stl"); export_stl(part, f.name, .02, .2); r = vtk.vtkSTLReader(); r.SetFileName(f.name); r.Update(); t = vtk.vtkOBBTree(); t.SetDataSet(r.GetOutput()); t.BuildLocator()
    b = part.bounding_box(); worst = (9, None); p = vtk.vtkPoints(); steps = lambda a, z, d: [a + d*(i + .37) for i in range(int((z - a)/d))]
    lines = [((x, b.min.Y - 1, z), (x, b.max.Y + 1, z)) for x in steps(b.min.X + 4, b.max.X - 4, 1) for z in steps(0, b.max.Z, .5)] + [((b.min.X - 1, y, z), (b.max.X + 1, y, z)) for y in steps(b.min.Y + 4, b.max.Y - 4, 1) for z in steps(0, b.max.Z, .5)]
    lines += [((x, y, -1), (x, y, b.max.Z + 1)) for x in steps(b.min.X, b.max.X, 2) for y in steps(b.min.Y, b.max.Y, 2)]
    for a, z in lines:
        t.IntersectWithLine(a, z, p, None); q = [p.GetPoint(i) for i in range(p.GetNumberOfPoints())]
        if len(q) % 2: continue
        for u, v in zip(q[::2], q[1::2]):
            d = sum(abs(i - j) for i, j in zip(u, v))
            if .005 < d < worst[0]: worst = (d, tuple(round(i, 1) for i in u))
    print("%s: thinnest plastic %.2f mm at %s" % (name, *worst))
    if worst[0] < .55: bad.append(name + " too thin")
def run(shift=None):
    for half in HALVES:
        c, n = Case(half), half.name; tray, cover = c.tray(), c.cover(); g, p = c.ghosts(), c.ghosts(True)
        if shift: cover = Pos(*shift)*cover
        test(n + ": tray / cover", tray, cover); thinnest(tray, n + " tray"); thinnest(cover, n + " cover")
        for k, s in g.items():
            test("%s: tray / %s" % (n, k), tray, s); test("%s: cover / %s" % (n, k), cover, s)
        for k, s in (("tray", tray), ("cover", cover), ("screws", g["screws"]), ("plate", g["plate"])): test("%s: %s / pressed caps" % (n, k), s, p["caps"])
        keys = list(g); above = [k for k in keys if k not in ("legs", "magnets")]
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                if {a, b} not in ({"switches", "plate"}, {"switches", "caps"}): test("%s: %s / %s" % (n, a, b), g[a], g[b])
        for up in (.5, 1, 2, 3, 5, 8, 12):                                  # the board goes into the tray, then the cover over it
            for k in above + ["legs"]: test("%s: tray / %s lifted %g" % (n, k, up), tray, Pos(0, 0, up)*g[k])
            for k in above: test("%s: cover lifted %g / %s" % (n, up, k), Pos(0, 0, up)*cover, g[k])
        for i, up in ((.5, 0), (1, 0), (1.5, 0), (2, 0), (2.5, 0), (2.5, 1), (2.5, 3), (2.5, 6)): test("%s: tray / magnets %g mm short, %g up" % (n, i, up), tray, Pos(-i, 0, up)*g["magnets"])
        if common(tray, Pos(0, 0, .5)*cover) < .5: bad.append("beads"); print(n + ": the beads do not hold the cover")
        o = c.outside; w, h = USB_PLUG; plug = prism_x(o[0] - 20, c.ctrl[0] - USB_OUT, (AXIS - w/2 + .3, AXIS + w/2 - .3), (USB_Z - h/2 + .3, USB_Z + h/2 - .3))
        test(n + ": cover / USB plug", cover, plug); test(n + ": tray / USB plug", tray, plug)
        whole = place(Compound([tray, cover]), half); mate = place(Compound([tray, cover] + list(g.values())), half)
        test(n + ": sticks out past the joint", mate, Pos((50 if half.left else -50), 0, 0)*Box(100 - .002, 400, 100))
        for s in c.pillars + c.posts: assert c.clear(*s, (POST if s in c.posts else PILLAR)/2), ("support under a leg", s)
        caps = g["caps"]; print("%s: cover to caps %.2f, tray to pressed caps %.2f, screw heads to pressed caps %.2f, cover to battery %.2f, cover to controller %.2f mm" % (
            n, gap(cover, caps), gap(tray, p["caps"]), gap(g["screws"], p["caps"]), gap(cover, g["battery"]), gap(cover, g["controller"])))
        m = c.magnet_z; print("%s: magnets y %s, plastic below %.2f, above %.2f, to the joint %.2f mm" % (n, MAGNET_Y, m - MAGNET[1]/2 - MAGNET_FIT, SPLIT - m - MAGNET[1]/2 - MAGNET_FIT, MAGNET_SKIN))
    print("heights: board %.1f, plate %.1f, low cover %.1f, high cover %.1f, keycaps %.1f mm" % (Z1, ZP, LOW + ROOF, HIGH + ROOF, ZP + CAP_TOP))
run(eval(sys.argv[1]) if len(sys.argv) > 1 else None)
print("FAILED: %d" % len(bad) if bad else "ok: no overlaps"); sys.exit(bool(bad))
