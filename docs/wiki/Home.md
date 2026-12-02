# CyberBrick RC Semi: Wiki

The practical reference for building the truck: what to print and how, what to buy, how it
goes together, and what still needs measuring. It is updated in the same commit as every part change.

**Status (2026-12-02):** 1:14 scale. Driveline layout done; diff, axle housing (power divider
built in), spur gears, bearing sleeves, jaw couplers, motor mount, axle hangers, frame rails and crossmembers, rims, rear hubs, TPU tires, front axle, steering, battery box, fifth wheel, electronics tray, classic cab/sleeper, hood and fenders designed and fit-checked.
Next: bumper, fuel tanks (behind the step box), exhaust stacks, mirrors, then the lights (cab markers, tail lights, LED hubs). Waiting on motor measurements (see [Open items](Open-Items.md)).

## Pages

| Page | Use it for |
|---|---|
| [Printing](Printing.md) | **Print guide**: printer setup, filament, and one card per part (settings, orientation, quantity, file) |
| [Parts](Parts.md) | Every designed part: what it does, its files, its status |
| [Drivetrain](Drivetrain.md) | How the power gets from the motor to the wheels; gear specs and ratios |
| [Electronics](Electronics.md) | Receiver port map, power, current limits, board safety rules |
| [Assembly](Assembly.md) | Build order and assembly steps (filled in as parts are finished) |
| [Open items](Open-Items.md) | **What Jody has to measure, buy or decide** before parts can be printed |
| [Workflow](Workflow.md) | Regenerating a part after a parameter change, CAD and git routine |

## Source-of-truth files (the wiki links to them, doesn't copy them)

| File | Holds |
|---|---|
| [`docs/BOM.md`](../BOM.md) | Shopping list: every part, quantity, kit vs. buy |
| [`docs/dimensions.md`](../dimensions.md) | Hardware dimensions with their trust level (OFFICIAL / MEASURED / VERIFY) |
| [`docs/decisions.md`](../decisions.md) | Dated log of every design decision and why |
| [`params/semi_globals.json`](../../params/semi_globals.json) | Every design parameter (sizes, fits, gear teeth) |

## Truck at a glance

- 1:14 conventional (long-nose) 6x4 tractor, ≈557 × 185 × 285 mm, dual rear wheels.
- Bambu CyberBrick core board + receiver shield + transmitter remote.
- One JGB37-520 12 V motor drives both rear axles (propshaft, power dividers, printed bevel diffs).
- 3S 18650 11.1 V pack in a side battery box; 9g servo steering; WS2812 lights.
- Printer: Bambu X1C (256 × 256 × 256 bed), 0.4 mm nozzle.
- Coordinates in all CAD: mm, X forward, Y left, Z up, origin on the ground at the front axle.
