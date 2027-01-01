# Parts list: one keyboard without a case

Quantities cover both halves of the v0.15 board (92 keys). Prices are a guide from December 2026, in euros, from shops that deliver in the EU. Everything comes to **about €298** with the boards, but without tools, battery shipping and the magnetic USB-C adapter. **The design has not been built yet:** see the checks in [plan.md](plan.md) before buying.

## 1. Switches, keycaps, pins

| Part | Needed | Buy | Price |
|---|---|---|---|
| Kailh Choc v1 switches, for example [Brown, 10 pcs](https://keycapsss.com/Kailh-Low-Profile-Choc-Switches-V1/KC10034-BR) | 92 | 10 packs | €69.00 |
| MBK 1u keycaps, [black, 10 pcs](https://keycapsss.com/MBK-Choc-Low-Profile-Blank-Keycaps/KC10130-1U-BK) | 80 | 8 packs | €36.00 |
| MBK 1u Homing keycaps, [black, 2 pcs](https://keycapsss.com/MBK-Choc-Low-Profile-Blank-Keycaps/KC10130-1U-H-BK) | 2 | 1 pack | €1.20 |
| MBK 2u keycaps, [black](https://keycapsss.com/MBK-Choc-Low-Profile-Blank-Keycaps/KC10130-2U-BK) | 10 | 10 | €12.00 |
| [Kailh Choc stabilizers, set with 8×2u](https://keycapsss.com/keyboard-parts/parts/163/kailh-choc-stabilizer-2u-6.25u-plate-mount-1350) | 10 of 2u | 2 sets | €21.80 |
| [MSK12C02 power switch, 2 pcs](https://keycapsss.com/keyboard-parts/parts/259/slide-switch-smd-msk12c02-2pcs) | 2 | 1 pack | €1.50 |
| [2×12 pin headers for the controller](https://keycapsss.com/keyboard-parts/parts/142/pin-header-2x12-pins-1x-5-pins), if not supplied with it | 2 | 2 | €3.80 |

- The controller is soldered flat with single pins pulled out of the header strip: [how to](controller-options.md). To keep it removable, add 2 rows of [7 mm sockets](https://keycapsss.com/Single-Row-Socket-Headers-2.54-Pitch/KC10148-7mm), €6.80, and print the case from `case/sockets/`.

## 2. Controllers

| Part | Needed | Price |
|---|---|---|
| [SuperMini nRF52840, set of 2](https://www.amazon.es/Placa-Desarrollo-NRF52840-Compatible-Bluetooth/dp/B0D2D4RDS8), or another nice!nano-compatible board | 2 | €28.62 |

- Also sold on [AliExpress](https://es.aliexpress.com/w/wholesale-supermini-nrf52840.html), from €6.59 each.
- Check the controller with a multimeter before connecting it to the board: RAW must be connected to B+, not to 5 V from USB.

## 3. Small parts

Prices from [TME](https://www.tme.eu/es/) without VAT, for the quantity in the "Buy" column.

| Part | Part number | Needed | Buy | Price |
|---|---|---|---|---|
| Diode 1N4148W, SOD-123 | [1N4148W-AKS](https://www.tme.eu/es/details/1n4148w-aks/diodos-universales-smd/akyga-semi/aks0998/) | 93 | 100 | €3.07 |
| Resettable fuse 1812, 0.35 A, 30 V | [1812L035/30DR](https://www.tme.eu/es/katalog/?queryPhrase=1812L035%2F30DR) | 2 | 3 | €4.71 |
| Resistor 4.7 ohm, 1 W, 2512 | [RC2512JK-074R7](https://www.tme.eu/es/katalog/?queryPhrase=RC2512JK-074R7) | 2 | 5 | €1.44 |
| Resistor 330 ohm, 0805 | [RC0805FR-07330R](https://www.tme.eu/es/katalog/?queryPhrase=RC0805FR-07330R) | 2 | 10 | €0.78 |
| Resistor 4.7 kohm, 0805 | [ERJ6ENF4701V](https://www.tme.eu/es/katalog/?queryPhrase=ERJ6ENF4701V) | 2 | 10 | €0.17 |
| Resistor 1.5 kohm, 0805 | [RC0805FR-071K5](https://www.tme.eu/es/katalog/?queryPhrase=RC0805FR-071K5) | 3 | 10 | €0.76 |
| Red LED, 0805 | [LS-R976](https://www.tme.eu/es/katalog/?queryPhrase=LS-R976) | 1 | 5 | €0.19 |
| Yellow LED, 0805 | [KP-2012SYC](https://www.tme.eu/es/katalog/?queryPhrase=KP-2012SYC) | 1 | 5 | €0.92 |
| Green LED, 0805 | [LL-S170UGC-1B](https://www.tme.eu/es/katalog/?queryPhrase=LL-S170UGC-1B) | 1 | 10 | €0.56 |

- `C1` and `C101` (10 µF, 1206) are optional and not listed.
- Board v0.18 needs other numbers: 4 pcs BSS138 (SOT-23), 4 x 330 ohm, 4 x 4.7 kohm, 1 x 1.5 kohm and one LED.

## 4. Batteries

| Part | Needed | Price |
|---|---|---|
| [Li-Po 602045, 500 mAh, with protection board](https://soldered.com/products/li-po-battery-500mah-3-7v-602045-jst), two per half in parallel | 4 | €17.00 |

- Use protected cells only.
- Before joining the two cells of a half, charge both fully and check that their voltages differ by less than 0.05 V.
- Fallback: one [Li-Po 801860, 1000 mAh](https://es.aliexpress.com/item/1005011774922582.html) per half, 2 in total, €21.98. It is 2 mm thicker, and its protection board is not confirmed: check the listing.
- The 602045 has a 2 mm JST PH connector, while `J1` and `J2` on the board are pairs of holes 2.54 mm apart. The wires are soldered in: cut them **one at a time** to avoid a short. Check the polarity with a multimeter before soldering.

## 5. Connector, slider, button

| Part | Needed | Price |
|---|---|---|
| [Magnetic connector, right angle, 2.54 mm pitch](https://es.aliexpress.com/item/1005010576740270.html), option **C-C2-09 6P Bent**, 1 Set (both parts) | 1 | €3.09 |
| [SK13D07VG4 slider, 4 mm knob, 20 pcs](https://es.aliexpress.com/item/1005006354452454.html) | 1 | €2.99 |
| [Push button 3×6×4.3 mm, DIP, 2 pins, 20 pcs](https://es.aliexpress.com/item/1005012993109538.html), option **3x6x4.3H** | 1 | €2.89 |

- The listing has no drawing of the magnetic connector. Order the board only after its pin length, height and overhang have been measured.

## 6. Boards and plates

| Part | Price (estimate) |
|---|---|
| Board panel 179×274 mm, both halves, 5 pcs: [JLCPCB](https://jlcpcb.com/) or [PCBWay](https://www.pcbway.com/) | €35, not updated for this size |
| Plate panel, FR4 1.2 mm, 173×230 mm, both halves, 5 pcs | €30, not updated |

## 7. Optional

- Magnetic USB-C adapters with data, one per half, and a matching cable. [Candidate](https://www.amazon.es/-/en/Magnetic-Adapter-Charging-Replacement-Connector/dp/B0F74R1WF3), not checked. An ordinary cable works too.

## 8. Expansion boards: parts for debugging on wires

Not included in the total.

| Part | Quantity | Price |
|---|---|---|
| [Azoteq TPS65 trackpad, 65×49 mm, I2C](https://keycapsss.com/Azoteq-ProxSense-I2C-Touch-Sensor-Module-Capacitive-Trackpad/KC10195-65) | 1 | €12.00 |
| [Glass for the TPS65, 1.1 mm, black](https://keycapsss.com/Azoteq-ProxSense-I2C-Touch-Sensor-Module-Capacitive-Trackpad/KC10195-65-GLASS) | 1 | €6.90 |
| [AS5600 angle sensor, I2C, with magnet and pins](https://es.aliexpress.com/item/1005008401280982.html) | 1 | €1.55 |
| [693ZZ bearings, 3×8×4 mm, 10 pcs](https://es.aliexpress.com/item/1005006412792829.html) | 1 | €1.75 |
| 3.3 V regulator [MCP1700-3302E/TO](https://www.tme.eu/es/katalog/?queryPhrase=MCP1700-3302E%2FTO) | 1 per module | €0.43 without VAT |
| 1 µF capacitor, through-hole [FG24X7R1H105KRT06](https://www.tme.eu/es/katalog/?queryPhrase=FG24X7R1H105KRT06) | 2 per regulator | €0.36 without VAT |
| Fuse, 4.7 ohm resistor and Li-Po cell as in sections 3 and 4, for a battery module | 1 each | |
| Steel rod 3 mm, 100 mm | 1 | |

- Scroll wheel: a wide 3D-printed roller on the rod with two bearings, a magnet on its end and the AS5600 facing it across a 0.5-3 mm gap. The magnet must be magnetized diametrically, which the listing does not state: the reading must change as it turns.
- Power: a module takes battery voltage from the port (up to 4.2 V) and makes 3.3 V itself.
- The trackpad connects with six wires to the pads `RDY RST GND 3V3 SCL SDA`.
- ZMK drivers (third-party, not tested by us): [IQS5xx](https://github.com/AYM1607/zmk-driver-azoteq-iqs5xx) and [AS5600](https://github.com/adolto/zmk-driver-ams-as5600).

## Tools

A temperature-controlled soldering iron, 0.6 mm solder with rosin, no-clean flux and a small brush, a **multimeter** (required), flush cutters, tweezers and desoldering braid.
