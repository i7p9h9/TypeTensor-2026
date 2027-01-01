# PCB v0.19: no strip beside the keys

The circuit, parts and controller pins are those of [v0.18](../pcb-v18/README.md). Only the shape and the places of the parts differ. What to measure first, soldering the controller and the battery: see [v0.16](../pcb-v16/README.md).
**Untested. ERC and DRC pass.**

| | v0.18 | v0.19 |
|---|---|---|
| Left half | 160.05 x 136 mm | 153.70 x 136 mm |
| Right half | 179.05 x 136 mm | 172.70 x 136 mm |
| Panel | 179.05 x 274 mm | 172.70 x 274 mm |
| Port | Beside the keys | Rear corner, 11 mm from the rear edge to its middle |
| Left power switch | Rear edge | Outer edge, lower side, 109 mm from the rear edge |

- The board ends where the plate ends. The channels for the stabilizer wires of the tall Backspace and Enter are notches in the edge, as in the plates. The plates are still those of `plate-v14`.
- On the upper side by the joint: port, battery and reset pads; Bluetooth slider and pairing button on the left; power switch and Caps indicator on the right.
- Everything else sits on the lower side: `F1`, `R1`, `C1` and the I2C parts, on the left partly below the two inner keys of the first row. The case leaves 2 mm there. Leave out the optional `C1` and `C101` if they are higher than 1.7 mm.
- Port contacts are marked `+ G D C G +`: battery, ground, `SDA`, `SCL`, ground, battery.

## Measure before ordering

The magnetic connector. It has 22 mm of edge, taken as 20 mm long. On the left its body must not reach further in than 4.4 mm from the edge of the board, where the Bluetooth slider begins.

**The board has been edited by hand** near `SW15`, `SW7`, `SW60` and the screws `H7` and `H108`. `BOARD=v19 build.sh` and `finish.sh` would overwrite those tracks.

The draft case for this board is in [`case/slim/`](../../case/README.md).
