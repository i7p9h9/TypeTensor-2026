"""Generate the schematic. Nets are joined with global labels."""
import json, os
from common import *

ROOT = uid("root")
def sexp_block(text, name):
    i = text.index('(symbol "%s"' % name); d = 0; q = False
    for j in range(i, len(text)):
        ch = text[j]
        if ch == '"' and text[j-1] != "\\": q = not q
        elif not q:
            d += (ch == "(") - (ch == ")")
            if d == 0: return text[i:j+1]
def lib_symbol(lib, name):
    path = SYM_LIB if lib == LIB else os.path.join(KICAD, "symbols", lib + ".kicad_sym")
    return sexp_block(open(path).read(), name).replace('(symbol "%s"' % name, '(symbol "%s:%s"' % (lib, name), 1)

used, items, counts = [], [], {}
def sym(lib, name, ref, value, x, y, pins, rot=0, fp="", dref=(0, -3), dval=(0, 3), hide_val=False, bom=True):
    if (lib, name) not in used: used.append((lib, name))
    p = lambda k, v, dx, dy, hide: '(property "%s" "%s" (at %g %g 0)%s (effects (font (size 1.27 1.27))))' % (k, v, x+dx, y+dy, " (hide yes)" if hide else "")
    items.append('(symbol (lib_id "%s:%s") (at %g %g %d) (unit 1) (exclude_from_sim no) (in_bom %s) (on_board yes) (dnp no) (uuid "%s")\n%s\n%s\n(instances (project "%s" (path "/%s" (reference "%s") (unit 1)))))' % (
        lib, name, x, y, rot, "yes" if bom else "no", uid(ref),
        "\n".join([p("Reference", ref, *dref, ref.startswith("#")), p("Value", value, *dval, hide_val), p("Footprint", fp, 0, 0, True), p("Datasheet", "", 0, 0, True)]),
        "\n".join('(pin "%s" (uuid "%s"))' % (n, uid("%s.%s" % (ref, n))) for n in pins), NAME, ROOT, ref))
def label(net, x, y, left):
    items.append('(global_label "%s" (shape passive) (at %g %g %d) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s"))' % (
        net, x, y, 180 if left else 0, "right" if left else "left", uid("lbl%s%g,%g" % (net, x, y))))
def nc(x, y): items.append('(no_connect (at %g %g) (uuid "%s"))' % (x, y, uid("nc%g,%g" % (x, y))))
def note(s, x, y, size=2): items.append('(text "%s" (exclude_from_sim no) (at %g %g 0) (effects (font (size %g %g)) (justify left)) (uuid "%s"))' % (s, x, y, size, size, uid("t" + s)))

G = 1.27
note("Key matrix, col2row. Same board for both halves; COL0 is next to the outer strip.", 95*G, 14*G)
for r in range(ROWS):
    for c in range(COLS):
        if (r, c) in SKIP: continue
        n, x, y = r * COLS + c + 1, (103 + 32*c) * G, (24 + 14*r) * G
        sym("Switch", "SW_Push", "SW%d" % n, "Choc v1 2u" if (c, r) == WIDE else "Choc v1", x, y, (1, 2), fp=LIB + (":Choc_V1_Tall_1u" if (r, c) in TALL_CELLS else ":Choc_V1_Reversible"), dref=(0, -5), hide_val=True)
        sym("Device", "D", "D%d" % n, "1N4148W", x + 7*G, y, (1, 2), rot=180, fp=LIB + ":" + DIODE_FP, dref=(1, -2.6), hide_val=True)
        label("COL%d" % c, x - 4*G, y, True); label("ROW%d" % r, x + 10*G, y, False)

note("Tall 2u keys, left half only: each replaces the two 1u keys of its spot, in parallel with the upper one", 95*G, 108*G)
for i, (c, r, _) in enumerate(TALL):
    x, y = (103 + 32*i) * G, 116 * G
    sym("Switch", "SW_Push", "SW%d" % (44 + i), "Choc v1 2u", x, y, (1, 2), fp=LIB + ":Choc_V1_Tall_2u", dref=(0, -5))
    label("COL%d" % c, x - 4*G, y, True); label("TALL%d" % i, x + 4*G, y, False)
    ux_, uy_ = (103 + 32*c + 4) * G, (24 + 14*r) * G          # node between the upper switch and its diode
    items.append('(wire (pts (xy %g %g) (xy %g %g)) (stroke (width 0) (type default)) (uuid "%s"))' % (ux_, uy_, ux_, uy_ + 3*G, uid("w%d" % i)))
    label("TALL%d" % i, ux_, uy_ + 3*G, False)

note("Controller", 20*G, 14*G)
ux, uy = 42*G, 32*G
sym(LIB, "nice_nano", "U1", "nice_nano", ux, uy, sorted(NANO_PINS), fp=LIB + ":nice_nano", dref=(0, -17.78), dval=(0, 17.78))
for n in NANO_PINS:
    left = n <= 12
    x, y = ux + (-15.24 if left else 15.24), uy - 13.97 + 2.54 * ((n-1) if left else (24-n))
    net = hole_net(n)
    label(net, x, y, left) if net else nc(x, y)

note("Battery input and power switch", 20*G, 58*G)
sym("Connector_Generic", "Conn_01x02", "J1", "Battery", 30*G, 66*G, (1, 2), fp="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", dref=(0, -3.5), dval=(0, 6))
label("VBAT", 26*G, 66*G, True); label("GND", 26*G, 68*G, True)
sym("Switch", "SW_SPDT", "SW43", "MSK12C02", 56*G, 66*G, (1, 2, 3), fp=LIB + ":MSK12C02_Reversible", dref=(0, -5), dval=(0, 5.5))
label("VBAT", 52*G, 66*G, True); label("VBAT_SW", 60*G, 64*G, False); nc(60*G, 68*G)
for i, net in enumerate(("GND", "VBAT_SW")):
    x, y = (28 + 24*i)*G, 78*G
    sym("power", "PWR_FLAG", "#FLG%d" % (i+1), "PWR_FLAG", x, y, (1,), dval=(0, -4), bom=False); label(net, x, y, False)

note("Port at the inner edge: joins the halves, takes I2C modules", 20*G, 88*G)
for ref, value, x in (("J4", "Inner edge", 40),):
    sym("Connector_Generic", "Conn_01x06", ref, value, x*G, 98*G, range(1, 7), fp=LIB + ":Port_1x06", dref=(0, -8), dval=(0, 11))
    for i, net in enumerate(PORT): label(net, (x - 4)*G, (94 + 2*i)*G, True)
note("Battery link: fuse and resistor on each half", 20*G, 158*G)
note("I2C pull-ups and series resistors, left half only", 90*G, 158*G)
SMD = "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder"
for ref, name, value, fp, a, b, x in (
        ("F1", "Polyfuse", "0.35A hold", "Fuse:Fuse_1812_4532Metric_Pad1.30x3.40mm_HandSolder", "VBAT", "VBAT_F", 28),
        ("R1", "R", "2R2 1W", "Resistor_SMD:R_2512_6332Metric_Pad1.40x3.35mm_HandSolder", "VBAT_F", "LINK", 50),
        ("C1", "C", "10u, optional", "Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder", "LINK", "GND", 72),
        ("R2", "R", "330", SMD, "SDA", "SDA_X", 94), ("R3", "R", "330", SMD, "SCL", "SCL_X", 116),
        ("R4", "R", "4k7", SMD, "VCC", "SDA", 138), ("R5", "R", "4k7", SMD, "VCC", "SCL", 160)):
    y = 168*G
    sym("Device", name, ref, value, x*G, y, (1, 2), fp=fp, dref=(5, -1.5), dval=(8, 1.5))
    label(a, x*G, y - 3*G, False); label(b, x*G, y + 3*G, False)
note("Bluetooth channel and pairing button, left half only. The button takes the free matrix position.", 95*G, 122*G)
x, y = 150*G, 128*G + 0
sym("Switch", "SW_SP3T", SLIDER, "SK13D07VG5", x, y, (1, 2, 3, 4), fp=LIB + ":SK13D07", dref=(0, -5), dval=(0, 5.5))
for n, dx, dy in (("1", 4, -2), ("2", 4, 0), ("4", 4, 2), ("3", -4, 0)): label(SLIDER_NETS[n], x + dx*G, y + dy*G, dx < 0)
x = 108*G
sym("Switch", "SW_Push", BUTTON, "Pair", x, y, (1, 2), fp=LIB + ":Tact_3x6_2pin", dref=(0, -5), dval=(0, 3))
sym("Device", "D", "D42", "1N4148W", x + 7*G, y, (1, 2), rot=180, fp=LIB + ":" + DIODE_FP, dref=(1, -2.6), hide_val=True)
label("COL6", x - 4*G, y, True); label("ROW5", x + 10*G, y, False)
note("Reset pads", 20*G, 112*G)
sym("Connector_Generic", "Conn_01x02", "J3", "Reset", 40*G, 118*G, (1, 2), fp="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", dref=(0, -3.5), dval=(0, 6))
label("RST", 36*G, 118*G, True); label("GND", 36*G, 120*G, True)

note("Side selection. Left half: close JP1-JP8 on the front. Right half: close JP11-JP18 on the back. Never both.", 20*G, 130*G)
for i, (ref, n, back, net) in enumerate(JUMPERS):
    x, y = (32 + 32*(i % 8))*G, (138 + 12*back)*G
    sym("Jumper", "SolderJumper_2_Open", ref, "RIGHT" if back else "LEFT", x, y, (1, 2), fp="Jumper:" + JUMPER_FP, dref=(0, -2.6), dval=(0, 2.6), bom=False)
    label("U%d" % n, x - 4*G, y, True); label(net, x + 4*G, y, False)

os.makedirs(PCB_DIR, exist_ok=True)
base = os.path.join(PCB_DIR, NAME)
open(base + ".kicad_sch", "w").write('(kicad_sch (version 20250114) (generator "gen_sch") (generator_version "9.0") (uuid "%s") (paper "A3")\n(title_block (title "TypeTensor-2026") (rev "0.10") (comment 1 "CC BY-NC-ND 4.0"))\n(lib_symbols\n%s\n)\n%s\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n' % (
    ROOT, "\n".join(lib_symbol(*u) for u in used), "\n".join(items)))
row = '(lib (name "%s")(type "KiCad")(uri "%s")(options "")(descr ""))'
open(os.path.join(PCB_DIR, "sym-lib-table"), "w").write("(sym_lib_table\n  (version 7)\n  %s\n)\n" % (row % (LIB, "${KIPRJMOD}/../lib/%s.kicad_sym" % LIB)))
open(os.path.join(PCB_DIR, "fp-lib-table"), "w").write("(fp_lib_table\n  (version 7)\n  %s\n)\n" % (row % (LIB, "${KIPRJMOD}/../lib/%s.pretty" % LIB)))
if not os.path.exists(base + ".kicad_pro"):
    json.dump({"meta": {"filename": NAME + ".kicad_pro", "version": 3}}, open(base + ".kicad_pro", "w"), indent=2)
print("schematic written")
