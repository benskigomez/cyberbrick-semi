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
| Axle shaft (×4) | ≈ 85, set with the wheel hubs | 2 at the tube end (+ the side gear in the carrier) | side gear → wheel hub |
| Pinion shaft (×2) | ≈ 20.5 | 2 (one each side of the spur gear) | pinion, lower spur gear |
| Input shaft (×2) | ≈ 75, set with the couplers | 3 (two at the spur gear, one in the rear block) | upper spur gear; axle 1's continues to the interaxle |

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

## Still to design

Propshaft and interaxle couplers (the motor shaft is Ø6 D, VERIFY), motor mount, housing mounts to the frame
(and suspension), wheel hubs (set the axle shaft length).
