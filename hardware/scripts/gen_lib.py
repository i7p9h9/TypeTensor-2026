"""Project symbols and footprints, drawn from manufacturer dimensions."""
import os
from common import *

os.makedirs(FP_LIB, exist_ok=True)

def fx(size=1.27, extra=""):
    return "(effects (font (size %g %g))%s)" % (size, size, extra)

# --- symbol -----------------------------------------------------------------
def nano_symbol():
    kinds = {"GND": "power_in", "RAW": "power_in", "VCC": "power_out", "RST": "input"}
    pins = []
    for n, name in sorted(NANO_PINS.items()):
        left = n <= 12
        y = 13.97 - 2.54 * ((n - 1) if left else (24 - n))
        pins.append('(pin %s line (at %g %g %d) (length 2.54) (name "%s" %s) (number "%d" %s))' % (
            kinds.get(name, "bidirectional"), -15.24 if left else 15.24, y, 0 if left else 180, name, fx(), n, fx()))
    prop = lambda k, v, y, hide="": '(property "%s" "%s" (at 0 %g 0) %s %s)' % (k, v, y, hide, fx())
    return '\n'.join(['(symbol "nice_nano" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
        prop("Reference", "U", 17.78), prop("Value", "nice_nano", -17.78),
        prop("Footprint", LIB + ":nice_nano", 0, "(hide yes)"), prop("Datasheet", "https://nicekeyboards.com/docs/nice-nano/", 0, "(hide yes)"),
        prop("Description", "nRF52840 board with Pro Micro footprint", 0, "(hide yes)"),
        '(symbol "nice_nano_0_1" (rectangle (start -12.7 16.51) (end 12.7 -16.51) (stroke (width 0.254) (type default)) (fill (type background))))',
        '(symbol "nice_nano_1_1"', *pins, '))'])

# --- footprints --------------------------------------------------------------
def pad(num, kind, shape, x, y, w, h, layers, drill=None):
    return '(pad "%s" %s %s (at %g %g) (size %g %g)%s (layers %s)%s)' % (
        num, kind, shape, x, y, w, h, " (drill %g)" % drill if drill else "", layers,
        " (roundrect_rratio 0.25)" if shape == "roundrect" else "")
CU = '"*.Cu" "*.Mask"'
def th(num, x, y, size, drill): return pad(num, "thru_hole", "circle", x, y, size, size, CU, drill)
def hole(x, y, d): return pad("", "np_thru_hole", "circle", x, y, d, d, CU, d)
def rect(x0, y0, x1, y1, layer, w=.12):
    return '(fp_rect (start %g %g) (end %g %g) (stroke (width %g) (type solid)) (fill no) (layer "%s"))' % (x0, y0, x1, y1, w, layer)
def text(s, x, y, layer, size=.9):
    m = " (justify mirror)" if layer.startswith("B.") else ""
    return '(fp_text user "%s" (at %g %g) (layer "%s") (effects (font (size %g %g) (thickness %g))%s))' % (s, x, y, layer, size, size, size * .15, m)
def footprint(name, descr, attr, body, ref=(0, 0)):
    p = lambda k, v, y, layer, hide="": '(property "%s" "%s" (at %g %g) (layer "%s") %s (effects (font (size 0.8 0.8) (thickness 0.12))))' % (k, v, ref[0], ref[1] + y, layer, hide)
    out = '\n  '.join(['(footprint "%s" (version 20241229) (generator "gen_lib") (layer "F.Cu")' % name, '(descr "%s")' % descr,
        p("Reference", "REF**", 0, "F.Fab"), p("Value", name, 1.2, "F.Fab"), '(attr %s)' % attr, *body]) + '\n)\n'
    open(os.path.join(FP_LIB, name + ".kicad_mod"), "w").write(out)

# Kailh drawing CPG135001D01-12: post 3.4, locating holes 1.9 at +-5.5,
# pins 1.2 at 5.9 on the axis and at (3.8, 5.0). Second pin is mirrored so the switch fits either side.
choc = [hole(0, 0, 3.4), hole(-5.5, 0, 1.9), hole(5.5, 0, 1.9),
        th("1", 0, 5.9, 2, 1.2), th("2", -5, 3.8, 2, 1.2), th("2", 5, 3.8, 2, 1.2)]
for s in "FB":
    choc += [rect(-6.9, -6.9, 6.9, 6.9, s + ".Fab", .1), rect(-6.9, -6.9, 6.9, 6.9, s + ".CrtYd", .05)]
choc.append(rect(-8.75, -8.25, 8.75, 8.25, "Dwgs.User", .1))
footprint("Choc_V1_Reversible", "Kailh Choc v1 PG1350, reversible, soldered", "through_hole", choc, (0, -3))

# Pro Micro outline 18x33. Header offset from the board end must be checked on a real part.
FIRST, L, W = 3.8, 33.0, 18.0
nano = []
for n in NANO_PINS:
    left = n <= 12
    nano.append(th(n, -7.62 if left else 7.62, FIRST + 2.54 * ((n - 1) if left else (24 - n)), 1.7, 1.0))
for s in "FB":
    nano += [rect(-W/2, 0, W/2, L, s + ".SilkS"), rect(-W/2, 0, W/2, L, s + ".CrtYd", .05), rect(-W/2, 0, W/2, L, s + ".Fab", .1),
             text("USB", 0, 1.6, s + ".SilkS"), text("ANTENNA", 0, L - 1.6, s + ".SilkS")]
nano += [text("FACE UP", 0, 15, "F.SilkS"), text("FACE DOWN", 0, 15, "B.SilkS")]
footprint("nice_nano", "nice!nano or compatible. Face up on F, face down on B: same pinout", "through_hole", nano, (0, 18))

# MSK12C02 land pattern on both sides, sharing the locating holes. 2 is the common contact.
sw = [hole(-1.5, 0, .85), hole(1.5, 0, .85)]
for s, m in (("F", 1), ("B", -1)):
    ly = '"%s.Cu" "%s.Mask" "%s.Paste"' % (s, s, s)
    for n, x in ((1, -2.25), (2, .75), (3, 2.25)):
        sw.append(pad(n, "smd", "roundrect", m * x, -1.95, .6, 1.3, ly))
    for x in (-3.675, 3.675):
        for y in (-1.1, 1.1):
            sw.append(pad("", "smd", "roundrect", x, y, 1.05, .7, ly))
    sw += [rect(-3.35, -1.35, 3.35, 1.35, s + ".Fab", .1), rect(-4.4, -2.8, 4.4, 2.9, s + ".CrtYd", .05)]
footprint("MSK12C02_Reversible", "Shouhan MSK12C02 slide switch, reversible", "smd", sw)

open(SYM_LIB, "w").write('(kicad_symbol_lib (version 20241209) (generator "gen_lib")\n' + nano_symbol() + '\n)\n')
print("library written")
