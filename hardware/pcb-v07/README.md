# PCB v0.7

The hand-edited v0.6 board with combined diode places. Assembly, jumpers, slider and expansion are described in [v0.5](../pcb/README.md).

- Each diode place takes either a 1N4148W in SOD-123 or a 1N4148 in DO-35 with legs bent to 7.62 mm. Fit one of them, on the lower side.
  SOD-123 pads are on both layers; the plated holes that join the layers are outside these pads.
- The line at the end of the place marks the cathode, toward the rear for the key diodes.
- The first row of diodes sits 0.65 mm lower than the others to clear the tracks at the rear edge.
- Edited by hand: do not run `scripts/build.sh` on this folder.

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
