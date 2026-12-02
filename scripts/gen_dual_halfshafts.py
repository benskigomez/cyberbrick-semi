"""Dual-tire half-shafts -> cad/solidcraft/dual_halfshafts.json  (run: python -I scripts/gen_dual_halfshafts.py)

Single rear tires use the OFFICIAL Truck half-shafts (01-0009, 01-B0002) and rear rims unchanged
(TRACK_REAR = the official track). Duals sit at TRACK_REAR_DUAL, so each half-shaft is the
official one with D = (TRACK_REAR - TRACK_REAR_DUAL)/2 taken out of its outer hex:
  split at 22 mm from the diff center (plain hex + steel-shaft bore, no other features),
  cut a D-wide slice off the outer piece, slide it back in by D, join, and re-cut the Ø2.4
  steel-shaft bore to its original depth (the kit steel shaft does not move).
The diff end, journal, wheel hex, retention slot and wheel-screw hole stay exactly Bambu's.

Input: reference/derived/official_halfshaft_*.step, exported from the official
CB_Truck_Assembly.stp (see reference/README.md). Bambu geometry: the batch JSON is ours and
committed, but the built .sc and exports stay out of git (cad/solidcraft/derived/, export/).
Official frame: X lateral (diff center x = -17), shaft axis at y -60.57, z 4.0.
Output bodies lie flat on the hex flat they had in the assembly (z = 0), side by side.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

ROOT = scparams.ROOT
REF = ROOT / "reference" / "derived"
AXIS_Y, AXIS_Z = -60.57012049331, 4.0
C = -17.0             # official diff center x
S_SPLIT = 22.0        # split, measured from the diff center along the shaft
HEX_AF = 5.0          # official hex across flats
BORE_D = 2.4          # official steel-shaft bore
RECUT_D = 2.42        # re-cut 0.01/side bigger and starting 0.2 inside the old bore: the kernel refuses exactly coincident cylinders
RECUT_LEAD = 0.2
SHAFTS = {            # official body, outward direction (+1 = +x), bore end s, outer end s, vol, hex flat z
    "L": ("official_halfshaft_01-0009", -1, 24.01, 32.51464851379, 439.22463865263717),
    "R": ("01-B0002", +1, 27.79, 32.48535148621, 355.54332228948766),
}
FILES = {"L": "official_halfshaft_01-0009.step", "R": "official_halfshaft_01-B0002.step"}

cmds = scparams.steps(["TRACK_REAR", "TRACK_REAR_DUAL"], {"D": "(TRACK_REAR - TRACK_REAR_DUAL)/2"})
P = {k: p["value"] for k, p in scparams.load().items()}
D = (P["TRACK_REAR"] - P["TRACK_REAR_DUAL"]) / 2
assert 0 < D < 3, "the cut window only holds up to ~3 mm (then it reaches the retention slot)"

hex_area = 3 * math.sqrt(3) / 2 * (HEX_AF / math.sqrt(3)) ** 2
bore_a = math.pi * (BORE_D / 2) ** 2
expect, place_y = 0.0, 0.0
bb_max = [0.0, 0.0, 0.0]
for t, (body, sgn, s_bore, s_end, v0) in SHAFTS.items():
    name = f"HS_{t}"
    xs = C + sgn * S_SPLIT                       # split plane x
    cmds += [
        {"command": "file.insert_step", "params": {"path": str(REF / FILES[t]), "flatten": True,
                                                   "link": False, "name": f"Official_{t}"}},
        {"command": "body.rename", "params": {"body": body, "name": name}},
        # the body keeps the inner side (the -normal side is the new body): normal points inward
        {"command": "solid.split_body", "params": {
            "body": name, "plane": {"origin": [xs, 0, 0], "normal": [-sgn, 0, 0]},
            "body_names": [f"{name}_out"], "name": f"Split_{t}"}},
        {"command": "solid.box", "params": {
            "corner": [xs if sgn > 0 else f"{xs} mm - D", AXIS_Y - 4, AXIS_Z - 4],
            "length": "D", "width": 8, "height": 8, "operation": "cut",
            "targets": [f"{name}_out"], "name": f"Slice_{t}"}},
        {"command": "solid.move", "params": {
            "bodies": [f"{name}_out"], "translate": [f"{-sgn}*D", 0, 0], "name": f"Shorten_{t}"}},
        {"command": "solid.combine", "params": {
            "target": name, "tools": [f"{name}_out"], "operation": "join", "name": f"Join_{t}"}},
        {"command": "solid.cylinder", "params": {
            "diameter": RECUT_D, "height": f"D + {RECUT_LEAD} mm",
            "base": [f"{C + s_bore} mm - D - {RECUT_LEAD} mm" if sgn > 0 else C - s_bore,
                     AXIS_Y, AXIS_Z], "axis": [1, 0, 0],
            "operation": "cut", "targets": [name], "name": f"SteelShaftBore_{t}"}},
    ]
    # lay it out for printing: inner end at x = 0, hex flat on z = 0, rows 10 mm apart
    s_in = {"L": 5.51464851379, "R": 9.28535148621}[t]
    if sgn > 0:
        dx = f"{-(C + s_in)} mm"
    else:
        dx = f"{-(C - s_end)} mm - D"
    cmds.append({"command": "solid.move", "params": {
        "bodies": [name], "translate": [dx, -(AXIS_Y - HEX_AF / math.sqrt(3)) + place_y,
                                        -(AXIS_Z - HEX_AF / 2)], "name": f"Layout_{t}"}})
    # expected volume: minus the slice (hex minus bore), minus the re-cut bore
    v = v0 - (hex_area - bore_a) * D
    rr = RECUT_D / 2
    v -= math.pi * (rr ** 2 - 1.2 ** 2) * RECUT_LEAD      # widened lead-in inside the old bore
    if t == "L":
        v -= math.pi * rr ** 2 * D                        # solid that slid into the bore zone
    else:                                                 # 1 mm web, then the Ø2.3 screw hole
        v -= math.pi * rr ** 2 * 1.0 + math.pi * (rr ** 2 - 1.15 ** 2) * (D - 1.0)
    expect += v
    length = s_end - s_in - D
    bb_max = [max(bb_max[0], length), place_y + 2 * HEX_AF / math.sqrt(3), HEX_AF]
    print(f"HS_{t}: volume {v:.3f}, length {length:.3f} (official {s_end - s_in:.3f}), "
          f"outer end {s_end - D:.3f} from the diff center")
    place_y += 10

scparams.write("dual_halfshafts", cmds)
print(f"expect: 2 bodies, volume {expect:.3f}, bbox [0,0,0]-[{bb_max[0]:.3f},{bb_max[1]:.3f},{bb_max[2]:.3f}]")
print(f"D = {D:.3f}; outer end {P['TRACK_REAR_DUAL']/2 - 1.85:.3f} expected for the dual inner tire")
