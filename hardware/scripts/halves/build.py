"""Place one half on a board and prepare the router input: KiCad Python, halves/build.py"""
import pickle, xml.etree.ElementTree as ET
import pcbnew
from model import *
from tracks import tracks
mm = pcbnew.FromMM; vec = lambda x, y: pcbnew.VECTOR2I(mm(round(x, 4)), mm(round(y, 4))); P = lambda x, y: vec(x + 100, y + 60)
at = lambda v: (round(pcbnew.ToMM(v.x) - 100, 4), round(pcbnew.ToMM(v.y) - 60, 4)); LR = pcbnew.FLIP_DIRECTION_LEFT_RIGHT
nl = ET.parse(os.path.join(BUILD, "net-v14.xml")).getroot()
pin_net = {(x.get("ref"), x.get("pin")): n.get("name") for n in nl.find("nets") for x in n.findall("node")}
comp = {c.get("ref"): c for c in nl.find("components")}
def load(fpid):
    lib, name = fpid.split(":"); f = pcbnew.FootprintLoad(FP_LIB if lib == LIB else os.path.join(KICAD, "footprints", lib + ".pretty"), name); f.SetFPID(pcbnew.LIB_ID(lib, name)); return f
def board_only(f, ref):
    f.SetReference(ref); f.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES); f.Reference().SetVisible(False); f.Value().SetVisible(False)
def net_of(b, name):
    n = b.FindNet(name)
    if n is None: n = pcbnew.NETINFO_ITEM(b, name); b.Add(n)
    return n
def rect(b, x0, y0, x1, y1, layer, w):
    e = pcbnew.PCB_SHAPE(b); e.SetShape(pcbnew.SHAPE_T_RECT); e.SetStart(P(x0, y0)); e.SetEnd(P(x1, y1)); e.SetLayer(layer); e.SetWidth(mm(w)); b.Add(e); return e
LABEL = {"SW60": (4.9, 0), "SW61": (0, 3.1), "SW62": (0, 4.9), "SW160": (0, 3.4), "F1": (0, 2.6), "R1": (0, 0), "C1": (0, 3.1), "Q1": (-1.7, 2.35), "Q2": (0, 2.5), "R2": (0, -1.4), "R3": (0, -1.5), "R4": (0, 1.45), "R5": (0, 1.4),
         "F101": (0, 0), "Q101": (0, 2.4), "Q102": (0, 2.4), "C101": (0, 3.1), "R102": (1, -1.35), "R103": (0, -1.35), "R104": (0, 1.35), "R105": (0, 1.35), "R106": (0, 2.3)}
class Placed:
    def __init__(self, b, half):
        self.b, self.half, self.items, self.fps = b, half, [], {}; add = self.items.append
        for ref, _, _, value, fpid, nets, x, y, a, back in half.parts():
            f = load(fpid); f.SetReference(ref); f.SetValue(value); f.SetPath(pcbnew.KIID_PATH("/" + comp[ref].find("tstamps").text)); b.Add(f); f.SetPosition(P(x, y))
            f.SetOrientationDegrees(a)
            if back: f.Flip(f.GetPosition(), LR)                      # mirror image of the turned part
            f.Reference().SetVisible(False); f.Value().SetVisible(False)
            if ref in ("U1", "U101") or ref.startswith("SW") and self.pin1(half, ref):
                want = self.target(half, ref)                         # flipping mirrors the part: find the angle that puts pin 1 where the model wants it
                for k in range(4):
                    f.SetOrientationDegrees(90*k); got = {p.GetNumber(): at(p.GetPosition()) for p in f.Pads()}
                    if all(abs(got[n][0]-q[0]) + abs(got[n][1]-q[1]) < .02 for n, q in want.items()): break
                else: raise SystemExit(ref + " cannot be placed")
            for p in f.Pads():
                if p.GetNumber(): p.SetNet(net_of(b, pin_net[ref, p.GetNumber()]))
            self.fps[ref] = f; add(f)
        for i, (x, y) in enumerate(half.screws):
            f = load("MountingHole:MountingHole_2.2mm_M2"); board_only(f, "H%d" % (half.base + i + 1)); b.Add(f); f.SetPosition(P(x, y)); self.fps[f.GetReference()] = f; add(f)
        self.cut_items = [rect(b, *c, pcbnew.Edge_Cuts, .1) for c in half.cuts() if c not in half.notches()]; self.items += self.cut_items
        self.texts(); self.zones()
    def pin1(self, half, ref): return int(ref[2:]) % 100 < 60
    def target(self, half, ref):
        if ref[0] == "U":
            from tracks import hole_xy
            return {str(n): hole_xy(half, 25 - n if half.turned else n) for n in (1, 12, 13, 24)}
        r, c = next(q for q in half.cells if half.number(*q) == int(ref[2:])); p = half.pins_xy(r, c); return {"1": p[0], "2": p[1]}
    def texts(self):
        h, b = self.half, self.b; up = "F" if h.left else "B"
        def text(s, x, y, size=1.0, side=up):
            t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(P(x, y)); t.SetTextSize(vec(size, size)); t.SetTextThickness(mm(size*.15)); t.SetLayer(pcbnew.F_SilkS if side == "F" else pcbnew.B_SilkS); t.SetMirrored(side == "B"); b.Add(t); self.items.append(t)
        if SLIM: return self.slim_texts(text)
        corner = CORNER and not h.left; text("PWR", 144.5, -16.5, .8); text("BAT", 143.77, -10.4, .8)
        for s, x, y in (("F1", 150.8, -1.7), ("4R7", 155.4, 0)) if corner else (("F1", 151, -6.4), ("4R7", 159, -6.4), ("C1", 160.6, 50.1)): text(s, x, y, .8)
        if corner: text("C1", 155.4, 0, .8, "F")
        if BUS:
            for s, x, y in (("Q1", 160.6, 6.5), ("Q2", 160.6, 11.5)) if h.left else (("Q1", 157.55, -16.1), ("Q2", 157.55, -11.4), ("330", 161.6, -15.75), ("330", 161.6, -10.65), ("4k7", 161.6, -5.55), ("4k7", 161.6, -.45)): text(s, x, y, .8)
        for n in (1, 2):
            pads = {p.GetNumber(): at(p.GetPosition()) for p in self.fps[h.ref("J", n)].Pads()}
            for s, p in (("+", "1"), ("-", "2")): text(s, pads[p][0], pads[p][1] + 2.35)
        text("RST", sum(at(p.GetPosition())[0] for p in self.fps[h.ref("J", 3)].Pads())/2, -11.7, .8)
        if h.left:
            text("BT", 155.8, -16.5, .8); text("PAIR", 159.1, -11.7, .8)
            for s, x in (("4k7", 150.2), ("330", 154), ("330", 157.8), ("4k7", 161.6)): text(s, x, -2.7, .8)
        for net, i in h.led:
            x, y = (LED_X[i], -16) if corner else (160.7, 6.1 + 5.2*(i - 1)); text({"CAPS": "CAP", "LANG": "LNG"}.get(net, net) if corner else net, x, y, .8 if corner else .9); text("1k5", x, y, .8, "F")
        for i, s in enumerate(("B+", "GND", "SDA", "SCL", "GND", "B+") if h.left or BUS else ("B+", "GND", "-", "-", "GND", "B+")): text(s, 158.75, 31.72 + 2.54*i, .8)
        if SUNK:
            for s, y in (("%s HALF. THIS SIDE UP, DIODES BELOW. CONTROLLER: CHIP DOWN, USB OUTWARD" % h.name.upper(), -.4), ("TypeTensor-2026 v%s  CC BY-NC-ND 4.0. PROTECTED CELLS ONLY, JOIN AT EQUAL VOLTAGE" % VERSION, 1.3)): text(s, (BATTERY[0] + BATTERY[2])/2, y, 1)
            return
        self.items.append(rect(b, *BATTERY, pcbnew.F_SilkS if h.left else pcbnew.B_SilkS, .15))
        for s, y, z in (("%s HALF" % h.name.upper(), -18.2, 1.5), ("THIS SIDE UP, DIODES BELOW", -15.3, 1.1), ("Li-Po 801860, or two 602045 in parallel", -12, 1.2), ("PROTECTED CELLS ONLY. JOIN TWO CELLS ONLY AT EQUAL VOLTAGE", -9.4, 1), ("TypeTensor-2026 v" + VERSION, -6, 1.1), ("CC BY-NC-ND 4.0", -3.6, 1)): text(s, (BATTERY[0] + BATTERY[2])/2, y, z)
    def slim_texts(self, text):
        h = self.half; up, low = "FB" if h.left else "BF"; name = {"SW60": "PWR", "SW61": "BT", "SW62": "PAIR", "F1": "F1", "R1": "4R7", "C1": "C1", "Q1": "Q1", "Q2": "Q2", "R2": "330", "R3": "330", "R4": "4k7", "R5": "4k7", "R6": "1k5"}
        for ref, f in self.fps.items():
            n = ref if h.left else ref.replace("10", "", 1) if ref != "SW160" else "SW60"
            if n not in name: continue
            x, y = at(f.GetPosition()); upper = f.IsFlipped() != h.left; dx, dy = LABEL.get(ref, (0, 0)); text(name[n], x + dx, y + dy, .8, up if upper else low)
        for n in (1, 2):
            for p in self.fps[h.ref("J", n)].Pads(): x, y = at(p.GetPosition()); text("+" if p.GetNumber() == "1" else "-", x, y + 2.35)
        text("BAT", 143.77, -10.4, .8); text("RST", 149.98, -16.4 if h.left else -11.7, .8)
        if not h.left: text("CAP", 150.9, -16.2, .8)
        for i, c in enumerate("+GDCG+"): text(c, 153.25, PORT_XY[1] + 2.54*i, .8)
        x = (BATTERY[0] + BATTERY[2])/2
        for s, y in (("%s HALF. THIS SIDE UP, DIODES BELOW. CONTROLLER: CHIP DOWN, USB OUTWARD" % h.name.upper(), -.4), ("TypeTensor-2026 v%s  CC BY-NC-ND 4.0. PROTECTED CELLS ONLY, JOIN AT EQUAL VOLTAGE" % VERSION, 1.3)): text(s, x, y, 1)
    def zones(self):
        h, b = self.half, self.b
        def zone(pts, layers, rule, name="antenna"):
            z = pcbnew.ZONE(b); z.SetIsRuleArea(rule); s = pcbnew.LSET()
            for l in layers: s.AddLayer(l)
            z.SetLayerSet(s); o = z.Outline(); o.NewOutline()
            for p in pts: o.Append(P(*p))
            if rule: z.SetZoneName(name); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
            else: z.SetNet(net_of(b, h.net("GND"))); z.SetLocalClearance(mm(.25)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.4)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
            b.Add(z); self.items.append(z)
        box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        self.keep = [(h.ox + 27, AXIS - 5.8, h.ox + 34, AXIS + 5.8), (h.ox + 34, AXIS - 9, h.ox + 40.5, AXIS + 8.8)]
        if SUNK: self.keep = [(h.ox + 34.2, AXIS - 6.6, h.ox + 37.7, AXIS + 6.6)]
        for k in self.keep: zone(box(*k), (pcbnew.F_Cu, pcbnew.B_Cu), True)
        for k in h.tab_keep(): zone(box(*k), (pcbnew.F_Cu, pcbnew.B_Cu), True, "tab"); self.keep.append(k)
        for l in (pcbnew.F_Cu, pcbnew.B_Cu): zone(box(h.ox + .4, TOP + .4, EDGE - .4, FRONT - .4), (l,), False)
    def track(self, net, layer, a, z, w):
        t = pcbnew.PCB_TRACK(self.b); t.SetStart(P(*a)); t.SetEnd(P(*z)); t.SetWidth(mm(round(w, 3))); t.SetLayer((pcbnew.F_Cu, pcbnew.B_Cu)[layer]); t.SetNet(net); self.b.Add(t); self.items.append(t)
    def via(self, net, v, size, drill):
        t = pcbnew.PCB_VIA(self.b); t.SetPosition(P(*v)); t.SetWidth(mm(size)); t.SetDrill(mm(drill)); t.SetNet(net); self.b.Add(t); self.items.append(t)
    def node(self, net):
        """Board net of a net name of the model."""
        if net[0] == "K": return self.b.FindNet(pin_net["D" + net[1:], "2"])
        return self.b.FindNet(self.half.net(net))
if __name__ == "__main__":
    for half in HALVES:
        b = pcbnew.NewBoard(os.path.join(BUILD, "half-%s.kicad_pcb" % half.name)); pl = Placed(b, half); ox, oy = half.ox, TOP; pads = []
        for f in pl.fps.values():
            for p in f.Pads():
                bb = p.GetBoundingBox(); x, y = at(bb.GetCenter()); npth = p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
                ls = (0, 1) if npth else tuple(i for i, l in enumerate((pcbnew.F_Cu, pcbnew.B_Cu)) if p.IsOnLayer(l))
                pads.append((-1 if npth else p.GetNetCode() or -1, x - ox, y - oy, pcbnew.ToMM(bb.GetWidth())/2, pcbnew.ToMM(bb.GetHeight())/2, p.GetShape() in (pcbnew.PAD_SHAPE_CIRCLE, pcbnew.PAD_SHAPE_OVAL), ls, len(ls) == 1, .25 if npth else .2))
        sh = lambda q: (q[0] - ox, q[1] - oy); box = lambda q: (*sh(q[:2]), *sh(q[2:])); fixed = {}
        for net, segs in tracks(half).items(): fixed[pl.node(net).GetNetCode()] = [[l, sh(a), sh(z), w] for l, a, z, w in segs]
        code = {str(n): v.GetNetCode() for n, v in b.GetNetsByName().items() if str(n)}
        pickle.dump(dict(w=EDGE - ox, h=FRONT - oy, pads=pads, cuts=[box(c) for c in half.cuts() + half.openings()], keep=[box(k) for k in pl.keep], code=code, fixed=fixed, gnd=half.net("GND"),
                         power=[half.net(n) for n in ("VBAT", "VBAT_F", "VBAT_SW", "VCC", "LINK")], origin=(ox, oy)), open(os.path.join(BUILD, "half-%s.pkl" % half.name), "wb"))
        pcbnew.SaveBoard(os.path.join(BUILD, "half-%s.kicad_pcb" % half.name), b); print(half.name, "%.2f x %.2f mm" % (EDGE - ox, FRONT - oy), len(pads))
    sys.stdout.flush(); os._exit(0)
