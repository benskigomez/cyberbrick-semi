"""Drive module housing -> cad/solidcraft/drive_housing.json  (run: python -I scripts/gen_drive_housing.py)

One identical housing per tandem axle. Modeled at AXLE 1 in vehicle coordinates (X forward,
Y left, Z up; axle 1 at x = X_R1); axle 2 uses the same part turned 180 deg about Z.
v = x - X_R1 is the distance from the axle along the gearbox.

Two printed parts:
  Cage  - bolts to both rails; carries the half-shaft bearing bores, wraps the diff, holds the
          gearbox between wall A (output-gear side), the wall-B front face (near end), the
          motor-end crossmember and a top plate.  Rail bolts: wall A x4 (rail split A),
          wall B x2 (rail split B), motor-end crossmember x1.
  Floor - screws up into the cage (4 x M2.5x8) and clamps the gearbox against the top plate.
Uses the OFFICIAL Truck diff parts unchanged; half-shafts are ours (separate part, later).
Gearbox pocket is a plain box from the official envelope: VERIFY against the real gearbox.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

NAMES = ["TIRE_OD", "WHEELBASE", "TANDEM_SPACING", "FRAME_RAIL_GAP", "FRAME_RAIL_H",
         "RIDE_HEIGHT", "SCREW_CLEAR", "SCREW_PILOT", "BEARING_BORE",
         "DRV_SHIFT", "DRV_GB_NEAR", "DRV_GB_FAR", "DRV_GB_H", "DRV_GB_T", "DRV_GB_Z0",
         "DRV_GB_U0", "DRV_DIFF_D",
         "HSG_WALL_A", "HSG_OUT_Y0", "HSG_OUT_T", "HSG_B_T", "HSG_V_REAR", "HSG_CONN_T",
         "HSG_BELOW_AXLE", "HSG_MCM_T", "HSG_GB_GAP", "HSG_TOP_V0", "HSG_FLOOR_T",
         "HSG_WIRE_SLOT_W", "HSG_WIRE_SLOT_H", "HSG_SPLIT_A_V", "HSG_SPLIT_B_V", "HSG_BOLT_OFF"]
LOCAL = {
    "A": "-(WHEELBASE - TANDEM_SPACING/2)",          # axle 1 x
    "AZ": "TIRE_OD/2",                               # axle height
    "Y_RAIL": "FRAME_RAIL_GAP/2",                    # rail inner face
    "Z_TOP": "RIDE_HEIGHT + FRAME_RAIL_H",           # frame top
    "Z_RAILMID": "RIDE_HEIGHT + FRAME_RAIL_H/2",     # rail bolt height
    "GB_Z0": "AZ + DRV_GB_Z0",                       # gearbox bottom
    "GB_Z1": "AZ + DRV_GB_Z0 + DRV_GB_H",            # gearbox top
    "GB_YB": "-(DRV_GB_U0 + DRV_GB_T + DRV_SHIFT)",  # gearbox output (B) face
    "GB_YA": "-(DRV_GB_U0 + DRV_SHIFT)",             # gearbox A face
    "YA_IN": "-FRAME_RAIL_GAP/2 + HSG_WALL_A",       # wall A inner face
    "Z_LOW": "AZ - HSG_BELOW_AXLE",                  # bearing walls bottom
    "Z_MID": "RIDE_HEIGHT - 0.5 mm",                 # walls under the rails stop here
    "V_CONN_F": "HSG_V_REAR - HSG_CONN_T",           # = diff radius + 0.8
    "V_A0": "HSG_V_REAR",                            # wall A (inner) starts
    "V_B1": "DRV_GB_NEAR - HSG_GB_GAP",              # wall B front face (gearbox near-end stop)
    "V_MCM0": "DRV_GB_FAR + HSG_GB_GAP",             # motor-end crossmember
    "V_MCM1": "DRV_GB_FAR + HSG_GB_GAP + HSG_MCM_T",
    "V_FLOOR0": "DRV_DIFF_D/2 + 0.3 mm",             # floor starts clear of the diff
    "Y_OUT": "HSG_OUT_Y0 + HSG_OUT_T",               # outer bearing wall outer face (abs)
    "LIP_W": "2 mm",                                 # floor lip beside the gearbox output face
    "FLOOR_SCREW_D": "6 mm",                         # pilot depth for the floor screws
    "MCM_PILOT_D": "6 mm",
    "V_FS1": "47 mm", "V_FS2": "59 mm",              # floor screws into wall A
    "Y_FS_MCM1": "-5 mm", "Y_FS_MCM2": "12.5 mm",    # floor screws into the motor-end wall
}
cmds = scparams.steps(NAMES, LOCAL)


def box(name, corner, l, w, h, op="join", body=None, targets=None):
    p = {"length": l, "width": w, "height": h, "corner": corner, "operation": op, "name": name}
    if body:
        p["body_name"] = body
    if targets:
        p["targets"] = targets
    cmds.append({"command": "solid.box", "params": p})


def cyl(name, base, d, h, axis, targets):
    cmds.append({"command": "solid.cylinder", "params": {
        "diameter": d, "height": h, "base": base, "axis": axis, "operation": "cut",
        "name": name, "targets": targets}})


Y, Z = [0, 1, 0], [0, 0, 1]
# ---- Cage (blocks touch face-to-face; no volume overlaps) ----
box("WallB", ["A - HSG_V_REAR", "Y_RAIL - HSG_B_T", "Z_LOW"], "HSG_V_REAR + V_B1", "HSG_B_T",
    "Z_TOP - Z_LOW", op="new", body="Cage")
box("ConnRear", ["A - HSG_V_REAR", "-HSG_OUT_Y0", "Z_LOW"], "HSG_CONN_T",
    "HSG_OUT_Y0 + Y_RAIL - HSG_B_T", "Z_MID - Z_LOW")
box("WallAOut", ["A - HSG_V_REAR", "-Y_OUT", "Z_LOW"], "HSG_V_REAR + V_CONN_F", "HSG_OUT_T",
    "Z_MID - Z_LOW")
box("ConnFront", ["A + V_CONN_F", "-Y_OUT", "GB_Z0"], "HSG_CONN_T", "Y_OUT + YA_IN", "Z_MID - GB_Z0")
box("WallAIn", ["A + V_A0", "-Y_RAIL", "GB_Z0"], "V_MCM1 - V_A0", "HSG_WALL_A", "Z_TOP - GB_Z0")
box("MotorEnd", ["A + V_MCM0", "YA_IN", "GB_Z0"], "HSG_MCM_T", "Y_RAIL - YA_IN", "Z_TOP - GB_Z0")
box("TopPlate", ["A + HSG_TOP_V0", "YA_IN", "GB_Z1"], "V_MCM0 - HSG_TOP_V0", "Y_RAIL - YA_IN",
    "Z_TOP - GB_Z1")
box("WireSlot", ["A + V_MCM0", "(GB_YA + GB_YB)/2 - HSG_WIRE_SLOT_W/2", "GB_Z0"], "HSG_MCM_T",
    "HSG_WIRE_SLOT_W", "HSG_WIRE_SLOT_H", op="cut", targets=["Cage"])
cyl("BearingBores", ["A", "-Y_OUT", "AZ"], "BEARING_BORE", "Y_OUT + Y_RAIL", Y, ["Cage"])
for k, v in enumerate(["HSG_SPLIT_A_V + 2*HSG_BOLT_OFF", "HSG_SPLIT_A_V + HSG_BOLT_OFF",
                       "HSG_SPLIT_A_V - HSG_BOLT_OFF", "HSG_SPLIT_A_V - 2*HSG_BOLT_OFF"]):
    cyl(f"RailA{k}", [f"A + {v}", "-Y_RAIL", "Z_RAILMID"], "SCREW_PILOT", "HSG_WALL_A", Y, ["Cage"])
for k, v in enumerate(["HSG_SPLIT_B_V + HSG_BOLT_OFF", "HSG_SPLIT_B_V - HSG_BOLT_OFF"]):
    cyl(f"RailB{k}", [f"A + {v}", "Y_RAIL - HSG_B_T", "Z_RAILMID"], "SCREW_PILOT", "HSG_B_T", Y,
        ["Cage"])
cyl("RailMotorEnd", ["A + V_MCM0 + HSG_MCM_T/2", "Y_RAIL - MCM_PILOT_D", "Z_RAILMID"],
    "SCREW_PILOT", "MCM_PILOT_D", Y, ["Cage"])
FS = [("V_FS1", "-Y_RAIL + HSG_WALL_A/2"), ("V_FS2", "-Y_RAIL + HSG_WALL_A/2"),
      ("V_MCM0 + HSG_MCM_T/2", "Y_FS_MCM1"), ("V_MCM0 + HSG_MCM_T/2", "Y_FS_MCM2")]
for k, (v, y) in enumerate(FS):
    cyl(f"FloorPilot{k}", [f"A + {v}", y, "GB_Z0"], "SCREW_PILOT", "FLOOR_SCREW_D", Z, ["Cage"])

# ---- Floor plate ----
box("FloorMain", ["A + V_FLOOR0", "GB_YB", "GB_Z0 - HSG_FLOOR_T"], "V_MCM1 - V_FLOOR0",
    "Y_RAIL - 0.2 mm - GB_YB", "HSG_FLOOR_T", op="new", body="Floor")
box("FloorWing", ["A + HSG_TOP_V0", "-Y_RAIL", "GB_Z0 - HSG_FLOOR_T"], "V_MCM1 - HSG_TOP_V0",
    "GB_YB + Y_RAIL", "HSG_FLOOR_T", targets=["Floor"])
box("FloorLip", ["A + HSG_TOP_V0", "GB_YB - LIP_W", "GB_Z0"], "DRV_GB_FAR - HSG_TOP_V0", "LIP_W",
    "Z_TOP - GB_Z1", targets=["Floor"])
for k, (v, y) in enumerate(FS):
    cyl(f"FloorHole{k}", [f"A + {v}", y, "GB_Z0 - HSG_FLOOR_T"], "SCREW_CLEAR", "HSG_FLOOR_T", Z,
        ["Floor"])

scparams.write("drive_housing", cmds)

# ---------------- expected numbers ----------------
P = {k: p["value"] for k, p in scparams.load().items()}
A = -(P["WHEELBASE"] - P["TANDEM_SPACING"] / 2)
AZ = P["TIRE_OD"] / 2
Yr = P["FRAME_RAIL_GAP"] / 2
Ztop = P["RIDE_HEIGHT"] + P["FRAME_RAIL_H"]
gz0 = AZ + P["DRV_GB_Z0"]; gz1 = gz0 + P["DRV_GB_H"]
gyb = -(P["DRV_GB_U0"] + P["DRV_GB_T"] + P["DRV_SHIFT"]); gya = gyb + P["DRV_GB_T"]
ya_in = -Yr + P["HSG_WALL_A"]
zl = AZ - P["HSG_BELOW_AXLE"]; zm = P["RIDE_HEIGHT"] - 0.5
vcf = P["HSG_V_REAR"] - P["HSG_CONN_T"]; vb1 = P["DRV_GB_NEAR"] - P["HSG_GB_GAP"]
vm0 = P["DRV_GB_FAR"] + P["HSG_GB_GAP"]; vm1 = vm0 + P["HSG_MCM_T"]
yo = P["HSG_OUT_Y0"] + P["HSG_OUT_T"]
cage_boxes = [
    (P["HSG_V_REAR"] + vb1, P["HSG_B_T"], Ztop - zl),
    (P["HSG_CONN_T"], P["HSG_OUT_Y0"] + Yr - P["HSG_B_T"], zm - zl),
    (P["HSG_V_REAR"] + vcf, P["HSG_OUT_T"], zm - zl),
    (P["HSG_CONN_T"], yo + ya_in, zm - gz0),
    (vm1 - P["HSG_V_REAR"], P["HSG_WALL_A"], Ztop - gz0),
    (P["HSG_MCM_T"], Yr - ya_in, Ztop - gz0),
    (vm0 - P["HSG_TOP_V0"], Yr - ya_in, Ztop - gz1),
]
ap = math.pi * (P["SCREW_PILOT"] / 2) ** 2
cage = sum(a * b * c for a, b, c in cage_boxes)
cage -= P["HSG_MCM_T"] * P["HSG_WIRE_SLOT_W"] * P["HSG_WIRE_SLOT_H"]
cage -= math.pi * (P["BEARING_BORE"] / 2) ** 2 * (P["HSG_OUT_T"] + P["HSG_B_T"])
cage -= ap * (4 * P["HSG_WALL_A"] + 2 * P["HSG_B_T"] + 6 + 4 * 6)
fl = (vm1 - (P["DRV_DIFF_D"] / 2 + 0.3)) * (Yr - 0.2 - gyb) * P["HSG_FLOOR_T"]
fl += (vm1 - P["HSG_TOP_V0"]) * (gyb + Yr) * P["HSG_FLOOR_T"]
fl += (P["DRV_GB_FAR"] - P["HSG_TOP_V0"]) * 2 * (Ztop - gz1)
fl -= 4 * math.pi * (P["SCREW_CLEAR"] / 2) ** 2 * P["HSG_FLOOR_T"]
bbmin = [A - P["HSG_V_REAR"], -yo, zl]
bbmax = [A + vm1, Yr, Ztop]
print(f"expect: 2 bodies, cage {cage:.3f} + floor {fl:.3f} = {cage + fl:.3f}, "
      f"bbox {[round(v, 3) for v in bbmin]} - {[round(v, 3) for v in bbmax]}")
print(f"gearbox pocket: y {gyb:.2f}..{gya:.2f} (wall A inner {ya_in:.2f}, rail {Yr}), "
      f"z {gz0:.2f}..{gz1:.2f}, v {vb1:.2f}..{vm0:.2f}")
