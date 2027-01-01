"""Matrix tracks laid out by formula: columns on the back, rows on the front. The router adds power, ports and controls."""
from model import *
F, B = 0, 1
def chamfer(pts, k=.6):
    out = [pts[0]]
    for a, b, z in zip(pts, pts[1:], pts[2:]):
        u = lambda p: ((p[0] > b[0]) - (p[0] < b[0]), (p[1] > b[1]) - (p[1] < b[1])); ua, uz = u(a), u(z)
        out += [(b[0] + ua[0]*k, b[1] + ua[1]*k), (b[0] + uz[0]*k, b[1] + uz[1]*k)]
    return out + [pts[-1]]
def hole_xy(half, n): return half.ox + 4.32 + 2.54*((n - 1) if n <= 12 else (24 - n)), AXIS + (7.62 if n <= 12 else -7.62)
def sunk_columns(half, put, cx, first):
    """v0.16: from the rear pins along the rear edge, down between controller and battery, then in front of the battery."""
    hole = {v: n for n, v in half.holes.items() if v}; rear = [c for c in half.cols if hole[half.col(c)] > 12]; front = [c for c in half.cols if hole[half.col(c)] <= 12]
    web = BATTERY[0] - .6 if half.left else half.ox + 38 + .55*len(rear); near = BATTERY[3] + (.6 if half.left else 1.28); step = .55
    for i, c in enumerate(reversed(rear)):                            # the last column takes the outermost path
        px, py = hole_xy(half, hole[half.col(c)]); k = len(rear) - 1 - i; x = cx(c) + (2.85 if c < 6 else -2.85); y = py if k == 0 else py - 1.2 - step*(k - 1)
        put(half.col(c), B, chamfer(([(px, py)] if k else []) + [(px, y), (web - step*i, y), (web - step*i, near + step*i), (x, near + step*i), (x, first)], .4), .35)
    if not half.left:                                                 # ground of the rear pins would be cut off by the lanes: it goes outside them
        px, py = hole_xy(half, 23); put("GND", B, chamfer([(px, py), (px, TOP + .7), (web + .7, TOP + .7), (web + .7, BATTERY[3] + .62), (142, BATTERY[3] + .62)], .4), .5)
    low = near + step*len(rear)
    for i, c in enumerate(reversed(front)):
        px, py = hole_xy(half, hole[half.col(c)]); x = cx(c) + 2.85; y = low + step*i
        if c == half.cols[0]: y = low + step*(len(front) - 1)
        put(half.col(c), B, chamfer([(px, py), (px, y), (x, y), (x, first)], .4), .35)
def sunk_signals(half, put):
    """v0.16: the other nets of the rear pins take the same way on the front, up to the inner end of the battery."""
    hole = {v: n for n, v in half.holes.items() if v}; nets = ("SDA", "SCL", "INT", "DET") if half.left else ("VBAT_SW", "RST", "VCC", "CAPS", "ROW0") if BUS else ("VBAT_SW", "RST", "CAPS", "NUM", "LANG")
    drop = 0 if half.left else 1.25; web = BATTERY[0] - .6 if half.left else 27.4; near = BATTERY[3] + .67; q = .65 if drop else 0      # the right half has a tab at the rear edge
    for i, net in enumerate(nets):
        px, py = hole_xy(half, hole[net]); d = .57*i + (q if i else .15 if drop else 0); w = .6 if net == "VBAT_SW" else .35; y = TOP + .6 + d; x = 19.4 - .24*i; e = .57*i + (.15 if drop and i else 0)
        put(net, F, chamfer([(px, py), (px, y)] + ([(x, y), (x + drop, y + drop)] if drop else []) + [(web - e, y + drop), (web - e, near + e), *(((half.diode_xy(0, 6)[0], near + e), (half.diode_xy(0, 6)[0], R[0])) if net == "ROW0" else ((143.3 - .8*i, near + e), (143.3 - .3*i, near + e + .5*i), (144 if i else 143.8, near + e + .5*i)) if BUS and not half.left else ((141 - .8*i, near + e), (141 - .3*i, near + e + .5*i), (143 if i else 141.45, near + e + .5*i)))], .2), w)   # the ends fan out for the router
    if BUS and not half.left:                                         # from the front row, below the others; the router takes them over from there
        for net, y in (("SCL", 1.98), ("SDA", 2.55)): px, py = hole_xy(half, hole[net]); put(net, F, chamfer([(px, py), (px, y), (135, y)], .4), .35)
def tracks(half):
    """{net: [[layer, start, end, half width]]}"""
    t = {}; L = half.left
    def put(net, layer, pts, w=.5):
        for a, z in zip(pts, pts[1:]):
            if abs(a[0]-z[0]) + abs(a[1]-z[1]) > 1e-6: t.setdefault(net, []).append([layer, a, z, w/2])
    cx = lambda c: X0 + PITCH*(c + .5); cy = lambda r: PITCH*(r + .5); s = lambda r: cy(r) + 5.9; first = s(0)
    # --- columns
    for i, c in enumerate(half.cols[:8]):
        net = half.col(c); px, py = hole_xy(half, 5 + i); x = cx(c) + (2.85 if c < 6 else -2.85); lane = -1.5 + .68*(7 - i)
        if SUNK: continue
        put(net, B, [(px, py), (px, py + 1.6), (x, py + 1.6 + abs(x - px)), (x, first)] if i == 0 else chamfer([(px, py), (px, lane), (x, lane), (x, first)]), .4)
    if SUNK: sunk_columns(half, put, cx, first); sunk_signals(half, put)
    for c in half.cols:
        net = half.col(c); x = cx(c) + 2.85
        for r in range(ROWS):
            if (r, c) in half.cells and half.kind(r, c) == "1u": put(net, B, [(cx(c) + (2.85 if c < 6 else -2.85), s(r)), (cx(c), s(r))])
        if c == 6:                                                    # between the stabilizer openings, around the pins of the tall keys
            m, p = cx(6) + 4.35, cx(6) + 5.9
            put(net, B, [(cx(6), first), (m - 1.65, first), (m, first + 1.65), (m, 29.5), (p, 31.05), (p, 45), (m, 46.55), (m, 67.5), (p, 69.05), (p, 76)])
        elif c == -2:
            put(net, B, [(x, first), (x, 38), (.85, 39.5), (.85, 48.5), (2.4, 50.05), (2.4, 64), (.85, 65.55), (.85, 73.5), (x, 75), (x, s(5))])
        elif c == 0 and L:
            put(net, B, [(x, first), (x, 54.5), (39.5, 56.65), (39.5, 94.9), (x, 97.05), (x, s(5))]); put(net, B, [(39.5, 73.4), (31.2, 73.4), (28.6, 76)])
        elif c in (3, 5): put(net, B, [(x, first), (x, 94), (x + 3.8, 97.8), (x + 3.8, s(5)), (x + 6.65, s(5))])
        else: put(net, B, [(x, first), (x, s(5 if c != 4 else 4))])
    # --- switch to diode
    for r, c in half.cells:
        net = "K%d" % half.number(r, c); x, y = half.key_xy(r, c); k = half.kind(r, c); p2 = half.pins_xy(r, c)[1]; an = (half.diode_xy(r, c)[0], R[r] + 4.1)
        if k == "wide": pts = [(x - 8, y - .25), (x - 8, y + .8), (x - 5, y + 3.8), p2]
        elif k == "1u": pts = [an, (an[0] + 2.3, an[1] + 2.3), (x - 5, y + 3.8), p2] if c == 6 else [an, (x + 7.3, an[1]), (x + 5, y + 3.8), p2]
        elif c == 6 and L: pts = [an, (an[0], an[1] + 3), (an[0] + 7.6, y + 2.6), (x + 1.4, y + 2.6), p2]
        elif c == 6: pts = [an, (x - 3.1, y - 2.6), (x + 1.4, y - 2.6), p2]
        elif c == 0: pts = [p2, (33.1, 73.4), (36, 73.4), (41.4, 68), an]
        else: pts = [p2, (2.9, 52), (5.9, 49), an]
        put(net, F, pts)
    # --- rows
    D = lambda r, c: half.diode_xy(r, c)[0]
    span = lambda r, a, z: put("ROW%d" % r, F, [(D(r, a), R[r]), (D(r, z), R[r])])
    e = half.cols[0]
    for r in (0, 1): span(r, e, 6)
    if L: span(2, e, 5); span(3, 1, 6); span(4, 1, 5)
    else: span(2, e, 5); span(3, -1, 6); span(4, e, 5)
    span(5, e, 2); put("ROW5", F, [(D(5, 2), R[5]), (D(5, 2) + 1.75, R[5] - 1.75), (D(5, 5), R[5] - 1.75)])
    def lane(r, d, *rest):                                            # between the pin rows toward the outer edge and along it
        px, py = hole_xy(half, 15 + r); x = half.ox + 2.95 - d
        if SUNK:                                                      # straight from the front row, the outermost hole takes the outermost lane
            px, py = hole_xy(half, next(n for n, v in half.holes.items() if v == "ROW%d" % r)); y0 = 1.8 - d
            put("ROW%d" % r, F, chamfer([(px, py), (px, y0), (x, y0), (x, rest[0])])[:-1] + [(x, rest[0])] + list(rest[1:]), .35); return
        put("ROW%d" % r, F, chamfer([(px, py), (px, AXIS - d), (x, AXIS - d), (x, rest[0])])[:-1] + [(x, rest[0])] + list(rest[1:]), .35)
    ox = half.ox; y = R
    lane(1, 0, y[1] - 1, (ox + 3.95, y[1]), (D(1, e), y[1]))
    lane(4, 1.8, y[4] - 1, (ox + 2.15, y[4]), (D(4, e), y[4])); lane(5, 2.4, y[5] - 1, (ox + 1.55, y[5]), (D(5, e), y[5]))
    if L:
        lane(2, .6, y[2] - 1, (ox + 3.35, y[2]), (D(2, e), y[2])); q = 56.34; d = D(3, -1)
        lane(3, 1.2, 52.6, (9.29, q), (d - 3.86, q), (d, q + 3.86), (d + 3, q + 3.86), (d + 6.86, q), (36.44, q), (44, y[3]), (D(3, 1), y[3])); put("ROW3", F, [(d, q + 3.86), (d, y[3])])
        put("ROW4", F, [(D(4, -1), y[4]), (27.3, 79.1), (38, 79.1), (41.8, y[4]), (D(4, 1), y[4])])
    else:
        lane(2, .6, 39.3, (ox + 3.35, 40.3), (4.6, 40.3), (6.9, 42.6), (6.9, y[2])); lane(3, 1.2, 59.1, (ox + 2.75, 60.1), (8, 60.1), (11.8, y[3]), (D(3, -1), y[3]))
    return t
