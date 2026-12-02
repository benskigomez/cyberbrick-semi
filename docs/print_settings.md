# Print settings

| Part | File | Material | Orientation | Supports | Walls / infill | Notes |
|---|---|---|---|---|---|---|
| Fit coupon (plate, peg, servo slice) | `export/print/fit_coupon.3mf` | PETG | As exported: flat, Z up (peg standing) | None | 4 walls, 40% gyroid | 0.2 mm layers. Print with the same filament/profile as the real parts |
| Frame rails (RailL_F, RailL_R, RailR_F, RailR_R per truck) | `export/print/frame_rails.3mf` (one truck's set: 4 different pieces) | PETG | Flat on the side, as exported (3 mm tall on the bed) for layer strength along the rail | None | 100% solid (3 mm part), 0.2 mm layers | Wait for the coupon results and the drive housing before printing. Hole positions must match the mating parts |
| Drive housing Cage (×2 per truck) | `export/print/drive_housing.3mf` (body Cage) | PETG | Upside down: the top plate / rail-top face (vehicle z 40) on the bed. Exported in vehicle position; flip it in Bambu Studio | None expected (Ø5.3 bores and the wire slot bridge) | 4 walls, 40% gyroid | Don't print until the gearbox pocket is checked against the real gearbox (VERIFY) and the coupon fixes `SCREW_PILOT` |
| Drive housing Floor (×2 per truck) | same file (body Floor) | PETG | As exported: flat, lip up | None | 4 walls, 40% gyroid | Screw holes Ø2.7 clearance |
