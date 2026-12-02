# Print settings

| Part | File | Material | Orientation | Supports | Walls / infill | Notes |
|---|---|---|---|---|---|---|
| Fit coupon (plate, peg, servo slice) | `export/print/fit_coupon.3mf` | PETG | As exported: flat, Z up (peg standing) | None | 4 walls, 40% gyroid | 0.2 mm layers. Print with the same filament/profile as the real parts |
| Frame rails (Rail_F + Rail_R; print the pair twice per truck) | `export/print/frame_rails.3mf` | PETG | Flat on the side, as exported (3 mm tall on the bed) for layer strength along the rail | None | 100% solid (3 mm part), 0.2 mm layers | Wait for the coupon results before printing. Hole positions must match the mating parts |
| Drive housing Cage (×1 per truck, axle 1) | `export/print/drive_housing.3mf` (body Cage) | PETG | Upside down: the frame-top face (vehicle z 48) on the bed. Exported in vehicle position; flip it in Bambu Studio | None | 4 walls, 40% gyroid | Don't print until the gearbox pocket is checked against the real gearbox (VERIFY) and the coupon fixes `SCREW_PILOT` |
| Drive housing Lower (×1 per truck) | same file (body Lower) | PETG | As exported: flat underside (vehicle z 10.85) on the bed | None | 4 walls, 40% gyroid | Half-bores face up. Screw holes Ø2.7 |
| Dual half-shafts (HS_L + HS_R; ×2 sets per truck, duals only) | `export/print/dual_halfshafts.3mf` (not in git: Bambu geometry) | PETG (same as Bambu's half-shafts) | As exported: lying on a hex flat | None | 100% solid | Singles use Bambu's half-shafts from MakerWorld 1396031 instead. Rebuild with `scripts/gen_dual_halfshafts.py` |
| Tag housing Cage (×1 per truck, axle 2) | `export/print/tag_housing.3mf` (body Cage) | PETG | Upside down: the frame-top face (vehicle z 48) on the bed; flip it in Bambu Studio | None | 4 walls, 40% gyroid | Wait for the coupon results (`SCREW_PILOT`) |
| Tag housing Lower (×1 per truck) | same file (body Lower) | PETG | As exported: flat underside (vehicle z 10.85) on the bed | None | 4 walls, 40% gyroid | Half-bores and the half-shaft channel face up; the dummy pumpkin is flat-bottomed |
