# Print settings

| Part | File | Material | Orientation | Supports | Walls / infill | Notes |
|---|---|---|---|---|---|---|
| Fit coupon (plate, peg, servo slice) | `export/print/fit_coupon.3mf` | PETG | As exported: flat, Z up (peg standing) | None | 4 walls, 40% gyroid | 0.2 mm layers. Print with the same filament/profile as the real parts |
| Frame rails (Rail_F + Rail_R; print the pair twice per truck) | `export/print/frame_rails.3mf` | PETG | Flat on the side, as exported (3 mm tall on the bed) for layer strength along the rail | None | 100% solid (3 mm part), 0.2 mm layers | Wait for the coupon results before printing. Hole positions must match the mating parts |
| Drive housing Cage (×1 per truck, axle 1) | `export/print/drive_housing.3mf` (body Cage) | PETG | Upside down: the frame-top face (vehicle z 48) on the bed. Exported in vehicle position; flip it in Bambu Studio | None | 4 walls, 40% gyroid | Don't print until the gearbox pocket is checked against the real gearbox (VERIFY) and the coupon fixes `SCREW_PILOT` |
| Drive housing Lower (×1 per truck) | same file (body Lower) | PETG | As exported: flat underside (vehicle z 10.85) on the bed | None | 4 walls, 40% gyroid | Half-bores face up. Screw holes Ø2.7 |
| Dual half-shafts (HS_L + HS_R; ×2 sets per truck, duals only) | `export/print/dual_halfshafts.3mf` (not in git: Bambu geometry) | PETG (same as Bambu's half-shafts) | As exported: lying on a hex flat | None | 100% solid | Singles use Bambu's half-shafts from MakerWorld 1396031 instead. Rebuild with `scripts/gen_dual_halfshafts.py` |
| Axle-2 housing Cage (×1 per truck) | `export/print/axle2_housing.3mf` (body Cage) | PETG | Upside down: the frame-top face (vehicle z 48) on the bed; flip it in Bambu Studio | None | 4 walls, 40% gyroid | Wait for the coupon results (`SCREW_PILOT`) |
| Axle-2 housing Lower (×1 per truck) | same file (body Lower) | PETG | As exported: flat underside (vehicle z 10.85) on the bed | None | 4 walls, 40% gyroid | Half-bores face up |
| Tandem idler gear (×1 per truck) | `export/print/idler.3mf` | PETG | Flat, as modeled | None | 100% solid, 0.12 mm layers | Bore 3.2 (TUNE) must spin freely on the Ø3 pin |
| Crossmembers CM_Front, CM_Rear (×1 each per truck) | `export/print/crossmembers.3mf` | PETG | Standing on the front (CM_Front) / rear light-bar face (CM_Rear, tail-light pockets down): the I-section is then all vertical walls | None | 4 walls, 40% gyroid | Tail-light lead slots are VERIFY (bead lead exit) |
| Crossmember CM_Fifth (×1 per truck) | same file | PETG | Upside down (top face on the bed) so the idler cheeks point up | None | 4 walls, 40% gyroid | Top pilots for the fifth wheel are provisional until Phase 5 |
| Battery cradle (×1 per truck) | `export/print/battery_cradle.3mf` (body Cradle) | PETG | Upside down: the frame-top face (vehicle z 48) on the bed. Ledge slopes then face down at 45°, the ceiling bridges ~33 mm between the hangers | None | 4 walls, 40% gyroid | Bridge cooling on |
| Battery tray (×1 per truck) | same file (body Tray) | PETG | As modeled: flat on its underside | None | 3 walls, 20% | Slides out to the left (+y); test the slide fit (`FIT_SLIDE`) |
