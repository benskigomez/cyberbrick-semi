# CyberBrick hardware dimensions

Status key: **OFFICIAL** = from a Bambu spec PDF or measured from Bambu's own STEP model
(`reference/`); **MEASURED** = Jody with calipers; **VERIFY** = not confirmed, don't print against it.
STEP measurements were made with `scripts/step_measure.py` (bounding boxes + cylindrical features).
All values in mm. Re-check anything critical with calipers on the real part before final prints.

Last updated: 2026-12-01 (extracted from official Bambu files Jody supplied)

---

## Electronics

### Multi-Function Core Board (XA003): OFFICIAL
| Item | Value |
|---|---|
| Envelope (incl. components) | 23.2 × 27.9 × 11.5 |
| Mounts to the shield via | 4 × Ø2.0 holes, pattern 13.0/16.0 × 19.0 (x = ±6.5 at one end, ±8.0 at the other, y = ±9.5) |
| USB-C | 5 V input; used for programming. **Must stay reachable** (cutout in the body/chassis) |
| Other features | RGB status LED, reset button, user button. Leave a light path/access if useful |
| Weight | 6 g |

### Receiver Shield (XA004) with Core installed: OFFICIAL
| Item | Value |
|---|---|
| Board footprint | **29.0 × 30.0** |
| Stack height (shield + core + connectors) | 22.6 |
| Mounting holes | **4 × Ø2.7 (M2.5 clearance), rectangular pattern 23.0 × 24.0** (±11.5, ±12.0 from board center); the 23.0 spacing runs along the 29.0 side (receiver STEP, 2026-12-02) |
| Stack layout (STEP + official Truck) | Connectors on one face, up to 10.8 tall: XH power in the middle, SH motor/LED ports at the two 29-side edges. Core board on the other face, reaching 10.65 below the shield board, between the corner holes. The official Truck mounts it core down on 4 posts at the corner holes |
| Power in | XH2.54 2-pin, DC 7.4–12.6 V |
| Current | standby 60 mA, typical 200–300 mA, **max 3 A total** |
| Motor ports (2) | SH1.0 2P, output = battery voltage, **max 1 A each** |
| Servo ports (4) | PWM, **5 V** VCC |
| LED ports (2) | SH1.0 3P, WS2812 |
| Current sharing | Each side's PWM + LED ports share max 2 A; total PWM + LED max 3 A |
| Weight | 6 g (shield) |

### Transmitter Shield (XA005): OFFICIAL
6 ADC + 4 digital inputs, 4.5–12.6 V, 65 mA, 5.5 g. (Only needed if you design a custom remote.)

### Power Switch Module (XA007): OFFICIAL
| Item | Value |
|---|---|
| Envelope incl. connectors | 20.5 × 32.0 × 19.8 |
| Mounting | From the STEP (2026-12-02). Board 32 × 20.5 × 1.6. One Ø2.7 hole (M2.5) at mid-length, 3.0 in from the long edge that has the tab. Two Ø2.0 holes 5.0 in from that edge, ±4.0 along the length |
| Slide switch | Body 12.7 × 6.7, top 11.4 above the board face. Knob 3.9 square, 2.16 tall, slides along the board's 20.5 width; its center is 15.0 from the tab edge at one end of travel (travel ≈ 2, VERIFY). Solder pins 4.6 below the board |
| Connectors | Two side-entry XH2.54 2P, one at each 32 mm end (plugs go in along the board's length), 6.0 tall on the switch side |
| Rating | max 12.7 V, XH2.54 2P in/out, 4.1 g |

### WS2812 LED Hub (XA006): OFFICIAL
| Item | Value |
|---|---|
| Board | 6.0 × 28.0, height incl. connectors 6.8 |
| Mounting | 1 × Ø2.7 hole (M2.5), 3.0 from one end |
| In / out | SH1.0 3P 5 V in, 4 × IDC 0.8 mm 4P out |

### WS2812 RGBW LED (KB003): OFFICIAL
| Item | Value |
|---|---|
| Bead board | **6.0 × 6.0 × 2.9** |
| Supply | 3.5–5.3 V, IDC 0.8 mm 4P lead |
| Lead length | VERIFY (short. Community designs note the stock leads are too short to reach rear lights from a front-mounted hub, so put a hub near each light group) |

### Battery, 14500 2S 7.4 V 800 mAh (PC003): OFFICIAL
| Item | Value |
|---|---|
| Pack body | **51.2 × 28.4 × 16.3** (two 14500 cells side by side) |
| Lead + XH2.54 plug | ≈107 long from the body; plug ≈5.9 × 4.9 |
| Weight | 50 g |
| Protection | short circuit, overcurrent ~20 A |
| Cradle design | Pocket 51.2 × 28.4 × 16.3 + `FIT_LOOSE` each side, strap/latch over the top, lead exit at one end |

---

## Motion

### 030 Micro DC Motor (LA024 motor only): OFFICIAL
| Item | Value |
|---|---|
| Body | Ø15.5 with 12.0 across flats, length 16.6 |
| Shaft | Ø1.5 |
| End-cap mounting | 2 × M2 × 0.4 on Ø9.6 PCD (not needed if using the gearbox) |
| Rated / operating voltage | 8.0 V / 5.0–9.0 V |
| No-load | 10,500 rpm, 45 mA |
| Rated load | 6,900 rpm, 150 mA (5 g·cm) |
| Start current | 350 mA max (stall must not persist. Never lock the shaft under power) |
| Lead | ≈105 to SH1.0 plug |
| Weight | ≈22 g |

### 1:48 Gearbox with 030 motor (LA024 "Reducer"): OFFICIAL envelope, mount VERIFY
| Item | Value |
|---|---|
| Housing envelope | **22.0 wide × 18.0 thick × ≈54 tall** (motor housed in the lower end, leads exit the bottom) |
| Output shaft | **Ø5.3 double-D, 3.64 across flats**, with a Ø2.0 center bore (retaining screw); one side only |
| Output shaft protrusion | 8.1 beyond the housing face (incl. a Ø5.7 × 1.8 collar at the face) |
| Output axis location | centered in width, 11.0 below the top (non-motor) end of the housing |
| Housing features | 2 × Ø4.0 cross holes, 6.0 apart, through the width near the motor end; 2 × screw bosses Ø4.5 at ±5.8 |
| **Mount interface** | **VERIFY (partly extracted 2026-12-01, see below)** |

**Gearbox housing features, from the official Truck STEP** (housing frame: origin at the
non-motor end, "width" = the 22 dimension, "thickness" = 18, A face = side opposite the output):
- Output shaft exits the B face; axis 11.0 from the non-motor end, centered in width.
- 2 × Ø4.0 holes through the width, 3.0 from the A face, at 40.15 and 46.15 from the non-motor end (6.0 apart).
- 2 × Ø6.0 × 1.0 features on the A face, mid-width, at 38.15 and 48.15 from the non-motor end.
- Transverse Ø4 rounded features on both width faces (top/bottom, symmetric): one on the face at 29.83, one 2.0 in from the face at 26.17 from the non-motor end, spanning 15.85 of the thickness from the A face.
- The 2 × M2.5 screws at 33.0 from the non-motor end (±5.8 about center) hold the housing halves together. They are not a chassis mount.

**How the official Truck holds it (interpretation, VERIFY visually):** no screws. The gearbox lies flat
on the 3 mm floor of part `01-00` (floor top = housing face), and the floor carries matching transverse
Ø4 rib geometry offset about 0.3 mm, which keys it fore and aft. Side walls and the deck above
(`01-020002`) box it in. Check this visually in SolidCraft (insert the Truck STEP, hide the deck, view the gearbox area) through the housing at 26–30 mm
from its non-motor end before copying it.
| Wheel speed (calc) | 6,900 rpm ÷ 48 ≈ 144 rpm at 8 V rated load → ≈133 rpm at 7.4 V → ≈0.23 m/s with Ø33.7 tires (≈25 km/h scale speed at 1:30) |

Hub design: a printed hub with a 3.7 × 5.4 double-D bore (tune with coupon), retained with a
screw into the Ø2.0 center bore (likely M2/M2.3 self-tapper, VERIFY length).

### 9 g Servo 180° (PG001) and 360° (PG002): OFFICIAL
| Item | Value |
|---|---|
| Case | **23.0 × 12.0** (STEP: 22.7 × 11.8) |
| Mounting tabs | overall **32.5**, holes **Ø2.2 at 27.8 centers**, tab thickness 2.3 |
| Height | case bottom → tab underside 16.3; case bottom → top of gear tower 27.3; incl. spline ≈30.8 |
| Output spline | **40T, Ø4.85** (Ø4.7–4.8 in STEP); center 8.56 from the nearer tab hole center, i.e. offset toward one end |
| Horn screw | Ø2.3 × 4.5 self-tapping (supplied) |
| 180° servo | 4.8–6 V; stall torque ≥1.0 kgf·cm @4.8 V / ≥1.2 @6 V; 0.12 s/60° @6 V; 500–2500 µs, 1500 µs neutral; travel 180°±10°; clutch slips at ≥0.9 kgf·cm; cuts out after 5 s continuous stall |
| 360° servo | 80 ± 15 rpm no load, stall 550 mA, no stall protection; 12.4 g |
| Cable | 245 mm, JR 3-pin: brown GND, red V+, orange signal |
| Weight | 180°: 9 g |

### Rubber tire Ø33.7 × 13.85 (LA027): OFFICIAL
| Item | Value |
|---|---|
| OD × width | 33.6 × 13.7 (STEP) / 33.7 × 13.85 (nominal) |
| **Rim seat (tire ID)** | **Ø30.5**, 10.2 wide |
| Bead lips | one side Ø26.8 × 2.5 wide; other side Ø30.0 × 1.0 wide |
| Rim design | Printed rim: seat Ø30.5 (+0/−0.2 for stretch), flanges to match the lips. Copy the hub from the official Truck assembly as the starting point |

### Plastic differential gear kit (LA026): OFFICIAL envelope, interface VERIFY
| Item | Value |
|---|---|
| Envelope (assembled incl. half-shafts) | Ø22.4 × 65.0 |
| Axle bore | Ø2.4 through |
| Output/half-shaft interface | VERIFY in SolidCraft |

### Compression springs: OFFICIAL
0.5 × 5 × 20 (BB007) and 0.6 × 8 × 20 (BB016): wire × OD × free length.

---

### JGB37-520 12 V gear motor (approved exception): all VERIFY
Seller-typical values, not measured. Nothing that depends on them gets printed until Jody measures the motor.

| Item | Value | Param | Status |
|---|---|---|---|
| Gearbox diameter | 37 | `MOTOR_GB_D` | VERIFY |
| Overall length (gearbox face to motor end) | 75 | `MOTOR_L` | VERIFY |
| Output shaft Ø / across the flat / length | 6 / 5.5 / 15 | `MOTOR_SHAFT_D` / `_FLAT` / `_L` | VERIFY |
| Shaft offset from the gearbox center | 7 | `MOTOR_SHAFT_OFFSET` | VERIFY |
| Face screw holes | 6 × M3 on PCD 31 | `MOTOR_HOLES`, `MOTOR_HOLE_PCD` | VERIFY |
| Center boss around the shaft | Ø12 | `MOTOR_BOSS_D` | VERIFY |

## Hardware

| Part | Value | Status |
|---|---|---|
| M2.5 × 6 BHCS (AA050) | head ≈Ø5.1 × 1.8, overall 7.8 | OFFICIAL (model) |
| Clearance hole used on Bambu boards | Ø2.7 | OFFICIAL |
| 4 × 2 magnet (CA001) | nominal Ø4 × 2 (model Ø4.33 × 2.0) | OFFICIAL, pocket fit by coupon |

---

## Reference: official CyberBrick Truck (from `CB_Truck_Assembly.stp`)
Useful as a sanity check for proportions and proven geometry:

| Item | Value |
|---|---|
| Overall | 213.5 L × 109.2 W × 100.9 H |
| Wheelbase | ≈91 |
| Track (tire center to center) | ≈68.7 front and rear |
| Wheel center height | 4.0 above model origin, so ground is ≈16.8 below wheel center |

Our tractor's track (70–72) is in line with the official truck's ≈68.7, which suggests the
gearbox + hub stack fits that width.

---

## Still VERIFY (do these in SolidCraft against the STEP files, then caliper-check)
1. Gearbox mounting interface (copy from the official Truck)
2. ~~Power switch module hole positions~~ (done 2026-12-02 from the STEP)
3. Differential half-shaft interface
4. Gearbox output retaining screw size/length
5. WS2812 LED lead length
6. Servo horn geometry for the steering linkage (horn STEPs are in `reference/modules/9g Servo .../`)
7. Servo tab mounting screw size (coupon uses Ø1.6 pilots, which assumes M2 self-tappers)
