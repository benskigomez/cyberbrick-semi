"""Frame rails -> cad/solidcraft/frame_rails.json  (run: python -I scripts/gen_frame_rails.py)

Each rail is 2 printed pieces (256 mm bed), both rails split at X_R1 + HSG_SPLIT_V, inside the
axle-1 drive housing's doubler plates, which bolt to both pieces and are the splice. The drive
housings are symmetric left/right, so the left and right rails are identical: print the
2-piece set twice per truck.
Axle 2 is an unpowered tag axle (gen_tag_housing.py); its housing bolts sit at X_R2 + v for each
v in TAG_RAIL_BOLT_V. Crossmembers (gen_crossmembers.py) take 2 bolts per side at
+/- CM_BOLT_DX from their centers; the battery cradle (gen_battery_cradle.py) 2 per side.

Modeled in PRINT orientation (flat on the side, per CLAUDE.md §8):
  print X = along the rail, rearward from the piece's front end; print Y = rail height;
  print Z = rail thickness. Holes are SCREW_CLEAR through the web at mid-height for
  M2.5x8 BHCS into the mating part's pilot holes. Vehicle frame: X forward, front axle x = 0.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

NAMES = ["FRAME_RAIL_H", "FRAME_RAIL_T", "SCREW_CLEAR", "FRONT_OVERHANG", "WHEELBASE",
         "TANDEM_SPACING", "FRAME_REAR_OVERHANG", "DRV_GB_FAR", "BATT_L", "BATT_HOLE_IN",
         "FAXLE_HOLE", "HSG_GB_GAP", "HSG_MCM_T", "HSG_SPLIT_V", "CM_L", "CM_BOLT_DX",
         "CM_FIFTH_DX", "FIFTH_WHEEL_OFFSET", "CRADLE_HSG_GAP", "CRADLE_T", "BATT_CLR"]
LOCAL = {
    "X_R1": "-(WHEELBASE - TANDEM_SPACING/2)",
    "X_R2": "-(WHEELBASE + TANDEM_SPACING/2)",
    "RAIL_FRONT": "FRONT_OVERHANG - 3 mm",
    "RAIL_REAR": "-(WHEELBASE + TANDEM_SPACING/2 + FRAME_REAR_OVERHANG)",
    "SPLIT": "X_R1 + HSG_SPLIT_V",
    "X_BATT_R": "X_R1 + DRV_GB_FAR + HSG_GB_GAP + HSG_MCM_T + CRADLE_HSG_GAP + CRADLE_T + BATT_CLR",  # battery rear end
    "X_CMF": "RAIL_FRONT - CM_L/2",                                   # front crossmember center
    "X_CM5": "-(WHEELBASE - FIFTH_WHEEL_OFFSET) + CM_FIFTH_DX",       # fifth-wheel crossmember center
    "X_CMR": "RAIL_REAR + CM_L/2",                                    # rear crossmember center
    "PIECE_GAP": "5 mm",
}
cmds = scparams.steps(NAMES, LOCAL)
BOLT_V = scparams.load()["HSG_RAIL_BOLT_V"]["value"]
TAG_V = scparams.load()["TAG_RAIL_BOLT_V"]["value"]

holes = {
    "FaxleF": "FAXLE_HOLE",
    "FaxleR": "-FAXLE_HOLE",
    "BattF": "X_BATT_R + BATT_L - BATT_HOLE_IN",
    "BattR": "X_BATT_R + BATT_HOLE_IN",
}
for cm in ("CMF", "CM5", "CMR"):
    holes[f"{cm}a"] = f"X_{cm} + CM_BOLT_DX"
    holes[f"{cm}b"] = f"X_{cm} - CM_BOLT_DX"
for k, v in enumerate(BOLT_V):
    holes[f"R1_{k}"] = f"X_R1 + {v} mm"
for k, v in enumerate(TAG_V):
    holes[f"R2_{k}"] = f"X_R2 + ({v} mm)"

pieces = [("Rail_F", "RAIL_FRONT", "SPLIT", holes), ("Rail_R", "SPLIT", "RAIL_REAR", holes)]

# numeric evaluation (for sorting holes into pieces and for the expected numbers)
P = {k: p["value"] for k, p in scparams.load().items()}
env = {k: v for k, v in P.items() if not isinstance(v, list)}
env.update(X_R1=-(P["WHEELBASE"] - P["TANDEM_SPACING"] / 2),
           X_R2=-(P["WHEELBASE"] + P["TANDEM_SPACING"] / 2),
           RAIL_FRONT=P["FRONT_OVERHANG"] - 3,
           RAIL_REAR=-(P["WHEELBASE"] + P["TANDEM_SPACING"] / 2 + P["FRAME_REAR_OVERHANG"]))
env.update(SPLIT=env["X_R1"] + P["HSG_SPLIT_V"],
           X_BATT_R=env["X_R1"] + P["DRV_GB_FAR"] + P["HSG_GB_GAP"] + P["HSG_MCM_T"]
           + P["CRADLE_HSG_GAP"] + P["CRADLE_T"] + P["BATT_CLR"],
           X_CMF=env["RAIL_FRONT"] - P["CM_L"] / 2,
           X_CM5=-(P["WHEELBASE"] - P["FIFTH_WHEEL_OFFSET"]) + P["CM_FIFTH_DX"],
           X_CMR=env["RAIL_REAR"] + P["CM_L"] / 2)
ev = lambda e: eval(e.replace(" mm", ""), {}, env)
r = P["SCREW_CLEAR"] / 2
total, n_holes, longest = 0.0, 0, 0.0
for i, (name, x0, x1, holes) in enumerate(pieces):
    y0 = f"{i}*(FRAME_RAIL_H + PIECE_GAP)"
    cmds.append({"command": "solid.box", "params": {
        "length": f"{x0} - {x1}", "width": "FRAME_RAIL_H", "height": "FRAME_RAIL_T",
        "corner": [0, y0, 0], "operation": "new", "name": name, "body_name": name}})
    a, b = ev(x0), ev(x1)
    length = a - b
    longest = max(longest, length)
    total += length * P["FRAME_RAIL_H"] * P["FRAME_RAIL_T"]
    print(f"{name}: vehicle x {a:.3f} .. {b:.3f}  length {length:.3f}")
    for hn, he in holes.items():
        x = ev(he)
        if not (b < x < a):
            continue
        margin = min(a - x, x - b) - r
        print(f"    {hn:9s} x = {x:9.3f}  end margin {margin:6.2f}")
        assert margin >= 2, (name, hn)
        cmds.append({"command": "solid.cylinder", "params": {
            "diameter": "SCREW_CLEAR", "height": "FRAME_RAIL_T",
            "base": [f"{x0} - ({he})", f"{y0} + FRAME_RAIL_H/2", 0],
            "operation": "cut", "name": f"H_{name}_{hn}", "targets": [name]}})
        total -= math.pi * r * r * P["FRAME_RAIL_T"]
        n_holes += 1

scparams.write("frame_rails", cmds)
assert longest <= 256 - 10, "piece too long for the 256 mm bed"
ymax = (P["FRAME_RAIL_H"] + 5) + P["FRAME_RAIL_H"]
print(f"expect: 2 bodies, {n_holes} holes, volume {total:.3f}, "
      f"bbox [0,0,0]-[{longest:.3f},{ymax},{P['FRAME_RAIL_T']}]")
