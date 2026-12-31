"""Project symbols and footprints, drawn from manufacturer dimensions."""
import os
from common import *

os.makedirs(FP_LIB, exist_ok=True)

def fx(size=1.27, extra=""):
    return "(effects (font (size %g %g))%s)" % (size, size, extra)

# --- symbol -----------------------------------------------------------------
def nano_symbol():
    kinds = dict.fromkeys(("GND", "RAW", "VCC", "RST"), "passive")   # reached through solder jumpers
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

# The two tall-spot footprints overlap on purpose (only one is fitted), so they have no courtyard;
# check.py verifies their clearances instead.
# Tall spot, right half: a 1u switch turned by 90 degrees, soldered from the back side only.
# Its posts fall into the stabilizer openings, so the plate locates it.
footprint("Choc_V1_Tall_1u", "Choc v1 in a tall spot, back side only, located by the plate", "through_hole",
    [th("1", -5.9, 0, 2, 1.2), th("2", -3.8, 5, 2, 1.2), rect(-6.9, -6.9, 6.9, 6.9, "B.Fab", .1)], (0, -3))
# Tall spot, left half: 2u switch turned by 90 degrees. The slots hold its posts and clear those of the 1u switches.
slot = lambda y: '(pad "" np_thru_hole oval (at 0 %g) (size 1.9 3.9) (drill oval 1.9 3.9) (layers %s))' % (y, CU)
footprint("Choc_V1_Tall_2u", "Choc v1 2u vertical, front side only, plate-mount stabilizer", "through_hole",
    [hole(0, 0, 3.4), slot(-4.5), slot(4.5), th("1", 5.9, 0, 2, 1.2), th("2", 3.8, 5, 2, 1.2),
     rect(-6.9, -6.9, 6.9, 6.9, "F.Fab", .1), rect(-8.25, -17.75, 8.25, 17.75, "Dwgs.User", .1)], (0, -3))
# The same for both halves: the second pin has a pad for either side.
footprint("Choc_V1_Tall_2u_Reversible", "Choc v1 2u vertical, either side, plate-mount stabilizer", "through_hole",
    [hole(0, 0, 3.4), slot(-4.5), slot(4.5), th("1", 5.9, 0, 2, 1.2), th("2", 3.8, 5, 2, 1.2), th("2", 3.8, -5, 2, 1.2),
     *[rect(-6.9, -6.9, 6.9, 6.9, s + ".Fab", .1) for s in "FB"], rect(-8.25, -17.75, 8.25, 17.75, "Dwgs.User", .1)], (0, -3))

# Pro Micro outline 18x33. Header offset from the board end must be checked on a real part.
FIRST, L, W = 3.8, 33.0, 18.0
nano = []
for n in NANO_PINS:
    left = n <= 12
    nano.append(th(n, -7.62 if left else 7.62, FIRST + 2.54 * ((n - 1) if left else (24 - n)), 1.7, 1.0))
for s in "FB":
    nano += [rect(-W/2, 0, W/2, L, s + ".SilkS"), *[rect(x - 1.1, FIRST - 1.1, x + 1.1, FIRST + 11*2.54 + 1.1, s + ".CrtYd", .05) for x in (-7.62, 7.62)], rect(-W/2, 0, W/2, L, s + ".Fab", .1),
             text("USB", 0, 1.6, s + ".SilkS"), text("ANTENNA", 0, L - 1.6, s + ".SilkS")]
for s in "FB":
    nano += [text(t, 0, y, s + ".SilkS") for t, y in (("SOLDER ALL 8", 14), ("THIS SIDE ONLY", 15.5), ("CHIP FACE UP", 18.5))]
footprint("nice_nano", "nice!nano or compatible, chip up on either side. Pads are numbered for the front; courtyard covers the pin rows only, jumpers sit between them", "through_hole", nano, (0, 18))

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

# Bare row of wire holes for the inner edge, tight enough to sit next to a screw.
footprint("Port_1x06", "Six wire holes, 2.54 mm pitch, for a magnetic connector or a module", "through_hole",
    [th(i + 1, -2.54*i, 0, 1.7, 1.0) for i in range(6)] + [rect(-13.6, -.9, .9, .9, s + ".CrtYd", .05) for s in "FB"], (-6.35, 0))

# Shouhan SK13D07VG5 drawing (2021-06-09): pins at -4, 0, 2, 4, frame legs 12.3 apart, body 12.8 x 4.5,
# knob 4 mm long toward +y. The clip joins contacts 4 mm apart, so the pin at 0 is common.
leg = lambda x: '(pad "" thru_hole oval (at %g 0) (size 1.4 2.2) (drill oval 0.8 1.6) (layers %s))' % (x, CU)
slider = [leg(-6.15), leg(6.15)] + [th(n, x, 0, 1.5, .9) for n, x in (("1", -4), ("3", 0), ("2", 2), ("4", 4))]
for s in "FB":
    slider += [rect(-6.4, -2.25, 6.4, 2.25, s + ".Fab", .1), rect(-6.8, -2.4, 6.8, 2.4, s + ".CrtYd", .05)]
slider.append(rect(-3, 2.25, 3, 6.25, "Dwgs.User", .1))
footprint("SK13D07", "Shouhan SK13D07VG slide switch, 1P3T, right angle", "through_hole", slider)
# SOD-123 for either side: every pad is on both layers, joined by a small plated hole beyond the lead end.
diode = ['(pad "%s" thru_hole roundrect (at %g 0) (size 1.7 1.3) (drill 0.3 (offset %g 0)) (layers %s) (roundrect_rratio 0.15))' % (n, 2.55*s, -.5*s, CU) for n, s in (("1", -1), ("2", 1))]
for s in "FB":
    diode += [rect(-1.35, -.8, 1.35, .8, s + ".Fab", .1), rect(-3.35, -1, 3.35, 1, s + ".CrtYd", .05), rect(-3.2, -.65, -3.2, .65, s + ".SilkS", .15).replace("fp_rect", "fp_line").replace(" (fill no)", "")]
footprint("D_SOD-123_Reversible", "SOD-123 diode, solderable on either side, pad 1 is the cathode", "smd", diode, (0, 0))
# Either diode on either side: SOD-123 pads on both layers between the holes of a DO-35. The holes join the
# layers and stay clear of the SMD pads; the necks between them are under the mask.
diode = []
for n, k in (("1", -1), ("2", 1)):
    diode.append(th(n, 3.81*k, 0, 1.4, .7))
    for s in "FB":
        diode += [pad(n, "smd", "rect", 1.775*k, 0, 1.15, 1.2, '"%s.Cu" "%s.Mask" "%s.Paste"' % (s, s, s)),
                  pad(n, "smd", "rect", 2.9*k, 0, 1.4, .5, '"%s.Cu"' % s)]
for s in "FB":
    diode += [rect(-1.35, -.8, 1.35, .8, s + ".Fab", .1), rect(-4.75, -1, 4.75, 1, s + ".CrtYd", .05), rect(-4.8, -.65, -4.8, .65, s + ".SilkS", .15).replace("fp_rect", "fp_line").replace(" (fill no)", "")]
footprint("D_SOD-123_DO-35_Reversible", "SOD-123 or DO-35 (7.62 mm) diode, solderable on either side, pad 1 is the cathode", "through_hole", diode, (0, 0))
# Generic 3 x 6 x 4.3 mm tact switch with two legs 6.5 mm apart.
tact = [th("1", -3.25, 0, 1.7, 1.0), th("2", 3.25, 0, 1.7, 1.0)]
for s in "FB": tact += [rect(-3, -1.75, 3, 1.75, s + ".Fab", .1), rect(-4.2, -1.85, 4.2, 1.85, s + ".CrtYd", .05)]
footprint("Tact_3x6_2pin", "Tact switch 3 x 6 mm, two legs, 6.5 mm pitch", "through_hole", tact)

# --- since v0.14: every half is its own board, so the parts sit on one side only. For the right half they are flipped as usual.
# The switch covers 1u and 2u, upright and turned; its courtyard is on the switch side.
footprint("Choc_V1", "Kailh Choc v1 PG1350, soldered", "through_hole",
    [hole(0, 0, 3.4), hole(-5.5, 0, 1.9), hole(5.5, 0, 1.9), th("1", 0, 5.9, 2, 1.2), th("2", -5, 3.8, 2, 1.2),
     rect(-6.9, -6.9, 6.9, 6.9, "F.Fab", .1), rect(-6.9, -6.9, 6.9, 6.9, "F.CrtYd", .05)], (0, -3))
footprint("nice_nano_Single", "nice!nano or compatible, chip up. Courtyard covers the pin rows only", "through_hole",
    [e for e in nano if '"B.' not in e and "SOLDER ALL" not in e and "THIS SIDE" not in e], (0, 18))
# Chip down over an opening in the board: the rows change places, the pads are smaller to stay clear of the edge.
down = [th(n, (7.62 if n <= 12 else -7.62), 3.8 + 2.54*((n - 1) if n <= 12 else (24 - n)), 1.5, 1.0) for n in range(1, 25)]
footprint("nice_nano_Down", "nice!nano or compatible, chip down, parts in an opening of the board", "through_hole",
    down + [rect(-9, 0, 9, 33, "F.Fab", .1), rect(6.77, 2.95, 8.47, 32.6, "F.CrtYd", .05), rect(-8.47, 2.95, -6.77, 32.6, "F.CrtYd", .05)], (0, 18))
footprint("MSK12C02", "Shouhan MSK12C02 slide switch", "smd", [e for e in sw if '"B.' not in e])
# Row of holes on a break-off tab, 5 mm wide.
footprint("MouseBites_5mm", "Break-off tab: six 0.5 mm holes", "exclude_from_pos_files exclude_from_bom", [hole(-2 + .8*i, 0, .5) for i in range(6)])
open(SYM_LIB, "w").write('(kicad_symbol_lib (version 20241209) (generator "gen_lib")\n' + nano_symbol() + '\n)\n')
print("library written")
