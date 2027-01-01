"""Draft case for both halves, made from the dimensions of the board: python case/case.py (build123d)

Both halves are drawn in the frame of hardware/scripts/halves/model.py with y pointing away from the user: the outer
edge is on the left. The right half is mirrored at the end. z = 0 is the underside of the case.
"""
import json, os, sys
if os.environ.get("CASE") in ("sunk", "slim"): os.environ["BOARD"] = {"sunk": "v16", "slim": "v19"}[os.environ["CASE"]]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "hardware", "scripts", "halves")]
from model import HALVES, EDGE, TOP, FRONT, PITCH, X0, PLATE_EDGE, AXIS, BATTERY, BUILD
from build123d import *
from params import *
BOARD = json.load(open(os.path.join(BUILD, "case-board.json")))
Z0 = FLOOR + BELOW; Z1 = Z0 + PCB; ZP = Z1 + SPACER + PLATE          # lower and upper side of the board, top of the plate
RIM_Z = ZP + RIM; SPLIT = Z1                                         # the cover starts level with the board
LOW = Z1 + max(BATTERY_H + SWELL, PORT[1] + .4, SLIDER_H + .4, PAIR_H + .4); HIGH = Z1 + SOCKET + HEADER + CTRL_PCB + max(USB[1] + .5, USB[1]/2 + USB_PLUG[1]/2)
if SUNK:                                                             # low over battery and controller, higher at the inner end with its switches and the port
    HIGH = Z1 + max(PORT[1], SLIDER_H, PAIR_H) + .4
    LOW = max(FLOOR + BATTERY_H + SWELL, Z1 + SOCKET + CTRL_PCB + PIN_TOP + .3)
if 0 < HIGH - LOW < 1: LOW = HIGH                                      # no step for less than a millimetre
USB_Z = Z1 + SOCKET - USB[1]/2 if SUNK else Z1 + SOCKET + HEADER + CTRL_PCB + USB[1]/2
STEP_X = 139.0 if SLIM else 137.0                                                       # sunk: the higher part of the cover starts here
PORT_Y = -11.0 if SLIM else 31.72 + 2.54*2.5
PORT_X = 153.2 if SLIM else 159.2                                    # inner end of the connector
SLIDER_X = 146.2 if SLIM else 155.8
PAIR = (149.65, -7.8, 1.75, 3) if SLIM else (159.1, -14, 3, 1.75)     # x, y and half sizes
SIDE = (5.8, 87.2)                                                   # slim: power switch of the left half, at the outer edge on the lower side
SKIRT_Y, ARM_X = (-.9, .1), (158.1, 159.1)                           # edges of the cover next to the keys

def box(x0, y0, z0, x1, y1, z1):
    """y as on the board, toward the user."""
    return Pos((x0 + x1)/2, -(y0 + y1)/2, (z0 + z1)/2)*Box(x1 - x0, y1 - y0, z1 - z0)
def rod(x, y, z0, z1, d): return Pos(x, -y, (z0 + z1)/2)*Cylinder(d/2, z1 - z0)
def prism(b, r, z0, z1):
    x0, y0, x1, y1 = b
    return Pos((x0 + x1)/2, -(y0 + y1)/2, z0)*extrude(RectangleRounded(x1 - x0, y1 - y0, r), z1 - z0)
def grow(b, d): return b[0] - d, b[1] - d, b[2] + d, b[3] + d

class Case:
    def __init__(self, half):
        self.half, self.data = half, BOARD[half.name]; ox = self.ox = half.ox
        self.inside = (ox - GAP, TOP - GAP, EDGE + GAP, FRONT + GAP); a = self.inside
        self.outside = (a[0] - WALL, a[1] - WALL, a[2] + INNER_WALL, a[3] + WALL)
        self.ctrl = (ox + .52, AXIS - 9, ox + 33.52, AXIS + 9); self.high_x = self.ctrl[2] + .6
        self.usb_in = max(0, ox - GAP - (self.ctrl[0] - USB_OUT) + .3)        # relief in the wall, so that the shell passes it from above
        self.low = []                                                         # slim: parts on the lower side: x0, y0, x1, y1, height
        for n, p in self.data["parts"].items() if SLIM else ():
            if p[2] or n[0] not in LOW_H or n[0] == "D" and n != "D62": continue
            q = [(x - w, y - v, x + w, y + v) for m, x, y, w, v, _ in self.data["pads"] if m == n]
            self.low.append((min(i[0] for i in q), min(i[1] for i in q), max(i[2] for i in q), max(i[3] for i in q), LOW_H[n[0]]))
        self.side = SLIM and half.left
        if self.side: self.low.append((SIDE[0] - 1.35, SIDE[1] - 3.35, SIDE[0] + 1.35, SIDE[1] + 3.35, POWER_H))
        self.posts = half.screws; self.pillars = self.find_pillars()
    def clear(self, x, y, r):
        """Room around a support under the board: no leg, no pad, no opening for a stabilizer."""
        far = lambda dx, dy: (max(dx, 0)**2 + max(dy, 0)**2)**.5
        if any(far(abs(x - px) - w, abs(y - py) - h) < r + .5 for _, px, py, w, h, _ in self.data["pads"]): return False
        if any(far(abs(x - p[0]) - .9, abs(y - p[1]) - 1.9) < r + .4 for n, p in self.data["parts"].items() if n[0] == "D"): return False
        return not any(far(max(a - x, x - c), max(b - y, y - d)) < r for a, b, c, d in self.half.cuts() + self.half.openings() + [i[:4] for i in self.low])
    def find_pillars(self):
        """Plain supports, as evenly spread as the legs allow: first the strip with the electronics, then between the keys."""
        res = []; near = lambda x, y, pts, d: any((x - a)**2 + (y - b)**2 < d*d for a, b in pts)
        x0, x1 = self.ox + 6, EDGE - 5
        spots = [(x0 + i, y) for i in range(0, int(x1 - x0) + 1) for y in ((-19.5, -13, -10, -7, 1.5) if SUNK else (-13, -10, -7))] + [(X0 + PITCH*c, PITCH*r) for r in range(1, 6) for c in range(self.half.first + 1, 7)]
        for x, y in spots:
            if self.clear(x, y, PILLAR/2) and not near(x, y, res, 26) and not near(x, y, self.posts, 26 if y > 0 else 12): res.append((x, y))
        return res
    def region(self, d, z0, z1):
        """Plan of the cover, an L behind and beside the keys, drawn d inside its edges at the keys."""
        o = grow(self.outside, 1)
        if SLIM: return box(o[0], o[1], z0, o[2], SKIRT_Y[1] - d, z1)
        return box(o[0], o[1], z0, o[2], SKIRT_Y[1] - d, z1) + box(ARM_X[0] + d, o[1], z0, o[2], o[3], z1)
    def ring(self, a, b, z0, z1): return prism(grow(self.inside, b), CORNER + max(b, 0), z0, z1) - prism(grow(self.inside, a), CORNER + max(a, 0), z0 - 1, z1 + 1)
    def beads(self, extra=0):
        d, e = 2*(BEAD + extra), TONGUE; z = SPLIT + 1.5; a = self.inside; L = 5 + extra; s = []
        for x in (self.ox + 48, 90, 128): s.append(Pos(x, -(a[1] - e), z)*Rot(0, 90, 0)*Cylinder(d/2, 2*L))
        if SLIM: s.append(Pos(154, -(a[1] - e), z)*Rot(0, 90, 0)*Cylinder(d/2, 2*(2.5 + extra)))
        for x, y in ((a[0] - e, -3.1),) + (() if SLIM else ((a[2] + e, 22), (a[2] + e, 58), (a[2] + e, 96))):
            n = 2 + extra if x == a[0] - e else L; s.append(Pos(x, -y, z)*Rot(90, 0, 0)*Cylinder(d/2, 2*n))
        return Compound(s)
    def usb_hole(self):
        if SUNK: return box(self.outside[0] - 1, AXIS - USB_PLUG[0]/2, -1, self.inside[0] + .1, AXIS + USB_PLUG[0]/2, USB_Z + USB_PLUG[1]/2)      # the plug reaches down to the desk
        return prism_x(self.outside[0] - 1, self.inside[0] + .1, (AXIS - USB_PLUG[0]/2, AXIS + USB_PLUG[0]/2), (USB_Z - USB_PLUG[1]/2, USB_Z + USB_PLUG[1]/2))
    def openings(self):
        """Cut through the rear, outer and inner walls. The lower ones reach down to the split, so that the cover goes on from above."""
        a, o, h = self.inside, self.outside, self.half; s = SPLIT - .01
        res = [self.usb_hole(),
               box(a[0] - self.usb_in, AXIS - USB[0]/2 - .4, s, a[0] + .1, AXIS + USB[0]/2 + .4, USB_Z + USB[1]/2 + .4)]
        x = 144.5; res += [] if self.side else [box(x - POWER_KNOB/2 - .4, o[1] - 1, s, x + POWER_KNOB/2 + .4, a[1] + .1, SPLIT + POWER_H + .4),
                           box(x - 6, o[1] - 1, s, x + 6, o[1] + 1.2, SPLIT + 4.6)]                                   # room for a fingertip
        if h.left:
            w, _, z = SLIDER_KNOB; res.append(box(SLIDER_X - w/2 - .4, o[1] - 1, s, SLIDER_X + w/2 + .4, a[1] + .1, SPLIT + z + 1.6))
        res.append(box(a[2] - .1, PORT_Y - PORT[0]/2 - .3, s, o[2] + 1, PORT_Y + PORT[0]/2 + .3, SPLIT + PORT[1] + .3))
        return res
    def gates(self, d):
        """Where the tongue and its groove are interrupted: parts pass here on the way down, and the cover is thinner."""
        b = [c.bounding_box() for c in self.openings()] + [self.notch().bounding_box()]
        return [box(c.min.X - d, -c.max.Y - 1, SPLIT - 2, c.max.X + d, -c.min.Y + 3, SPLIT + 9) if c.max.Y > -self.outside[1] else
                box(c.min.X - 3, -c.max.Y - d, SPLIT - 2, c.max.X + 3, -c.min.Y + d, SPLIT + 9) for c in b if c.min.Z < SPLIT + 1]
    def side_slot(self):
        """Slim, left half: slot for the knob of the power switch, room for a fingertip from below, and a groove by which the knob comes down past the wall."""
        a, o, (x, y) = self.inside, self.outside, SIDE; w = POWER_KNOB/2 + .4; z = Z0 + .1; tip = x - 1.35 - POWER_OUT
        return [box(o[0] - 1, y - w, FLOOR, a[0] + .1, y + w, z), box(o[0] - 1, y - 6, -1, o[0] + 1.2, y + 6, z), box(tip - .3, y - w, FLOOR, a[0] + .1, y + w, RIM_Z + 1)]
    def notch(self): o = self.outside; return box(100, o[1] - 1, SPLIT - .01, 112, o[1] + .9, SPLIT + 1.2)     # to lift the cover with a coin
    def tray(self):
        a, o = self.inside, self.outside
        body = prism(o, RADIUS, 0, RIM_Z) - prism(a, CORNER, FLOOR, RIM_Z + 1)
        body -= self.region(-FIT, SPLIT, RIM_Z + 1)                                           # the cover sits here
        shelf = self.ring(-GAP - LEDGE, .01, FLOOR - .01, Z0); t = GAP + LEDGE + .5                # under the edge of the board, open around legs
        near = [(x, y, w, h) for _, x, y, w, h, _ in self.data["pads"] if x - w < a[0] + t or x + w > a[2] - t or y - h < a[1] + t or y + h > a[3] - t]
        for x, y, w, h in near: shelf -= box(x - w - .5, y - h - .5, 0, min(x + w + .5, a[2]), y + h + .5, Z0 + 1)
        for y in MAGNET_Y: shelf -= box(a[2] - 3, y - MAGNET[0]/2 - .3, 0, a[2], y + MAGNET[0]/2 + .3, Z0 + 1)     # magnets go in here
        for x0, y0, x1, y1, _ in self.low: shelf -= box(a[0] if x0 < a[0] + t + .5 else x0 - .5, y0 - .5, 0, min(x1 + .5, a[2]), y1 + .5, Z0 + 1)
        for x0, y0, x1, y1 in self.half.notches() if SLIM else (): shelf -= box(x0 - .3, y0 - .3, 0, a[2], y1 + .3, Z0 + 1)
        for x0, y0, x1, y1 in self.half.openings(): shelf -= box(x0 - 1, y0 - 1, 0, x1 + .3, y1 + .3, Z0 + 1)
        body += shelf
        body += [rod(x, y, FLOOR - .01, Z0, POST) for x, y in self.posts] + [rod(x, y, FLOOR - .01, Z0, PILLAR) for x, y in self.pillars]
        tongue = (self.ring(0, TONGUE, SPLIT - .01, SPLIT + TONGUE_H) & self.region(.6, SPLIT - 1, SPLIT + 9)) + (self.beads() & self.ring(TONGUE/2, WALL, SPLIT, SPLIT + TONGUE_H))
        tongue -= self.gates(.3)
        body += tongue
        body -= [rod(x, y, Z0 - SCREW_DEPTH, Z0 + 1, SCREW_PILOT) for x, y in self.posts]
        if USB_Z - USB_PLUG[1]/2 < SPLIT: body -= self.usb_hole()
        body -= [self.magnet(a[2] - MAGNET[2] - 1, o[2] - MAGNET_SKIN, y, MAGNET_FIT) for y in MAGNET_Y]            # and a trough in the floor to slide them in
        if self.side: body -= self.side_slot()
        body -= [rod(x, y, -1, FOOT[1], FOOT[0]) for x in (o[0] + 10, o[2] - 16) for y in (o[1] + 10, o[3] - 10)]
        return body
    magnet_z = SPLIT/2
    def magnet(self, x0, x1, y, d=0): l, h, z = MAGNET[0]/2 + d, MAGNET[1]/2 + d, self.magnet_z; return box(x0, y - l, z - h, x1, y + l, z + h)
    def shell(self, d, top):
        """The cover without its walls: d = 0 outer shape, d = 1 the space inside."""
        plan = prism(self.outside, RADIUS, SPLIT, top) if not d else prism(self.inside, CORNER, SPLIT - 1, top)
        return plan & self.region(0 if not d else SKIRT_Y[1] - SKIRT_Y[0], SPLIT - 2, top + 1)
    def cover(self):
        o, a = self.outside, self.inside; far = lambda x, top: box(o[0] - 1, o[1] - 1, SPLIT - 2, x, SKIRT_Y[1] + (0 if x > self.high_x else SKIRT_Y[0] - SKIRT_Y[1]), top)
        if SUNK: far = lambda x, top: box(2*STEP_X - x, o[1] - 1, SPLIT - 2, o[2] + 1, o[3] + 1, top)
        step = STEP_X if SUNK else self.high_x; roof = HIGH if SUNK else LOW
        body = self.shell(0, LOW + ROOF) + (self.shell(0, HIGH + ROOF) & far(step + ROOF, HIGH + 9))
        body -= self.shell(1, LOW); body -= self.shell(1, HIGH) & far(step, HIGH)
        body -= box(a[0], SKIRT_Y[0] - .01, SPLIT - 1, a[2] if SLIM else ARM_X[1], SKIRT_Y[1] + .01, ZP + .2)     # skirts end above the plate
        if not SLIM: body -= box(ARM_X[0] - .01, SKIRT_Y[0], SPLIT - 1, ARM_X[1] + .01, a[3], ZP + .2)
        body -= (self.ring(-.01, TONGUE + FIT, SPLIT - 1, SPLIT + TONGUE_H + FIT) & self.region(-1, SPLIT - 2, SPLIT + 9)) - self.gates(.1)
        body -= self.beads(.1); h = self.half
        if h.led:                                                                            # a tube to each indicator
            at = self.leds(); body += [rod(x, y, SPLIT + LED_H + .6, roof + .1, 4) for x, y in at]
            body -= [rod(x, y, SPLIT, LOW + 9, 2.2) for x, y in at]
        else: body -= rod(PAIR[0], PAIR[1], SPLIT, LOW + 9, 2.6)                                       # pairing button, pressed with a pin
        x = h.parts_xy["J3"][0] + 1.27*(1 if h.left else -1); body -= box(x - 2.8, -15.3, roof - 1, x + 2.8, -12.7, LOW + 9)    # reset pads
        body -= self.openings()
        body -= self.notch()
        return body
    def leds(self): return [self.data["parts"]["LED101"][:2]] if SLIM else [(160.7, 4 + 5.2*(i - 1)) for _, i in self.half.led]
    def ghosts(self, pressed=False):
        """Simple stand-ins for the real parts, to look at and to check against: name -> solid."""
        h, ox = self.half, self.ox; g = {}
        legs = [rod(x, y, Z0 - (1.6 if w < 1.05 else 1.4), Z0, max(1, min(2*w, 2*q) - .4)) for n, x, y, w, q, t in self.data["pads"] if t and n[0] != "H" and w < 1.8 and q < 1.8]
        legs += [box(p[0] - .9, p[1] - 1.9, Z0 - 1.4, p[0] + .9, p[1] + 1.9, Z0) for n, p in self.data["parts"].items() if n[0] == "D"]
        legs += [box(a, b, Z0 - t, c, d, Z0) for a, b, c, d, t in self.low]
        g["board"] = prism((ox, TOP, EDGE, FRONT), 2, Z0, Z1) - [rod(x, y, 0, 99, 2.2) for x, y in h.screws] - [box(a - 1, b - (b == TOP), 0, c, d, 99) for a, b, c, d in h.openings()] - [box(a, b, 0, c + 1, d, 99) for a, b, c, d in (h.notches() if SLIM else ())]
        g["legs"] = Compound(legs); g["plate"] = box(ox, 0, ZP - PLATE, PLATE_EDGE, FRONT, ZP) - [rod(x, y, 0, 99, 2.2) for x, y in h.screws]
        sw, caps = [], []; down = TRAVEL if pressed else 0
        for r, c in h.cells:
            x, y = h.key_xy(r, c); k = h.kind(r, c); w = CAP/2 + (PITCH/2 if k == "wide" else 0); q = CAP/2 + (PITCH/2 if k in (1, -1) else 0)
            sw.append(box(x - 6.9, y - 6.9, Z1, x + 6.9, y + 6.9, ZP + 3)); caps.append(box(x - w, y - q, ZP + CAP_REST - down, x + w, y + q, ZP + CAP_TOP - down))
        g["switches"], g["caps"] = Compound(sw), Compound(caps)
        c = self.ctrl; zc = Z1 + SOCKET + HEADER
        g["controller"] = Compound([box(c[0], c[1], zc, c[2], c[3], zc + CTRL_PCB), box(c[0] - USB_OUT, AXIS - USB[0]/2, zc + CTRL_PCB, c[0] + 7, AXIS + USB[0]/2, zc + CTRL_PCB + USB[1])]
                                   + [box(c[0] + 2.7, AXIS + s*7.62 - 1.25, Z1, c[0] + 32.8, AXIS + s*7.62 + 1.25, zc) for s in (-1, 1)])
        if SUNK:
            g["controller"] = Compound([box(c[0], c[1], zc, c[2], c[3], zc + CTRL_PCB), box(c[0] - USB_OUT, AXIS - USB[0]/2, zc - USB[1], c[0] + 7, AXIS + USB[0]/2, zc), box(c[0] + 7.1, AXIS - CHIPS[0], zc - CHIPS[1], c[2], AXIS + CHIPS[0], zc)]
                                       + [rod(ox + 4.32 + 2.54*i, AXIS + s*7.62, *z, .8) for i in range(12) for s in (-1, 1) for z in ((Z1, zc), (zc + CTRL_PCB, zc + CTRL_PCB + PIN_TOP))])
        b = BATTERY; g["battery"] = box(b[0], b[1], Z1, b[2], b[3], Z1 + BATTERY_H)
        if SUNK: g["battery"] = box(b[0] + .5, b[1] - .2, FLOOR, b[2] - .5, b[3] - .5, FLOOR + BATTERY_H)
        back = -20 - 1.35
        g["power"] = Compound([box(144.5 - 3.35, back, Z1, 144.5 + 3.35, -20 + 1.35, Z1 + POWER_H), box(144.5 - POWER_KNOB/2, back - POWER_OUT, Z1 + .3, 144.5 + POWER_KNOB/2, back, Z1 + POWER_H - .3)])
        if self.side:                                                        # its body is among the parts on the lower side
            x, y = SIDE; g["power"] = box(x - 1.35 - POWER_OUT, y - POWER_KNOB/2, Z0 - POWER_H + .3, x - 1.35, y + POWER_KNOB/2, Z0 - .3)
        if h.left:
            w, l, z = SLIDER_KNOB
            g["slider"] = Compound([box(SLIDER_X - 6.4, -21.85, Z1, SLIDER_X + 6.4, -17.35, Z1 + SLIDER_H), box(SLIDER_X - w/2, -21.85 - l, Z1 + z - 1, SLIDER_X + w/2, -21.85, Z1 + z + 1)])
            g["button"] = box(PAIR[0] - PAIR[2], PAIR[1] - PAIR[3], Z1, PAIR[0] + PAIR[2], PAIR[1] + PAIR[3], Z1 + PAIR_H)
        else: g["leds"] = Compound([box(x - (.7 if SLIM else 1), y - (1 if SLIM else .7), Z1, x + (.7 if SLIM else 1), y + (1 if SLIM else .7), Z1 + LED_H) for x, y in self.leds()])
        g["port"] = box(PORT_X, PORT_Y - PORT[0]/2, Z1, EDGE + PORT_OUT, PORT_Y + PORT[0]/2, Z1 + PORT[1])
        o = self.outside[2] - MAGNET_SKIN - .05; g["magnets"] = Compound([self.magnet(o - MAGNET[2], o, y) for y in MAGNET_Y])
        d, t = SCREW_HEAD; g["screws"] = Compound([rod(x, y, ZP, ZP + t, d) for x, y in h.screws]); return g
def prism_x(x0, x1, ys, zs, r=2):
    """Rounded opening through a side wall."""
    w, h = ys[1] - ys[0], zs[1] - zs[0]
    return Pos(x0, -sum(ys)/2, sum(zs)/2)*(Plane.YZ*extrude(RectangleRounded(w, h, r), x1 - x0))
for h in HALVES: h.parts_xy = {n.replace("10", "", 1) if not h.left else n: v[:2] for n, v in BOARD[h.name]["parts"].items() if n[0] == "J"}
def place(shape, half, apart=0):
    """From the common frame to the desk: the joint is at x = 0, the right half is mirrored."""
    edge = EDGE + GAP + INNER_WALL; s = Pos(-edge - apart/2, 0, 0)*shape
    return s if half.left else mirror(s, Plane.YZ)
def spacer(): return Cylinder(POST/2, SPACER) - Cylinder(1.1, SPACER + 1)
def main():
    out = {k: os.path.join(HERE, "" if CASE == "flush" else CASE, k) for k in ("step", "stl")}; [os.makedirs(p, exist_ok=True) for p in out.values()]; both = []
    for half in HALVES:
        case = Case(half)
        for name, part in (("tray", case.tray()), ("cover", case.cover())):
            part = place(part, half); assert part.is_valid and len(part.solids()) == 1, (half.name, name, part.is_valid, [round(s.volume) for s in part.solids()])
            part = part.solids()[0]; part.label = "%s-%s" % (half.name, name); both.append(part); s = part.bounding_box().size
            export_step(part, os.path.join(out["step"], part.label + ".step")); export_stl(part, os.path.join(out["stl"], part.label + ".stl"), .02, .2)
            print("%-12s %.1f x %.1f x %.1f mm, %.0f cm3" % (part.label, s.X, s.Y, s.Z, part.volume/1000))
        print(half.name, len(case.posts), "screws,", len(case.pillars), "plain supports")
    export_step(Compound(children=both), os.path.join(out["step"], "assembly.step")); export_stl(spacer(), os.path.join(out["stl"], "spacer.stl"), .02, .2)
if __name__ == "__main__": main()
