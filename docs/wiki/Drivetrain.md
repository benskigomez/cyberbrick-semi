# Drivetrain

One motor drives both rear axles, arranged like a real truck's driveline so it looks right
from underneath.

```
JGB37-520 motor (lengthwise under the sleeper, like a transmission)
   │ propshaft (Ø10, at z 60)
   ▼
Rear axle 1: power divider ── input shaft passes through ──► interaxle shaft ──► Rear axle 2: power divider
             1:1 spur drop (m1.25, 18T/18T)                                        (identical housing)
             bevel pinion 15T → ring 28T (on diff carrier) → spiders → side gears → axle shafts → wheels
```

| Item | Value |
|---|---|
| Motor | JGB37-520, 12 V, 200 rpm output (VERIFY dimensions and stall current, see [Open items](Open-Items.md)) |
| Driveline height | propshaft and input shafts at z 60 (22.5 above the axle centers) |
| Power divider drop | spur pair, m1.25, 18T : 18T (1:1) |
| Final drive | straight bevel, m1.5, pinion 15T : ring 28T = **1.87 : 1** |
| Tire | Ø75 printed TPU |
| Top speed (no load, 12 V) | ≈ 107 wheel rpm → ≈ 0.42 m/s (≈ 21 km/h at scale) |
| Ground clearance under the diffs | ≈ 11.5 mm (≈ 16 cm real; housing envelope Ø52) |
| Driveline offset | motor, propshaft and power dividers run 1.6 mm left of center (the pinion sits off the diff center, toward the ring gear) |

Both axles turn the same way because axle 2's housing is identical and fed by a level
interaxle shaft, so there is no steep shaft angle.

## Bevel gears and diff (designed 2026-12-02)

| Gear | Teeth | Module | Face width | Pitch Ø | Outside Ø | Bore | Per axle |
|---|---|---|---|---|---|---|---|
| Ring (part of carrier A) | 28 | 1.5 | 6 | 42.0 | 43.4 | — | 1 |
| Pinion | 15 | 1.5 | 6 | 22.5 | 25.1 | 5 D-bore, blind | 1 |
| Side | 16 | 1.25 | 3.8 | 20.0 | 21.3 | 5 D-bore | 2 |
| Spider | 10 | 1.25 | 3.8 | 12.5 | 14.6 | 3.2 (3 mm steel pin) | 2 |

- Straight bevels, 20° pressure angle, 90° shaft angle.
- **Why these sizes:** the carrier has to hold the side and spider gears and still fit inside the
  pinion's inner end. With the first set (ring 22T, spiders m1.5) the carrier would have been
  r ≈ 14 against a pinion toe at r 11.2. The 28T ring puts the pinion toe at r 15.7, and the
  smaller m1.25 spiders let the carrier be r 14.5. Even tooth counts (16/10) let both spiders
  mesh without phasing tricks.
- **Carrier:** two halves split on the spider-pin plane. Half A carries the ring gear, printed
  in one piece (no ring bolts), and two bosses that hold the press-fit 3 mm pin. Half B keys onto
  those bosses. A 6700ZZ bearing sits in a pocket in each outer face, on stub tubes of the axle
  housing, and the housing clamps the halves together. The pinion axis is 1.6 mm off the
  carrier's middle, toward the ring.
- **Backlash:** `BEVEL_CLR` 0.15 → about ±0.85° free play at the pinion (≈ 0.33 mm at the teeth); more at the spiders.
- **Checked in CAD:**
  - Ring/pinion rolled 24° and side/spider rolled 36° in small steps with no interference (`cad/solidcraft/derived/diff_mesh_check.sc`).
  - Full assembly (both carrier halves, pinion, 2 side, 2 spider): no interference (`cad/solidcraft/diff_assembly.sc`).
  - Differential action (side gears turning opposite ways 36°, spiders turning on the pin): clear.
- How the teeth are modeled: SolidCraft has no bevel-gear command, so each gear is a loft from the
  large-end tooth outline to the cone tip. See the docstring in `scripts/gen_diff_gears.py`.

## Shafts and bearings (decided 2026-12-02)

All shafts are **5 mm steel D-shaft** (flat 0.5 deep, `SHAFT_FLAT` VERIFY). Printed flanged sleeves
(OD 9.95, D-bore) carry them in Bambu's 6700ZZ bearings (10 × 15 × 4) and set the end play.

| Shaft | Length (cut) | Bearings | Carries |
|---|---|---|---|
| Axle shaft (×4) | 57.5 (side gear D-bore to 0.5 short of the hub's D-bore end) | 2 at the tube end (+ the side gear in the carrier) | side gear → wheel hub |
| Pinion shaft (×2) | ≈ 20.5 | 2 (one each side of the spur gear) | pinion, lower spur gear |
| Input shaft, axle 1 | 87.5 | 3 (two at the spur gear, one in the rear block) | upper spur gear; C2 hub at the front, C3 hub at the rear |
| Input shaft, axle 2 | 79.25 | 3 | upper spur gear; C3 hub at the front |
| Propshaft rod | 65.2 | none (carried by the C1 and C2 hubs) | printed cover tube Ø10 |

Per axle: 11 × 6700ZZ (2 carrier, 4 wheel end, 2 pinion, 3 input).

## Axle housing (designed 2026-12-02)

One part per rear axle, both identical, split on the axle-center plane into an upper and a lower
half held by 8 × M2.5 × 8 BHCS.
- **Drum** Ø52 around the diff. Stubs on its end walls go into the carrier's bearings, with a collar on
  each inner race, so the housing clamps the two carrier halves together (0.1 end play each side).
- **Tubes** Ø16 out to Ø21 bells, each holding two wheel bearings, ending 1 mm inside the inner wheel.
- **Power divider nose**, ahead of the axle (39.5 mm): pinion, then a lip and bearing, the 18/18 spur
  pair (pinion shaft at axle height, input shaft 22.5 above), a bearing and the front wall. Pinion thrust
  goes pinion → long sleeve → spur gear → front sleeve → front bearing → front wall.
- **Ridge and rear block**: the input shaft runs back over the diff (above the carrier, beside the ring) to a third
  bearing 30 mm behind the axle. On axle 1 it continues to the interaxle (≈ 24 mm gap to axle 2's nose).
- Ground clearance: 11.5 under the drum, 21.5 under the nose. Nose top at z 75.9, under the rails' top (82)
  and 8 mm under the fifth wheel on axle 2.
- **Checked in CAD** (`cad/solidcraft/axle_assembly.sc`): the housing with the full diff, both spur gears,
  all 11 bearings and 7 sleeves in place has no interference. Layout: housing envelope clear of tires,
  rails, fifth wheel, battery and motor.

## Couplers, propshaft and motor mount (designed 2026-12-02)

The whole driveline is straight and level at y 1.6, z 60: motor shaft, propshaft, both input shafts.
- **Jaw couplings** (`scripts/gen_driveline.py`): two PETG hubs (Ø16, 7 mm D-bore base + 3 jaws 5 long),
  a 6-leg TPU spider between them. The spider takes small misalignment and softens shock loads on
  the printed gears. Each hub has an M3 set screw onto the shaft's flat. 19.5 mm long in total.
  - C1: motor shaft (Ø6 D) → propshaft rod, at x −216.5..−197
  - C2: propshaft rod → axle 1 input shaft, at x −287.25..−267.75
  - C3: axle 1 input shaft → axle 2 input shaft (the interaxle), at x −380.25..−360.75 (2.25 clear of each housing)
- **Propshaft:** a 65.2 mm length of the 5 mm D-shaft, with a printed Ø10 tube over it for looks.
- **Motor mount:** a 4 mm crossmember plate across the frame at the gearbox face (x −193..−189). Six M3
  screws go through it into the gearbox face (PCD 31, VERIFY), and the shaft passes through a Ø13 hole.
  Tabs at each end screw through the rails (2 × M2.5 × 10 each side). The JGB37-520's output shaft is
  7 mm off the gearbox center (VERIFY), so the motor hangs below the shaft line (body z 34.5..71.5, under
  the sleeper, between the rails).

## Axle mounting (rigid v1, designed 2026-12-02)

Four PETG hangers, one each side of each rear axle. Each hanger has two pads on the housing's tube
flange (the two flange screws go through pad + flange, M2.5 × 12 instead of × 8), a bridge over the
tube, and a web against the inside of the rail with 2 × M2.5 × 10 through the rail (x = axle ± 8, z 72).
No suspension in v1: all 10 tires are on a hard floor, and a sprung tandem is listed in
[Open items](Open-Items.md#future-updates).

**Checked in CAD** (`cad/solidcraft/driveline_assembly.sc`): both housings, motor, mount plate, rails, 4
hangers, 3 couplers and the prop tube have no interference.

## Wheel ends (designed 2026-12-02)

- **Rims** (`scripts/gen_wheels.py`): one design for all 10 wheels, like a real truck's disc wheels. Disc
  (2.4 thick) at the mounting end with 10 lug holes on a Ø24 circle and 5 hand holes, barrel 21.5 wide, tire
  seat Ø41 with a 0.5 lock ridge near the free end, Ø45 × 1.5 flange at the disc end. Rear duals mount back
  to back: the two flanges make the 3 mm gap between the tires. Dual centers at y ±71, outside width 185.
- **Rear hub**: on the D-shaft outboard of the wheel bearings. Its nub bears on the outer bearing's inner
  race; the wheel sleeve (now flange *inward*, behind the inner bearing) runs 5.8 out into the hub, and the
  hub's M3 × 5 set screw goes through the sleeve onto the shaft's flat. That clamps both bearings between the
  sleeve flange and the hub, so the axle shaft is held both ways. 10 × M2.5 × 10 BHCS through both rim discs
  into the hub flange: the heads are the lug nuts. The hub cap (Ø16) sticks out 12 past the outer disc.
- **Tires**: printed TPU, Ø75 × 20, bore 0.4 under the seat (`TIRE_STRETCH`, TUNE) with a groove that
  snaps over the rim ridge. Drive tires: 30 lugs per shoulder (2.5 wide × 2 deep × 7 long), the second row
  offset half a pitch. Steer tires: 3 circumferential ribs.
- **Checked in CAD** (`cad/solidcraft/wheel_assembly.sc`, render `export/renders/wheel_assembly.png`): a rear
  axle with hubs, 4 rims and 4 tires has no interference except the intended tire-on-rim press fits.

## Still to design

Nothing in the driveline. The front hubs are done with the steering (see [Steering](#front-axle-and-steering)).

## Front axle and steering

Generator `scripts/gen_front_axle.py`. Rigid v1, like the rear.

- **Axle beam:** I-beam across the frame at wheel-center height, a kingpin boss at each end (y ±64.5),
  and a bracket under each rail held by 2 × M2.5 × 10 through the rail.
- **Knuckles:** real-truck layout. A fork goes around the boss and an M3 × 18 kingpin runs through it
  (clearance in the upper arm, threaded into the lower arm). The kingpin is 8.5 inside the wheel center,
  so the scrub radius is small; the kit servo is weak (≈ 1 kgf·cm). The spindle is printed (Ø9.95).
- **Front hubs:** two 6700ZZ on the spindle, the same 10-lug circle as the rear (so the same rim), and
  M2.5 × 6 lugs. The cap is clamped by an M2.5 × 8 into the spindle end, so the inner races are clamped
  and the cap doesn't turn.
- **Ackermann:** the tie-rod arms point at the tandem center. A tie rod behind the axle joins the lower arms.
- **Servo:** the kit 180° servo hangs between the rails behind the axle, hidden under the hood, output down.
  It sits on a crossmember plate. Its horn drives a drag link to the left knuckle's upper arm.
- **Lock:** 30° on the inside wheel. The outside wheel turns 27.2° (left lock) or 33.7° (right lock);
  the horn turns −28° / +38°. Set the servo endpoints in the app so it never pushes past this.
- **Checked in CAD:** straight and at both full locks (`front_axle_assembly.sc`, `front_axle_lock_left.sc`,
  `front_axle_lock_right.sc`, render `export/renders/front_axle_assembly.png`). Nothing interferes except
  the tire-on-rim press fits.
