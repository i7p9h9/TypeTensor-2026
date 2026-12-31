# PCB v0.16: sunk battery and controller

The keys, plates, screws and port are those of [v0.15](../pcb-v15/README.md). Each half has two new openings, so that the case can be lower behind the keys: 10.0 mm instead of 14.1 mm.
**Untested. ERC and DRC pass, but the board relies on sizes that have not been measured. Do not order it before the list below is done.**

- **Battery:** 93.4 x 20.3 mm, open to the rear edge. The cells lie on the floor of the case, beside the board.
- **Controller:** 34.2 x 13 mm between the pin rows, open to the outer edge. The controller lies **chip down**, USB outward; its parts hang into the opening.

## Measure first

1. Everything between the pin rows of the controller must fit into 13 mm. A KiCad drawing of the SuperMini puts the outermost part, a crystal, 6.54 mm from the middle; the opening ends at 6.5 mm. The controller lies on 0.3 mm of tape, so a part that overlaps the edge would keep it from lying flat. Its parts must not hang lower than 3.6 mm either.
2. The USB-C shell: width, height, and whether it is let into the controller board. The opening in the case depends on it.
3. The battery with its wires and protection board: at most 92.4 x 20 mm.

## Soldering the controller

1. Test the controller first. It is hard to remove later.
2. Put 0.3 mm of insulating tape along both edges of the opening, with the holes left free.
3. Lay the controller chip down, USB outward. `RAW` goes to the hole at the outer edge: in front on the left half, at the rear on the right half. **The other way up, the battery voltage reaches the wrong pins.**
4. Solder single pins or 0.6-0.8 mm wire on both sides. At most 0.8 mm may stick out above the controller and 1.6 mm below the board.

The pads are 1.5 mm, smaller than usual, to stay clear of the opening. The strip behind the controller is only 5.9 mm wide: do not bend it before the controller is soldered in.
The LEDs and the reset button of the controller face the floor. The board has its own reset pads and pairing button.

## Differences to v0.15

- Three tabs instead of four, at 10, 122.85 and 132.85 mm from the left edge: the battery opening takes the place of the others.
- The antenna end of the controller is about 8 mm from the battery on the left half and 23 mm on the right one. Check the range of the left half first.
- **The firmware pin table is different** for both halves, see below.

## Battery

Four 602045 cells, two per half, wired in parallel to `J1` and `J2` (`J101` and `J102`). The 8 mm thick 801860 needs a cover 2 mm higher.
Use protected cells of the same type and age. Before soldering two in parallel, charge both fully and check that their voltages differ by less than 0.05 V. Cover the edges of the opening with tape: the cells lie against them.

## Long keys

| Key | Left half | Right half |
|---|---|---|
| Backspace, tall | `SW16` | `SW118` |
| Enter, tall | `SW32` | `SW136` |
| Shift, tall | `SW26` | `SW119` |
| Alt, wide | `SW45` | `SW151` |
| Space, wide | `SW47` | `SW153` |

## Parts on one half only

- Left: Bluetooth slider `SW61`, pairing button `SW62` (`ROW5`/`COL7`), I2C resistors `R2`-`R5`. Expansion boards work on this half only.
- Right: `LED101` CAPS, `LED102` NUM, `LED103` LANG on the upper side, their resistors `R106`-`R108` (1.5 kohm) below. Use red, yellow or green LEDs. The two middle contacts of its port are not connected.

The slider has two contacts, `INT` and `DET`; the third position closes neither. With eight columns, I2C and the slider all 18 signal pins of the left controller are in use.
The right controller has none to spare either. `C1` and `C101` are optional.

## Port at the inner edge

`J4` and `J104`: `B+ GND SDA SCL GND B+`. Always live, ahead of the power switch, behind the fuse `F1`/`F101` and the 4.7 ohm resistor `R1`/`R101`.

## Controller pins

`COL0` is at the outer edge of each half. In the schematic the nets of the halves start with `L_` and `R_`.

| Net | Left half | Right half |
|---|---|---|
| ROW0 | P1.11 | P0.24 |
| ROW1 | P1.13 | P0.22 |
| ROW2 | P1.15 | P0.20 |
| ROW3 | P0.02 | P0.17 |
| ROW4 | P0.29 | P0.08 |
| ROW5 | P0.31 | P0.06 |
| COL0 | P0.10 | P1.00 |
| COL1 | P0.09 | P0.11 |
| COL2 | P1.06 | P1.04 |
| COL3 | P1.04 | P1.06 |
| COL4 | P0.11 | P0.09 |
| COL5 | P1.00 | P0.10 |
| COL6 | P0.24 | P1.11 |
| COL7 | P0.22 | P1.13 |
| COL8 | - | P1.15 |
| SDA | P0.06 | - |
| SCL | P0.08 | - |
| INT | P0.17 | - |
| DET | P0.20 | - |
| CAPS | - | P0.31 |
| NUM | - | P0.29 |
| LANG | - | P0.02 |
