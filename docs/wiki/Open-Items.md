# Open items

What has to be measured, bought or decided before the parts that depend on it can be printed.
Values come from `params/semi_globals.json`: **VERIFY** = a guess, **TUNE** = set from the fit coupon.

## Measure (calipers, once the parts arrive)

| Item | Current guess | Blocks |
|---|---|---|
| JGB37-520 gearbox diameter (`MOTOR_GB_D`) | 37 | motor mount |
| JGB37-520 overall length (`MOTOR_L`) | 75 | motor mount, sleeper layout |
| Motor output shaft Ø, flat depth, length (`MOTOR_SHAFT_D`) | 6 D-cut | propshaft coupler |
| JGB37-520 **stall current** (label or seller spec) | unknown | receiver port is rated 1 A; may need a different motor or a driver |
| 3S pack L × W × H (`BATT_L/W/H`) | 70 × 57 × 20 | battery box |
| WS2812 lead exit and slot size (`LED_LEAD_SLOT_W/H`) | 4 × 2.5 | light housings |
| Power switch mounting holes | unknown | switch mount |
| Heat-set insert hole (`INSERT_HOLE`), only if inserts are used | 3.6 | lids |

## Decide

| Item | Options | Blocks |
|---|---|---|
| Drive shafts (`SHAFT_D`, `PINION_BORE`, `SIDE_BORE`) | printed vs. steel rod; Ø5 placeholder | gear bores, carrier, housings |

## Tune with the fit coupon

`SCREW_PILOT` 2.15, `MAGNET_D` 4.2, `MAGNET_DEPTH` 2.1, `FIT_PRESS` 0.10, `FIT_SLIDE` 0.25,
`FIT_LOOSE` 0.40, `LED_POCKET` 6.4. After the gears are printed: `BEVEL_CLR` 0.15.

## Kit contents to confirm (Ultimate kit, not in hand yet)

Joystick/rocker/button counts, power switch module, magnet and spring counts. See [`docs/BOM.md`](../BOM.md).
