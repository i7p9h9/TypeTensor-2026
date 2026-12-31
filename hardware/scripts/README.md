# Scripts

## v0.15: `halves/`

`halves/build.sh [seeds]` makes the schematic, routes both halves, joins them on one panel, makes the plates if needed and runs ERC, DRC and `check.py`.
**It overwrites `hardware/pcb-v15`;** stop running it once the board is edited by hand. The plates in `hardware/plate-v14` are drawn only if the file is missing.
`halves/export.sh` then writes the paper template, DXF and STL files to `hardware/build/`.

- `model.py` - keys, parts, nets and controller pins of both halves; `sch.py` - schematic
- `tracks.py` - rows and columns laid out by formula; `build.py`, `route.py` - placement and router input, routing of the rest
- `panel.py`, `plate.py` - boards and plates on their panels
- `check.py` - compares the board with `layout/layout-kle.json` and the plates, checks clearances; `-v` prints the pin table

Shared files in this folder:

- `gen_lib.py` - symbols and footprints in `hardware/lib/`; `common.py` - its paths and pin names
- `router.py`, `router.c` - two-layer router, clean-up and ground stitching
- `fix_stl.py` - repairs the STL file of the plates

Needs KiCad 10; on macOS it is found automatically, elsewhere set `KICAD_APP` and `KICAD_SHARE`. Also needs a C compiler (`cc`).
