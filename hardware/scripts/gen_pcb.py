"""Generate, route and fill the board. Run with KiCad's bundled Python (see build.sh).

Overwrites the .kicad_pcb file: once the board is edited by hand, stop using this script.
"""
import math, sys
import xml.etree.ElementTree as ET
import pcbnew
from common import *
from matrix_tracks import tracks
from router import Router, net_order, CLEAR, VIA, DRILL, WIDE_SIGNAL

mm = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))
F, B = pcbnew.F_Cu, pcbnew.B_Cu
OX, OY = 50.0, 40.0                      # board origin on the sheet
P = lambda x, y: V(OX + x, OY + y)
POWER_NETS = ("VBAT", "VBAT_SW", "VCC", "GND")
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
        if (r, c) in SKIP: continue
        n, (x, y) = r * COLS + c + 1, key_xy(r, c)
        side = TALL_CELLS.get((r, c))
        place("SW%d" % n, x, y, 180 if side == -1 else 0)
for r in range(ROWS):
    for c in range(COLS): place("D%d" % (r*COLS + c + 1), *diode_xy(r, c), 0 if (r, c) in SKIP else 270)
# Openings for the stabilizer feet and wire (after marbastlib STAB_choc_2u), widened to clear
# the posts of the 1u switches. Next to the inner edge the wire opening is a notch in the outline.
OPEN, NOTCH = [], []
for i, (c, r, side) in enumerate(TALL):
    x, y = tall_xy(c, r)
    place("SW%d" % (44 + i), x, y, 0 if side == 1 else 180)
    for e in (-1, 1):
        box = lambda x0, x1, y0, y1: (min(x + side*x0, x + side*x1), min(y + e*y0, y + e*y1), max(x + side*x0, x + side*x1), max(y + e*y0, y + e*y1))
        OPEN.append(box(-2.3, 3.2, 7.25, 15.45))
        w = box(5.5, 9, 10, 14)
        (NOTCH if w[2] >= BOARD_W else OPEN).append(w)
wx, wy = key_xy(WIDE[1], WIDE[0])
for e in (-1, 1):
    for x0, x1, y0, y1 in ((9.35, 14.65, -3.2, 2.3), (10, 14, -9, -5.5)):
        OPEN.append((min(wx + e*x0, wx + e*x1), wy + y0, max(wx + e*x0, wx + e*x1), wy + y1))
NOTCH.sort(key=lambda b: b[1])
SEED = 18                                 # routing order, found by assign_pins.py
NX, NY = 13.8, .518                      # header pins fall on the routing grid
u1 = place("U1", NX, NY)
for ref, n, back, _ in JUMPERS:          # pad 1 faces its hole
    hx, hy = pad_xy(u1, str(n)); s = 1 if hx < NX else -1
    for rot in (0, 180):
        jp = place(ref, hx + 3.1*s, hy, rot, back)
        if (pad_xy(jp, "1")[0] - pad_xy(jp, "2")[0]) * s < 0: break
        board.Remove(jp)
    assert pad_xy(jp, "1") == (round(hx + 2.45*s, 3), hy), (ref, pad_xy(jp, "1"))
JX, JY = 149.098, 18.034                     # inner port: in the gap between two switch rows
place("J4", JX, JY)
place("J2", 7.366, 52.07, 90); place("J1", 10, 45, 90); place("J3", 17, 45, 90)
# Slider at the outer edge, knob pointing out, pad 1 toward the rear; pairing button in front of it.
sl = place(SLIDER, 2.4, 8, 270); assert pad_xy(sl, "1")[1] < pad_xy(sl, "4")[1]
place(BUTTON, 2.4, 20.6, 270)
sw = place("SW43", 2.0, 47, 270); assert pad_xy(sw, "2")[0] > 2
for i, (x, y) in enumerate(SCREWS):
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
for a in ((R, 0, BOARD_W-R, 0), (BOARD_W-R, BOARD_H, R, BOARD_H), (0, BOARD_H-R, 0, R)):
    shape(SEG, *a, E_, .1)
y = R
for x0, y0, _, y1 in NOTCH:
    for a in ((BOARD_W, y, BOARD_W, y0), (BOARD_W, y0, x0, y0), (x0, y0, x0, y1), (x0, y1, BOARD_W, y1)): shape(SEG, *a, E_, .1)
    y = y1
shape(SEG, BOARD_W, y, BOARD_W, BOARD_H-R, E_, .1)
for b in OPEN: shape(pcbnew.SHAPE_T_RECT, *b, E_, .1)
k = R * (1 - math.sqrt(.5))
for s, m, e in (((0, R), (k, k), (R, 0)), ((BOARD_W-R, 0), (BOARD_W-k, k), (BOARD_W, R)),
                ((BOARD_W, BOARD_H-R), (BOARD_W-k, BOARD_H-k), (BOARD_W-R, BOARD_H)), ((R, BOARD_H), (k, BOARD_H-k), (0, BOARD_H-R))):
    a = pcbnew.PCB_SHAPE(board); a.SetShape(pcbnew.SHAPE_T_ARC); a.SetArcGeometry(P(*s), P(*m), P(*e)); a.SetLayer(E_); a.SetWidth(mm(.1)); board.Add(a)
BAT = (.6, 58, 21.4, 103)
def text(s, x, y, back, size=1, rot=0):
    t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(P(x, y)); t.SetTextSize(V(size, size)); t.SetTextThickness(mm(size*.15))
    t.SetLayer(pcbnew.B_SilkS if back else pcbnew.F_SilkS); t.SetMirrored(back); t.SetTextAngleDegrees(rot); board.Add(t)
for back in (False, True):
    shape(pcbnew.SHAPE_T_RECT, *BAT, pcbnew.B_SilkS if back else pcbnew.F_SilkS, .15)
    text("RIGHT HALF" if back else "LEFT HALF", 11, 62, back, 1.5)
    text("THIS SIDE UP", 11, 65, back, 1.2); text("DIODES BELOW", 11, 67.5, back, 1.2)
    text("Li-Po 602045", 11, 78, back, 1.2); text("PROTECTED CELL ONLY", 11, 80.5, back)
    text("TypeTensor-2026 v0.7", 11, 92, back, 1.1); text("CC BY-NC-ND 4.0", 11, 94.5, back)
    text("+", 10, 42.8, back, 1.4); text("-", 12.54, 42.8, back, 1.4); text("BAT", 11.27, 47.4, back)
    text("RST", 18.27, 47.4, back); text("PWR", 2.6, 52.6, back)
    for i, s in enumerate(PORT): text(s, 7.366 + 2.54*i, 54.1, back, .8)
    if not back:
        text("BT", 2.4, 15.7, back, .8); text("PAIR", 2.5, 25.8, back, .8)
    for i, s in enumerate(PORT): text(s, JX - 2.54*i - (.3 if i == 0 else 0), JY - 1.6, back, .8)

# --- keepout under and in front of the antenna ----------------------------------
KEEP = [(8, 27, 19.6, 34), (5, 34, 22.8, 40.5)]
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

# --- routing ------------------------------------------------------------------------
pads = []
for p in board.GetPads():
    q, bb = p.GetPosition(), p.GetBoundingBox(); hx, hy = pcbnew.ToMM(bb.GetWidth())/2, pcbnew.ToMM(bb.GetHeight())/2
    npth = p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
    ls = (0, 1) if npth else tuple(i for i, l in enumerate((F, B)) if p.IsOnLayer(l))
    q = bb.GetCenter()                     # not the hole: the diode pads have it at one end
    pads.append((-1 if npth else p.GetNetCode() or -1, pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY, hx, hy,
                 p.GetShape() in (pcbnew.PAD_SHAPE_CIRCLE, pcbnew.PAD_SHAPE_OVAL), ls, len(ls) == 1, .25 if npth else CLEAR))
code = {n: board.FindNet(n).GetNetCode() for n in map(str, board.GetNetsByName())}
fixed = {}
for k, v in tracks(lambda n: pad_xy(u1, str(n))).items(): fixed[pin_net[k].GetNetCode() if isinstance(k, tuple) else code[k]] = v
router = Router(BOARD_W, BOARD_H, pads, OPEN + NOTCH, KEEP, {code[n] for n in POWER_NETS}, fixed)
for net, v in fixed.items():             # the hand layout must respect the rules too
    router.segs[net] = v; router.vias[net] = []
for net, v in fixed.items():
    for l, a, z, hw in v:
        r_ = router.room(a, z, router.around(net, l, (min(a[0], z[0]), min(a[1], z[1]), max(a[0], z[0]), max(a[1], z[1]))))
        if r_ < hw - .001: print("tight: %s %s-%s layer %d, room %.2f of %.2f" % (board.FindNet(net).GetNetname(), a, z, l, r_, hw))
if "--dump" in sys.argv:                 # input for scripts/assign_pins.py
    import pickle; pickle.dump((BOARD_W, BOARD_H, pads, OPEN + NOTCH, KEEP, code, {int(p.GetNumber()): p.GetNetname() for p in u1.Pads()},
        {int(p.GetNumber()): i for i, p in enumerate(board.GetPads()) if p.GetParentFootprint().GetReference() == "U1"}, fixed), open(sys.argv[-1], "wb")); os._exit(0)
if "--place" in sys.argv: router.terms = {code["GND"]: router.terms[code["GND"]]}       # placement only, no tracks
failed = [board.FindNet(n).GetNetname() for n in router.run(net_order(code, router.terms, SEED))]
islands = 0 if "--place" in sys.argv else router.stitch(code["GND"])
length, narrow = 0, 0
for net in router.segs:
    for l, a, z, hw in router.segs[net]:
        t = pcbnew.PCB_TRACK(board); t.SetStart(P(*a)); t.SetEnd(P(*z)); t.SetWidth(mm(round(2*hw, 3))); t.SetLayer((F, B)[l]); t.SetNetCode(net); board.Add(t)
        length += math.dist(a, z); narrow += math.dist(a, z) * (2*hw < WIDE_SIGNAL - .001)
    for x, y in router.vias[net]:
        v = pcbnew.PCB_VIA(board); v.SetPosition(P(x, y)); v.SetWidth(mm(VIA)); v.SetDrill(mm(DRILL)); v.SetNetCode(net); board.Add(v)
print("tracks: %.0f mm, %.0f mm of them narrower than %.1f mm; ground areas left out: %.0f mm2; ground vias: %d" % (length, narrow, WIDE_SIGNAL, islands, len(router.vias.get(code["GND"], []))))

gnd = board.FindNet("GND")
for l in (F, B): zone(corners(.4, .4, BOARD_W - .4, BOARD_H - .4), (l,), gnd)
# Zones are filled by kicad-cli in build.sh: filling here ignores holes and the outline.
tb = board.GetTitleBlock(); tb.SetTitle("TypeTensor-2026"); tb.SetRevision("0.7"); tb.SetComment(0, "CC BY-NC-ND 4.0")
pcbnew.SaveBoard(out, board)
vias = sum(isinstance(t, pcbnew.PCB_VIA) for t in board.GetTracks())
print("board %.1f x %.1f mm, %d footprints, %d vias, unrouted: %s" % (BOARD_W, BOARD_H, len(board.GetFootprints()), vias, failed or "none"))
sys.exit(bool(failed))
