# Scripts

`./build.sh` regenerates the library, schematic and board, routes and fills it, runs ERC and DRC
(any violation fails the build) and writes reports and a 1:1 paper template to `hardware/build/`.
Needs KiCad 10; on macOS it is found automatically, elsewhere set `KICAD_APP` and `KICAD_SHARE`. Also needs a C compiler (`cc`).

**The build overwrites the schematic and the board.** Once either is edited by hand, stop running it.

- `check.py` - assembly variants on both sides and clearances that DRC does not cover
- `gen_plate.py` - left and right switch plates; DXF copies go to `hardware/build/`
- `common.py` - dimensions and the controller pin map
- `gen_lib.py`, `gen_sch.py`, `gen_pcb.py` - library, schematic, board
- `router.py`, `router.c` - two-layer router, clean-up and ground stitching
- `assign_pins.py` - optional search for a controller pin assignment that routes with fewer vias
