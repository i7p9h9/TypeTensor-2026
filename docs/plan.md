# Plan

## Decisions for v1

| Topic | Decision |
|---|---|
| Layout | Variant 3b: 8 columns and 43 keys on the left, 9 columns and 49 keys on the right, 6 rows, 92 keys in total. [See the layout](https://i7p9h9.github.io/TypeTensor-2026/layout.html), source in `layout/layout-kle.json`. Ten keys are 2u: tall Backspace, Enter and Shift, wide Space and Alt on each half. The rest are 1u |
| Switches and pitch | Kailh Choc v1, 19×19 mm (was 18×18: the bridges in the switch plate came out too narrow), soldered without sockets, FR4 plate 1.2 mm |
| Board | Two different halves on one 179×274 mm panel, one above the other, joined by break-off tabs. 2 layers, 1.2 or 1.6 mm. The halves differ in width: 160 and 179 mm |
| Controller | nice!nano compatible (18×33 mm), soldered flat onto the board, chip up on both halves. No solder jumpers any more. Alternatives: [controller options](controller-options.md) |
| Electronics strip | At the rear, behind the keys (`pcb-v15`). From the inner edge the strip holds the port circuit and switches, the battery, antenna clearance and the controller |
| Battery | About 1000 mAh per half: two protected 602045 cells in parallel. Fallback: one 801860 |
| Wireless | BLE between the halves and to the hosts, 3 profiles |
| Charging in v1 | USB-C with a magnetic adapter. Joined halves charge together: the batteries are linked through a fuse and 4.7 ohm on each half |
| Port | One, at the inner edge: `B+ GND SDA SCL GND B+`. It joins the halves and takes I2C expansion boards. Up to v0.17 only the left half has I2C; [v0.18](../hardware/pcb-v18/README.md) has it on both |
| Indicators | Caps, Num and keyboard language, 0805, on the right half only, at the inner edge. Each has its own controller line. v0.18 keeps only Caps |
| License | CC BY-NC-ND 4.0 for now: building for yourself is allowed, selling is not. Pull requests are not accepted. A move to MIT is under discussion |
| Encoder | Only as an expansion module |

On the left half the 6×8 matrix takes 14 GPIO, the port 2 (I2C) and the Bluetooth channel slider 2 (INT and DET; the third position closes neither line). On the right half the 6×9 matrix takes 15 and the indicators 3. Neither half has free pins left at the edges of the controller. In v0.18 the right half gives two indicator pins to I2C.

## Stage 0. Preparation
- [x] Install KiCad
- [ ] Print the [layout](https://i7p9h9.github.io/TypeTensor-2026/layout.html) 1:1 on paper and try the 19×19 mm pitch by hand
- [ ] Order the parts with long delivery times (controllers, batteries)

**Done when** the pitch and the layout feel right.

## Stage 1. Board
- [x] Footprints: Choc v1, controller, diode, power switch, battery
- [x] Schematic: matrix, power, expansion port
- [x] Placement and routing, copper-free zone under the antenna
- [ ] Check RAW on the purchased controller with a multimeter: it must go to B+, **not to 5 V from USB**. Otherwise USB puts 5 V straight on the battery
- [ ] On the same controller, measure the distance from the pin row to the edge (3.8 mm in the model) and the antenna position
- [x] ERC and DRC without errors (v0.15)
- [ ] Buy a pair of magnetic connectors and compare their dimensions with the place on the board
- [ ] Print `hardware/build/print-1to1-v15.pdf` on A4 at 100% (both halves on one sheet, printer margins may cut the edge) and lay the real parts on it
- [ ] Fit a 2u stabilizer and a switch into a 3D-printed or cut plate. The opening sizes come from an open library and have not been checked on a real part
- [ ] Check that the stabilizer wire moves freely and that the board openings match its feet
- [ ] Ask the manufacturer whether two different boards on one panel and the tabs cost extra
- [ ] Gerber files and order: board panel and plate panel

**Done when** the paper template matches the real parts. Do not order the board before that.

## Stage 2. Assembly
- [ ] Break the panels apart at the tabs and file the edge
- [ ] Before fitting the controller, check that VCC, RST and B+ are not shorted to GND
- [ ] Test each controller before soldering it: it is very hard to remove. Check that nothing sticks out below it, the USB-C shell included
- [ ] Trim all legs under the board to 1.6 mm
- [ ] Assemble one half and test it over USB without a battery
- [ ] With two cells per half: charge both fully and check that their voltages differ by less than 0.05 V before joining them
- [ ] Check the polarity and connect the battery
- [ ] Measure the charging current. If the controller charges at 100 mA, a full charge of 1000 mAh takes over 10 hours
- [ ] Before joining the halves for the first time, charge both batteries and measure the current between them
- [ ] Assemble the second half

**Done when** all 92 keys work.

## Stage 3. Firmware
- [ ] Separate pin mapping for the right half (table in `hardware/pcb-v15/README.md`)
- [ ] ZMK configuration, built in GitHub Actions
- [ ] Keymap, layers, 3 Bluetooth profiles
- [ ] A small module of our own for the slider: it reads INT and DET; 01, 10 and 11 select channels 1, 2 and 3 (described in `firmware/README.md`)
- [ ] Indicators: the host sends Caps and Num itself, and `CONFIG_ZMK_SPLIT_PERIPHERAL_HID_INDICATORS` passes them to the right half. The host does not report the keyboard language, and ZMK does not pass layers to the right half: this needs our own code
- [ ] Measure the battery life

**Done when** the keyboard has been usable for a week.

## Stage 4. Case and magnets
- [x] Parametric draft of both halves, made from the board (`case/`)
- [x] Lower variant: PCB v0.16 and `case/sunk/`, battery and controller sunk into openings
- [x] Variant for PCB v0.19, `case/slim/`: no strip beside the keys, port in the rear corner
- [ ] Choose between v0.15 and v0.16 once the controller is measured (list in `hardware/pcb-v16/README.md`)
- [ ] Measure the parts marked `GUESS` in `case/params.py` and build the case again
- [ ] Measure how far a 2u stabilizer reaches below the plate: the case leaves 5.8 mm from the top of the plate
- [ ] Print a short piece of the joint and the cover first: click, magnets, port
- [ ] Measure the real thickness of the assembly
- [ ] FDM case, then MJF PA12
- [ ] Magnets on the bottom, to stack the halves (the draft has them on the inner side only)

## Stage 5. Board v2
- [ ] More ports for expansion boards at the outer edges, possibly with a microcontroller of their own
- [ ] ESD protection on the ports
- [ ] Common to all modules: the input is battery voltage; the 3.3 V regulator and the protection are on the module itself
- [ ] The port is wired ahead of the power switch, so a module stays powered when the keyboard is off. It needs a regulator with an enable input, driven for example by the I2C lines: their pull-ups are powered by the controller
- [ ] Extra battery module: a protected cell, its own 0.35 A fuse and 4.7 ohm 1 W resistor. If it sits between the halves, it needs connectors on both sides and all 6 lines passed through. The user should not have to watch battery voltages, so the module has a power controller. With a large voltage difference or a deeply discharged cell it lets only a small current through, and it connects directly once the voltages are close. Choose the circuit and the chip before laying out the module
- [ ] Firmware for modules on either half: each half looks for a module every 0.5 s. If both see it, the right one takes it and tells the left one over Bluetooth, which stops asking until it is released. Drivers must set the module up again each time it appears
- [ ] Wide scroll wheel module: a roller with a magnet and an AS5600 sensor on I2C
- [ ] Trackpad module, Azoteq TPS65 on I2C. The existing ZMK driver also needs the RDY signal, which the port lacks. Decide before layout: change the driver to polling, put a microcontroller on the module, or add a line to the port

## Risks

| Risk | What we do |
|---|---|
| Wrong footprint | 1:1 paper template, checked against the parts |
| Parts soldered on the wrong side | THIS SIDE UP is printed on each half |
| Edge or track damaged when breaking the panel | Copper stays at least 1.1 mm away from the tabs; break before soldering |
| Battery polarity reversed | Polarity marked on the board, checked with a multimeter |
| The controller clone differs from the original | Check the pins and the charger on the board that arrives |
| The stabilizer does not fit the openings | Try it in a test plate before ordering |
| Weak antenna | Copper-free zone; magnets and battery kept away |
