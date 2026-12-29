# Scripts

`./build.sh` regenerates the library, schematic and board, routes and fills it, runs ERC and DRC
(any violation fails the build) and writes reports and a 1:1 paper template to `hardware/build/`.
Needs KiCad 10; on macOS it is found automatically, elsewhere set `KICAD_APP` and `KICAD_SHARE`. Also needs a C compiler (`cc`).

Set `PCB_OUT` to a new folder next to `pcb`, for example `PCB_OUT=pcb-test`. The boards in `hardware/pcb*` are edited by hand,
and the scripts no longer reproduce them: `gen_sch.py` still produces the v0.10 schematic, but `gen_pcb.py` knows nothing of the wider edge and the parts added in v0.8.

**The build overwrites the schematic and the board.** Once either is edited by hand, stop running it.

- `check.py` - assembly variants on both sides and clearances that DRC does not cover
- `gen_plate.py` - left and right switch plates; DXF copies go to `hardware/build/`
- `common.py` - dimensions and the controller pin map
- `gen_lib.py`, `gen_sch.py`, `gen_pcb.py` - library, schematic, board
- `matrix_tracks.py` - rows and columns laid out by hand; the router adds the rest
- `router.py`, `router.c` - two-layer router, clean-up and ground stitching
- `assign_pins.py` - optional search for a controller pin assignment that routes with fewer vias
