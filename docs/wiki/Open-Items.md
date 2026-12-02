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
| 5 mm D-shaft: across the flat (`SHAFT_FLAT`) | 4.5 | every D-bore (gears, sleeves) |
| 6700ZZ inner-race shoulder Ø (`BRG_RACE_D`) | 12.0 (flange / collar must not touch the outer race) | sleeves, stub collars |

## Decide

| Item | Options | Blocks |
|---|---|---|
| ~~Drive shafts~~ | **Decided 2026-12-02: 5 mm steel D-shaft + 6700ZZ with printed sleeves** | — |
| Housing mounting to the frame / suspension | rigid v1 vs. sprung tandem | frame crossmembers |

## Tune with the fit coupon

`SCREW_PILOT` 2.15, `MAGNET_D` 4.2, `MAGNET_DEPTH` 2.1, `FIT_PRESS` 0.10, `FIT_SLIDE` 0.25,
`FIT_LOOSE` 0.40, `LED_POCKET` 6.4. After the gears and carrier are printed: `BEVEL_CLR` 0.15,
`SPIDER_PIN_HOLE` 3.0 (press fit on the 3 mm pin), `SIDE_THRUST_GAP` 0.2. After the housing and
sleeves are printed: `SHAFT_BORE` / `PINION_BORE` / `SIDE_BORE` 5.15 (D-bore fit), `BRG_SEAT_CLR` 0.05.

**Watch:** the side gears' D-bore is only 2 mm long (the gear is thin). If it wears loose, the fix is a side gear
with a hub through the carrier's end wall.

## Optional, later (Phase 7: trailer)

| Item | Notes | Blocks |
|---|---|---|
| Landing-gear motor: 12 V worm gear motor, JSX40-370 / ZWL-FP type (Greartisan on Amazon, ≈ $15) | Self-locking worm, so the legs hold the trailer with the power off. Buy a **slow version (≈ 10–30 rpm)**, not the 250 rpm one. Drawing (seller): gearbox 46 × 32 × 21.5, 4 × M3 holes on a 33 × 18 pattern, Ø6 D-shaft (4.8 across the flat) × 11 long with an M3 tapped hole 5 deep in its end, motor can Ø24.4 × 30.8. Stall current unknown: the receiver motor port is rated 1 A. Needs end stops or a time limit in code | powered landing gear |
| Trailer electronics: second core board + receiver, or run the landing gear from the tractor's spare Motor B | decide with the trailer design | trailer wiring |

## Kit contents to confirm (Ultimate kit, not in hand yet)

Joystick/rocker/button counts, power switch module, magnet and spring counts. See [`docs/BOM.md`](../BOM.md).
