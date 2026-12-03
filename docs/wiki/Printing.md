# Printing guide

Everything needed at the printer. Each part has a card below; the summary table lists what is
ready to print. Print files are in `export/print/` (3MF, open straight in Bambu Studio).
`export/` is not in git: regenerate a missing file with [Workflow](Workflow.md).

> Files in `export/_old_1to30/` are from the old 1:30 design. **Don't print them.**

## Status summary

| Part | File | Material | Ready? |
|---|---|---|---|
| [Fit coupon](#fit-coupon) | `fit_coupon.3mf` | PETG | **Print first** (tunes the fits every other part uses) |
| [Diff bevel gears](#diff-bevel-gears) | `diff_gears.3mf` | PETG | Ready once the D-shaft is measured (`SHAFT_FLAT`) |
| [Diff carrier](#diff-carrier) | `diff_carrier.3mf` | PETG | Ready (check the fits on the first print) |
| [Axle housing](#axle-housing) | `axle_housing.3mf` | PETG | Ready; check bearing and screw fits on the first one |
| [Axle internals](#axle-internals-spur-gears-and-sleeves) | `axle_internals.3mf` | PETG | Ready once the D-shaft is measured |
| [Driveline parts](#driveline-parts-couplers-prop-tube-motor-mount-axle-hangers) | `driveline_parts.3mf` | PETG | Wait for the motor measurements (shaft, holes, offset) |
| [Coupler spiders](#coupler-spiders-tpu) | `coupler_spiders.3mf` | TPU | Ready |
| [Frame rails](#frame-rails) | `frame_rails.3mf` | PETG | Ready: every part's holes are in (front axle, battery box, fifth wheel) |
| [Frame crossmembers](#frame-crossmembers) | `frame_crossmembers.3mf` | PETG | Ready |
| [Wheel rims](#wheel-rims) | `wheel_rims.3mf` | PETG | Ready |
| [Rear wheel hubs](#rear-wheel-hubs) | `wheel_hubs.3mf` | PETG | Ready once the D-shaft is measured |
| [Tires](#tires-tpu) | `tires_drive.3mf`, `tires_steer.3mf` | TPU | Print one first and tune `TIRE_STRETCH` on a rim |
| [Front axle](#front-axle) | `front_axle.3mf` | PETG | Ready (check the kingpin fit) |
| [Steering parts](#steering-parts) | `steering_parts.3mf` | PETG | Ready; servo tab screw size VERIFY |
| [Battery box](#battery-box) | `battery_box.3mf` | PETG (+ red handle) | Hold until the 3S pack is measured |
| [Fifth wheel](#fifth-wheel) | `fifth_wheel.3mf` | PETG | Ready; check the kit spring's solid length first |
| [Electronics tray](#electronics-tray) | `electronics_tray.3mf` | PETG | Ready (holds the tray and the cab mount) |
| [Cab and sleeper](#cab-and-sleeper) | `body_cab.3mf` | PLA (body colour) | Ready; tune `MAGNET_D` and `LED_POCKET` on the fit coupon first |
| [Hood](#hood) | `hood.3mf` | PLA (hood) + PETG (pads) | Ready; tune `MAGNET_D` first |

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
| Quantity | 1 plate (3 pieces: test plate 140 x 86 x 6, 6 mm peg, servo slice) |
| Material | PETG, the same spool and profile as the real parts. Most magnet and LED pockets sit in **PLA** body parts: print a second plate in the body PLA and test those rows on it too |
| Layer / walls / infill | 0.20 mm, 4 walls, 40 % gyroid |
| Orientation | As exported: plate flat (bearing stubs up), peg standing up |
| Supports | None |

Hardware to have on hand: M2.5 x 6, an M2 screw (servo horn type), an M3 set screw and an M3 screw (kingpin),
4 x 2 magnets, a WS2812 bead, a 6700ZZ bearing, the 5 mm D-shaft, 3 mm pin, the 9 g servo.

**What to test.** The notched corner is front-left; every row goes smallest to largest, left to right, and the
middle-ish size is the current value (marked **bold**).

| Row (back to front) | Sizes | Test | Sets |
|---|---|---|---|
| 1, left | 2.0 / 2.1 / **2.2** / 2.3 (current 2.15) | Drive an M2.5 x 6 into each. Firm bite, no cracking, no stripping when snugged | `SCREW_PILOT` |
| 1, middle | 4.0 / 4.1 / **4.2** / 4.3 | Press a magnet in by thumb. Must hold upside down and need a push (Ø2 hole underneath) to come out. Depth: flush with the top | `MAGNET_D`, `MAGNET_DEPTH` |
| 1, right (square) | 6.0 / 6.1 / **6.2** / 6.3 | Press a bead in: snug, flush or just under the top; pushes out from the Ø3 hole | `LED_POCKET` |
| 2 | M2 1.5 / **1.6** / 1.7 | M2 screw bites firmly | `M2_PILOT` |
| 2 | M3 2.4 / **2.5** / 2.6 | M3 set screw threads in by hex key and holds | `M3_PILOT` |
| 2 | 3.1 / **3.2** / 3.3 | M3 screw (kingpin) turns freely by hand with no wobble | `KP_HOLE` |
| 2 | 2.9 / **3.0** / 3.1 | 3 mm pin presses in by hand or with a light tap and stays put | `SPIDER_PIN_HOLE` |
| 3, left (D) | 5.05 / 5.10 / **5.15** / 5.20 / 5.25 | 5 mm D-shaft slides in with no rattle (flat lined up); measure the shaft's flat with calipers too | `SHAFT_BORE`, `PINION_BORE`, `SIDE_BORE`; `SHAFT_FLAT` (VERIFY) |
| 3, right (big) | 15.0 / 15.1 / **15.2** / 15.3 (0 / 0.05 / 0.10 / 0.15 per side) | Press a 6700ZZ in: firm press, no wobble, comes out with a push through the lip | `FIT_PRESS` (bearing pockets) |
| 4, left (square) | peg in press / slide / loose sockets | Snug press, free slide, loose | `FIT_PRESS`, `FIT_SLIDE`, `FIT_LOOSE` |
| 4, right (stubs) | 9.85 / 9.90 / **9.95** / 10.0 (clearance 0.15 / 0.10 / 0.05 / 0) | The bearing slides onto the stub by hand with no rattle | `BRG_SEAT_CLR` |
| Servo slice | 23.5 x 12.5 pocket, tab pilots at 27.8 | Servo drops in with light friction; tab screws hold | `FIT_SLIDE`, `SERVO_TAB_PILOT` (VERIFY) |

Report the winning sizes (and which plate, PETG or PLA). They get locked in `params/semi_globals.json`
(status TUNE -> SET) and every part is regenerated. If PLA and PETG disagree by more than 0.05, the parameter gets
split per material.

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

**Bores:** pinion and side gears have **D-bores** (Ø5.15, `SHAFT_BORE`/`PINION_BORE`/`SIDE_BORE`) for the 5 mm
steel D-shaft. The pinion's bore is blind: a 1 mm floor at the small end stops the shaft (it bridges, no support).
Measure the bought D-shaft's across-flat size first (`SHAFT_FLAT`, now 4.5) and regenerate if it differs.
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

### Axle housing

| | |
|---|---|
| File | `export/print/axle_housing.3mf` (generator `scripts/gen_axle_housing.py`) |
| Plate holds | Upper half (with the power-divider nose and input-shaft ridge) and lower half, both split face down |
| Quantity per truck | 2 plates (one housing per rear axle; both axles identical) |
| Material | PETG |
| Layer height | 0.2 mm (0.16 if the bearing bores come out rough) |
| Walls / infill | **6 walls**, 30 % gyroid, 5 top / 5 bottom layers. ≈ 65 g per housing |
| Orientation | As exported: split faces on the bed. Upper half: nose up; lower half: drum dome up |
| Supports | **None.** The diff cavity has 45° (diamond) roofs, the ring-gear band and gear cavities are short bridges, the bearing seats are half-round on the split face, and the three input-shaft bearing bores (Ø15.2) print as horizontal holes |
| Plate settings | Elephant-foot compensation on (the half bearing seats and stubs are on the bed face). Brim off |

**Check after printing:**
- Each 6700ZZ sits in its half-seat with the two halves screwed together and does not turn in the seat (`FIT_PRESS`).
- The carrier bearings slide onto the Ø9.95 stubs by hand (`BRG_SEAT_CLR`).
- The three upper bearings push into their bores from inside the gear cavity and stop on the lips.
- M2.5 × 8 BHCS thread into the lower half's pilot holes without splitting the flange (`SCREW_PILOT`).

### Axle internals (spur gears and sleeves)

| | |
|---|---|
| File | `export/print/axle_internals.3mf` (generator `scripts/gen_axle_housing.py`) |
| Plate holds | One axle's set: 2 spur gears (18T m1.25, 5.8 wide), 1 long pinion sleeve (`SleeveP`), 4 short sleeves (`SleeveS`), 2 wheel sleeves (`SleeveW`, 13.8 long, with an M3 clearance hole for the hub set screw) |
| Quantity per truck | 2 plates |
| Material | PETG |
| Layer height | **0.12 mm** |
| Walls / infill | 100 % infill (≈ 8.5 g per plate) |
| Orientation | As exported: gears flat; sleeves flange down |
| Supports | None |

**Check after printing:**
- Each sleeve slides through a 6700ZZ inner race with no play you can feel, and its flange presses only on the inner race.
- The sleeves and spur gears slide onto the D-shaft with the flat engaged and no rocking (`SHAFT_BORE` 5.15, TUNE).
- The two spur gears mesh by hand with a little play.

### Driveline parts (couplers, prop tube, motor mount, axle hangers)

| | |
|---|---|
| File | `export/print/driveline_parts.3mf` (generator `scripts/gen_driveline.py`) |
| Plate holds | One truck's set: motor mount plate, 4 axle hangers (2 left, 2 right), 6 coupler hubs (1 `HubM` with the Ø6 motor bore, 5 `Hub5` for the 5 mm shafts), 1 propshaft cover tube |
| Quantity per truck | 1 plate |
| Material | PETG |
| Layer height | 0.16 mm |
| Walls / infill | **5 walls**, 40 % gyroid. Hubs: 100 % infill (per-object modifier) |
| Orientation | As exported: motor plate face down with the rail tabs up; hangers on their rail face; hubs base down, jaws up; tube on end |
| Supports | None. The hangers' screw holes and counterbores print as small horizontal holes |

**Check after printing:**
- Each hub slides onto its shaft with the flat engaged and no rocking. The motor hub (`HubM`) fits the motor's Ø6 D shaft (`MOTOR_SHAFT_*`, VERIFY until measured).
- An M3 set screw goes into each hub's radial hole. Cut the thread first with an M3 tap, or by running in an M3 screw once.
- Two hubs and a TPU spider push together by hand with no play you can feel (`COUPLER_CLR`).
- The motor plate's 6 holes line up with the gearbox face holes (`MOTOR_HOLE_PCD`, VERIFY), and the shaft passes through the Ø13 center hole.
- Each hanger's pad sits flat on the housing's tube flange, with both flange screws through it.
- The motor plate's tabs have a vertical pilot in their tops (electronics tray screws, 7 deep).

### Coupler spiders (TPU)

| | |
|---|---|
| File | `export/print/coupler_spiders.3mf` (generator `scripts/gen_driveline.py`) |
| Plate holds | 3 six-leg spiders (C1 motor → propshaft, C2 propshaft → axle 1, C3 interaxle) |
| Quantity per truck | 1 plate |
| Material | TPU 95A |
| Layer height | 0.2 mm |
| Walls / infill | 100 % infill |
| Orientation | Flat, as exported |
| Supports | None |

**Check after printing:** the spider fits between two hub jaws with a light push. If it binds, print again
with `COUPLER_CLR` 0.15.

### Frame rails

| | |
|---|---|
| File | `export/print/frame_rails.3mf` (generator `scripts/gen_frame.py`) |
| Plate holds | All 6 rail pieces: front, middle and rear for each side (183, 190 and 241 long), 20 × 4 section |
| Quantity per truck | 1 plate |
| Material | PETG |
| Layer height | 0.2 mm |
| Walls / infill | **4 walls**, 40 % gyroid (≈ 110 g for the plate) |
| Orientation | As exported: inner face on the bed, outer face and rivets up, so the layers run the whole length of each rail |
| Supports | None |
| Plate settings | Brim 3 mm (long thin parts), or glue stick on the textured plate |

All rail holes are in: front axle, battery box (3, in both middle pieces so the rails stay identical) and
fifth wheel (2 **pilot** holes, Ø2.15, in both rear pieces: the bracket screws thread into the rail). The
generator puts them in automatically; a later part that needs rail holes regenerates the rails.

**Check after printing:**
- Each piece is straight (lay it on the glass or a flat table).
- At each joint the two half-height tongues stack with the ends against the shoulders, and the outer faces are flush.
- An M2.5 screw passes through every hole freely (`SCREW_CLEAR` 2.7).

### Frame crossmembers

| | |
|---|---|
| File | `export/print/frame_crossmembers.3mf` (generator `scripts/gen_frame.py`) |
| Plate holds | 4 crossmembers: front, splice 1, splice 2, rear (the motor mount plate is the fifth, on the driveline plate) |
| Quantity per truck | 1 plate |
| Material | PETG |
| Layer height | 0.2 mm |
| Walls / infill | **5 walls**, 40 % gyroid |
| Orientation | As exported: standing on the bottom face (the driveline cutout is an arch from the bed up) |
| Supports | None. The arch (Ø20) top bridges |

**Check after printing:** M2.5 × 10 BHCS thread into the flange pilots (`SCREW_PILOT`) without splitting the flange.
The front crossmember and splices 1 and 2 also have 2 vertical pilots in their flange tops (hood pads, cab mount and
electronics tray screws).

### Wheel rims

| | |
|---|---|
| File | `export/print/wheel_rims.3mf` (generator `scripts/gen_wheels.py`) |
| Plate holds | 10 identical disc rims (8 rear duals + 2 front), Ø45 flange, 21.5 wide |
| Quantity per truck | 1 plate |
| Material | PETG |
| Layer height | 0.2 mm |
| Walls / infill | 4 walls, 30 % gyroid (≈ 70 g for the plate) |
| Orientation | As exported: mounting face (disc) on the bed, barrel up |
| Supports | None. The disc-to-barrel corner has a 45° chamfer inside, and the tire-lock ridge has 45° sides |

**Check after printing:** an M2.5 screw passes every lug hole freely; the rim slides over the hub (Ø16) with no play you can feel.

### Rear wheel hubs

| | |
|---|---|
| File | `export/print/wheel_hubs.3mf` (generator `scripts/gen_wheels.py`) |
| Plate holds | 4 rear hubs (one per rear wheel end) |
| Quantity per truck | 1 plate |
| Material | PETG |
| Layer height | 0.12 mm (the D-bore and sleeve bore fit) |
| Walls / infill | 100 % infill |
| Orientation | As exported: small inner end (the nub) on the bed, hub cap up. The flange sits on a 45° cone |
| Supports | None |

**Check after printing:**
- The hub slides onto the wheel sleeve's outer end (bore Ø10.05) and onto the D-shaft with the flat engaged.
- The M3 set screw threads into the radial hole (cut the thread first with a tap or an M3 screw).
- 10 M2.5 × 10 BHCS thread into the flange pilots without splitting it.

### Tires (TPU)

| | |
|---|---|
| Files | `export/print/tires_drive.3mf` (8 lugged drive tires), `export/print/tires_steer.3mf` (2 ribbed steer tires); generator `scripts/gen_wheels.py` |
| Quantity per truck | 1 plate of each |
| Material | TPU (95A) |
| Layer height | 0.2 mm |
| Walls / infill | 3 walls, 15 % gyroid (≈ 250 g for both plates). More infill = harder tire |
| Orientation | As exported: on a sidewall. The 3 mm shoulder radius and the lug grooves print without supports |
| Supports | None |
| Plate settings | Bambu Studio TPU profile, external spool (not through the AMS), slow outer walls |

**Print one tire first.** It should push onto the rim seat (bore 0.4 under the seat, `TIRE_STRETCH`, TUNE)
and its bore groove should snap over the rim's ridge. If it spins on the rim, raise `TIRE_STRETCH`; if it
won't go on, lower it. Then print the plates.

### Front axle

| | |
|---|---|
| File | `export/print/front_axle.3mf` (generator `scripts/gen_front_axle.py`) |
| Plate holds | The front axle beam: I-beam (8 × 7.5) with a kingpin boss (Ø9 × 10) at each end and a bracket under each rail |
| Quantity per truck | 1 |
| Material | PETG |
| Layer height | 0.2 mm |
| Walls / infill | **5 walls**, 40 % gyroid |
| Orientation | As exported: standing on its bottom face, so the kingpin bores are vertical and round |
| Supports | None (the bracket undersides are 45° chamfers) |

**Check after printing:**
- An M3 screw turns freely in each kingpin boss (`KP_HOLE` 3.2, TUNE) without wobble.
- M2.5 × 10 screws thread into the 4 bracket pilots from outside the rails.

### Steering parts

| | |
|---|---|
| File | `export/print/steering_parts.3mf` (generator `scripts/gen_front_axle.py`) |
| Plate holds | 2 knuckles (left has the drag-link arm), 2 front hubs, 2 hub caps, 2 race spacers, tie rod, drag link, servo crossmember |
| Quantity per truck | 1 plate |
| Material | PETG |
| Layer height | 0.2 mm (0.12 mm for the knuckles if the spindle looks rough) |
| Walls / infill | **5 walls**, 50 % gyroid (the knuckles and links carry all the steering load) |
| Orientation | As exported. Knuckles lie on their front face with the spindle along the bed, so its layers run along the spindle (strong in bending) |
| Supports | None expected. If the slicer flags the knuckle spindle's underside, use supports on the build plate only |

**Check after printing:**
- Two 6700ZZ press into each hub (bearing seats Ø15.05) and the lip between them stops both.
- The hub with its bearings slides onto the knuckle spindle (Ø9.95) by hand.
- An M3 screw passes the upper fork arm freely (`M3_CLEAR` 3.4) and threads into the lower arm (`M3_PILOT` 2.5).
- The tie rod and drag link eyes pass an M2.5 screw freely; the drag link's servo-end eye takes an M2 screw (`M2_PILOT` 1.6, TUNE).
- The servo drops into the crossmember cutout and its tabs sit flat on the plate.
- The servo crossmember's flange tops each have a vertical pilot for a hood pad screw.

### Battery box

| | |
|---|---|
| File | `export/print/battery_box.3mf` (generator `scripts/gen_battery_box.py`) |
| Plate holds | Battery box (with the power switch mount), its cover, and the disconnect handle |
| Quantity per truck | 1 plate |
| Material | Box: PETG. Cover: PETG or PLA in the body color. Handle: **red** PLA/PETG (filament change or AMS) |
| Layer height | 0.2 mm |
| Walls / infill | Box **4 walls**, 25 % gyroid; cover 3 walls, 15 %; handle 100 % (it is tiny) |
| Orientation | As exported: box on its inner (rail-side) wall with the open side up; cover on its inner face with the ribs and step up; handle standing on its grip |
| Supports | None. The handle slot and wire hole in the box walls are short bridges |

**Hold this print** until the 3S pack is measured (`BATT_L/W/H` are VERIFY placeholders: 70 × 57 × 20).

**Check after printing:**
- The power switch board drops onto the two pegs and an M2.5 × 8 threads into the pad pilot.
- The handle presses onto the switch knob (`SW_KNOB` + `FIT_PRESS`) and slides end to end in the slot.
- 4 magnets press into the box pads and 4 into the cover. **Check the polarity before gluing:** the cover must snap on, not push off.
- The pack slides in and out with the cover off, and the cover sits flat with the pack in.

### Fifth wheel

| | |
|---|---|
| File | `export/print/fifth_wheel.3mf` (generator `scripts/gen_fifth_wheel.py`) |
| Plate holds | Top plate, lock bar (with release rod), keeper strip, release handle, 2 identical mounting brackets, kingpin test puck |
| Quantity per truck | 1 plate |
| Material | PETG (all parts). Handle in a bright color (yellow or red) if you have it |
| Layer height | 0.2 mm |
| Walls / infill | Plate and brackets **4 walls**, 40 % gyroid; lock bar, keeper, handle 100 %; puck 3 walls, 20 % |
| Orientation | As exported: plate **upside down** (top face on the bed, so it comes out smooth); brackets on their outer face; bar, keeper and puck flat; handle standing on its grip |
| Supports | None. The rod slot in the channel end wall opens upward as printed |

**Check after printing:**
- The lock bar slides end to end in its channel with no binding (sand or file the bar, not the channel).
- An M3 × 12 turns freely in the bracket pedestal hole (`KP_HOLE` 3.2) and threads firmly into the plate lug (`M3_PILOT` 2.5).
- The kit spring (0.5 × 5 × 20) slides over the square rod, and squeezed to 8 mm it is not yet solid (`FW_SPRING_L`, VERIFY).
- The puck's pin drops into the kingpin hole and slides out through the throat with the bar held open.

### Electronics tray

| | |
|---|---|
| File | `export/print/electronics_tray.3mf` (generator `scripts/gen_electronics_bay.py`) |
| Plate holds | The tray (flat plate with 4 receiver posts, wire slots, zip-tie slots, 2 body-magnet pockets) and the cab mount (small plate with 2 body-magnet pockets) |
| Quantity per truck | 1 |
| Material | PETG |
| Layer height | 0.2 mm |
| Walls / infill | **4 walls**, 30 % gyroid (the posts come out solid) |
| Orientation | As exported: flat, posts up |
| Supports | None |

**Check after printing:**
- The receiver's 4 corner holes sit on the posts, with the core board hanging between the posts without touching them.
- An M2.5 × 6 threads into each post (`SCREW_PILOT`) without splitting it.
- The tray lies flat across both rail tops, and its 4 clearance holes line up with the pilots in the splice-2 crossmember flanges and the motor-plate tabs.
- The cab mount's 2 holes line up with the pilots in the splice-1 crossmember flange tops.
- The magnet pockets (tray rear, cab mount) take a 4 × 2 magnet flush.

### Cab and sleeper

| | |
|---|---|
| File | `export/print/body_cab.3mf` (generator `scripts/gen_body_cab.py`) |
| Plate holds | The classic cab + flat-top sleeper shell (one piece, 227 × 150 × 143.5): two separately rounded boxes joined by a recessed neck |
| Quantity per truck | 1 |
| Material | PLA (body colour). About 292 cm³ (≈ 360 g PLA) |
| Layer height | 0.2 mm (0.16 if you want the window and door lines crisper) |
| Walls / infill | **5 walls** (the 2 mm shell is all wall), 15 % infill for the 4 magnet columns |
| Orientation | As exported: **upside down on the flat roof**. The 2-pane windshield leans 20° and the rounded roof line above it (r 18) prints as a gentle curve off the bed; the neck roof (a 4 mm bridge) faces up; the bottom is open and faces up |
| Supports | None |

**Check after printing:**
- The 4 magnet pockets in the column feet take a 4 × 2 magnet flush (`MAGNET_D`, `MAGNET_DEPTH`).
- Set on the frame, the body sits level on the tray and the cab mount with all 4 columns touching (the side walls stay 2.5 above the rails).
- Paint the window recesses (or stick dark tint film in them) before fitting.

### Hood

| | |
|---|---|
| File | `export/print/hood.3mf` (generator `scripts/gen_hood.py`) |
| Plate holds | The hood (hollow, 150 wide at the cowl tapering to 136, with the grille and headlight pods), the left and right fenders and 4 identical hood pads |
| Quantity per truck | 1 plate |
| Material | Hood: PLA (body colour). Pads: PETG |
| Layer height | 0.2 mm (0.16 for a finer grille) |
| Walls / infill | Hood **5 walls** (2 mm shell), 15 % infill for the magnet bars; fenders are solid: **4 walls, 15 % gyroid** (≈ 20 g each; they take 3 screws); pads 4 walls, 100 % |
| Orientation | As exported: hood **standing on its flat rear face** (the side against the cab), grille up; fenders **on their flat inner faces**, turned to match the hood taper; pads flat |
| Supports | None. The light cavity in each pod is a short bridge |

**Check after printing:**
- The 4 magnet pockets under the hood bars and the 4 in the pads take a 4 × 2 magnet flush.
- The grille slots are open through the front wall.
- Each pod's 2 lamp windows open into the light cavity, and the 6.2 square hole behind it is open through the front wall (the bead presses in).
- The 3 screw holes in each hood side wall are open; each fender has 3 pilots in its inner face.
- Each fender's inner face lies flat against the hood side, with the bottoms (z 70) and rear faces flush.
- Set on the frame with the pads fitted, the hood sits on all 4 pads and clears the cab front by 0.5 mm.

### Bumper

| | |
|---|---|
| File | `export/print/bumper.3mf` (generator `scripts/gen_bumper.py`) |
| Plate holds | The bumper: bar (180 wide, swept wings) with 2 tow-hook lugs and the 2 rail brackets in one piece |
| Quantity per truck | 1 |
| Material | PETG (it takes the knocks) |
| Layer height | 0.2 mm |
| Walls / infill | 4 walls, 25 % gyroid (≈ 42 cm³ solid, ≈ 30 g) |
| Orientation | As exported: **standing on its bottom face**, front face toward −Y; the brackets are vertical plates |
| Supports | None. The tow-hook eyes are 3.5 mm horizontal holes |

**Check after printing:**
- The 2 screw holes in each bracket pass an M2.5; the 4 rivet pockets on the bracket inner faces are open.
- Offered up to the frame, each bracket lies flat on the rail's outer face and the bar clears the rail ends (0.5 mm).

### Fuel tanks

| | |
|---|---|
| File | `export/print/fuel_tank.3mf` (generator `scripts/gen_fuel_tank.py`) |
| Plate holds | The left and right fuel tanks (mirror images), each with its mounting plate, straps, filler cap and drain plug in one piece |
| Quantity per truck | 1 plate (2 tanks, one behind each step box) |
| Material | PLA (body colour or aluminium grey) |
| Layer height | 0.2 mm |
| Walls / infill | Solid parts: **3 walls, 10 % gyroid** (≈ 155 cm³ solid, ≈ 50 g each) |
| Orientation | As exported: both **standing on their rear ends**, axis vertical |
| Supports | None. Beads, straps and the strap brackets are ledges of 0.7–2.5 mm; the filler cap is at 45° |

**Check after printing:**
- The 2 pilot holes in the plate (from the rail side) take an M2.5 × 8.
- The 4 pockets in the plate clear the splice screw heads when the plate lies on the rail.

### Right step box

| | |
|---|---|
| File | `export/print/step_box.3mf` (generator `scripts/gen_step_box.py`) |
| Plate holds | The right step box (an empty storage box) and its cover (step tread, ribs, latch blocks) |
| Quantity per truck | 1 plate |
| Material | PLA (body colour or black) |
| Layer height | 0.2 mm |
| Walls / infill | Box 4 walls (it holds screws), 20 % infill; cover 3 walls, 20 % |
| Orientation | As exported: box **on its inner (rail) wall**, open side up; cover **on its inner face** |
| Supports | None |

**Check after printing:**
- The 4 magnet pockets in the box pads and the 4 in the cover take a 4 × 2 magnet flush.
- The 3 pilots in the inner wall take an M2.5 × 8.

### Air cleaners

| | |
|---|---|
| File | `export/print/air_cleaner.3mf` (generator `scripts/gen_air_cleaner.py`) |
| Plate holds | Left and right air cleaners (mirror images): canister, cap, bands, dust cup, intake stub, mounting pad and 2 screw bosses in one piece |
| Quantity per truck | 1 plate |
| Material | PLA (black or body colour) |
| Layer height | 0.2 mm |
| Walls / infill | 4 walls, 15 % (≈ 33 cm³ solid each; 2 screws each) |
| Orientation | As exported: **standing upright** on the dust cup, pad vertical |
| Supports | None. The webs bridge ≈ 5 mm; the intake stub is a short horizontal cylinder |

**Check after printing:** the pad is flat (it goes on the cab side) and its 2 pilots are open.

### Exhaust stacks

| | |
|---|---|
| File | `export/print/exhaust.3mf` (generator `scripts/gen_exhaust.py`) |
| Plate holds | Left and right stacks (mirror images), each with flange, ribbed heat shield, 2 clamps and 2 brackets with screw pads |
| Quantity per truck | 1 plate |
| Material | PLA (silver / chrome-look) |
| Layer height | 0.2 mm |
| Walls / infill | 4 walls, 20 % |
| Orientation | As exported: **standing upright** (176 tall, thin): **use a brim** |
| Supports | None. The brackets have 45° undersides |

**Check after printing:** the top bore is open; both pads of a stack lie flat on a table together and their pilots are open.

### Mirrors

| | |
|---|---|
| File | `export/print/mirrors.3mf` (generator `scripts/gen_mirrors.py`) |
| Plate holds | 2 West Coast mirrors (foot, 2 arms, head with a glass recess) and 2 door pads |
| Quantity per truck | 1 plate |
| Material | PLA (black, or silver for the head) |
| Layer height | 0.12-0.16 mm (small detail) |
| Walls / infill | 4 walls, 100 % (small parts) |
| Orientation | As exported: mirrors **on their feet** (magnet face down; arms upright, the head bridges across their tops); pads **on their inner (cab-side) faces** |
| Supports | None. The head's underside bridges about 26 mm between the arms |

**Check after printing:** the 2 magnet pockets in each foot and pad take a 4 x 2 magnet as a snug press fit, flush; the 2 pilots in each pad's inner face are open.

### Lights (marker bar, tail bar, LED hub clips)

| | |
|---|---|
| File | `export/print/lights.3mf` (generator `scripts/gen_lights.py`) |
| Plate holds | Cab roof marker bar (5 lamps), rear light bar (4 round lenses, plate panel, rail brackets), 2 LED hub clips |
| Quantity per truck | 1 plate |
| Material | Marker bar PLA (body colour); tail bar and clips **PETG** |
| Layer height | 0.2 mm (0.12 for the marker bar if you want crisper lamps) |
| Walls / infill | 4 walls, 30 % (the clips and the tail bar brackets take screws) |
| Orientation | As exported: bars **on their bottom faces**; clips **upside down on their bridge** |
| Supports | None. The light cavities are short bridges; the bead pockets open from below (marker bar) or from the front face (tail bar) |

**Check after printing:**
- A WS2812 bead (6 x 6 x 2.9) presses snugly into each bead pocket (2 in the marker bar, 2 in the tail bar) and stays put upside down.
- The marker bar's 2 pilots (in its solid ends, from below) are open.
- Each clip pushes down over a rail's top edge and stays put; the hub's M2.5 x 6 bites into the clip's pilot.
- Lenses: fill the marker windows with amber and the tail lenses with red (translucent filament inserts, or tinted UV resin).

### Cab steps

| | |
|---|---|
| File | `export/print/cab_steps.3mf` (generator `scripts/gen_cab_steps.py`) |
| Plate holds | Left and right cab entry steps (slotted tread, 2 hangers with gussets) |
| Quantity per truck | 1 plate |
| Material | PETG (black or body colour) |
| Layer height | 0.2 mm |
| Walls / infill | 4 walls, 40 % (they take screws and get stepped on by fingers) |
| Orientation | As exported: **on the hangers' outer face**; the tread stands up as a wall, the gussets recede |
| Supports | None. The tread slots are 5 mm bridges |

**Check after printing:** each hanger's pilot (inner face) is open; the tread is square to the hangers.

### Mud flaps

| | |
|---|---|
| File | `export/print/mud_flaps.3mf` (generator `scripts/gen_mud_flaps.py`) |
| Plate holds | Left and right mud flaps (flap with a recessed panel, hanger arm, rail mount plate) |
| Quantity per truck | 1 plate |
| Material | PETG (black); TPU works too if you want them to flex |
| Layer height | 0.2 mm |
| Walls / infill | 4 walls, 30 % |
| Orientation | As exported: **on the flap's rear face** (the border is the contact face) |
| Supports | None |

**Check after printing:** the 2 pilots in each mount plate are open; the flap is flat.

### Grab handles

| | |
|---|---|
| File | `export/print/grab_handles.3mf` (generator `scripts/gen_grab_handles.py`) |
| Plate holds | Left and right grab handles (2 feet and a flat 5 x 3 bar with rounded outer edges) |
| Quantity per truck | 1 plate |
| Material | PETG (silver or black) |
| Layer height | 0.2 mm |
| Walls / infill | 4 walls, 100 % (small parts with a screw in each foot) |
| Orientation | As exported: **lying on one side** (feet and bar are the same width, so the side is flat) |
| Supports | None |

**Check after printing:** each foot's pilot (mounting face) is open.

### Tandem fenders

| | |
|---|---|
| File | `export/print/rear_fenders.3mf` (generator `scripts/gen_rear_fenders.py`) |
| Plate holds | Left and right full tandem fenders (sheet over both axles, centre web, rail mount plate) |
| Quantity per truck | 1 plate |
| Material | PETG (black or body colour) |
| Layer height | 0.2 mm |
| Walls / infill | 4 walls, 30 % |
| Orientation | As exported: **on the fender's outer edge**: the side profile stands up and builds straight, the web rises with it |
| Supports | None. The mount plate overhangs the web by 2-4 mm only |
| Size | 158 long on the bed, 48 tall |

**Check after printing:** the 2 pilots in each mount plate are open; the sheet is not warped (lay the flat section on a table).

<!-- Add a card for every new part: file, quantity, material, layer, walls/infill, orientation, supports, checks. -->
