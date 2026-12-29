"""Checks DRC cannot do: assembly variants, both sides, and switch-to-part clearances."""
import pcbnew, sys, math
from common import *
b = pcbnew.LoadBoard(os.path.join(PCB_DIR, NAME + ".kicad_pcb")); mm = pcbnew.ToMM
fps = {f.GetReference(): f for f in b.GetFootprints()}
at = lambda f: (mm(f.GetPosition().x) - 50, mm(f.GetPosition().y) - 40)
def pads(ref): return [(p.GetNumber(), round(mm(p.GetPosition().x) - 50, 2), round(mm(p.GetPosition().y) - 40, 2), p.GetNetname()) for p in fps[ref].Pads()]
errors = []
# Kailh pins relative to the switch centre, seen from the side the switch sits on.
PINS = [("1", 0, 5.9), ("2", -5, 3.8)]
def fits(ref, x, y, flip):
    """Does some 90-degree rotation put both pins on the right pads?"""
    ps = pads(ref)
    for k in range(4):
        ok = True
        for n, a, q in PINS:
            for _ in range(k): a, q = q, -a
            if flip: a = -a
            ok &= any(m == n and math.hypot(px - x - a, py - y - q) < .06 for m, px, py, _ in ps)
        if ok: return True
def net(ref, n): return {p[3] for p in pads(ref) if p[0] == n}
for r in range(ROWS):
    for c in range(COLS):
        if (r, c) in SKIP: continue
        n = r * COLS + c + 1; s, d = "SW%d" % n, "D%d" % n; x, y = key_xy(r, c); tall = (r, c) in TALL_CELLS
        if not fits(s, x, y, True): errors.append(s + " does not fit on the back")
        if not tall and not fits(s, x, y, False): errors.append(s + " does not fit on the front")
        if net(s, "1") != {"COL%d" % c} or net(s, "2") != net(d, "2") or net(d, "1") != {"ROW%d" % r}: errors.append(s + " wiring")
for i, (c, r, _) in enumerate(TALL):
    s, up = "SW%d" % (44 + i), "SW%d" % (r * COLS + c + 1)
    if not fits(s, *tall_xy(c, r), False): errors.append(s + " does not fit on the front")
    if net(s, "1") != net(up, "1") or net(s, "2") != net(up, "2"): errors.append(s + " is not parallel to " + up)
# Controller, chip up on both halves. Holes are joined to nets through the jumpers of the side facing up.
u = {int(n): (x, y, net_) for n, x, y, net_ in pads("U1")}; ux = at(fps["U1"])[0]
jp = {}
for ref, n, back, want in JUMPERS:
    f = fps[ref]; ps = {p[0]: p for p in pads(ref)}
    if f.IsFlipped() != back: errors.append(ref + " is on the wrong side")
    if ps["1"][3] != u[n][2] or ps["2"][3] != want: errors.append(ref + " wiring")
    jp[back, u[n][2]] = ps["2"][3]
POWER = {"RAW": "VBAT_SW", "GND": "GND", "RST": "RST", "VCC": "VCC"}
table = {}
for back in (False, True):
    for n, name in NANO_PINS.items():
        # Module pin n seen from the side facing up; on the back x is mirrored about the module axis.
        x, y = (-7.62 if n <= 12 else 7.62) * (-1 if back else 1) + ux, u[n][1]
        hole_ = [h for h, (a, q, _) in u.items() if math.hypot(a - x, q - y) < .01]
        if len(hole_) != 1: errors.append("pin %d has no hole" % n); continue
        raw = u[hole_[0]][2]; got = jp.get((back, raw), raw); table[back, name if name != "GND" else "GND%d" % n] = got
        if name in POWER and got != POWER[name]: errors.append("%s half: %s is on %s" % ("right" if back else "left", name, got))
        if name not in POWER and got in POWER.values(): errors.append("%s half: %s is on %s" % ("right" if back else "left", name, got))
for n, want in SLIDER_NETS.items():
    if net(SLIDER, n) != {want}: errors.append("slider pad %s wiring" % n)
if net(BUTTON, "1") != {"COL6"} or net(BUTTON, "2") != net("D42", "2") or net("D42", "1") != {"ROW5"}: errors.append("pairing button wiring")
signals = [n for n in NANO_NETS.values() if n and n not in POWER.values()]
for back in (False, True):
    for n in signals:
        if sum(v == n for (b_, _), v in table.items() if b_ == back) != 1: errors.append("%s half: %s is not on exactly one pin" % ("right" if back else "left", n))
if "-v" in sys.argv:
    pin = {(b_, v): k for (b_, k), v in table.items()}
    for n in signals: print("| %s | %s | %s |" % (n, pin[False, n], pin[True, n]))
smd = [p for f in fps.values() for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
if any(p.HitTest(v.GetPosition()) for v in b.GetTracks() if v.Type() == pcbnew.PCB_VIA_T for p in smd): errors.append("via in an SMD pad")
# Solder joints, DO-35 diodes included, and screws must stay clear of switch bodies (13.8 mm square).
bodies = [("key", *key_xy(r, c)) for r in range(ROWS) for c in range(COLS) if (r, c) not in SKIP] + [("tall", *tall_xy(c, r)) for c, r, _ in TALL]
gap = 99
for f in fps.values():
    if f.GetReference()[0] in "DH" or f.GetReference() == "J4":
        for p in f.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD: continue
            px, py = mm(p.GetPosition().x) - 50, mm(p.GetPosition().y) - 40; rad = mm(p.GetSize().x) / 2
            for _, x, y in bodies: gap = min(gap, math.hypot(max(0, abs(px-x) - 6.9), max(0, abs(py-y) - 6.9)) - rad)
if gap < .3: errors.append("part too close to a switch body: %.2f mm" % gap)
print("check: %s; smallest gap to a switch body %.2f mm" % (errors or "all variants fit", gap)); sys.exit(bool(errors))
