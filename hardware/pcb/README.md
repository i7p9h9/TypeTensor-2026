# PCB v0.5

One reversible two-layer board, 150.5 x 108 mm. **Untested: do not order before the checks in `docs/plan.md`.**

- Front (F) up is the left half, back (B) up is the right half.
- Switches go on the upper side, diodes on the lower side. The cathode is always the square pad.
- The 2u space bar (`SW41`) uses `ROW5`/`COL5` on both halves; `ROW5`/`COL6` is the pairing button.
- Three tall spots take one 2u switch from the front (left half) or two 1u switches turned by 90 degrees
  from the back (right half). Never fit both. A tall 2u key works in parallel with the upper 1u key of its spot.
- The openings are for the feet and wire of Kailh plate-mount stabilizers. A plate is required.
- The controller sits on the upper side, chip up, USB at the rear, on both halves. Solder jumpers select the half:
  bridge all 8 on the side facing up (`JP1`-`JP8` left, `JP11`-`JP18` right) and leave the other side open.
  Do it before fitting the sockets. **With both sides bridged, battery voltage reaches GPIO P0.06 and power
  and reset are shorted to ground.**
- Before plugging the controller in, check that `VCC` and `RST` are not shorted to `GND`.
- The power switch is fitted on the upper side.
- Matrix is `col2row`; `COL0` is next to the outer strip on both halves, so columns are mirrored on the right.

Only holes 1-4 and 21-24 go through jumpers. The rest carry GPIO only, so the same net lands on a
different pin on each half and the firmware remaps it.

| Net | Left half | Right half |
|---|---|---|
| SDA | P0.06 | P0.06 |
| SCL | P0.08 | P0.08 |
| INT | P0.17 | P0.31 |
| DET | P0.20 | P0.29 |
| BT | P0.22 | P0.02 |
| ROW0 | P0.24 | P1.15 |
| ROW1 | P0.09 | P1.06 |
| ROW2 | P1.00 | P1.13 |
| ROW3 | P0.11 | P1.11 |
| ROW4 | P1.04 | P0.10 |
| ROW5 | P1.06 | P0.09 |
| COL0 | P0.31 | P0.17 |
| COL1 | P0.29 | P0.20 |
| COL2 | P0.02 | P0.22 |
| COL3 | P1.15 | P0.24 |
| COL4 | P1.13 | P1.00 |
| COL5 | P1.11 | P0.11 |
| COL6 | P0.10 | P1.04 |

- P0.09 and P0.10 are NFC pins by default; the firmware must configure them as GPIO.
- `SDA` and `SCL` go through the jumpers and stay on P0.06 and P0.08 on both halves. The other row of the
  module is meant by Nordic for low-frequency signals only, which is fine for the matrix, `INT` and `DET`.

## Bluetooth slider and pairing button, left half only

- `SW48` is a Shouhan SK13D07VG5 (three positions) at the outer edge next to the controller, knob pointing out.
  From the rear to the front it grounds `INT`, `DET` or `BT`, one position per Bluetooth host. Pin order and the
  common pin come from the maker's drawing. Contacts of other makers' "SK13D07" may differ: check with a multimeter
  that the pin second from the rear is the common one.
- `SW42` is a 3 x 6 mm tact switch with two legs, `D42` its diode. It takes the free `ROW5`/`COL6` matrix position.
- Because of the slider `INT` and `DET` are not available on the expansion ports of the left half. On the right half
  leave `SW48`, `SW42` and `D42` out: its ports keep all six lines.

## Expansion

`J2` (near the battery) and `J4` (inner edge, between the first two key rows) carry the same six nets:
`GND`, `VCC` (3.3 V), `SDA`, `SCL`, `INT`, `DET`. On `J4`, `GND` is next to the edge on both halves.

- `J4` is a row of wire holes for a magnetic connector in the case or for a module. Solder from the lower side:
  keycaps cover the upper one. No ESD parts yet.
- **To link the two halves, connect only `GND` and the signals, never `VCC` to `VCC`**: that would tie the
  regulators of both controllers together. `INT` and `DET` must not be linked either: the left ones belong to the slider.

## Tracks and ground

Signals are 0.5 mm and power up to 0.8 mm, down to 0.35 mm where a track passes between pads. Straight and
45-degree lines only. Ground is poured on both layers and not routed; apart from the antenna keepout
only small pockets between dense tracks next to the controller stay empty.
