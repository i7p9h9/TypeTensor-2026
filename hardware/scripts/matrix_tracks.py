"""Matrix tracks laid out by hand: columns fan out along the rear edge on the back, rows run straight on the front.

The router keeps these and adds what is missing (tall spots next to the strip, row ends, power, ports).
"""
from common import *
F, B = 0, 1
W = .5
LANE = .68                               # pitch of the parallel column tracks between controller and keys
def poly(layer, pts, w=W): return [[layer, a, z, w/2] for a, z in zip(pts, pts[1:])]
def chamfer(pts, k):
    """Cut right angles at 45 degrees."""
    out = [pts[0]]
    for a, b, z in zip(pts, pts[1:], pts[2:]):
        u = lambda p: ((p[0] > b[0]) - (p[0] < b[0]), (p[1] > b[1]) - (p[1] < b[1])); ua, uz = u(a), u(z)
        out += [(b[0] + ua[0]*k, b[1] + ua[1]*k), (b[0] + uz[0]*k, b[1] + uz[1]*k)]
    return out + [pts[-1]]
def tracks(pin_xy):
    t = {}
    y_ = lambda r: PITCH_Y * (r + .5); cx = lambda c: STRIP + PITCH_X * (c + .5)
    for c in range(COLS):
        i = COLS - 1 - c; px, py = pin_xy(14 + c); rx, by = 22.9 + LANE*i, .75 + LANE*i
        x = cx(c) + (2.85 if c < 6 else -2.85)                 # between the centre post and a side post
        first = y_(0) + 5.9
        s = poly(B, chamfer([(px, py), (rx, py), (rx, by), (x, by), (x, first)], .6)[:1] + chamfer([(px, py), (rx, py), (rx, by), (x, by), (x, first)], .6)[1:], .4)
        for q in s:                                             # full width once clear of the fan
            if min(q[1][0], q[2][0]) > 28: q[3] = .2 if q[1][1] == q[2][1] else W/2
        if c in (1, 2, 3, 4): s += poly(B, [(x, first)] + [(x, y_(r) + 5.9) for r in range(1, ROWS)]); rows = range(ROWS)
        elif c == 0:
            s += poly(B, [(x, first), (x, y_(1) + 5.9), (x, y_(2) + 5.9), (x, 52.5), (39.9, 55.55), (39.9, y_(3)), (39.9, y_(4)), (39.9, 88.5), (x, 91.55), (x, y_(5) + 5.9)]); rows = (0, 1, 2, 5)
        elif c == 5:
            s += poly(B, [(x, first)] + [(x, y_(r) + 5.9) for r in range(1, 5)] + [(x, 88), (130.15, 91.3), (130.15, y_(5) + 5.9), (133, y_(5) + 5.9)]); rows = range(5)
        else:
            s += poly(B, [(x, first), (136.6, first), (134.95, first + 1.65), (134.95, 19.5), (136.1, 20.65)] + [(136.1, y_(r)) for r in range(1, 5)]); rows = (0,)
        for r in rows: s += poly(B, [(x, y_(r) + 5.9), (cx(c), y_(r) + 5.9)])
        t["COL%d" % c] = s
    for r in range(ROWS):
        y = y_(r) + ROW_DY; xs = [diode_xy(r, c)[0] for c in range(COLS if r < 5 else 5)]
        t["ROW%d" % r] = poly(F, [(x, y) for x in xs])
        if r == 5: t["ROW5"] += poly(F, [(115, y), (116.75, 94.65), (125, 94.65)])
        for c in range(COLS):
            if (r, c) in SKIP: continue
            x, an = cx(c), (diode_xy(r, c)[0], y + 4.1); ref = "D%d" % (r*COLS + c + 1)
            if (r, c) == (5, 5): s = poly(F, [(125, 98.75), (125, 99.8), (128, 102.8), (138, 102.8)])
            elif c == 0 and r in (3, 4): continue
            elif c == 6 and r: s = poly(F, [an, (an[0] + 3.5, an[1] + 3.5), (138.2, y_(r) + 5)])
            elif c == 6: s = poly(F, [an, (an[0] + 2.3, an[1] + 2.3), (x - 5, y_(r) + 3.8), (x + 5, y_(r) + 3.8)])
            else: s = poly(F, [an, (x + 7.3, an[1]), (x + 5, y_(r) + 3.8), (x - 5, y_(r) + 3.8)])
            t[ref, "2"] = s
    return t
