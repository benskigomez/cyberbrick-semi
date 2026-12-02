# CLAUDE.md: CyberBrick RC Semi Truck

You (Claude Code) are helping Jody design, 3D print, wire and program a remote-controlled
semi truck (tractor + optional trailer) built on the **Bambu Lab CyberBrick** ecosystem.
CAD is done in **SolidCraft** (open-source parametric CAD with a CLI and MCP servers; see
section 7). Jody does not have SolidWorks. Printing is on a Bambu Lab printer
via Bambu Studio.

Read this whole file before doing anything. Then read `docs/decisions.md` and
`docs/dimensions.md` if they exist.

---

## 1. Working rules (how Jody wants you to operate)

1. **Explain first, briefly.** Before any multi-step process, give a condensed 2–4 line
   summary of what it does and why.
2. **One command at a time.** For any procedure Jody runs by hand, give ONE command, then
   stop and wait for the result. Only batch commands that are fully independent. Never
   assume a previous command ran or succeeded. If he reports an error, fix that step before
   moving on.
3. **Give the actual code/command.** Don't describe how to do something; hand over the
   exact command, script or file content, even if it seems obvious.
4. **Never invent dimensions.** Any hardware dimension not confirmed in
   `docs/dimensions.md` is a guess. Mark it `VERIFY` in the file and in your reply, and
   ask Jody to measure it with calipers before a part that depends on it gets printed.
5. **Everything parametric.** No magic numbers in sketches. Every key dimension comes from
   the global parameters file (section 6).
6. **Small, testable prints.** Before a big part, print a fit coupon (a thin slice of the
   pocket, hole or interface) and confirm the fit.
7. **Log decisions.** Append every design decision (what, why, date) to
   `docs/decisions.md`. Keep `docs/BOM.md` current whenever a part is added or removed.
   **Keep the wiki (`docs/wiki/`) current in the same commit** (Jody, 2026-12-02): every new or
   changed part gets its Printing card (file, quantity, material, layer, walls/infill, orientation,
   supports, post-print checks), its Parts row, Assembly steps once known, and Open-Items updates.
   The wiki links to BOM/dimensions/decisions/params instead of copying them.
8. **Parts policy.** Allowed: anything sold in the CyberBrick / Bambu Maker's Supply
   ecosystem, any standard metric fasteners, and only *common, easily obtained* extras
   (e.g., small ball bearings, steel rod, heat-set inserts, O-rings). If you want a part
   outside the ecosystem, say so explicitly, explain why, and give a CyberBrick-only
   alternative. **Approved exceptions (Jody, 2026-12-02, 1:14 switch):** one JGB37-520 12 V gear
   motor and a 3S 18650 11.1 V pack (as the GORAL 815 uses); TPU filament for printed tires.
   Bearings: prefer Bambu's 6700ZZ (b-ea032).
9. **No logos or trademarks** on printed parts (no real truck brand badges or grilles
   copied exactly). Generic "conventional long-nose" styling only.

### Git workflow (Jody's standard)
```bash
git init
git add .
git commit -m "message"
gh repo create cyberbrick-semi --public --source=. --push   # first time only
git push                                                    # later updates
```
Commit after each completed phase or fit test. Don't commit `reference/` vendor files
if their license is unclear; add them to `.gitignore`.

---

## 2. Project goal and scope

**Vehicle:** Conventional (long-nose) Class 8 tractor at **1:14** (decided 2026-12-02; was 1:30,
recoverable from git tag `scale-1to30`), 6x4 with dual rear wheels, about 557 × 185 × 285 mm,
with a working fifth wheel, plus a detachable box trailer as a later phase. Bambu/CyberBrick
electronics; one JGB37-520 motor; printed TPU tires on printed rims; printed diffs.

**Functional targets (v1 tractor):**
- Proportional throttle forward/reverse
- Proportional servo steering with Ackermann geometry
- One JGB37-520 motor drives both rear axles (printed diffs; drivetrain layout to be designed at 1:14)
- Working headlights, marker lights, tail/brake lights (WS2812)
- Body (hood + cab + sleeper) removable without tools (magnets), for battery access
- Fifth wheel that can couple a trailer kingpin; servo-actuated release is a stretch goal

**Stretch / later phases:**
- Trailer with its own core board + receiver (CyberBrick "dual vehicle control" lets one
  remote drive two vehicles), trailer lights, powered landing gear
- Turn signals and hazard flashing in code
- Simple suspension using kit springs

---

## 3. Hardware reference: CyberBrick ecosystem

### 3.0 Official resources (check these BEFORE guessing anything)
| Resource | URL | Use it for |
|---|---|---|
| Wiki: CyberBrick intro / creator hub | https://wiki.bambulab.com/en/makerworld/cyberbrick/intro | Entry point: Generic Info, Assembly Instructions, **Part-Specific Technical Data**, Programming Help |
| Wiki: component list | https://wiki.bambulab.com/en/makerworld/cyberbrick/component-list | Port counts, voltages, module descriptions |
| Wiki: advanced programming | https://wiki.bambulab.com/en/makerworld/cyberbrick/ai-advanced-programming | Custom-project upload rules |
| Official hardware CAD + spec PDFs (Google Drive) | https://drive.google.com/drive/folders/1HcXULKSKgY02NHMsfqQHz-65YemSriH7 | Bambu says the dimensions and CAD "should be accurate". Some users found only PDF datasheets in parts of it |
| Store kit page → Documentation / 3D Models section | https://us.store.bambulab.com/products/cyberbrick-hardware-kit | STEP/STL "solid models" per part |
| Individual Maker's Supply product pages | https://us.store.bambulab.com/collections/makers-supply | Many list a "Solid Model" download + spec table |
| CyberBrick API docs (MicroPython) | https://makerworld.com/en/cyberbrick/api-doc/ | `bbl` libraries: servos, motors, LEDs, buzzer |
| Official GitHub | https://github.com/CyberBrick-Official/CyberBrick_Controller_Core | Source of the RC app (`src/app_rc/app`: `control.py`, `parser.py`) |
| Official Truck (MakerWorld 1396031) | https://makerworld.com/en/models/1396031 | Reference for gearbox/receiver/battery mounting |

Jody downloads vendor STEP/PDF files into `reference/` (Claude can't log into Google Drive or
the store for him). Keep a `reference/README.md` listing each file, its source URL, and the
date downloaded.

Sources for the tables below: wiki component list, Bambu store pages, reseller kit tables (Dec 2026).

### Electronics
| Part | Key facts |
|---|---|
| Multi-Function Core Board | ESP32-C3, Wi-Fi + Bluetooth, MicroPython runtime, Bluetooth-upgradable firmware. USB-C 5V or battery 3.7–12.6V. ~4 m RC range. **Never flash with third-party tools; Bambu says this permanently bricks it.** |
| Remote Control Receiver Shield | Input 7.4–12.6V, max 3A, XH2.54 power input. Outputs: **2× DC motor ports** (SH1.0 2-pin), **4× servo ports**, **2× LED ports** (SH1.0 3-pin). Core board plugs in. |
| Remote Control Transmitter Shield | Input 4.5–12.6V, 65 mA. 6 analog inputs (L1–L3, R1–R3, SH1.0 3-pin) + 4 digital inputs (SH1.0 2-pin). Core board slot on the rear. |
| WS2812 LED Hub | SH1.0 3-pin in (from receiver LED port), 4 outputs for WS2812 beads |
| WS2812 RGB LED | Bead on lead with IDC0.8 4-pin connector |
| Power Switch Module | Two XH2.54 2-pin ports; sits between battery and shield |
| Inputs (for the remote) | Dual-axis joystick, single-axis joystick, 3-position rocker, momentary button |
| Battery | 14500 7.4V 800 mAh Li-ion (2-cell pack), body 51.2 × 28.4 × 16.3 mm, XH2.54, ~50 g, short-circuit protection |
| Charger | USB-A 5V/2A in, 7.4V/0.5A out, XH2.54 |
| Cables | 100 mm XH2.54 2-pin, SH1.0 3-pin, SH1.0 2-pin; 200 mm 3-pin servo extension sold separately |

### Mechanical / motion
| Part | Key facts |
|---|---|
| 030 Micro DC Motor | SH1.0 connector, plugs into receiver motor port |
| 1:48 single-axis plastic reduction gear kit | Standard drive gearbox (used in official Truck, Forklift, SoccerBot) |
| 1:21 single-axis gearbox (LA012) | Faster/lower-torque option |
| N20 motor variants | Several shaft/speed variants, SH1.0 2-pin |
| Plastic differential gear kit | Included in vehicle kits |
| 9g Positional Digital Servo, 180° | Closed-loop position; angle/limits/speed set in software; **clutch protection** against stall damage |
| 9g Continuous Rotation Servo, 360° | Closed-loop speed control, low torque, quiet |
| Electric push rod | 25 mm (LA010) and 60 mm (LA011) stroke versions |
| Rubber tire | Ø33.7 × 13.85 mm |
| Magnets | 4×2 mm round (20 in vehicle kits) |
| Springs | 0.5×5×20 mm and 0.6×8×20 mm compression springs |
| Fasteners | **M2.5×6 BHCS** is the ecosystem standard screw |
| Misc | 0.6 mm nylon cord, lubricant grease, rubber bands |

### Kit contents worth knowing
- **Ultimate kit:** 4 core boards, 2 receivers, 2 transmitters, 4× 030 motors, 4× 1:48
  gearboxes, 1× 180° servo, 2× 360° servos, 6 WS2812 LEDs, 2 LED hubs, 2 batteries,
  4 tires, 100 M2.5×6 screws. This kit covers tractor + trailer with no extra electronics.
- **Beginner kit:** 2 core boards, 1 receiver, 1 transmitter, 2 motors, 2 gearboxes,
  1× 180° servo, 1× 360° servo, 4 LEDs, 1 battery, 4 tires.
- Jody should confirm which kit(s) he owns. Record it in `docs/BOM.md`.

### Programming
- Basic RC (channel to motor/servo/LED mapping) is configured in the CyberBrick app /
  MakerWorld CyberBrick editor with no code.
- Advanced: MicroPython against the CyberBrick API. Docs:
  https://makerworld.com/en/cyberbrick/api-doc/ (e.g., `ServosController.set_angle(idx, angle)`,
  servo indices 1–4).
- Keep any custom MicroPython in `firmware/` with comments mapping each port to its function.

**Core board filesystem (stock, as reported by the community):**
```
/boot.py          # runs first, then loads app/rc_main.py
/rc_config        # JSON (no extension), written by the CyberBrick app; same format as
                  # the config files downloadable from MakerWorld model pages
/app/rc_main.py   # ~200 lines, loads rc_config
/app/control.mpy, parser.mpy   # source in the official GitHub repo
/bbl/             # buzzer.py, executor.py, leds.py, motors.py, servos.py
/log/
```
- Commit the truck's `rc_config` to `firmware/rc_config.json` so the RC mapping is
  version-controlled. Study the official Truck's config as a template.
- File access over USB-C REPL (e.g., `mpremote`) is OK for reading files and backing them up.
- **Hard rules:** never run `esptool`, never erase or flash firmware, and never modify
  `boot.py` or `bbl/`. Before writing any file to the board, back up the whole
  filesystem to `firmware/backup/<date>/`. Prefer deploying custom code through the official
  app's custom-project path.

### Reference geometry
- Official CyberBrick Truck: `reference/official-designs/CB_Truck_Assembly.stp` (also
  Forklift, SoccerBot, standard remote assemblies). Study its gearbox mounts, receiver mount,
  battery bay and tire hubs. Match the interface geometry (pockets, hub bores, rim seat)
  exactly; design the rest of the part yourself. Its proportions: ≈91 wheelbase,
  ≈68.7 track, 213.5 × 109.2 × 100.9 overall.
- Prefer the official STEP models (section 3.0). Use community models (e.g., the 1:1 9g servo
  STEP, MakerWorld 2368881) only as a fallback, and verify them against the real part.

---

## 4. Electrical allocation (receiver shield ports)

Tractor receiver (v1):

| Port | Device | Notes |
|---|---|---|
| Motor A | JGB37-520 12 V (1:14, 2026-12-02), drives both rear axles via propshaft + power dividers | The only drive motor; port rated 1 A, check the motor's stall current |
| Motor B | spare | Axle 2 is driven by the idler (2026-12-02); free for e.g. powered landing gear or a winch later |
| Servo 1 | 180° servo, steering | Center trim + endpoint limits in software |
| Servo 2 | 180° servo, fifth wheel release (stretch) | Extra servo needed beyond the kit's one 180° |
| Servo 3 | spare | |
| Servo 4 | spare | |
| LED 1 | LED hub → front: 2 headlights + 2 cab marker | 4 beads |
| LED 2 | LED hub → rear: 2 tail/brake | Brake = brighter red when throttle drops / reverses |
| Power | 3S 18650 pack (side battery box) → power switch → receiver XH2.54 | 11.1 V (receiver takes 7.4–12.6 V); total draw must stay under 3A |

Electrical limits (official spec): each motor port max **1 A** at battery voltage (030 motor
start current ≤350 mA, so fine); servo ports are **5 V**; each side's servo + LED ports share
**2 A**, total servo + LED **3 A**. Put the steering servo and a fifth-wheel servo on opposite
sides if both are used.

Alternative drivetrain if only one motor is free: one motor + 1:48 gearbox into the kit
differential on rear axle 1, with axle 2 driven by a printed gear train or left as a
dummy. Document the choice in `docs/decisions.md`.

Remote mapping (default; adjust in the app):
- Left stick Y → throttle (Motor A)
- Right stick X → steering (Servo 1)
- 3-position rocker → lights off / running / full
- Momentary button → fifth wheel release (stretch)

---

## 5. Dimensions: source them FIRST (Phase 0)

Order of trust for every dimension:
1. **Official STEP model** from the Drive folder / store "Solid Model" download → status `OFFICIAL`
2. **Official spec PDF** → `OFFICIAL`
3. **Caliper measurement** by Jody → `MEASURED`
4. Community model or guess → `VERIFY` (don't print against it)

Even `OFFICIAL` rows get one caliper spot-check on the real part for the critical fit
(mount hole spacing, shaft profile, tire bore) before production prints.

**`docs/dimensions.md` is the dimension source of truth.** It already holds OFFICIAL values
extracted from Bambu's spec PDFs and STEP models in `reference/`. Nothing depending on a
row gets printed while that row says `VERIFY`.

Key numbers (see `docs/dimensions.md` for the full tables):
| Part | Critical dims |
|---|---|
| Receiver + core stack | 29.0 × 30.0 board, 22.6 tall; 4 × Ø2.7 holes on a **23.0 × 24.0** rectangle (M2.5) |
| 1:48 gearbox | 22.0 × 18.0 × ≈54 housing; output **Ø5.3 double-D, 3.64 across flats**, 8.1 protrusion, Ø2.0 center bore; mount interface VERIFY |
| 9g servo | case 23.0 × 12.0; tab holes Ø2.2 @ 27.8; 40T Ø4.85 spline offset 8.56 from one tab hole |
| Tire | OD 33.7 × 13.85; **rim seat Ø30.5 × 10.2** with bead lips |
| Battery | body **51.2 × 28.4 × 16.3**, lead ≈107 to the XH plug |
| WS2812 bead | 6.0 × 6.0 × 2.9 |
| LED hub | 6.0 × 28.0, one Ø2.7 hole |

Still VERIFY: gearbox mount interface (copy it from the official Truck STEP), power switch
hole positions, differential half-shaft interface, LED lead length.

Tool (needs `pip install cadquery-ocp`): `python3 -I scripts/step_measure.py <file.step> [--min-r R --max-r R]` prints the
bounding box and every cylindrical feature (holes, shafts) with diameter, axis and position.
Use it to check any vendor STEP quickly (or insert the STEP in headless SolidCraft and use `body_topology`).

---

## 6. Global parameters (single source of truth)

`params/semi_globals.json` is the single master. Every `scripts/gen_*.py` part generator
reads it and adds the values it needs as SolidCraft design parameters (via
`scripts/scparams.py`), so each part design carries live, editable parameters. The block below
is the original starting set; the JSON is authoritative.

Original 1:30 starting values, kept for history only. The project is now **1:14** (2026-12-02): real
dimension / 14, tire Ø75. `params/semi_globals.json` holds the current set:

```
"SCALE"            = 30
"TIRE_OD"          = 33.7
"TIRE_W"           = 13.85
"TRACK_FRONT"      = 72        ' wheel center to wheel center
"TRACK_REAR"       = 70
"WHEELBASE"        = 175       ' front axle to center of tandem
"TANDEM_SPACING"   = 45        ' rear axle 1 to rear axle 2
"FRAME_RAIL_GAP"   = 30        ' inner gap between ladder rails (real trucks ~34 in)
"FRAME_RAIL_H"     = 10
"FRAME_RAIL_T"     = 3
"RIDE_HEIGHT"      = 12        ' frame bottom to ground
"BODY_W"           = 86        ' ~2.59 m / 30
"CAB_ROOF_H"       = 125       ' from ground
"FIFTH_WHEEL_OFFSET" = 8       ' ahead of tandem center (positive = forward)
"FIFTH_WHEEL_H"    = 40        ' top of plate from ground
"KINGPIN_D"        = 6
"SCREW_D"          = 2.5       ' M2.5 BHCS
"SCREW_CLEAR"      = 2.7       ' matches Bambu's own board holes
"SCREW_PILOT"      = 2.15      ' self-tap M2.5 into PLA/PETG; tune with coupon
"INSERT_HOLE"      = 3.6       ' M2.5 heat-set insert (only if Jody adopts inserts) VERIFY per insert brand
"MAGNET_D"         = 4.2       ' 4 mm magnet + clearance; tune with coupon
"MAGNET_DEPTH"     = 2.1
"FIT_PRESS"        = 0.10
"FIT_SLIDE"        = 0.25
"FIT_LOOSE"        = 0.40
"WALL_MIN"         = 1.6
"STEER_LOCK_DEG"   = 30
```

Tune `SCREW_PILOT`, `MAGNET_D` and the `FIT_*` values from the Phase 0 coupon, then lock them.

---

## 7. CAD workflow

### 7.1 SolidCraft (the only CAD tool; Jody does not have SolidWorks)
SolidCraft is an open-source parametric CAD app with a CLI and two MCP servers:
`solidcraft` (headless) and `solidcraft-live` (drives the open desktop app on port 7878 so
Jody can watch). **Default to `solidcraft-live`** when the app is running; use headless for
throwaway checks (e.g., inspecting a big vendor STEP).
- Units mm. Origin = ground plane, centered between front wheels, X forward, Z up
  (decide once, document in `docs/decisions.md`, and use it everywhere). Note the official
  Truck STEP uses X lateral, Y forward.
- One design file per printable part in `cad/solidcraft/parts/`; an assembly design
  `cad/solidcraft/SEMI_TRACTOR.sc` with components `CHASSIS`, `FRONT_AXLE_STEERING`,
  `REAR_TANDEM`, `ELECTRONICS_BAY`, `FIFTH_WHEEL`, `BODY_HOOD`, `BODY_CAB`, `BODY_SLEEPER`,
  later `TRAILER`.
- Insert vendor STEP files from `reference/` (`file.insert_step`) as reference bodies for
  interference checks.
- Layout design `cad/solidcraft/SEMI_LAYOUT.sc` holds axle positions, frame rails and body
  envelope; parts take their numbers from it and from the global parameters.
- **Every part is generated by a script** `scripts/gen_<part>.py` that reads
  `params/semi_globals.json` and writes a SolidCraft batch `cad/solidcraft/<part>.json`
  (parameters first, then features). Run that batch through the MCP `batch` tool (with an
  `expect` volume/bbox worked out beforehand) or `solidcraft-cli run`. A parameter change =
  edit the JSON → regenerate → rebuild. Coupon example: `scripts/gen_fit_coupon.py`.

### 7.2 SolidCraft setup and CLI
Setup (one time):
```bash
claude mcp add solidcraft -- solidcraft-cli mcp
```
On Windows, if `solidcraft-cli` isn't on PATH:
```bash
claude mcp add solidcraft -- "C:\Program Files\SolidCraft\solidcraft-cli.exe" mcp
```
Use `solidcraft-cli mcp --connect` to drive the running desktop app so Jody can watch.
Script files go in `cad/solidcraft/*.json` and run with
`solidcraft-cli run <file>.json --out export/step/<name>.step`. List available commands with
`solidcraft-cli commands` (or the MCP `find_commands`); don't guess command names.
SolidCraft is early-stage: check every build with `measure` / `body_topology`, and save the
generating script so any part can be rebuilt from scratch.

### 7.2b Other Craft apps (optional)
- **VectorCraft**: decals/livery artwork (generic, no real brands), sticker sheets.
- **DesignCraft**: printable build manual / wiring sheet (PDF).
- **TextureCraft / MaterialCraft**: render-only paint finishes for showing the design.

### 7.3 Export & slicing
- Export each printable part as **3MF** (preferred) or STL to `export/print/`, plus
  STEP to `export/step/`.
- Orientation notes for every part go in its card in `docs/wiki/Printing.md` (orientation, supports,
  material, walls, infill).

---

## 8. Design-for-print rules

- **Material:** PLA for body/cosmetic; **PETG** for chassis, steering knuckles, gear
  mounts and the fifth wheel (tougher, less brittle). Tires are printed TPU on printed rims
  (1:14: the kit Ø33.7 tires are too small).
- **Nozzle/layers:** 0.4 mm nozzle, 0.2 mm layers default; 0.12 mm for small cab details.
- **Walls:** ≥ 4 perimeters on anything holding a screw; 25–40% gyroid infill structural.
- **Screws:** M2.5×6 BHCS self-tapping into `SCREW_PILOT` holes, with ≥ 5 mm boss depth.
  Parts that get disassembled often (electronics bay lid) get heat-set inserts instead,
  if Jody approves.
- **Ladder frame:** print the frame rails flat on their sides for layer strength along
  the length. If the frame exceeds the bed, split with an overlapping lap joint + 2 screws.
- **Axles:** printed axles OK for v1; offer an upgrade path to 3 mm steel rod + small
  bearings (e.g., 3×7×3 mm 683ZZ). Mark as optional common parts.
- **Steering:** Ackermann linkage. Steering arms angled so their extensions meet near the
  rear-axle (tandem center) line. Servo horn → drag link → steering arm. Keep the servo
  clutch as the overload protection; don't add hard stops that fight the servo past its
  software limits.
- **Body attach:** 4×2 mm magnets in pockets (`MAGNET_D`, `MAGNET_DEPTH`), press-fit or
  CA-glued, paired frame-side and body-side. Check polarity before gluing.
- **Wire routing:** printed channels and clips; every SH1.0 connector must be reachable
  and unpluggable without removing other parts.
- **Battery:** cradle with a strap or latch; XH plug must reach the power switch module;
  switch actuator accessible from outside (e.g., under the sleeper side panel or in a
  "fuel tank" or "battery box" detail).
- **Clearances:** steer the front wheels to full lock in the assembly and run an
  interference check; tire must not touch the frame or fenders.
- **Center of gravity:** battery low and roughly over the tandem for traction.
- **Scale detail and hiding (Jody, 2026-12-02):** every visible part should look like a real
  truck part once its interfaces are fixed: rivet/bolt rows on rails and crossmembers, panel
  lines, steps, fuel tanks, battery box, air tanks, mud flaps, light housings. Hardware that
  isn't on a real truck stays out of sight: receiver in the sleeper, battery between the rails
  behind the fuel tanks / battery box, switch reached through a tank or box detail, wires
  inside the rails and body. Use the cab, sleeper, hood and fuel tanks as hiding places.
  Keep detail printable (≥0.8 mm features, no unsupported overhangs) and generic (no brands).

---

## 9. Build phases (do them in order)

### Phase 0: Source dimensions & calibrate
- Official files are in `reference/` and `docs/dimensions.md` is filled (done 2026-12-01).
  Insert the STEP models into SolidCraft as reference bodies (`file.insert_step`).
- Resolve the remaining `VERIFY` rows in `docs/dimensions.md` (start with the gearbox mount,
  taken from the official Truck assembly), then spot-check the critical fits with calipers.
- Print a fit coupon: screw pilot holes (2.0/2.1/2.2/2.3), magnet pockets (4.0/4.1/4.2/4.3),
  slide fits, servo pocket slice, gearbox mount slice, tire-hub bore. Generate with
  SolidCraft (`scripts/gen_fit_coupon.py`).
- Lock `FIT_*`, `SCREW_PILOT`, `MAGNET_D` in params. Commit.

### Phase 1: Chassis + rear tandem
- Drivetrain layout at 1:14 (JGB37-520 motor, printed diffs on 6700ZZ bearings, both rear axles driven);
  ladder frame rails (split for the bed) + crossmembers; printed TPU tires and rims; battery box.
- Bench test: battery → switch → receiver → motors, drive the wheels from the remote.

### Phase 2: Front axle + steering
- Front beam, knuckles with kingpins (printed pins or M2.5 screws as pivots), tie rod,
  drag link, servo mount. Calibrate center and endpoints in the CyberBrick app.

### Phase 3: Electronics bay
- Core+receiver mount, battery cradle, power switch access, LED hub mounts, wire channels.
- Roll test on the floor: straight tracking, turning radius, no binding.

### Phase 4: Body
- Hood (with grille as generic slots, headlight pockets for WS2812 beads), cab, sleeper,
  fuel tanks, steps, exhaust stacks, mirrors (break-away via magnet). Split for bed size
  and for multi-color without AMS waste. Magnet-mounted.

### Phase 5: Fifth wheel
- Tilting plate with a jaw that captures a `KINGPIN_D` kingpin; spring-loaded latch (kit
  springs), manual release lever first; servo release as a stretch.

### Phase 6: Lights & code
- LED configuration in the app; optional MicroPython in `firmware/` for brake lights on
  deceleration, turn signals tied to steering angle, hazard flash on button.

### Phase 7: Trailer (optional)
- Box or flatbed trailer sized to print in sections (a 28 ft pup trailer is ~610 mm long at 1:14). Kingpin, landing gear (manual or push rod), tandem trailer axles
  (free-rolling). Optional second core + receiver for lights / powered landing gear,
  bound as a second vehicle.

---

## 10. Repo layout

```
cyberbrick-semi/
├── CLAUDE.md
├── docs/
│   ├── BOM.md              # every part, qty, source (kit / Maker's Supply / common)
│   ├── dimensions.md       # measured hardware dims (section 5)
│   ├── decisions.md        # dated design decisions
│   ├── wiki/               # Home, Printing (per-part print cards), Parts, Drivetrain,
│   │                       # Electronics, Assembly, Open-Items, Workflow
│   └── wiring.md           # port map (section 4) + photos
├── params/
│   └── semi_globals.json   # master parameters (read directly by scripts/gen_*.py)
├── cad/
│   └── solidcraft/         # generated batch JSON, SEMI_LAYOUT.sc, SEMI_TRACTOR.sc, parts/*.sc
├── reference/              # official Bambu files (gitignored); see reference/README.md
│   ├── modules/            # per-part STEP + STL (core, receiver, gearbox, servo, tire…)
│   ├── official-designs/   # CB_Truck/Forklift/SoccerBot/remote assemblies
│   ├── specs/              # PDFs: module specs, 030 motor, 9g servos
│   └── timelapse/
├── scripts/
│   ├── step_measure.py     # STEP bbox + hole/shaft finder (OCP / cadquery-ocp)
│   ├── scparams.py         # JSON params → SolidCraft parameters.add steps
│   └── gen_*.py            # one generator per part → cad/solidcraft/<part>.json
├── firmware/               # rc_config.json, custom MicroPython, backup/
└── export/{step,print}/
```

---

## 11. BOM starter (`docs/BOM.md`)

| Item | Qty (tractor) | Source |
|---|---|---|
| Multi-Function Core Board | 1 (+1 remote, +1 trailer opt.) | CyberBrick |
| Receiver Shield | 1 (+1 trailer opt.) | CyberBrick |
| Transmitter Shield + inputs | 1 | CyberBrick |
| JGB37-520 12 V/200 rpm gear motor | 1 | approved exception (AliExpress) |
| 9g 180° servo | 1 (+1 fifth-wheel release) | CyberBrick |
| WS2812 LED + LED hub | 4–6 LEDs, 2 hubs | CyberBrick |
| 3S 18650 11.1 V pack + charger | 1 | approved exception |
| Power switch module | 1 | CyberBrick |
| Printed TPU tires + printed rims (Ø75) | 10 (2 front + 8 rear duals) | printed |
| 6700ZZ bearings 10×15×4 | ~20 | Bambu (b-ea032) |
| M2.5×6 BHCS | ~60 | Kit / any supplier |
| M2.5 BHCS other lengths (8, 10, 12) | as needed | common |
| 4×2 mm magnets | 12–16 | Kit |
| Optional: 3 mm steel rod, 683ZZ bearings, M2.5 heat-set inserts | as needed | common |

Note on wheel count: a real 6x4 has 10 wheels (dual rear). Decide early: duals (8 rear
tires, wider rear track, more parts) or singles (simpler). Log it in `decisions.md`.

---

## 12. Definition of done (v1 tractor)

- Drives forward/reverse smoothly on a hard floor, no gear skipping
- Steers lock to lock with no binding; tires clear everything at full lock and bump
- Body removes/installs by hand in < 10 s; battery swap without tools
- Lights work per the rocker switch
- All parts exported (STEP + 3MF), BOM complete, print settings documented, pushed to GitHub
