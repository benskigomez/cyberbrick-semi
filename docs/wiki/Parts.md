# Parts

Every designed part. "Generator" is the script that builds it from `params/semi_globals.json`.
Print details are on [Printing](Printing.md).

| Part | Phase | Generator | CAD | Print file | Status |
|---|---|---|---|---|---|
| Fit coupon | 0 | `scripts/gen_fit_coupon.py` | built from `cad/solidcraft/fit_coupon.json` | `export/print/fit_coupon.3mf` | Ready, print first |
| Layout (axles, rails, envelopes, placeholders) | 1 | `scripts/gen_layout.py` | `cad/solidcraft/SEMI_LAYOUT.sc` | not printed | Reference for every part |
| Diff bevel gears (pinion, side, spider) | 1 | `scripts/gen_diff_gears.py` | `cad/solidcraft/parts/diff_gears.sc` | `export/print/diff_gears.3mf` | Designed, mesh-checked; bores VERIFY |
| Diff carrier A (with ring gear) + B | 1 | `scripts/gen_diff_carrier.py` | `cad/solidcraft/parts/diff_carrier.sc`; assembly check `cad/solidcraft/diff_assembly.sc` | `export/print/diff_carrier.3mf` | Designed, interference- and motion-checked; axle hole VERIFY |
| Axle housing (upper + lower, power divider built in) | 1 | `scripts/gen_axle_housing.py` | `cad/solidcraft/parts/axle_housing.sc`; full fit check `cad/solidcraft/axle_assembly.sc` | `export/print/axle_housing.3mf` | Designed, interference-checked with the diff and all bearings |
| Axle internals (spur gears, bearing sleeves) | 1 | `scripts/gen_axle_housing.py` | `cad/solidcraft/parts/axle_internals.sc` | `export/print/axle_internals.3mf` | Designed; D-bores wait on `SHAFT_FLAT` |
| Couplers (hubs), prop tube, motor mount, axle hangers | 1 | `scripts/gen_driveline.py` | `cad/solidcraft/parts/driveline_parts.sc`; vehicle fit check `cad/solidcraft/driveline_assembly.sc` | `export/print/driveline_parts.3mf` | Designed, interference-checked in the frame; motor dims VERIFY |
| Coupler spiders (TPU) | 1 | `scripts/gen_driveline.py` | `cad/solidcraft/parts/coupler_spiders.sc` | `export/print/coupler_spiders.3mf` | Designed |
| Frame rails (3 pieces per side) + 4 crossmembers | 1 | `scripts/gen_frame.py` | `cad/solidcraft/parts/frame_rails.sc`, `parts/frame_crossmembers.sc`; frame + driveline fit check `cad/solidcraft/frame_assembly.sc` | `export/print/frame_rails.3mf`, `frame_crossmembers.3mf` | Designed, interference-checked with the driveline; rails get more holes from later parts |
| Wheel rims (10 identical), rear hubs, TPU tires (8 drive, 2 steer) | 1 | `scripts/gen_wheels.py` | `cad/solidcraft/parts/wheel_rims.sc`, `wheel_hubs.sc`, `tires_drive.sc`, `tires_steer.sc`; wheel-end fit check `cad/solidcraft/wheel_assembly.sc` | `export/print/wheel_rims.3mf`, `wheel_hubs.3mf`, `tires_drive.3mf`, `tires_steer.3mf` | Designed, interference-checked on a rear axle; front hubs come with the steering |
| Battery box with power switch mount, cover, disconnect handle | 1 | `scripts/gen_battery_box.py` | `cad/solidcraft/parts/battery_box.sc`; fit check `cad/solidcraft/battery_box_assembly.sc` | `export/print/battery_box.3mf` | Designed, interference-checked on the frame with the driveline; pack size VERIFY |
| Front axle beam, 2 knuckles, 2 front hubs + caps + spacers, tie rod, drag link, servo crossmember | 2 | `scripts/gen_front_axle.py` | `cad/solidcraft/parts/front_axle.sc`, `parts/steering_parts.sc`; fit checks `cad/solidcraft/front_axle_assembly.sc`, `front_axle_lock_left.sc`, `front_axle_lock_right.sc` | `export/print/front_axle.3mf`, `steering_parts.3mf` | Designed, interference-checked straight and at both full locks |
| Electronics tray (receiver + core board, wire and zip-tie slots, rear body magnets) + cab mount (front body magnets) | 3 | `scripts/gen_electronics_bay.py` | `cad/solidcraft/parts/electronics_tray.sc`; fit check `cad/solidcraft/electronics_bay_assembly.sc` | `export/print/electronics_tray.3mf` | Designed, interference-checked with the frame, driveline and battery box; LED hub mounts come with the body lights |
| Cab + high-roof sleeper shell (windows, doors, magnet columns) | 4 | `scripts/gen_body_cab.py` | `cad/solidcraft/parts/body_cab.sc`; fit check `cad/solidcraft/body_cab_assembly.sc` | `export/print/body_cab.3mf` | Designed, interference-checked on the frame with the driveline, battery box and electronics |
| Hood with fenders, grille, headlight windows; 4 hood pads | 4 | `scripts/gen_hood.py` | `cad/solidcraft/parts/hood.sc`; fit checks `cad/solidcraft/hood_assembly.sc`, `hood_lock_left.sc`, `hood_lock_right.sc` | `export/print/hood.3mf` | Designed, interference-checked with the front axle straight and at both full locks |
| Bumper, tanks, steps, stacks, mirrors, cab marker / tail lights | 4 | — | — | — | Planned |
| Fifth wheel: brackets, tilting top plate, lock bar, keeper, release handle, kingpin test puck | 5 | `scripts/gen_fifth_wheel.py` | `cad/solidcraft/parts/fifth_wheel.sc`; fit check `cad/solidcraft/fifth_wheel_assembly.sc` | `export/print/fifth_wheel.3mf` | Designed; interference-checked coupled, open, and with the pin pulled out; kit spring solid length VERIFY |
| Trailer | 7 | — | — | — | Optional |
