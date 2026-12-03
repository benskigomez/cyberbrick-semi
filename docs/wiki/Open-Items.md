# Open items

What has to be measured, bought or decided before the parts that depend on it can be printed.
Values come from `params/semi_globals.json`: **VERIFY** = a guess, **TUNE** = set from the fit coupon.

## Measure (calipers, once the parts arrive)

| Item | Current guess | Blocks |
|---|---|---|
| Trailer swing over the tandem fenders (top z 81, y 47-95): check the trailer's front corners and landing gear clear them at full jackknife (Phase 7) | — | trailer design |
| Magnet pockets as a press fit (no glue anywhere on the truck): pick `MAGNET_D` from the coupon's 4.0/4.1/4.2/4.3 pockets so a magnet presses in and stays | 4.2 (TUNE) | every magnet mount |
| Bead pocket press fit (`LED_POCKET`): a bead must press in and stay upside down | 6.2 (TUNE) | headlights, marker bar, tail bar |
| WS2812 bead lead length (headlight beads to the front hub at x -46: about 110-150 mm routed; marker beads down the cab front: about 160 mm; tail beads to the rear hub: about 60-110 mm) | VERIFY | where the 2 hub clips go (they slide along the rails) |
| LED port cable runs: receiver (x about -215) to the front hub about 170 mm, to the rear hub about 240 mm | VERIFY (100 mm stock cables; 200 mm extensions?) | lights wiring |
| JGB37-520 gearbox diameter (`MOTOR_GB_D`) | 37 | motor mount |
| JGB37-520 overall length (`MOTOR_L`) | 75 | motor mount, sleeper layout |
| Motor output shaft: Ø, across the flat, length (`MOTOR_SHAFT_D` / `_FLAT` / `_L`) | 6 / 5.5 / 15 | motor hub (C1) |
| Motor shaft offset from the gearbox center (`MOTOR_SHAFT_OFFSET`) | 7 | motor mount, motor height |
| Gearbox face: screw holes count, PCD and thread (`MOTOR_HOLES`, `MOTOR_HOLE_PCD`), center boss Ø (`MOTOR_BOSS_D`) | 6 × M3 on 31, boss 12 | motor mount |
| JGB37-520 **stall current** (label or seller spec) | unknown | receiver port is rated 1 A; may need a different motor or a driver |
| 3S pack L × W × H (`BATT_L/W/H`) | 70 × 57 × 20 | battery box |
| 3S pack: which end the lead leaves, lead length (`BATT_LEAD_SPACE`) | rear end, 10 mm space | battery box |
| Power switch knob travel (`SW_TRAVEL`) and which end is ON | 2 (from the STEP) | disconnect handle slot |
| Kit spring 0.5 × 5 × 20: solid length (must be under 8 for `FW_SPRING_L` 15 / `FW_TRAVEL` 7) | unknown | fifth wheel lock bar |
| Steering servo lead: servo (front crossmember) to receiver, ≈ 250 mm run | kit lead + one 200 mm servo extension | wiring |
| LED hub cables (SH1.0 3-pin): receiver to the front hub ≈ 300 mm, to the rear hub ≈ 200 mm | the kit's 100 mm cables are too short; extension or longer cable needed | lights (body phase) |
| Body magnet hold: 4 magnet pairs for a ≈ 490 g shell | should be plenty on a level floor | if the body shifts, add pairs (columns are parameters) |
| Headlight lenses: the pod lamp windows are open | fine for v1 | clear UV resin or a clear PETG insert later |
| XH2.54 cable length, switch to receiver | ≈ 120 needed; the kit cable is 100 | wiring (a longer XH2.54 cable or an extension) |
| WS2812 lead exit and slot size (`LED_LEAD_SLOT_W/H`) | 4 × 2.5 | light housings |
| Heat-set insert hole (`INSERT_HOLE`), only if inserts are used | 3.6 | lids |
| 5 mm D-shaft: across the flat (`SHAFT_FLAT`) | 4.5 | every D-bore (gears, sleeves) |
| 6700ZZ inner-race shoulder Ø (`BRG_RACE_D`) | 12.0 (flange / collar must not touch the outer race) | sleeves, stub collars |
| Servo tab screws: size and pilot (`SERVO_TAB_PILOT`) | M2, pilot 1.6 | servo crossmember |
| Steering servo: does it turn the wheels on the floor with the truck's weight on them (kit 9g ≈ 1 kgf·cm, clutch slips ≈ 0.9) | test after assembly | steering |

## Decide

| Item | Options | Blocks |
|---|---|---|
| ~~Drive shafts~~ | **Decided 2026-12-02: 5 mm steel D-shaft + 6700ZZ with printed sleeves** | — |
| ~~Housing mounting to the frame~~ | **Decided 2026-12-02: rigid hangers for v1** (sprung tandem under Future updates) | — |

## Tune with the fit coupon

The coupon (see [Printing](Printing.md#fit-coupon)) now tests `SCREW_PILOT`, `MAGNET_D`, `LED_POCKET`, `M2_PILOT`, `M3_PILOT`, `KP_HOLE`, `SPIDER_PIN_HOLE`, the D-bores, the bearing pocket and seat fits, `FIT_*` and the servo pocket in one print. The rest below need the real part.

`SCREW_PILOT` 2.15, `MAGNET_D` 4.2, `MAGNET_DEPTH` 2.1, `FIT_PRESS` 0.10, `FIT_SLIDE` 0.25,
`FIT_LOOSE` 0.40, `LED_POCKET` 6.2 (bead press fit, no glue). After the gears and carrier are printed: `BEVEL_CLR` 0.15,
`SPIDER_PIN_HOLE` 3.0 (press fit on the 3 mm pin), `SIDE_THRUST_GAP` 0.2. After the housing and
sleeves are printed: `SHAFT_BORE` / `PINION_BORE` / `SIDE_BORE` 5.15 (D-bore fit), `BRG_SEAT_CLR` 0.05.
After the couplers are printed: `COUPLER_CLR` 0.1 (jaw-to-spider fit), `M3_PILOT` 2.5 (set screw thread).
After the rails are printed: `RAIL_JOINT_GAP` 0.25 (halved splice fit).
After the first tire and rim: `TIRE_STRETCH` 0.4 (tire-on-rim grip), `RIM_RIDGE_H` 0.5 (lock ridge).
After the front axle and steering parts: `KP_HOLE` 3.2 (kingpin turning in the boss), `M2_PILOT` 1.6 (horn screw into the drag link).

## Future updates

Improvements to make if testing shows the need, not needed for v1.

| Item | Why | Change |
|---|---|---|
| Sprung tandem | The v1 hangers are rigid; on uneven ground a wheel can lift | Walking-beam or leaf-spring hangers on a pivot between the axles, using the kit springs |
| Stronger steering servo | If the kit 9g can't steer the loaded truck | A standard-size servo in a larger crossmember, or a longer horn radius with a matching arm; the linkage geometry is all parameters |
| Side gear with a hub through the carrier end wall | The side gears' D-bore is only 2 mm long (the gear is thin), so it may wear loose on the axle shaft | Lengthen the side gear's bore with a hub that runs through the carrier's end wall and bearing; the carrier's axle passage and bearing seat grow to suit |

## Optional, later (Phase 7: trailer)

| Item | Notes | Blocks |
|---|---|---|
| Landing-gear motor: 12 V worm gear motor, JSX40-370 / ZWL-FP type (Greartisan on Amazon, ≈ $15) | Self-locking worm, so the legs hold the trailer with the power off. Buy a **slow version (≈ 10–30 rpm)**, not the 250 rpm one. Drawing (seller): gearbox 46 × 32 × 21.5, 4 × M3 holes on a 33 × 18 pattern, Ø6 D-shaft (4.8 across the flat) × 11 long with an M3 tapped hole 5 deep in its end, motor can Ø24.4 × 30.8. Stall current unknown: the receiver motor port is rated 1 A. Needs end stops or a time limit in code | powered landing gear |
| Trailer electronics: second core board + receiver, or run the landing gear from the tractor's spare Motor B | decide with the trailer design | trailer wiring |

## Kit contents to confirm (Ultimate kit, not in hand yet)

Joystick/rocker/button counts, power switch module, magnet and spring counts. See [`docs/BOM.md`](../BOM.md).
