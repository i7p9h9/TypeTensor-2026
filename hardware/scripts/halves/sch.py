"""Schematic of both halves on one sheet: python3 halves/sch.py. Nets of the halves carry the prefixes L_ and R_."""
from model import *
G = 1.27; ROOT = uid("root"); used, items = [], []
def block(text, name):
    i = text.index('(symbol "%s"' % name); d = 0; q = False
    for j in range(i, len(text)):
        ch = text[j]
        if ch == '"' and text[j-1] != "\\": q = not q
        elif not q:
            d += (ch == "(") - (ch == ")")
            if d == 0: return text[i:j+1]
def lib_symbol(lib, name):
    path = SYM_LIB if lib == LIB else os.path.join(KICAD, "symbols", lib + ".kicad_sym")
    return block(open(path).read(), name).replace('(symbol "%s"' % name, '(symbol "%s:%s"' % (lib, name), 1)
def sym(lib, name, ref, value, x, y, pins, rot=0, fp="", dref=(0, -3), dval=(0, 3), hide=False, bom=True):
    if (lib, name) not in used: used.append((lib, name))
    p = lambda k, v, dx, dy, h: '(property "%s" "%s" (at %g %g 0)%s (effects (font (size 1.27 1.27))))' % (k, v, x+dx, y+dy, " (hide yes)" if h else "")
    items.append('(symbol (lib_id "%s:%s") (at %g %g %d) (unit 1) (exclude_from_sim no) (in_bom %s) (on_board yes) (dnp no) (uuid "%s")\n%s\n%s\n(instances (project "%s" (path "/%s" (reference "%s") (unit 1)))))' % (
        lib, name, x, y, rot, "yes" if bom else "no", uid(ref), "\n".join([p("Reference", ref, *dref, ref[0] == "#"), p("Value", value, *dval, hide), p("Footprint", fp, 0, 0, True), p("Datasheet", "", 0, 0, True)]),
        "\n".join('(pin "%s" (uuid "%s"))' % (n, uid("%s.%s" % (ref, n))) for n in pins), NAME, ROOT, ref))
def label(net, x, y, left):
    if net is None: items.append('(no_connect (at %g %g) (uuid "%s"))' % (x, y, uid("nc%g,%g" % (x, y)))); return
    items.append('(global_label "%s" (shape passive) (at %g %g %d) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s"))' % (net, x, y, 180 if left else 0, "right" if left else "left", uid("lbl%s%g,%g" % (net, x, y))))
def note(s, x, y, size=2): items.append('(text "%s" (exclude_from_sim no) (at %g %g 0) (effects (font (size %g %g)) (justify left)) (uuid "%s"))' % (s, x, y, size, size, uid("t%s%g" % (s, y))))
# pins of the symbols, relative to their centre, in units of 1.27 mm: pin: (dx, dy, label to the left)
SHAPE = {"SW_Push": {"1": (-4, 0, 1), "2": (4, 0, 0)}, "SW_SPDT": {"2": (-4, 0, 1), "1": (4, -2, 0), "3": (4, 2, 0)}, "SW_SP3T": {"3": (-4, 0, 1), "1": (4, -2, 0), "2": (4, 0, 0), "4": (4, 2, 0)},
         "Conn_01x02": {"1": (-4, 0, 1), "2": (-4, 2, 1)}, "Conn_01x06": {str(i + 1): (-4, 2*i - 4, 1) for i in range(6)}}
for n in ("R", "C", "Polyfuse"): SHAPE[n] = {"1": (0, -3, 0), "2": (0, 3, 0)}
for n in ("D", "LED"): SHAPE[n] = {"1": (3, 0, 0), "2": (-3, 0, 1)}                                  # turned by 180 degrees
SHAPE["Q_NMOS_GSD"] = {"1": (-4, 0, 1), "2": (2, 4, 0), "3": (2, -4, 0)}
SHAPE["nice_nano"] = {str(n): (-12 if n <= 12 else 12, -11 + 2*((n - 1) if n <= 12 else (24 - n)), n <= 12) for n in PINS}
for half in HALVES:
    top = 0 if half.left else 160
    note("%s HALF" % half.name.upper(), 16*G, (12 + top)*G, 4); note("Key matrix, col2row. COL0 is at the outer edge.", 108*G, (14 + top)*G)
    at = {}
    for r, c in half.cells:
        n = half.number(r, c); x, y = 118 + 38*(c - half.first), 24 + 16*r + top; at["SW%d" % n], at["D%d" % n] = (x, y), (x + 7, y)
    B = half.base; row = 130 + top
    at[half.ref("U", 1)] = (44, 36 + top); at[half.ref("J", 1)] = (36, 66 + top); at[half.ref("J", 2)] = (56, 66 + top); at[half.ref("SW", 60)] = (44, 80 + top); at[half.ref("J", 3)] = (44, 94 + top); at[half.ref("J", 4)] = (44, 110 + top)
    for i, n in enumerate(("F%d" % (B+1), "R%d" % (B+1), "C%d" % (B+1), "R2", "R3", "R4", "R5") if half.left else ("F101", "R101", "C101")): at[n] = (124 + 26*i, row)
    at.update({"SW61": (330, row), "SW62": (372, row), "D62": (379, row)} if half.left else {})
    for net, i in half.led: at["R%d" % (105 + i)] = (220 + 44*i, row); at["LED%d" % (100 + i)] = (238 + 44*i, row)
    if BUS:
        for i, n in enumerate(("Q", ) * 2): at["%s%d" % (n, B + i + 1)] = (22 + 34*i, row)
        if not half.left: at.update({"R%d" % (102 + i): (330 + 26*i, row) for i in range(4)})
        note("I2C switches: off while this half is off", 16*G, (row - 7)*G)
    note("Battery fuse and resistor" + (", I2C resistors, Bluetooth slider, pairing button" if half.left else ", indicators"), 108*G, (row - 10)*G)
    note("Port at the inner edge" + ("" if half.left or BUS else ": I2C is not used on this half"), 16*G, (101 + top)*G)
    for ref, lib, name, value, fp, nets, *_ in half.parts():
        x, y = at[ref]; key = name == "SW_Push" and ref != "SW62"
        sym(lib, name, ref, value, x*G, y*G, sorted(nets, key=int), rot=180 if name in ("D", "LED") else 0, fp=fp,
            dref={"nice_nano": (0, -17.78), "SW_Push": (0, -5), "D": (1, -2.6), "Conn_01x06": (0, -8), "R": (5, -1.5), "C": (5, -1.5), "Polyfuse": (5, -1.5)}.get(name, (0, -5)),
            dval={"nice_nano": (0, 17.78), "R": (8, 1.5), "C": (8, 1.5), "Polyfuse": (8, 1.5), "Conn_01x02": (0, 6), "Conn_01x06": (0, 11), "Q_NMOS_GSD": (7, 0)}.get(name, (0, 5)), hide=key or name == "D")
        for p, net in nets.items():
            dx, dy, left = SHAPE[name][p]
            if net and net[0] == "K" and not (name == "SW_Push"): continue                                  # drawn as touching pins
            if net and net[0] == "K": continue
            label(half.net(net) if net else None, (x + dx)*G, (y + dy)*G, left)
    for i, net in enumerate(("GND", "VBAT_SW")):
        sym("power", "PWR_FLAG", "#FLG%d" % (B + i + 1), "PWR_FLAG", (76 + 14*i)*G, (66 + top)*G, (1,), dval=(0, -4), bom=False); label(half.net(net), (76 + 14*i)*G, (66 + top)*G, False)
os.makedirs(OUT, exist_ok=True); base = os.path.join(OUT, NAME)
open(base + ".kicad_sch", "w").write('(kicad_sch (version 20250114) (generator "halves") (generator_version "9.0") (uuid "%s") (paper "A1")\n(title_block (title "TypeTensor-2026") (rev "%s") (comment 1 "CC BY-NC-ND 4.0"))\n(lib_symbols\n%s\n)\n%s\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n' % (
    ROOT, VERSION, "\n".join(lib_symbol(*u) for u in used), "\n".join(items)))
line = '(lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/../lib/%s")(options "")(descr ""))'
open(os.path.join(OUT, "sym-lib-table"), "w").write("(sym_lib_table\n  (version 7)\n  %s\n)\n" % (line % (LIB, LIB + ".kicad_sym")))
open(os.path.join(OUT, "fp-lib-table"), "w").write("(fp_lib_table\n  (version 7)\n  %s\n)\n" % (line % (LIB, LIB + ".pretty")))
if not os.path.exists(base + ".kicad_pro"): json.dump({"meta": {"filename": NAME + ".kicad_pro", "version": 3}}, open(base + ".kicad_pro", "w"), indent=2)
print("schematic written", len(items))
