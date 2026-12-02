# Parts

Every designed part. "Generator" is the script that builds it from `params/semi_globals.json`.
Print details are on [Printing](Printing.md).

| Part | Phase | Generator | CAD | Print file | Status |
|---|---|---|---|---|---|
| Fit coupon | 0 | `scripts/gen_fit_coupon.py` | built from `cad/solidcraft/fit_coupon.json` | `export/print/fit_coupon.3mf` | Ready, print first |
| Layout (axles, rails, envelopes, placeholders) | 1 | `scripts/gen_layout.py` | `cad/solidcraft/SEMI_LAYOUT.sc` | not printed | Reference for every part |
| Diff bevel gears (ring, pinion, side, spider) | 1 | `scripts/gen_diff_gears.py` | `cad/solidcraft/parts/diff_gears.sc` | `export/print/diff_gears.3mf` | Designed, mesh-checked; bores VERIFY |
| Diff carrier | 1 | — | — | — | Next |
| Axle + power-divider housings | 1 | — | — | — | Planned |
| Frame rails + crossmembers | 1 | — | — | — | Planned (1:30 version in git tag `scale-1to30`) |
| TPU tires + rims | 1 | — | — | — | Planned |
| Battery box | 1 | — | — | — | Planned |
| Front axle + steering | 2 | — | — | — | Planned |
| Electronics mounts | 3 | — | — | — | Planned |
| Hood, cab, sleeper, tanks, steps | 4 | — | — | — | Planned |
| Fifth wheel | 5 | — | — | — | Planned |
| Trailer | 7 | — | — | — | Optional |
