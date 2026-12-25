# PCB v0.1

One reversible two-layer board, 150.5 x 102 mm. **Untested: do not order before the checks in `docs/plan.md`.**

- Front (F) up is the left half, back (B) up is the right half.
- Switches go on the upper side, diodes on the lower side. The cathode is always the square pad.
- The controller faces up on the left half and down on the right half, USB at the rear in both cases.
- The power switch is fitted on the upper side.
- Matrix is `col2row`; `COL0` is next to the outer strip on both halves, so columns are mirrored on the right.

| Net | Controller pins |
|---|---|
| `ROW0`-`ROW5` | P0.22, P0.24, P1.00, P0.11, P1.04, P1.06 |
| `COL0`-`COL6` | P0.31, P0.29, P0.02, P1.15, P1.13, P1.11, P0.10 |
| `SDA`, `SCL`, `INT`, `DET` | P0.17, P0.20, P0.08, P0.06 |
| Spare | P0.09 |
