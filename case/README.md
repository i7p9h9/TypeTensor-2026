# Case

**First draft, never printed.** It is made by a script from the dimensions of PCB v0.15, so the walls, supports and openings follow the board.

![Both halves with plain blocks for the keycaps](../docs/img/case.png)

To turn it around, open the [3D page](https://i7p9h9.github.io/TypeTensor-2026/case.html): it takes the case apart and hides parts. The same page is in the repository as `docs/case.html` and works offline.

| Part | Files in `stl/` and `step/` | Size, mm |
|---|---|---|
| Left half | `left-tray`, `left-cover` | 166 x 142 |
| Right half | `right-tray`, `right-cover` | 185 x 142 |
| Ring between board and plate, 15 pcs | `spacer.stl` | 5 x 1 |

`step/assembly.step` holds all four large parts in place, for further work in another CAD program.

At the cover it is 14.1 mm high, at the keycaps 14.9 mm. The controller is soldered straight onto the board: see [controller options](../docs/controller-options.md).

### Variant with sockets

`sockets/` holds the same parts for a controller in 7 mm sockets, with a raised corner of 23.3 mm. The trays differ slightly as well, so do not mix the two sets.

![Variant with sockets](../docs/img/case-sockets.png)

### Variant for PCB v0.16

`sunk/` holds the case for [PCB v0.16](../hardware/pcb-v16/README.md), where the battery lies on the floor and the controller lies chip down in an opening. [3D page](https://i7p9h9.github.io/TypeTensor-2026/case-sunk.html), also in the repository as `docs/case-sunk.html`.

![Variant for PCB v0.16](../docs/img/case-sunk.png)

| Place | Height, mm | Set by |
|---|---|---|
| Cover over battery and controller | 10.0 | Battery 6 mm + 0.8 mm for swelling |
| Cover at the inner end and beside the keys | 12.2 | Slider and magnetic connector, both taken as 5 mm |
| Keycaps | 14.9 | Unchanged |

USB-C is close to the desk: its middle is at 3.9 mm, and a plug 7.5 mm thick reaches down to 0.1 mm. The opening in the wall therefore runs down to the desk, and the case needs rubber feet of about 2 mm (they stick out 1.4 mm).

### Variant for PCB v0.19

`slim/` holds the case for [PCB v0.19](../hardware/pcb-v19/README.md), which has no strip beside the keys. [3D page](https://i7p9h9.github.io/TypeTensor-2026/case-slim.html), also in the repository as `docs/case-slim.html`.

![Variant for PCB v0.19](../docs/img/case-slim.png)

- Left half 159.3 x 141.6 mm, right half 178.3 x 141.6 mm. Heights are those of the variant for v0.16.
- The cover lies only behind the keys. Its higher part is 23 mm wide, at the joint, over the port and the switches.
- With the halves joined there are 5.6 mm between the keycaps of the two sides, if a keycap is 18 mm wide. The wall at the joint is 2.4 mm thick.
- The left power switch is reached through a slot in the outer wall, open from below for a fingertip. A groove inside the wall lets its knob pass when the board is lowered.
- Magnets sit at other heights along the joint than in the other variants, between the channels of the stabilizers. Halves of different variants do not fit together.
- Pressed keycaps pass the wall at the joint and the screw heads with 0.4 and 0.2 mm to spare. Measure the keycaps first.

### What limits the height

| Under the board | Below the board, mm | Source |
|---|---|---|
| Legs and posts of Choc v1: 3.0 mm below the housing, less 1.6 mm of board | 1.4 | Kailh drawing CPG135001D01 |
| Diodes, SOD-123 | up to 1.35 | Usual maximum of the package |
| All other legs and wires | trim to 1.6 | |
| **Room in the case** | **2.0** | 0.6 mm to spare for solder |

A 1.2 mm board does not make the case lower: the legs then stick out 0.4 mm further. Above the board the battery sets the limit.
**The 2u stabilizers have not been measured.** From the top of the plate to the floor there are 5.8 mm for them. If they need more, raise `BELOW`.

## How it goes together

1. Glue four 10 x 3 x 2 mm block magnets, magnetized through the 2 mm, into the inner wall of each tray: lower each into the trough in the floor and slide it into the wall. **Check the polarity first:** facing magnets of the two halves must attract. With the same pole outward everywhere on one half and the opposite pole on the other, they do.
2. Trim every leg under the board to 1.6 mm or less, then lower the board with its switches and plate into the tray. It rests on posts, plain supports and a shelf along its edge.
3. Put a 1 mm ring between board and plate at every screw hole, and drive M2 x 6 screws from above into the posts (7 on the left half, 8 on the right). The heads must be very flat, about 0.6 mm: pressed keycaps come close to them.
4. Lower the cover over the electronics until it clicks. A coin in the notch at the rear lifts it again.

Both port connectors must sit on the **upper** side of their boards, or they will not meet.

The openings are for USB-C at the outer edge, the power switch and the Bluetooth slider at the rear, the port at the inner edge, the indicators, the reset pads and the pairing button (pressed with a pin).

## Dimensions to measure

All of them are in `params.py`; `GUESS` marks those not taken from a drawing or a part. After a change run `case/build.sh`; it makes all variants. `case/build.sh sunk` makes one.

| What | Now | Affects |
|---|---|---|
| Magnetic connector: length, height, overhang | 20, 5, 3.4 mm | Opening at the joint, thickness of the inner wall |
| Controller: board and USB-C shell, anything below it | 1.6 + 3.3 mm, nothing below | Height of the raised corner and of the USB-C opening |
| 2u stabilizer, from the top of the plate down | 5.8 mm at most | Room under the board |
| Battery thickness | 6 mm + 0.8 mm for swelling | Height of the cover |
| Keycap size and height | 18 mm, 3.8 mm above the plate | Gap to the cover, height of the screw heads |
| Knobs of both switches | see `params.py` | Openings at the rear |

## Printing

The trays print as they lie. Print the covers upside down; only the variant with sockets needs supports, under its lower part. The right half needs a bed at least 190 mm wide.
Start with a short piece of the joint: the click of the cover and the pull of the magnets are untested.

## Files

`board.py` reads the board, `case.py` builds the parts, `render.py` draws the picture, `viewer.py` writes the 3D page. `check.py` compares the parts with simple blocks in place of the real components: at rest, with the keys pressed and while the case is put together. It also measures the thinnest walls.
It shows that the case fits the numbers, not that the numbers are right.
