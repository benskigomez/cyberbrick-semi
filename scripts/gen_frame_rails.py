"""Frame rails -> cad/solidcraft/frame_rails.json  (run: python -I scripts/gen_frame_rails.py)

Each rail is 2 printed pieces (256 mm bed). Left and right rails split at DIFFERENT points
because the axle-1 drive housing can only grab each rail where it has a wall:
  right rail: split at X_R1 + HSG_SPLIT_A_V (wall A, beside the gearbox)
  left rail:  split at X_R1 + HSG_SPLIT_B_V (wall B, beside the diff)
The axle-1 housing bolts to both pieces of each rail and is the splice.
Axle 2 uses the same housing turned 180 deg, so its wall A bolts to the LEFT rail and its
wall B to the RIGHT rail. 4 distinct pieces per truck: RailL_F, RailL_R, RailR_F, RailR_R.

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
         "FAXLE_HOLE", "CM_FRONT_IN", "HSG_GB_GAP", "HSG_MCM_T", "HSG_SPLIT_A_V",
         "HSG_SPLIT_B_V", "HSG_BOLT_OFF"]
LOCAL = {
    "X_R1": "-(WHEELBASE - TANDEM_SPACING/2)",
    "X_R2": "-(WHEELBASE + TANDEM_SPACING/2)",
    "RAIL_FRONT": "FRONT_OVERHANG - 3 mm",
    "RAIL_REAR": "-(WHEELBASE + TANDEM_SPACING/2 + FRAME_REAR_OVERHANG)",
    "SPLIT_R": "X_R1 + HSG_SPLIT_A_V",
    "SPLIT_L": "X_R1 + HSG_SPLIT_B_V",
    "V_MCM": "DRV_GB_FAR + HSG_GB_GAP + HSG_MCM_T/2",                 # motor-end wall bolt
    "X_BATT_R": "X_R1 + DRV_GB_FAR + HSG_GB_GAP + HSG_MCM_T + 1 mm",   # battery rear end
    "PIECE_GAP": "5 mm",
}
cmds = scparams.steps(NAMES, LOCAL)

common_front = {
    "CmFront": "RAIL_FRONT - CM_FRONT_IN",
    "FaxleF": "FAXLE_HOLE",
    "FaxleR": "-FAXLE_HOLE",
    "BattF": "X_BATT_R + BATT_L - BATT_HOLE_IN",
    "BattR": "X_BATT_R + BATT_HOLE_IN",
}
wallA = {f"A{k}": f"HSG_SPLIT_A_V {s}" for k, s in
         enumerate(["+ 2*HSG_BOLT_OFF", "+ HSG_BOLT_OFF", "- HSG_BOLT_OFF", "- 2*HSG_BOLT_OFF"])}
wallB = {f"B{k}": f"HSG_SPLIT_B_V {s}" for k, s in enumerate(["+ HSG_BOLT_OFF", "- HSG_BOLT_OFF"])}

# vehicle-x of every hole, per rail
left = dict(common_front)
left.update({f"R1{n}": f"X_R1 + ({v})" for n, v in wallB.items()})
left["R1Mcm"] = "X_R1 + V_MCM"
left["CmFifth"] = "-WHEELBASE"
left.update({f"R2{n}": f"X_R2 - ({v})" for n, v in wallA.items()})
right = dict(common_front)
right.update({f"R1{n}": f"X_R1 + ({v})" for n, v in wallA.items()})
right["CmFifth"] = "-WHEELBASE"
right.update({f"R2{n}": f"X_R2 - ({v})" for n, v in wallB.items()})
right["R2Mcm"] = "X_R2 - V_MCM"

pieces = [("RailL_F", "RAIL_FRONT", "SPLIT_L", left), ("RailL_R", "SPLIT_L", "RAIL_REAR", left),
          ("RailR_F", "RAIL_FRONT", "SPLIT_R", right), ("RailR_R", "SPLIT_R", "RAIL_REAR", right)]

# numeric evaluation (for sorting holes into pieces and for the expected numbers)
P = {k: p["value"] for k, p in scparams.load().items()}
env = dict(P)
env.update(X_R1=-(P["WHEELBASE"] - P["TANDEM_SPACING"] / 2),
           X_R2=-(P["WHEELBASE"] + P["TANDEM_SPACING"] / 2),
           RAIL_FRONT=P["FRONT_OVERHANG"] - 3,
           RAIL_REAR=-(P["WHEELBASE"] + P["TANDEM_SPACING"] / 2 + P["FRAME_REAR_OVERHANG"]))
env.update(SPLIT_R=env["X_R1"] + P["HSG_SPLIT_A_V"], SPLIT_L=env["X_R1"] + P["HSG_SPLIT_B_V"],
           V_MCM=P["DRV_GB_FAR"] + P["HSG_GB_GAP"] + P["HSG_MCM_T"] / 2,
           X_BATT_R=env["X_R1"] + P["DRV_GB_FAR"] + P["HSG_GB_GAP"] + P["HSG_MCM_T"] + 1)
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
ymax = 3 * (P["FRAME_RAIL_H"] + 5) + P["FRAME_RAIL_H"]
print(f"expect: 4 bodies, {n_holes} holes, volume {total:.3f}, "
      f"bbox [0,0,0]-[{longest:.3f},{ymax},{P['FRAME_RAIL_T']}]")
