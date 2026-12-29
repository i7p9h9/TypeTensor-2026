# PCB v0.6, variant

The same board as [v0.5](../pcb/README.md) (assembly, jumpers, slider and expansion are described there) with these changes:

- Diodes are 1N4148W in SOD-123, one to the right of each key. Fit them on the lower side. Every pad is on both layers,
  so the same place works on either half; the cathode is the pad next to the line, toward the rear.
- Columns leave the controller as parallel tracks on the back and run straight between the keys. Rows are straight tracks on the front.
- `ROW2`-`ROW5` and all columns except `COL3` moved to other controller pins. **The pin table of v0.5 does not apply:**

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

Generated with `PCB_OUT=pcb-v06`; `scripts/matrix_tracks.py` holds the matrix layout.
