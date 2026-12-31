# ZMK configuration

Not started. See stage 3 in `docs/plan.md`.

The two halves use different pins for the same matrix, so each needs its own `row-gpios` and `col-gpios`.
See the table in `hardware/pcb-v15/README.md`. The left matrix has 8 columns, the right one 9.

## Bluetooth slider and pairing button (left half), draft, not built yet

The slider grounds `INT`, `DET` or neither, and both lines are pulled up, so two lines tell three positions apart:

| Contact closed | INT | DET | Channel |
|---|---|---|---|
| `INT` | 0 | 1 | `BT_SEL 0` |
| `DET` | 1 | 0 | `BT_SEL 1` |
| none | 1 | 1 | `BT_SEL 2` |

The pull-ups inside the nRF52840 are enough; the board needs no resistors. Never pull the lines to 5 V: the pins take 3.3 V.

The stock `zmk,kscan-gpio-direct` driver reports key presses only, so it sends nothing when both lines go high. It also keeps polling
while a contact is closed. A small module of our own is needed: read both lines at power-on and then a few times a second,
wait until the reading is stable, select the channel if it changed. Switch the pull-ups on only while reading:
left on, a grounded line draws about 0.25 mA all the time.

The button sits at `ROW5`/`COL7`. Holding it for 2 s forgets the host of the current channel and makes the keyboard
discoverable again; a short press does nothing:

```dts
ZMK_MACRO(bt_forget, bindings = <&bt BT_CLR>;)

/ {
    behaviors {
        pair: pair {
            compatible = "zmk,behavior-hold-tap";
            #binding-cells = <2>;
            flavor = "tap-preferred";
            tapping-term-ms = <2000>;
            bindings = <&bt_forget>, <&none>;
        };
    };
};
```

Use it as `&pair 0 0`.
