# TypeTensor-2026

A low-profile, wireless split ortholinear keyboard inspired by the TypeMatrix 2030.

**Status: PCB v0.10 and switch plates are drawn and pass ERC and DRC. Nothing has been built or tested yet.**

![Left half, top side](docs/img/pcb-top.png)

- 79 keys on a 7 x 6 grid per half, 18 x 18 mm pitch, 2u space bar on both halves, tall 2u Backspace, Enter and Shift on the left half
- Kailh Choc v1 switches
- One reversible PCB used for both halves
- nice!nano-compatible nRF52840 controllers running ZMK, 3 Bluetooth hosts selected by a slider
- Planned: magnets to join the halves and to stack them for transport, magnetic charging
- The port at the inner edge joins the halves and takes I2C expansion boards

| Path | Contents |
|---|---|
| `docs/` | Plan and shopping list (in Russian) |
| `layout/` | Layout for Keyboard Layout Editor |
| `hardware/pcb/` | KiCad project |
| `hardware/pcb-v10/` | Current board: symmetric port at the inner edge joins the halves and links their batteries |
| `hardware/pcb-v09/`, `hardware/pcb-v08/` | Older variants with the port at the outer edge and at both edges |
| `hardware/pcb-v07/` | Older variant: parallel-track matrix, places for SOD-123 or DO-35 diodes |
| `hardware/pcb-v06/` | Older variant, SOD-123 only |
| `hardware/plate/` | Switch plates, left and right |
| `hardware/lib/` | Project symbols and footprints |
| `hardware/scripts/` | Board generation and checks |
| `firmware/` | ZMK configuration |
| `case/` | Case, after the PCB is proven |

## Contributing

**Pull requests are not accepted for now.** You are welcome to use the project as it is.

## License

[CC BY-NC-ND 4.0](LICENSE) with a permission to build. In short:

- You may download the files, share them unchanged with attribution, and build keyboards for yourself, including ordering the boards from a manufacturer.
- You may not sell the files or anything made from them, or publish modified versions.

These terms are temporary; a more permissive license may follow. Older board folders still carry the former name
and the MIT note in their drawings; the terms above apply to the current state of the whole repository.
