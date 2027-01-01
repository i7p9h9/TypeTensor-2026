"""Every dimension of the case that is not taken from the board, in mm. Heights of parts are above the upper side of the board.

GUESS marks what has not been measured on a real part: measure it, change the number, run case/build.sh again.
"""
import os
CASE = os.environ.get("CASE") or "flush"        # flush: the controller is soldered straight onto the board; sockets: it stands in 7 mm sockets
FLUSH, SUNK, SLIM = CASE != "sockets", CASE in ("sunk", "slim"), CASE == "slim"    # slim: PCB v0.19, sunk without a strip beside the keys; sunk: PCB v0.16, controller chip down in an opening, battery on the floor of the tray
# Printing
WALL, INNER_WALL = 2.4, 2.4 if SLIM else 3.0      # outer walls; wall between the halves, which holds the magnets
FLOOR, ROOF = 1.6, 1.6
GAP = 0.4                        # around the board
FIT = 0.15                       # between the tray and the cover
RADIUS, CORNER = 4.0, 1.0         # vertical corners outside and inside; the plates have square corners
# Board stack
PCB = 1.6                        # ordered thickness, 1.6 or 1.2
LEGS = 3.0                       # Kailh drawing CPG135001D01: nothing of a Choc v1 reaches lower than this below its housing
BELOW = max(LEGS - PCB, 1.35) + 0.6    # room under the board: legs or SOD-123 diodes, and 0.6 mm for solder. Trim all other legs to 1.6 mm
SPACER = 1.0                     # board to plate: 2.2 mm of a Choc v1 housing less the plate
PLATE = 1.2
RIM = 1.0                        # walls above the plate
SCREW_PILOT, SCREW_DEPTH = 1.7, 3.0   # M2 x 6 self-tapping from above, blind; 3.2 mm for a heat-set insert
POST, PILLAR, LEDGE = 5.0, 4.0, 1.0   # screw posts, plain supports, shelf under the board edge
SCREW_HEAD = (3.8, 0.6)          # GUESS: only very flat M2 heads fit under pressed keycaps
# Keys
CAP = 18.0                       # GUESS: keycap width per 1u, both ways
CAP_REST, CAP_TOP, TRAVEL = 3.8, 7.5, 3.0   # GUESS: lower and upper edge of a cap above the plate
# Controller
SOCKET, HEADER = 7.0, 2.5        # sockets from the parts list; GUESS: plastic of the pin header
if FLUSH: SOCKET, HEADER = 0.3, 0.0    # insulating tape only. GUESS: nothing sticks out below the controller, its USB-C shell included
CTRL_PCB, USB = 1.6, (9.0, 3.3)  # GUESS: thickness of the controller board; width and height of the USB-C shell
PIN_TOP = 0.8                    # sunk: solder and wire ends above the controller
CHIPS = (6.4, 1.6)               # sunk: half width of the parts between the pin rows, from a KiCad drawing of the SuperMini; GUESS: their height
USB_OUT = 1.0                    # GUESS: how far the shell sticks out of the controller board
USB_PLUG = (13.0, 7.5)           # opening for the plug or the magnetic tip
# Battery
BATTERY_H, SWELL = 6.0, 0.8      # 602045; set 8.0 for the 801860
# Magnetic connector of the port
PORT = (20.0, 5.0)               # GUESS: length along the edge, height
PORT_OUT = GAP + INNER_WALL      # GUESS: past the board edge; as drawn, flush with the wall
# Switches at the rear edge
POWER_H, POWER_OUT, POWER_KNOB = 1.4, 1.8, 3.6      # GUESS: MSK12C02 height, knob past its body, knob with its travel
SLIDER_H, SLIDER_KNOB = 5.0, (6.0, 4.0, 2.5)        # GUESS: SK13D07 height; knob travel, length, height of its middle
PAIR_H = 4.3                     # push button from the parts list
LED_H = 0.8
LOW_H = {"F": 1.7, "C": 1.7, "Q": 1.2, "R": 0.7, "D": 1.35}    # slim: parts on the lower side. GUESS: fuse and capacitor
# Magnets: blocks, set into the inner wall from inside, magnetized through the thickness
MAGNET, MAGNET_FIT = (10.0, 3.0, 2.0), 0.15    # along the edge, height, thickness
MAGNET_SKIN = 0.6                # plastic left between the magnet and the joint
MAGNET_Y = (-11.0, 38.0, 76.0, 102.0) if SLIM else (-9.0, 14.0, 62.0, 100.0)    # slim: between the notches for the stabilizers
# Cover: tongue on the tray, groove in the cover, small beads that click
TONGUE, TONGUE_H, BEAD = 1.0, 2.5, 0.35
FOOT = (10.4, 0.6)               # recesses for 10 mm rubber feet
