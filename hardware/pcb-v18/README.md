# PCB v0.18: I2C on both ports

[v0.17](../pcb-v17/README.md) with I2C on the right half too, so that an expansion module works at either half. What to measure first, soldering the controller and the battery: see [v0.16](../pcb-v16/README.md).
**Untested. ERC and DRC pass.**

- The right half has `SDA` and `SCL` on the middle contacts of its port. In return the Num and Lang indicators are gone; `LED101`, Caps, stays.
- Both halves have a BSS138 in each I2C line: `Q1`, `Q2` on the left, `Q101`, `Q102` on the right. The gate is on the 3.3 V of its own half. While a half is switched off, its controller is cut off from the port and cannot hold the bus down.
- The plates are those of v0.15. **The case does not fit yet:** its light tubes are at the old places of the indicators.

## Rules for modules

- The port carries battery voltage. A module makes its own 3.3 V and has its own pull-ups to it on `SDA` and `SCL`.
- `B+` is ahead of the power switch. A module with a battery of its own leaves `B+` open and takes only `GND`, `SDA` and `SCL`.
- To fit either half, or between them, a module needs a connector at both edges.
- Only one half may talk to a module at a time. The hardware does not see to that; the firmware has to.

## Parts, both halves

| Part | Number | References |
|---|---|---|
| BSS138, SOT-23 | 4 | `Q1`, `Q2`, `Q101`, `Q102` |
| 330 ohm, 0805 | 4 | `R2`, `R3`, `R102`, `R103` |
| 4.7 kohm, 0805 | 4 | `R4`, `R5`, `R104`, `R105` |
| 1.5 kohm, 0805 | 1 | `R106`, on the lower side |
| LED, 0805 | 1 | `LED101` |

## Controller pins

**The right half differs from v0.16 and v0.17.** I2C there is on pins meant for fast signals.

| Net | Left half | Right half |
|---|---|---|
| ROW0 | P1.11 | P0.29 |
| ROW1 | P1.13 | P0.22 |
| ROW2 | P1.15 | P0.20 |
| ROW3 | P0.02 | P0.17 |
| ROW4 | P0.29 | P0.08 |
| ROW5 | P0.31 | P0.06 |
| COL0 | P0.10 | P0.11 |
| COL1 | P0.09 | P1.04 |
| COL2 | P1.06 | P1.06 |
| COL3 | P1.04 | P0.09 |
| COL4 | P0.11 | P0.10 |
| COL5 | P1.00 | P1.11 |
| COL6 | P0.24 | P1.13 |
| COL7 | P0.22 | P1.15 |
| COL8 | - | P0.02 |
| SDA | P0.06 | P0.24 |
| SCL | P0.08 | P1.00 |
| INT | P0.17 | - |
| DET | P0.20 | - |
| CAPS | - | P0.31 |
