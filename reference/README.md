# reference/: official Bambu Lab CyberBrick files

Vendor files, not tracked in git (see .gitignore). Re-download into these same folders.
Source: Bambu Lab CyberBrick hardware CAD/spec release (Google Drive folder linked from the
Bambu forum + store "Solid Model" downloads). Supplied by Jody 2026-12-01.

| Folder | Contents | Source zip |
|---|---|---|
| modules/ | Per-part STEP + STL: core (XA003), receiver (XA004), transmitter (XA005), LED hub (XA006), power switch (XA007), button (XA008), joysticks (XA009/XA011), rocker (XA010), AAA case (XA012), 030 motor + 1:48 reducer (LA024), differential (LA026), tire (LA027), 9g servo + 3 horns (PG001/PG002), battery (PC003), WS2812 LED (KB003), magnet (CA001), M2.5x6 BHCS (AA050), springs (BB007/BB016) | CyberBrick_Module_CAD_Models.zip |
| official-designs/ | CB_Truck_Assembly.stp, CB_Forklift_Assembly.stp, CB_Soccer_Bot_Assembly.STEP, CB_AAA_Standard_Remote_Assembly.stp, CB_Lithium_Battery_Standard_Remote_Assembly.STEP | Official_Design_CAD_models.zip |
| specs/ | CyberBrick_Module_Specs.pdf (2025-03-19 preview), 030_Micro_DC_Motor_-LA024.pdf, 9g Servo 180deg - PG001.pdf, 9g Servo 360deg - PG002.pdf | CyberBrick_Part_Specifications.zip |
| timelapse/ | Time-lapse module STEP + case 3MF (not used in this project) | CyberBrick_Time-lapse_Module.zip |

Renamed on extraction: the tire folder/files (`Rubber Tire 33.7x13.85-LA027`) and the servo
PDFs, whose zip names had broken Unicode escapes.

## derived/ (made by Claude from the files above, also not tracked)

| File | Made from | How |
|---|---|---|
| official_halfshaft_01-0009.step, official_halfshaft_01-B0002.step | official-designs/CB_Truck_Assembly.stp | Insert the assembly in SolidCraft (headless), `file.export_step` with `bodies: ["01-0009"]` / `["01-B0002"]`. Coordinates kept (official frame). Input for `scripts/gen_dual_halfshafts.py` (2026-12-01) |

## goral/ (Jody's copies of GORAL 815 files, MakerWorld 2467631; not tracked)

Copied 2026-12-02 from Jody's network share. Licenses: Standard Digital File License (gearboxes) and MakerWorld Exclusive License (rims, accessories): personal printing only, no redistribution, so nothing derived from them is committed. Files: AllGearboxes.3mf, BOM xlsx, PARTS LIST docx, GORAL+815+V2.1.json (RC config), Small_Battery_holder, Big_Battery_Crate, Small_GasTank, GORAL-split-rim. Used for ideas only.
