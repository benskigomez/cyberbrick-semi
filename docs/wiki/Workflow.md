# Workflow

## Change a dimension and rebuild a part

1. Edit the value in `params/semi_globals.json` (e.g. `SCREW_PILOT` after the coupon).
2. Regenerate the batch: `python -I scripts/gen_<part>.py`. It prints the expected volume and body count.
3. Build it in SolidCraft: run `cad/solidcraft/<part>.json` with the MCP `batch` tool (with that expectation), or
   `solidcraft-cli run cad/solidcraft/<part>.json --out export/step/<part>.step`.
4. Save the design to `cad/solidcraft/parts/<part>.sc`. Export the 3MF to `export/print/` and the STEP to `export/step/`.
5. Update the part's card in [Printing](Printing.md) if anything changed. Commit.

## SolidCraft

- Live (watch the model build): start the app with `"C:\Program Files\SolidCraft\solidcraft.exe" --control 7878 <file.sc>`.
- Headless is used for quick checks and mesh/interference sweeps.
- Check every build: volume and bbox against the generator's numbers, plus an interference check against neighboring parts.

## Folders

| Folder | Holds | In git? |
|---|---|---|
| `params/` | master parameters | yes |
| `scripts/` | part generators | yes |
| `cad/solidcraft/` | generated batches, layout, `parts/*.sc` | yes (except `derived/`) |
| `cad/solidcraft/derived/` | checks built with Bambu geometry, mesh sweeps | no |
| `export/print`, `export/step` | print and STEP files, regenerated anytime | no |
| `reference/` | Bambu vendor files | no (license) |
| `docs/wiki/` | this wiki | yes |

## Git

Commit after each finished part or fit test, then push: `git push`. The old 1:30 design is in tag `scale-1to30`.
