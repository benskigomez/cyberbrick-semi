# Drivetrain

One motor drives both rear axles, arranged like a real truck's driveline so it looks right
from underneath.

```
JGB37-520 motor (lengthwise under the sleeper, like a transmission)
   │ propshaft (Ø10, at z 60)
   ▼
Rear axle 1: power divider ── input shaft passes through ──► interaxle shaft ──► Rear axle 2: power divider
             1:1 spur drop (m1.25, 18T/18T)                                        (identical housing)
             bevel pinion 12T → ring 22T → diff → axle shafts → wheels
```

| Item | Value |
|---|---|
| Motor | JGB37-520, 12 V, 200 rpm output (VERIFY dimensions and stall current, see [Open items](Open-Items.md)) |
| Driveline height | propshaft and input shafts at z 60 (22.5 above the axle centers) |
| Power divider drop | spur pair, m1.25, 18T : 18T (1:1) |
| Final drive | straight bevel, m1.5, pinion 12T : ring 22T = **1.83 : 1** |
| Tire | Ø75 printed TPU |
| Top speed (no load, 12 V) | ≈ 109 wheel rpm → ≈ 0.43 m/s (≈ 22 km/h at scale) |
| Ground clearance under the diffs | ≈ 15.5 mm (housing envelope Ø44) |

Both axles turn the same way because axle 2's housing is identical and fed by a level
interaxle shaft, so there is no steep shaft angle.

## Bevel gears (designed 2026-12-02)

| Gear | Teeth | Module | Face width | Pitch Ø | Outside Ø | Bore | Per axle |
|---|---|---|---|---|---|---|---|
| Ring | 22 | 1.5 | 6 | 33.0 | 34.4 | 5.2 placeholder (gets bolted to the carrier) | 1 |
| Pinion | 12 | 1.5 | 6 | 18.0 | 20.6 | 5.2 VERIFY | 1 |
| Side | 14 | 1.5 | 4 | 21.0 | 22.7 | 5.2 VERIFY | 2 |
| Spider | 10 | 1.5 | 4 | 15.0 | 17.4 | 3.2 (3 mm steel pin) | 2 |

- Straight bevels, 20° pressure angle, 90° shaft angle.
- Backlash: `BEVEL_CLR` 0.15 → about ±0.75° free play at the pinion and ±0.9° at the spider (≈ 0.25–0.3 mm at the teeth).
- Checked in CAD: each pair rolled through 30–36° in small steps with no interference
  (`cad/solidcraft/derived/diff_mesh_check.sc`).
- How they're modeled: SolidCraft has no bevel-gear command, so each gear is a loft from the
  large-end tooth outline to the cone tip. See the docstring in `scripts/gen_diff_gears.py`.

## Still to design

Diff carrier (holds the spider pin, ring bolted on), axle housings with 6700ZZ bearings,
power-divider housings with the spur pair, propshaft joints, motor mount.
