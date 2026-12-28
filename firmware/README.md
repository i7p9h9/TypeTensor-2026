# ZMK configuration

Not started. See stage 3 in `docs/plan.md`.

The two halves use different pins for the same matrix, so each needs its own `row-gpios` and `col-gpios`.
See the table in `hardware/pcb/README.md`.

## Bluetooth slider and pairing button (left half), draft, not built yet

The slider needs its own `zmk,kscan-gpio-direct` with `toggle-mode` and three `input-gpios` (`INT`, `DET`, `BT`),
joined with the matrix by `zmk,kscan-composite`. Bind its positions to `&bt BT_SEL 0`, `1` and `2`.
ZMK reads the position at power-on, so the channel always matches the knob.

The button sits at `ROW5`/`COL6`. Holding it for 2 s forgets the host of the current channel and makes the keyboard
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
