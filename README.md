# SplitOrthoBoard

An open-source, low-profile, wireless split ortholinear keyboard inspired by the TypeMatrix 2030.

**Status: PCB v0.1 is drawn and passes ERC and DRC. Nothing has been built or tested yet.**

![Left half, top side](docs/img/pcb-top.png)

- 84 keys, 7 x 6 per half, 1u keys only, 18 x 17 mm pitch
- Kailh Choc v1 switches
- One reversible PCB used for both halves
- nice!nano-compatible nRF52840 controllers running ZMK, 3 Bluetooth hosts
- Planned: magnets to join the halves and to stack them for transport, magnetic charging, an expansion port

| Path | Contents |
|---|---|
| `docs/` | Plan and shopping list (in Russian) |
| `layout/` | Layout for Keyboard Layout Editor |
| `hardware/pcb/` | KiCad project |
| `hardware/lib/` | Project symbols and footprints |
| `hardware/scripts/` | Board generation and checks |
| `firmware/` | ZMK configuration |
| `case/` | Case, after the PCB is proven |

Licensed under the [MIT License](LICENSE).
