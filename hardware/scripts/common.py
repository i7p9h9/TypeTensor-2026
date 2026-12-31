"""Shared geometry, pin map and paths. All dimensions in mm, y grows toward the user."""
import os, re, uuid

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB_DIR = os.path.join(HW, os.environ.get("PCB_OUT", "pcb"))     # PCB_OUT=folder writes elsewhere
# Where the electronics strip lies: side (outer edge), top (behind the keys) or bottom (in front of them).
LAYOUT = next((k for k in ("top", "bottom") if PCB_DIR.endswith("-" + k)), "side")
NAME = "split-ortho"
LIB = "SplitOrtho"
SYM_LIB = os.path.join(HW, "lib", LIB + ".kicad_sym")
FP_LIB = os.path.join(HW, "lib", LIB + ".pretty")
KICAD = os.environ.get("KICAD_SHARE", "/Applications/KiCad/KiCad.app/Contents/SharedSupport")

ROWS, COLS = 6, 7
# 19 mm since v0.12: the 18 mm pitch left too little material in the switch plate. Older folders keep 18 mm.
PITCH_X = PITCH_Y = 19.0 if re.search(r"pcb-v(1[2-9]|[2-9]\d)[^/]*$", PCB_DIR) else 18.0
# Since v0.13 (top layout only) there is one more column at the outer edge: number -1, net COL7, SW51-SW56.
EXTRA = bool(re.search(r"pcb-v(1[3-9]|[2-9]\d)[^/]*$", PCB_DIR))
VERSION = "0.13" if EXTRA else "0.12" if PITCH_X == 19 else "0.11"
STRIP = 25.0                       # outer strip: controller, switch, battery
BOARD_W = STRIP + COLS * PITCH_X - 0.5
BOARD_H = ROWS * PITCH_Y
FIELD_X = 22.8 - EXTRA * PITCH_X                                   # outer edge of the plate and of the top and bottom boards
def number(r, c): return 51 + r if c < 0 else r * COLS + c + 1     # of the switch and its diode
def col_net(c): return "COL%d" % (c if c >= 0 else COLS)

# Controller pins as seen from the component side with USB at the rear.
# 1..12 run down the left row, 24..13 down the right row.
NANO_PINS = {1: "P0.06", 2: "P0.08", 3: "GND", 4: "GND", 5: "P0.17", 6: "P0.20",
             7: "P0.22", 8: "P0.24", 9: "P1.00", 10: "P0.11", 11: "P1.04", 12: "P1.06",
             24: "RAW", 23: "GND", 22: "RST", 21: "VCC", 20: "P0.31", 19: "P0.29",
             18: "P0.02", 17: "P1.15", 16: "P1.13", 15: "P1.11", 14: "P0.10", 13: "P0.09"}
# Net on every controller pin. INT, DET and BT read the Bluetooth slider on the left half.
# SDA and SCL go through the jumpers, so they are on P0.06 and P0.08 on both halves: the whole right
# row of the module is meant for low-frequency signals only.
NANO_NETS = {1: "SDA", 2: "SCL", 3: "GND", 4: "GND", 5: "INT", 6: "DET",
             7: "BT", 24: "VBAT_SW", 23: "GND", 22: "RST", 21: "VCC"}
NANO_NETS.update({8: "ROW0", 13: "ROW1", 12: "ROW2", 11: "ROW3", 10: "ROW4", 9: "ROW5"})
# The farthest column takes the rearmost pin, so the columns fan out along the rear edge without crossing.
NANO_NETS.update({14 + c: "COL%d" % c for c in range(COLS)})
# With the strip above or below the keys the controller lies on its side, USB toward the outer edge, and the
# columns take the pin row next to the keys.
if LAYOUT != "side":
    near, far = (range(5, 13), range(13, 21)) if LAYOUT == "top" else (range(20, 12, -1), range(12, 4, -1))
    NANO_NETS.update(zip(near, ["COL%d" % c for c in range(COLS)] + ["ROW0" if LAYOUT == "top" else "ROW5"]))
    NANO_NETS.update(zip(far, (["BT", "DET", "INT"] if LAYOUT == "top" else ["INT", "DET", "BT"]) + ["ROW%d" % r for r in ((1, 2, 3, 4, 5) if LAYOUT == "top" else (4, 3, 2, 1, 0))]))
if EXTRA:                                                          # COL7 takes the line of the third slider position
    assert LAYOUT == "top"
    NANO_NETS.update(zip(range(5, 21), [col_net(c) for c in range(-1, COLS)] + ["ROW0", "DET", "INT"] + ["ROW%d" % r for r in range(1, 6)]))
# The controller always faces up, so on the flipped right half pin n lands in hole 25 - n (holes are
# numbered as pins of the left half). Rows 1-4 mix power with signals: solder jumpers join each of these
# holes to its left-half net on the front and to its right-half net on the back. The other holes carry
# GPIO only and are remapped in firmware.
# The same port on both edges, for a module or for the other half. It is symmetric: turned around, only SDA and
# SCL swap. LINK is the battery behind a fuse and a resistor.
PORT = ("LINK", "GND", "SDA_X", "SCL_X", "GND", "LINK")
JUMPER_HOLES = [1, 2, 3, 4, 24, 23, 22, 21]
def hole_net(n):
    return "U%d" % n if n in JUMPER_HOLES else NANO_NETS[n]
JUMPER_FP = "SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm"
# (reference, hole, back side, net)
JUMPERS = [("JP%d" % (i + 1 + 10*back), n, bool(back), NANO_NETS[25 - n if back else n])
           for back in (0, 1) for i, n in enumerate(JUMPER_HOLES)]

def key_xy(r, c):
    if (r, c) == (WIDE[1], WIDE[0]): c += .5
    return STRIP + PITCH_X * (c + .5), PITCH_Y * (r + .5)

# Tall 2u spots: (column, upper row, side). On the left half a 2u key replaces two 1u keys; on the
# right half the same spot takes two 1u switches turned by 90 degrees. "side" is the x direction in
# which the stabilizer wire lies: +1 toward the inner edge, -1 toward the outer strip.
TALL = [(6, 1, 1), (6, 3, 1), (0, 3, -1)]
TALL_CELLS = {(r + i, c): side for c, r, side in TALL for i in (0, 1)}
# Since v0.13 the two spots at the inner edge take a tall key on the right half too (or two 1u ones, as before).
TALL_BOTH = TALL[:2] if EXTRA else []

# Wide 2u space bar on both halves: (left column, row). It takes the matrix position of the left
# column; the right one stays empty. The stabilizer wire lies toward the rear.
WIDE = (5, 5)
SKIP = {(WIDE[1], WIDE[0] + 1)}
CELLS = [(r, c) for r in range(ROWS) for c in range(-1 if EXTRA else 0, COLS) if (r, c) not in SKIP]
# That free position (SW42, D42) belongs to the pairing button. SW48 is the Bluetooth slider:
# pad 3 is the common one, pads 1, 2, 4 are selected by the knob from the rear to the front.
BUTTON, SLIDER = "SW42", "SW48"
SLIDER_NETS = {"1": "INT", "2": "DET", "3": "GND", "4": "BT"}
if EXTRA: SLIDER_NETS["4"] = None                                  # third position: neither INT nor DET is closed

# Indicators, right half only: there the slider lines are free. (LED, resistor, net, label)
LEDS = [("LED1", "R6", "INT", "CAPS"), ("LED2", "R7", "DET", "NUM"), ("LED3", "R8", "SDA" if EXTRA else "BT", "LANG")]
# SDA is free on the right half: R2-R5 are fitted on the left one only.

DIODE_FP = "D_SOD-123_DO-35_Reversible"
ROW_DY = -2.6                            # row tracks and cathodes, relative to the key centre
def x_wide(): return STRIP + PITCH_X * (WIDE[0] + 1)
def diode_xy(r, c):
    """Centre of the diode; it stands upright, cathode toward the rear, to the right of its key."""
    x, y = STRIP + PITCH_X * (c + 1), PITCH_Y * (r + .5) + ROW_DY + 2.05
    if (r, c) in SKIP: return 13.8, 24.6                       # pairing button, lies under the controller
    if (r, c) == (WIDE[1], WIDE[0]): return x_wide() - 8, key_xy(r, c)[1] - 2.3          # between a stabilizer opening and the key
    if r == 0: y += .65                                        # clears the column fan and the VCC track
    if c == -1 and r in (3, 4): x -= 1.5                      # clears the stabilizer openings of the tall key
    if c == 5: x -= 1.1                                       # columns 5 and 6 share a gap
    if c == 6: x = STRIP + PITCH_X*6 + 1
    return x, y

SCREWS = [(STRIP + PITCH_X*c, PITCH_Y*r) for c, r in ((1, 1), (6, 1), (0, 3), (4, 3), (1, 5), (5, 5)) + (((-1, 3),) if EXTRA else ())]

def cell_xy(r, c):
    return STRIP + PITCH_X * (c + .5), PITCH_Y * (r + .5)

def tall_xy(c, r):
    return STRIP + PITCH_X * (c + .5), PITCH_Y * (r + 1)

def uid(s):
    """Stable ids, so regenerating produces a readable diff."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "split-ortho/" + s))
