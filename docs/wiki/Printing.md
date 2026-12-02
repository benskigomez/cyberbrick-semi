# Printing guide

Everything needed at the printer. Each part has a card below; the summary table lists what is
ready to print. Print files are in `export/print/` (3MF, open straight in Bambu Studio).
`export/` is not in git: regenerate a missing file with [Workflow](Workflow.md).

> Files in `export/_old_1to30/` are from the old 1:30 design. **Don't print them.**

## Status summary

| Part | File | Material | Ready? |
|---|---|---|---|
| [Fit coupon](#fit-coupon) | `fit_coupon.3mf` | PETG | **Print first** (tunes the fits every other part uses) |
| [Diff bevel gears](#diff-bevel-gears) | `diff_gears.3mf` | PETG | Test print OK; production waits for shaft sizes (see [Open items](Open-Items.md)) |
| [Diff carrier](#diff-carrier) | `diff_carrier.3mf` | PETG | Test print OK (check the fits); production waits for the shaft size |

## Printer and general settings

| Setting | Value |
|---|---|
| Printer | Bambu X1C, 0.4 mm nozzle, textured or smooth PEI plate |
| Default layer height | 0.20 mm; **0.12 mm** for gears and small cab details |
| Walls | ≥ 4 on anything holding a screw (`WALL_MIN` 1.6 mm = 4 × 0.4) |
| Infill | 25–40 % gyroid for structural parts; 100 % (or 6 walls) for gears |
| Screw holes | M2.5 BHCS self-tapping into `SCREW_PILOT` holes, ≥ 5 mm deep |

### Materials

| Material | Used for | Notes |
|---|---|---|
| PETG | Chassis, housings, gears, knuckles, fifth wheel, rims | Tougher, less brittle than PLA. Dry the spool if it strings |
| PLA | Body panels, cosmetic detail | Stiffer, crisper detail |
| TPU | Tires | Approved exception. Use Bambu Studio's TPU profile (slow); external spool, not through the AMS |

**Rule:** print the coupon and the real parts with the **same filament and profile**. The fit
values in the parameters are only valid for the setup they were tuned on.

## Part cards

### Fit coupon

| | |
|---|---|
| File | `export/print/fit_coupon.3mf` (generator `scripts/gen_fit_coupon.py`) |
| Quantity | 1 (3 pieces on one plate: plate, peg, servo slice) |
| Material | PETG (the same spool as the real parts) |
| Layer / walls / infill | 0.20 mm, 4 walls, 40 % gyroid |
| Orientation | As exported: plate flat, peg standing up |
| Supports | None |

**What to test.** Every row goes smallest to largest, starting at the notched corner.
- Pilot holes 2.0 / 2.1 / 2.2 / 2.3: drive an M2.5×6 screw into each. Pick the one that bites firmly without cracking → `SCREW_PILOT`.
- Magnet pockets 4.0 / 4.1 / 4.2 / 4.3: press a 4×2 magnet into each. Pick a firm push fit → `MAGNET_D`.
- Peg sockets: try the 6 mm peg in each. Snug press, free slide, loose → `FIT_PRESS`, `FIT_SLIDE`, `FIT_LOOSE`.
- Servo slice: the 9g servo should drop in with light friction. The screw-tab pilots should hold.
- Ignore the double-D row: that tested the 1:30 gearbox, which is no longer used.

Report the winning sizes. They get locked in `params/semi_globals.json` and every part is regenerated.

### Diff bevel gears

| | |
|---|---|
| File | `export/print/diff_gears.3mf` (generator `scripts/gen_diff_gears.py`) |
| Plate holds | 1 pinion, 1 side gear, 1 spider gear (the ring gear is part of the [diff carrier](#diff-carrier)) |
| Quantity per truck | 2 axles × (1 pinion, **2 side, 2 spider**) = 2 pinion, 4 side, 4 spider. Print the plate twice, plus 2 extra side and 2 extra spider gears (or set quantities in Bambu Studio) |
| Material | PETG |
| Layer height | **0.12 mm** (tooth detail) |
| Walls / infill | 100 % infill. The gears are small, so it costs almost nothing |
| Orientation | As exported: flat back face on the bed, teeth pointing up |
| Supports | None. Every tooth face slopes up toward the cone tip |
| Brim | Optional small brim on the spider (smallest footprint) |
| Approx. mass (PETG) | pinion 1.8 g, side 0.5 g, spider 0.3 g |

**Before production:** the bores (5.2 mm shaft, 3.2 mm spider pin) are placeholders until the
shafts are chosen. A test print now is fine for checking tooth quality and mesh by hand.
**Check after printing:** the teeth should mesh by hand with a little play (designed backlash
≈ 0.3 mm). If they bind, raise `BEVEL_CLR` (now 0.15) and regenerate.

### Diff carrier

| | |
|---|---|
| File | `export/print/diff_carrier.3mf` (generator `scripts/gen_diff_carrier.py`) |
| Plate holds | Carrier A (with the 28-tooth ring gear) and carrier B |
| Quantity per truck | 2 × A, 2 × B (one pair per rear axle): print the plate twice |
| Material | PETG |
| Layer height | **0.12 mm** (ring teeth) |
| Walls / infill | 6 walls, 100 % infill (≈ 8 g for A, 6 g for B) |
| Orientation | As exported: outer faces on the bed. A: ring gear down, teeth up, pin bosses on top. B: open cup up |
| Supports | None. The bearing pockets open onto the bed (their roof is a 15 mm bridge with a 6 mm hole); the Ø3 pin holes print fine horizontally |
| Plate settings | Keep **elephant-foot compensation on** (Bambu default): the bearing pockets are on the bed face |

**Check after printing:**
- A 6700ZZ bearing presses into each outer pocket by hand or in a vise (pocket Ø15.2, `FIT_PRESS`).
- B slides over A's two pin bosses with no force (`FIT_SLIDE`), and the split faces meet flat.
- The 3 mm pin is a press fit in A's bosses (`SPIDER_PIN_HOLE` 3.0, TUNE). Too tight: run a 3 mm drill through by hand. Too loose: a drop of CA on the pin ends.
- A side gear drops into each cup and spins freely.

<!-- Add a card for every new part: file, quantity, material, layer, walls/infill, orientation, supports, checks. -->
