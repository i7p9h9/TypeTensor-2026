# TypeTensor-2026

A low-profile, wireless split ortholinear keyboard inspired by the TypeMatrix 2030.

![Key layout: left and right halves side by side with a gap, magnets and the 6-pin port at the inner edges](docs/img/layout.svg)

Two separate halves that work apart or joined at the inner edges. The magnets are part of the [case](case/README.md), which is still a draft.

**Status: the PCB (v0.15) and switch plates are drawn and pass ERC and DRC. Nothing has been built or tested yet.**

- 92 keys, 19 x 19 mm pitch: 8 columns on the left half, 9 on the right one
- Tall 2u Backspace, Enter and Shift, wide 2u Space and Alt on both halves
- Kailh Choc v1 switches
- Two different halves made as one panel and broken apart
- nice!nano-compatible nRF52840 controllers running ZMK, 3 Bluetooth hosts selected by a slider
- Caps, Num and layout indicators on the right half
- Planned: magnets to join the halves and to stack them for transport, magnetic charging
- The port at the inner edge joins the halves and takes I2C expansion boards

## 3D view

**Click a picture to open the model in the browser:** turn it around, take it apart, hide parts. Keycaps and electronics are plain blocks.

[![Draft case for PCB v0.19, both halves](docs/img/case-slim.png)](https://i7p9h9.github.io/TypeTensor-2026/case-slim.html)

**[PCB v0.19](https://i7p9h9.github.io/TypeTensor-2026/case-slim.html)**: no strip beside the keys, 10 mm at the rear, 12.2 mm in the corner with the port

| [PCB v0.16](https://i7p9h9.github.io/TypeTensor-2026/case-sunk.html) | [PCB v0.15](https://i7p9h9.github.io/TypeTensor-2026/case.html) |
|---|---|
| [![Draft case for PCB v0.16](docs/img/case-sunk.png)](https://i7p9h9.github.io/TypeTensor-2026/case-sunk.html) | [![Draft case for PCB v0.15](docs/img/case.png)](https://i7p9h9.github.io/TypeTensor-2026/case.html) |
| Battery and controller sunk into openings in the board, 10 to 12.2 mm | Controller soldered flat on the board, 14.1 mm |

Offline: open `docs/case-slim.html`, `docs/case-sunk.html` or `docs/case.html` from a copy of the repository.

## Board

Both halves are made as one panel, one above the other, and broken apart before assembly.

<img src="docs/img/pcb-top.png" alt="Both halves on one panel, seen from above" width="480">

## Case

A parametric draft, made from the dimensions of the boards. It has not been printed; several parts still have to be measured. Details: [case/README.md](case/README.md).

## Files

| Path | Contents |
|---|---|
| `docs/` | Plan, parts list and [key layout](https://i7p9h9.github.io/TypeTensor-2026/layout.html) to look at or print 1:1 |
| `layout/` | Key layout source: `layout-kle.json` for Keyboard Layout Editor; `make_html.py` redraws `docs/layout.html` and the picture above; `variants.html` shows the layouts that were compared |
| `hardware/pcb-v15/` | Current board: both halves on one panel, room for about 1000 mAh per half |
| `hardware/plate-v14/` | Switch plates for the current board, on one panel |
| `hardware/lib/` | Project symbols and footprints |
| `hardware/scripts/` | Board generation and checks |
| `firmware/` | ZMK configuration |
| `hardware/pcb-v16/` | Variant with openings for the battery and the controller, for a lower case |
| `hardware/pcb-v17/` | v0.16 with the indicators and power parts of the right half moved off the strip beside the keys |
| `hardware/pcb-v18/` | v0.17 with I2C on both ports and only the Caps indicator |
| `hardware/pcb-v19/` | v0.18 without the strip beside the keys: each half is 6.35 mm narrower, the port is in the rear corner |
| `case/` | Draft case: build123d source, STEP and STL files |

## Contributing

**Pull requests are not accepted for now.** You are welcome to use the project as it is.

## License

[CC BY-NC-ND 4.0](LICENSE) with a permission to build. In short:

- You may download the files, share them unchanged with attribution, and build keyboards for yourself, including ordering the boards from a manufacturer.
- You may not sell the files or anything made from them, or publish modified versions.

These terms are temporary; a more permissive license may follow. Older boards in the git history carry the former name
and the MIT note in their drawings; the terms above apply to the current state of the whole repository.
