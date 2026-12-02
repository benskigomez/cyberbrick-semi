# Print settings

| Part | File | Material | Orientation | Supports | Walls / infill | Notes |
|---|---|---|---|---|---|---|
| Fit coupon (plate, peg, servo slice) | `export/print/fit_coupon.3mf` | PETG | As exported: flat, Z up (peg standing) | None | 4 walls, 40% gyroid | 0.2 mm layers. Print with the same filament/profile as the real parts |
| Diff bevel gears (ring, pinion, side, spider) | `export/print/diff_gears.3mf` | PETG | As exported: back face on the bed, teeth up | None (every tooth face slopes up toward the apex, so nothing overhangs) | 100% infill or 6 walls | 0.12 mm layers for tooth detail. Per axle print 1 ring, 1 pinion, 2 side, 2 spider |

1:30 part rows removed with the switch to 1:14 (2026-12-02; see git tag `scale-1to30`).
