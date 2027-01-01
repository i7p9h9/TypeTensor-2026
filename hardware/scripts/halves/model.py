"""Two different halves made as one panel. Geometry, nets and parts; all dimensions in mm.

BOARD=v15 to v19 in the environment picks the board. v0.16 has two openings in each half: the battery lies on the floor
of the case, the controller lies chip down with its parts inside the board. v0.17 is v0.16 with only the port left on the strip
beside the keys of the right half: indicators, R101 and C101 are in the rear corner. v0.18 has I2C
on both ports, with a transistor in each line that cuts it off while the half is switched off; Caps is the only indicator left.
v0.19 has no strip beside the keys: the board ends with the plate, the port is in the rear corner, most small parts are on the lower side.

Both halves are described in the same frame: the outer edge is on the left, the inner edge on the right, y grows toward
the user. That is the left half seen from above. The right half is seen from below, so the parts that face up there are
on the back; panel.py turns it over.
"""
import json, os, sys, uuid
HERE = os.path.dirname(os.path.abspath(__file__)); HW = os.path.dirname(os.path.dirname(HERE)); BUILD = os.path.join(HW, "build")
sys.path.insert(0, os.path.dirname(HERE))
BOARD = os.environ.get("BOARD", "v15"); SUNK = BOARD in ("v16", "v17", "v18", "v19"); CORNER = BOARD in ("v17", "v18"); BUS = BOARD in ("v18", "v19"); SLIM = BOARD == "v19"; assert SUNK or BOARD == "v15"
VERSION, NAME, LIB = "0." + BOARD[1:], "typetensor", "SplitOrtho"
if SUNK: BUILD = os.path.join(BUILD, BOARD); os.makedirs(BUILD, exist_ok=True)
OUT, PLATES = os.path.join(HW, "pcb-" + BOARD), os.path.join(HW, "plate-v14")   # the plates did not change
SYM_LIB, FP_LIB = os.path.join(HW, "lib", LIB + ".kicad_sym"), os.path.join(HW, "lib", LIB + ".pretty")
KICAD = os.environ.get("KICAD_SHARE", "/Applications/KiCad/KiCad.app/Contents/SharedSupport")
ROWS, PITCH, X0 = 6, 19.0, 25.0                      # X0: left border of column 0
TOP, FRONT, EDGE = -22.0, 114.0, 157.5 if SLIM else 163.85              # rear, front and inner edge of the boards
PLATE_EDGE = 157.5
AXIS = -9.6 if SUNK else TOP + 11.176                 # long axis of the controller
R = [PITCH*(r + .5) - 2.6 for r in range(ROWS)]      # row tracks
WIDE = [(5, 3), (5, 5)]                              # (row, left column) of the 2u keys in the front row: Alt, Space
PINS = {1: "P0.06", 2: "P0.08", 3: "GND", 4: "GND", 5: "P0.17", 6: "P0.20", 7: "P0.22", 8: "P0.24", 9: "P1.00", 10: "P0.11",
        11: "P1.04", 12: "P1.06", 24: "RAW", 23: "GND", 22: "RST", 21: "VCC", 20: "P0.31", 19: "P0.29", 18: "P0.02",
        17: "P1.15", 16: "P1.13", 15: "P1.11", 14: "P0.10", 13: "P0.09"}
GAP, TAB, PLATE_TABS = 2.0, 5.0, (10, 45, 80, 130)     # break-off tabs between the halves: x of their middle, from the left edge of the panel
TABS = (5, 116.5, 126.5) if SLIM else (10, 122.85, 132.85) if SUNK else PLATE_TABS
BATTERY = (45.2, TOP, 138.6, -1.7) if SUNK else (45.0, -21.2, 138.6, -1.0)      # room for one long cell or two 602045 in a row; in v0.16 an opening
WINDOW = 6.5                                         # v0.16: half width of the opening between the pin rows of the controller
LED_X, LED_Y = {1: 150.9, 2: 153.7, 3: 156.5}, -18.4    # v0.17: indicators of the right half
SMD = "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder"

# v0.19: x, y, angle, on the upper side. The lower side is free between the pins of the corner and in the rear half of every key.
PORT_XY = (EDGE - 2.67, -17.35, 90)
SPOTS = {"J4": (*PORT_XY, True), "SW61": (146.2, TOP + 2.4, 180, True), "J3": (148.71, -14, 90, True), "SW62": (149.65, -7.8, 90, True), "SW60": (5.8, 87.2, 90, False),
         "R1": (143.6, -10.8, 180, False), "F1": (143.4, -4.4, 0, False), "C1": (152.72, -7.8, 90, False), "D62": (151.5, .9, 0, False),
         "Q1": (149.2, 4.9, 0, False), "R2": (154.9, 3.7, 0, False), "R4": (154.9, 6.1, 0, False), "Q2": (124.1, 4.6, 0, False), "R3": (129.6, 3.4, 0, False), "R5": (129.6, 5.8, 0, False),
         "J104": (*PORT_XY, False), "J103": (151.25, -14, 90, True), "LED101": (150.9, -18.4, 270, True), "R106": (150.9, -18.4, 270, False),
         "F101": (143.2, -17.2, 180, False), "R101": (143.6, -10.8, 0, False), "C101": (152.7, -9.5, 90, False), "Q101": (142.6, -4.6, 0, False), "Q102": (148.6, -4.6, 0, False),
         "R102": (147.9, -7.6, 0, False), "R103": (149.6, -10.6, 0, False), "R104": (147, 4.2, 0, False), "R105": (152, 4.2, 0, False)}
class Half:
    def __init__(self, left):
        self.left, self.name, self.pre, self.base = left, "left" if left else "right", "L_" if left else "R_", 0 if left else 100
        self.first = -1 if left else -2; self.cols = list(range(self.first, 7)); self.ox = 22.8 + PITCH*self.first
        # Tall 2u keys: (column, upper row, side on which pin 1 and the stabilizer wire lie)
        self.tall = [(6, 1, 1), (6, 3, 1)] + ([(0, 3, -1)] if left else [(-2, 2, 1)])
        gone = {(r + 1, c) for c, r, _ in self.tall} | {(r, c + 1) for r, c in WIDE}
        self.cells = [(r, c) for r in range(ROWS) for c in self.cols if (r, c) not in gone]
        c = [self.col(c) for c in self.cols]
        # Net of every hole; holes are numbered as the pins of the left module. The right one lies the other way up: pin n is in hole 25 - n.
        h = dict(zip(range(5, 13), c)); h.update({16 + i: "ROW%d" % (i + 1) for i in range(5)}); h[13] = "ROW0"
        if left: h.update({14: "DET", 15: "INT", 1: "SDA", 2: "SCL", 3: "GND", 4: "GND", 21: "VCC", 22: "RST", 23: "GND", 24: "VBAT_SW"})
        else: h.update({14: c[8], 15: "CAPS", 23: "NUM", 24: "LANG", 1: "VBAT_SW", 2: "GND", 3: "RST", 4: None, 21: "GND", 22: "GND"})
        if SUNK:                                         # chip down: the rows change places, and with them the power pins
            if left: h = {1: "VBAT_SW", 2: "GND", 3: "RST", 4: "VCC", 22: "GND", 21: "GND", 24: "SDA", 23: "SCL", 20: "INT", 19: "DET", **{5 + i: "ROW%d" % (5 - i) for i in range(6)}, 11: "COL0", 12: "COL1", **{13 + i: "COL%d" % (2 + i) for i in range(6)}}
            else: h = {24: "VBAT_SW", 23: "GND", 22: "RST", 21: None, 3: "GND", 4: "GND", **{n: "ROW%d" % (5 - i) for i, n in enumerate((1, 2, 5, 6, 7, 8))}, **{9 + i: "COL%d" % i for i in range(9)}, 18: "LANG", 19: "NUM", 20: "CAPS"}
        if BUS and not left:                             # I2C on pins fit for fast signals, away from those with P0.02, P0.29 and the like
            h = {24: "VBAT_SW", 23: "GND", 22: "RST", 21: "VCC", 20: "CAPS", 19: "ROW0", 3: "GND", 4: "GND", **{n: "ROW%d" % (5 - i) for i, n in enumerate((1, 2, 5, 6, 7))}, 8: "SDA", 9: "SCL", **{10 + i: "COL%d" % i for i in range(9)}}
        self.turned = left == SUNK                       # pin n is in hole 25 - n
        self.holes = h; self.pins = {n: h[25 - n if self.turned else n] for n in PINS}
        self.port = ("LINK", "GND", "SDA_X" if left or BUS else None, "SCL_X" if left or BUS else None, "GND", "LINK")
        self.screws = [(X0 + PITCH*c, PITCH*r) for c, r in [(1, 1), (6, 1), (0, 3), (4, 3), (1, 5), (5, 5)] + ([(-1, 5)] if left else [(-1, 1), (-2, 5)])]
        self.led = [("CAPS", 1), ("NUM", 2), ("LANG", 3)][:1 if BUS else 3] if not left else []
    def col(self, c): return "COL%d" % (c - self.first)
    def number(self, r, c): return self.base + r*len(self.cols) + c - self.first + 1
    def net(self, n): return self.pre + n
    def ref(self, kind, n): return "%s%d" % (kind, self.base + n)
    def kind(self, r, c):
        """"1u", "wide" or the side of a tall key."""
        return next((s for a, q, s in self.tall if (q, a) == (r, c)), "wide" if (r, c) in WIDE else "1u")
    def key_xy(self, r, c):
        k = self.kind(r, c); x, y = X0 + PITCH*(c + .5), PITCH*(r + .5)
        return (x + PITCH/2, y) if k == "wide" else (x, y) if k == "1u" else (x, y + PITCH/2)
    def pins_xy(self, r, c):
        """Pins 1 and 2 of the switch in this frame."""
        x, y = self.key_xy(r, c); k = self.kind(r, c); m = -1 if self.left else 1
        if k in ("1u", "wide"): return (x, y + 5.9), (x + 5*m, y + 3.8)
        return (x + 5.9*k, y), (x + 3.8*k, y - 5*m*k)
    def diode_xy(self, r, c):
        """Upright, cathode toward the rear, to the right of its key."""
        x, y = X0 + PITCH*(c + 1), R[r] + 2.05
        if (r, c) in WIDE: x, y = self.key_xy(r, c); return x - 8, y - 2.3
        if r == 0: y += .65                          # clears the column fan
        if self.left and c == -1 and r in (3, 4): x -= 1.5    # clears the stabilizer of the tall Shift
        if not self.left and (r, c) == (2, -2): x += .9
        if c == 5: x -= 1.1                          # columns 5 and 6 share a gap
        if c == 6: x = X0 + PITCH*6 + 1
        return x, y
    def tab_keep(self):
        """No copper where a tab breaks off: 1.5 mm deep and 1 mm to each side."""
        y0, y1 = (FRONT - 1.5, FRONT) if self.left else (TOP, TOP + 1.5)
        return [(x - TAB/2 - 1, y0, x + TAB/2 + 1, y1) for x in ((self.ox + t) if self.left else (EDGE - t) for t in TABS)]
    def openings(self):
        """v0.16: openings that reach the edge, for the controller at the outer edge and for the battery at the rear one."""
        return [(self.ox, AXIS - WINDOW, self.ox + 34.2, AXIS + WINDOW), BATTERY] if SUNK else []
    def cuts(self):
        """Board openings for the plate-mounted stabilizers: x0, y0, x1, y1."""
        res = []
        for r, c in WIDE:
            x, y = self.key_xy(r, c); res += [box for e in (-1, 1) for box in ((x + min(9.35*e, 14.65*e), y - 3.2, x + max(9.35*e, 14.65*e), y + 2.3), (x + min(10*e, 14*e), y - 9, x + max(10*e, 14*e), y - 5.5))]
        for c, r, s in self.tall:
            x, y = self.key_xy(r, c)
            for e in (-1, 1):
                for a, z, p, q in ((-2.3, 3.2, 9.35, 14.65), (5.5, 9, 10, 14)):
                    xs, ys = sorted((x + s*a, x + s*z)), sorted((y + e*p, y + e*q)); res.append((xs[0], ys[0], xs[1], ys[1]))
        return res
    def notches(self):
        """Those of the cuts that reach the inner edge and are part of the outline: v0.19 only."""
        return [c for c in self.cuts() if c[2] > EDGE - .01]
    def parts(self):
        """(ref, symbol library, symbol, value, footprint, {pin: net}, x, y, angle, on the back)"""
        u, res = not self.left, []; fp = lambda n: LIB + ":" + n; up = lambda a: a
        dio = fp("D_SOD-123_DO-35_Reversible")
        for r, c in self.cells:
            n, k = self.number(r, c), self.kind(r, c); a = {"1u": 0, "wide": 0}.get(k, 90*k if k in (1, -1) else 0); node = "K%d" % n
            res.append(("SW%d" % n, "Switch", "SW_Push", "Choc v1" + ("" if k == "1u" else " 2u"), fp("Choc_V1"), {"1": self.col(c), "2": node}, *self.key_xy(r, c), a, u))
            res.append(("D%d" % n, "Device", "D", "1N4148W", dio, {"1": "ROW%d" % r, "2": node}, *self.diode_xy(r, c), -90, False))
        f = self.ref
        res.append((f("U", 1), LIB, "nice_nano", "nice_nano", fp("nice_nano_Down" if SUNK else "nice_nano_Single"), {str(n): v for n, v in self.pins.items()}, self.ox + .52, AXIS, 90, u))
        res += [(f("SW", 60), "Switch", "SW_SPDT", "MSK12C02", fp("MSK12C02"), {"1": "VBAT_SW", "2": "VBAT", "3": None}, 144.5, TOP + 2, 180, u),
                (f("F", 1), "Device", "Polyfuse", "0.35A hold", "Fuse:Fuse_1812_4532Metric_Pad1.30x3.40mm_HandSolder", {"1": "VBAT", "2": "VBAT_F"}, 151, -9, 0, u),
                (f("R", 1), "Device", "R", "4R7 1W", "Resistor_SMD:R_2512_6332Metric_Pad1.40x3.35mm_HandSolder", {"1": "VBAT_F", "2": "LINK"}, 159, -9, 0, u),
                (f("C", 1), "Device", "C", "10u, optional", "Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder", {"1": "LINK", "2": "GND"}, 160.6, 53.5, 90, u),
                *((f("J", n), "Connector_Generic", "Conn_01x02", "Battery", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", {"1": "VBAT", "2": "GND"}, 142.5 if self.left else 145.04, y, 90, u) for n, y in ((1, -14), (2, -7.6))),
                (f("J", 3), "Connector_Generic", "Conn_01x02", "Reset", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", {"1": "RST", "2": "GND"}, 150.4 if self.left else 152.94, -14, 90, u),
                (f("J", 4), "Connector_Generic", "Conn_01x06", "Inner edge", fp("Port_1x06"), {str(i + 1): n for i, n in enumerate(self.port)}, 161.18, 31.72, 90, False)]
        if self.left:
            res += [("SW61", "Switch", "SW_SP3T", "SK13D07VG4", fp("SK13D07"), {"1": "INT", "2": "DET", "3": "GND", "4": None}, 155.8, TOP + 2.4, 180, False),
                    ("SW62", "Switch", "SW_Push", "Pair", fp("Tact_3x6_2pin"), {"1": "COL7", "2": "K62"}, 159.1, -14, 180, False),
                    ("D62", "Device", "D", "1N4148W", dio, {"1": "ROW5", "2": "K62"}, 143.55, -3.4, 0, False)]
            res += [(n, "Device", "R", v, SMD, {"1": a, "2": b}, x, -4.4, 0, False) for n, v, a, b, x in (("R4", "4k7", "VCC", "SDA", 150.2), ("R2", "330", "SDA", "SDA_Q" if BUS else "SDA_X", 154), ("R3", "330", "SCL", "SCL_Q" if BUS else "SCL_X", 157.8), ("R5", "4k7", "VCC", "SCL", 161.6))]
        if BUS:                                          # source toward the controller, drain toward the port, gate on the 3.3 V of this half
            res += [(f("Q", i), "Transistor_FET", "Q_NMOS_GSD", "BSS138", "Package_TO_SOT_SMD:SOT-23_Handsoldering", {"1": "VCC", "2": n + "_Q", "3": n + "_X"}, *xy, 0, u) for i, n, xy in ((1, "SDA", (160.6, 4) if self.left else (157.55, -18.4)), (2, "SCL", (160.6, 9) if self.left else (157.55, -13.8)))]
            if not self.left: res += [(f("R", i), "Device", "R", v, SMD, {"1": a, "2": b}, 161.6, y, 90, u) for i, v, a, b, y in ((2, "330", "SDA", "SDA_Q", -18.3), (3, "330", "SCL", "SCL_Q", -13.2), (4, "4k7", "VCC", "SDA", -8.1), (5, "4k7", "VCC", "SCL", -3))]
        for net, i in self.led:
            y = 4 + 5.2*(i - 1)
            res += [("R%d" % (105 + i), "Device", "R", "1k5", SMD, {"1": net, "2": "LED%d" % i}, 160.7, y, 0, False),
                    ("LED%d" % (100 + i), "Device", "LED", net, "LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder", {"1": "GND", "2": "LED%d" % i}, 160.7, y, 180, True)]
        if CORNER and not self.left:                     # rear corner, nothing beyond the plate; the resistors lie below their indicators, C101 below R101
            spots = {"F101": (150.8, -5.78, 90), "R101": (155.4, -4.96, 270), "C101": (155.4, -4.96, 90)}
            for i, x in LED_X.items(): spots["LED%d" % (100 + i)] = (x, LED_Y, 270); spots["R%d" % (105 + i)] = (x, LED_Y, 90)
            res = [(*p[:6], *spots[p[0]], p[9] and p[0] != "C101") if p[0] in spots else p for p in res]
        if SLIM: res = [(*p[:6], *q[:3], q[3] != self.left) if (q := SPOTS.get(p[0])) else p for p in res]
        return res
HALVES = [Half(True), Half(False)]
def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL, "typetensor-v14/" + s))
