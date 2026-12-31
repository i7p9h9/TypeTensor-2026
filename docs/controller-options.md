# Controller options

The controller sets the height of the case at the rear. With the battery (6 mm) on top of the board the cover cannot go below about 13.6 mm, whatever the controller is. PCB v0.16 puts the battery beside the board. Heights come from the draft [case](../case/README.md); none of this has been built.

| Option | Height at the controller | Board | Soldering | State |
|---|---|---|---|---|
| SuperMini in 7 mm sockets | 23.3 mm | v0.15 as it is | Iron | Case variant in `case/sockets/` |
| **SuperMini soldered flat** | 14.1 mm | v0.15 as it is | Iron | **Main option** |
| **SuperMini chip down in an opening, battery beside the board** | 10.0 mm, 12.2 mm at the switches and the port | [v0.16](../hardware/pcb-v16/README.md) | Iron | Drawn, case variant in `case/sunk/` |
| XIAO nRF52840 Plus, castellated | about 14.1 mm | New layout | Iron | Idea, pins counted |
| E73 module, our own USB-C, charger and regulator | about 13.6 mm | New layout | Iron, plus an SWD programmer for the bootloader | Idea |
| Bare nRF52840, as on the Nordic Dongle or byrandev | about 13.6 mm | New layout, tuned antenna | Assembled at the factory, plus an SWD programmer | Idea |

## SuperMini soldered flat

No SuperMini with castellated edges was found: photos of the black and the red version show ordinary holes. They work too, because the underside carries no parts.

1. **Look at the USB-C shell first.** It sits in a cut-out of the controller board. If it sticks out below, the controller will not lie flat: measure by how much.
2. Test the controller before soldering. It is very hard to remove afterwards.
3. Put 0.3 mm of insulating tape (Kapton) on the board. The controller has bare pads underneath, and there are tracks below it.
4. Pass single pins or 0.6-0.8 mm wire through both holes, without the plastic strip. Solder on top and below, then cut flush: at most 1.6 mm may stick out below the board.

The two extra holes next to USB-C (`B+`, `B-`) stay unused, as with sockets. The rest of the wiring does not change.

## XIAO nRF52840 Plus

A factory-made board, 21 x 17.8 mm, made for soldering flat: 11 GPIO on the wide contacts and 9 more on small ones between them, 1.27 mm apart. `P0.31` measures the battery, which leaves 19. Each half needs 18.
Charging is 50 or 100 mA (`P0.13`). ZMK has the ordinary XIAO BLE as `xiao_ble`; the extra pins would be named directly, since the chip is the same. The battery contacts are on the underside, so the board needs a way to reach them. Not checked: the exact land pattern, and whether an iron reaches the small contacts well.

## Bare chip

The nRF52840 comes as aQFN73 with contacts under the body, so an iron is not enough. The author of [byrandev](https://github.com/byrantech/byrandev) (MIT, two layers) calls self-assembly difficult for the same reason, and paid 100 USD for two assembled boards in 2022.
It gains only about 0.5 mm over a SuperMini soldered flat. The [E73 module](https://github.com/joric/nrfmicro) (public-domain design by joric) holds the same chip with its antenna and crystals, and is the easier way to a circuit of our own.
