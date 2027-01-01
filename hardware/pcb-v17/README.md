# PCB v0.17: strip beside the right keys nearly empty

[v0.16](../pcb-v16/README.md) with other places for some parts of the **right half**. Everything else in its README applies here too: what to measure first, soldering, battery, controller pins.
**Untested. ERC and DRC pass.**

- `LED101`-`LED103` with `R106`-`R108` below them, `R101` and `F101` are in the rear corner by the joint, `C101` is below `R101`. None of them reaches past the edge of the plate.
- The strip beside the keys, 5.85 mm wide, now holds only the port `J104` and its supply track.
- The left half has not changed. Schematic, plates and firmware pins are those of v0.16.
- **The case does not fit yet:** `case/` still has the light tubes of the indicators at their old places.

What still needs the strip: the port, and the openings for the stabilizer wires of Backspace and Enter, which end 6.35 mm from the edge of the board.
