# PCB v0.15

Two different halves on one panel, one above the other, joined by four break-off tabs. Panel 179.1 x 274 mm; left half 160.1 x 136 mm
with 8 columns and 43 keys, right half 179.1 x 136 mm with 9 columns and 49 keys. Key pitch 19 x 19 mm, electronics behind the keys.
**Untested: do not order before the checks in `docs/plan.md`.**

Every part has one place on one side. From the inner edge the electronics strip holds the port circuit, switches and battery wires, then the battery, then the controller.
The silkscreen says which side of each half faces up. Diodes go on the lower side; their pads are on both sides.

## Panel

The tabs are 5 mm wide with two rows of 0.5 mm holes and bridge a 2 mm gap. Bend them to break them off and file the edge. Copper stays at least 1.1 mm away from the tabs.
Break the halves apart before soldering.

## Battery

The place is 93.6 x 20.2 mm on both halves. It takes either of these for about 1000 mAh per half:

- one 801860 cell (8 x 18 x 60 mm), wired to `J1`/`J101`;
- two 602045 cells (6 x 20 x 45 mm) in a row, wired in parallel to `J1` and `J2` (`J101` and `J102`).

Use protected cells only. Before soldering two cells in parallel, charge both fully and check that their voltages differ by less than 0.05 V.
Use two cells of the same type and age. Put insulating tape between the cells and the board. Keep the cells at the end of the frame away from the antenna if they are shorter than the frame.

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
| ROW0 | P0.09 | P1.06 |
| ROW1 | P1.13 | P1.00 |
| ROW2 | P1.15 | P0.24 |
| ROW3 | P0.02 | P0.22 |
| ROW4 | P0.29 | P0.20 |
| ROW5 | P0.31 | P0.17 |
| COL0 | P0.17 | P0.31 |
| COL1 | P0.20 | P0.29 |
| COL2 | P0.22 | P0.02 |
| COL3 | P0.24 | P1.15 |
| COL4 | P1.00 | P1.13 |
| COL5 | P0.11 | P1.11 |
| COL6 | P1.04 | P0.10 |
| COL7 | P1.06 | P0.09 |
| COL8 | - | P1.04 |
| SDA | P0.06 | - |
| SCL | P0.08 | - |
| INT | P1.11 | - |
| DET | P0.10 | - |
| CAPS | - | P0.11 |
| NUM | - | P0.08 |
| LANG | - | P0.06 |
