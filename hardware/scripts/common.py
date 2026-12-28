"""Shared geometry, pin map and paths. All dimensions in mm, y grows toward the user."""
import os, uuid

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB_DIR = os.path.join(HW, "pcb")
NAME = "split-ortho"
LIB = "SplitOrtho"
SYM_LIB = os.path.join(HW, "lib", LIB + ".kicad_sym")
FP_LIB = os.path.join(HW, "lib", LIB + ".pretty")
KICAD = os.environ.get("KICAD_SHARE", "/Applications/KiCad/KiCad.app/Contents/SharedSupport")

ROWS, COLS = 6, 7
PITCH_X, PITCH_Y = 18.0, 18.0
STRIP = 25.0                       # outer strip: controller, switch, battery
BOARD_W = STRIP + COLS * PITCH_X - 0.5
BOARD_H = ROWS * PITCH_Y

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
NANO_NETS.update({8: "ROW0", 13: "ROW1", 9: "ROW2", 10: "ROW3", 11: "ROW4", 12: "ROW5"})
NANO_NETS.update({20 - c: "COL%d" % c for c in range(COLS)})
# The controller always faces up, so on the flipped right half pin n lands in hole 25 - n (holes are
# numbered as pins of the left half). Rows 1-4 mix power with signals: solder jumpers join each of these
# holes to its left-half net on the front and to its right-half net on the back. The other holes carry
# GPIO only and are remapped in firmware.
PORT = ("GND", "VCC", "SDA", "SCL", "INT", "DET")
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

# Wide 2u space bar on both halves: (left column, row). It takes the matrix position of the left
# column; the right one stays empty. The stabilizer wire lies toward the rear.
WIDE = (5, 5)
SKIP = {(WIDE[1], WIDE[0] + 1)}
# That free position (SW42, D42) belongs to the pairing button. SW48 is the Bluetooth slider:
# pad 3 is the common one, pads 1, 2, 4 are selected by the knob from the rear to the front.
BUTTON, SLIDER = "SW42", "SW48"
SLIDER_NETS = {"1": "INT", "2": "DET", "3": "GND", "4": "BT"}

SCREWS = [(43, 18), (133, 18), (25, 54), (97, 54), (43, 90), (115, 90)]

def cell_xy(r, c):
    return STRIP + PITCH_X * (c + .5), PITCH_Y * (r + .5)

def tall_xy(c, r):
    return STRIP + PITCH_X * (c + .5), PITCH_Y * (r + 1)

def uid(s):
    """Stable ids, so regenerating produces a readable diff."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "split-ortho/" + s))
