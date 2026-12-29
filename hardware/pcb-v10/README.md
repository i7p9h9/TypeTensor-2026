# PCB v0.10

The hand-edited v0.7 board with a symmetric port at the inner edge that joins the halves or takes an I2C expansion board, and a battery link.
156.9 x 108 mm: 6.35 mm added at the inner edge. **Untested: do not order before the checks in `docs/plan.md`.**
Controller, jumpers and switches are described in [v0.5](../pcb/README.md), diode places in [v0.7](../pcb-v07/README.md);
the expansion section of v0.5 no longer applies.

## Port

`J4` (inner edge, parallel to it) is a row of wire holes, 2.54 mm pitch, wired

`B+  GND  SDA  SCL  GND  B+`

- `B+` is the battery behind `F1` and `R1`, taken before the power switch. **It is always live**, with the keyboard off too.
- Turned around, power stays right and only `SDA` and `SCL` swap: I2C does not work, nothing is damaged.
- Shifted by one contact, `B+` meets `GND`; the fuse and the resistor limit the current. A shift by two puts `B+` on a
  signal, so the case must not allow it.
- In version 1 this is the only place for expansion boards: on the left half, or between the halves if the board passes all six contacts through.
- There is no 3.3 V, interrupt or detect line. A module needs its own low-quiescent 3.3 V regulator, open-drain I2C and no pull-ups.
- Hole pitch and position are for wires. Check the footprint of the magnetic connector before soldering one directly.

## Battery link

When the halves are pushed together, both batteries work in parallel and either USB-C port charges both.
The right half is the same board turned over, so equal contacts face each other. The added edges leave the keys
of the joined halves about 12 mm further apart than the normal pitch, plus whatever the connector sticks out.

- Fit `F1` (resettable fuse, 1812, 0.35 A hold) and `R1` (2.2 ohm, 1 W, 2512) on **both** halves: a contact without them is a bare battery.
- Two equal protected cells only. Charge both before joining the halves for the first time.
- With 4.4 ohm in total, a difference of 1 V gives a little over 0.2 A.
- `C1` is optional, leave it out.

## Other parts

- `R2`, `R3`: 330 ohm in series with `SDA`, `SCL`. `R4`, `R5`: 4.7 kohm pull-ups. All 0805. Fit them on the **left half only**: they are needed for modules,
  and without them the right controller stays off the shared I2C lines when the halves are joined.
- `F1`, `R1`-`R5` and `C1` are always on the front of the board: that is the upper side of the left half and the lower side of the right one.
- `INT` and `DET` now go only to the Bluetooth slider.

## Controller pins

| Net | Left half | Right half |
|---|---|---|
| SDA | P0.06 | P0.06 |
| SCL | P0.08 | P0.08 |
| INT | P0.17 | P0.31 |
| DET | P0.20 | P0.29 |
| BT | P0.22 | P0.02 |
| ROW0 | P0.24 | P1.15 |
| ROW1 | P0.09 | P1.06 |
| ROW2 | P1.06 | P0.09 |
| ROW3 | P1.04 | P0.10 |
| ROW4 | P0.11 | P1.11 |
| ROW5 | P1.00 | P1.13 |
| COL0 | P0.10 | P1.04 |
| COL1 | P1.11 | P0.11 |
| COL2 | P1.13 | P1.00 |
| COL3 | P1.15 | P0.24 |
| COL4 | P0.02 | P0.22 |
| COL5 | P0.29 | P0.20 |
| COL6 | P0.31 | P0.17 |
