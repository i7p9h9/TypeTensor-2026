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
PITCH_X, PITCH_Y = 18.0, 17.0
STRIP = 25.0                       # outer strip: controller, switch, battery
BOARD_W = STRIP + COLS * PITCH_X - 0.5
BOARD_H = ROWS * PITCH_Y

# Controller pins as seen from the component side with USB at the rear.
# 1..12 run down the left row, 24..13 down the right row.
NANO_PINS = {1: "P0.06", 2: "P0.08", 3: "GND", 4: "GND", 5: "P0.17", 6: "P0.20",
             7: "P0.22", 8: "P0.24", 9: "P1.00", 10: "P0.11", 11: "P1.04", 12: "P1.06",
             24: "RAW", 23: "GND", 22: "RST", 21: "VCC", 20: "P0.31", 19: "P0.29",
             18: "P0.02", 17: "P1.15", 16: "P1.13", 15: "P1.11", 14: "P0.10", 13: "P0.09"}
# Net on every controller pin. P0.09 is spare.
NANO_NETS = {1: "DET", 2: "INT", 3: "GND", 4: "GND", 5: "SDA", 6: "SCL",
             24: "VBAT_SW", 23: "GND", 22: "RST", 21: "VCC", 13: None}
NANO_NETS.update({7 + r: "ROW%d" % r for r in range(ROWS)})
NANO_NETS.update({20 - c: "COL%d" % c for c in range(COLS)})

def key_xy(r, c):
    return STRIP + PITCH_X * (c + .5), PITCH_Y * (r + .5)

def uid(s):
    """Stable ids, so regenerating produces a readable diff."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "split-ortho/" + s))
