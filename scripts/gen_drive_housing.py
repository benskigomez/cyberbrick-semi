"""Drive module housing -> cad/solidcraft/drive_housing.json  (run: python -I scripts/gen_drive_housing.py)

Drive housing for rear axle 1 (the motor axle); axle 2 is driven from the axle-1 ring gear
through the tandem idler (gen_idler.py, gen_axle2_housing.py).
Modeled at AXLE 1 in vehicle coordinates (X forward, Y left, Z up; axle 1 at x = X_R1).
v = x - X_R1 is the distance from the axle along the gearbox.

The diff is centered (DRV_SHIFT 0, as on the official Truck) and the gearbox lies under the
left rail; the rails sit just above the gearbox tops (RIDE_HEIGHT 38).

Two printed parts:
  Cage  - rail doubler plates inside both rails (the rail splice and all rail bolts), upper
          halves of the half-shaft bearing blocks, a bridge over the diff, a motor-end
          crossmember and the gearbox near-end stop. The gearbox is clamped from above by the
          left plate and rail.
  Lower - left bearing cap (the official half-shafts are bigger than the bore on both sides
          of the journal, so the bearing must split at the axle line) and the gearbox floor with
          its two side walls. Screws up into the Cage: 4 x M2.5x12 (2 at the cap, 2 at the
          motor-end crossmember).
  CapR  - right bearing cap, its own part: the tandem idler (gen_idler.py) turns right behind
          the diff where a bridge joining the two caps used to be. 2 x M2.5x12.
          Prints flat as modeled (Lower, CapR) / upside down on the frame-top face (Cage), no supports.
Uses the OFFICIAL Truck diff parts and half-shafts (Ø4.9 journals in Ø5.3 bores).
The gearbox pocket is a plain box from the official envelope: VERIFY against the real gearbox.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

NAMES = ["TIRE_OD", "WHEELBASE", "TANDEM_SPACING", "FRAME_RAIL_GAP", "FRAME_RAIL_H",
         "RIDE_HEIGHT", "SCREW_CLEAR", "SCREW_PILOT", "BEARING_BORE",
         "DRV_SHIFT", "DRV_GB_NEAR", "DRV_GB_FAR", "DRV_GB_H", "DRV_GB_T", "DRV_GB_Z0",
         "DRV_GB_U0", "DRV_DIFF_D", "DRV_OUT_DX", "DRV_GEAR_D",
         "HSG_BRG_IN", "HSG_BRG_OUT", "HSG_BRG_V", "HSG_CAP_REAR", "HSG_PLATE_T",
         "HSG_BRIDGE_Z0", "HSG_BRIDGE_V1", "HSG_DIFF_CLR", "HSG_WALL_T", "HSG_CAP_SCREW_V",
         "HSG_BELOW_AXLE", "HSG_MCM_T", "HSG_GB_GAP", "HSG_FLOOR_T",
         "HSG_WIRE_SLOT_W", "HSG_WIRE_SLOT_H"]
LOCAL = {
    "A": "-(WHEELBASE - TANDEM_SPACING/2)",          # axle 1 x
    "AZ": "TIRE_OD/2",                               # axle height
    "Y_RAIL": "FRAME_RAIL_GAP/2",                    # rail inner face
    "Y_PIN": "FRAME_RAIL_GAP/2 - HSG_PLATE_T",       # doubler plate inner face
    "Z_RB": "RIDE_HEIGHT",                           # rail bottom
    "Z_TOP": "RIDE_HEIGHT + FRAME_RAIL_H",           # frame top
    "Z_RAILMID": "RIDE_HEIGHT + FRAME_RAIL_H/2",
    "GB_Y0": "-(DRV_GB_U0 + DRV_GB_T + DRV_SHIFT)",  # gearbox output-side face
    "GB_Y1": "-(DRV_GB_U0 + DRV_SHIFT)",             # gearbox outer face (under the left rail)
    "GB_Z0": "AZ + DRV_GB_Z0",
    "GB_Z1": "AZ + DRV_GB_Z0 + DRV_GB_H",
    "Z_LOW": "AZ - HSG_BELOW_AXLE",
    "Z_FL0": "AZ + DRV_GB_Z0 - HSG_FLOOR_T",
    "V_STOP": "DRV_GB_NEAR - HSG_GB_GAP",            # gearbox near-end stop
    "V_MCM0": "DRV_GB_FAR + HSG_GB_GAP",
    "V_MCM1": "DRV_GB_FAR + HSG_GB_GAP + HSG_MCM_T",
    "R_DIFFC": "DRV_DIFF_D/2 + HSG_DIFF_CLR",        # diff clearance radius
    # floor may only start where it clears the diff at the floor top (GB_Z0)
    "V_FLOOR0": "sqrt(R_DIFFC^2 - (AZ - GB_Z0)^2)",
    "V_AWALL0": "DRV_OUT_DX + DRV_GEAR_D/2 + 0.3 mm",  # clear of the output gear
    "Y_FL0": "GB_Y0 - 0.2 mm - HSG_WALL_T",
    "Y_FL1": "GB_Y1 + 0.2 mm + HSG_WALL_T",
    "Y_GEARCLR": "GB_Y0 - 0.1 mm",                   # floor edge beside the output gear (gear face 3.36)
    "Y_BRG_MID": "(HSG_BRG_IN + HSG_BRG_OUT)/2",
    "PILOT_D": "6 mm",
    "Y_MS1": "GB_Y0 + 1.2 mm", "Y_MS2": "GB_Y1 - 1.3 mm",  # motor-end floor screws
}
cmds = scparams.steps(NAMES, LOCAL)

# ---- numeric twin of the expressions (for the expected numbers) ----
P = {k: p["value"] for k, p in scparams.load().items()}
env = {k: v for k, v in P.items() if not isinstance(v, list)}


def ev(e):
    return eval(e.replace(" mm", "").replace("^", "**"), {"sqrt": math.sqrt}, env)


for k, e in LOCAL.items():
    env[k] = ev(e)

boxes = {"Cage": [], "Lower": [], "CapR": []}


def box(body, name, v0, v1, y0, y1, z0, z1):
    first = not boxes[body]
    p = {"corner": [f"A + ({v0})", y0, z0], "length": f"({v1}) - ({v0})",
         "width": f"({y1}) - ({y0})", "height": f"({z1}) - ({z0})",
         "operation": "new" if first else "join", "name": name}
    if first:
        p["body_name"] = body
    else:
        p["targets"] = [body]
    cmds.append({"command": "solid.box", "params": p})
    dims = [ev(f"({b}) - ({a})") for a, b in ((v0, v1), (y0, y1), (z0, z1))]
    assert min(dims) > 0, (name, dims)
    boxes[body].append((name, [ev(v0), ev(v1)], [ev(y0), ev(y1)], [ev(z0), ev(z1)]))


cuts = []


def cyl(name, base, d, h, axis, targets, removed):
    cmds.append({"command": "solid.cylinder", "params": {
        "diameter": d, "height": h, "base": base, "axis": axis, "operation": "cut",
        "name": name, "targets": targets}})
    cuts.append(removed)


Y, Z, NY = [0, 1, 0], [0, 0, 1], [0, -1, 0]
# ---- Cage ----
box("Cage", "PlateL", "-HSG_BRG_V", "V_MCM1", "Y_PIN", "Y_RAIL", "Z_RB", "Z_TOP")
box("Cage", "PlateR", "-HSG_BRG_V", "V_MCM1", "-Y_RAIL", "-Y_PIN", "Z_RB", "Z_TOP")
box("Cage", "BlockL", "-HSG_BRG_V", "V_STOP", "HSG_BRG_IN", "HSG_BRG_OUT", "AZ", "Z_RB")
box("Cage", "BlockR", "-HSG_BRG_V", "HSG_BRG_V", "-HSG_BRG_OUT", "-HSG_BRG_IN", "AZ", "Z_RB")
box("Cage", "BridgeLow", "-HSG_BRG_V", "HSG_BRIDGE_V1", "-HSG_BRG_IN", "HSG_BRG_IN", "HSG_BRIDGE_Z0", "Z_RB")
box("Cage", "BridgeTop", "-HSG_BRG_V", "HSG_BRIDGE_V1", "-Y_PIN", "Y_PIN", "Z_RB", "Z_TOP")
box("Cage", "MotorEndLow", "V_MCM0", "V_MCM1", "-Y_RAIL", "Y_FL1", "GB_Z0", "Z_RB")
box("Cage", "MotorEndTop", "V_MCM0", "V_MCM1", "-Y_PIN", "Y_PIN", "Z_RB", "Z_TOP")
# ---- Lower ----
box("Lower", "CapL", "-HSG_CAP_REAR", "HSG_BRG_V", "HSG_BRG_IN", "HSG_BRG_OUT", "Z_LOW", "AZ")
box("CapR", "CapR", "-HSG_CAP_REAR", "HSG_BRG_V", "-HSG_BRG_OUT", "-HSG_BRG_IN", "Z_LOW", "AZ")
box("Lower", "FloorConn", "HSG_BRG_V", "V_FLOOR0", "HSG_BRG_IN", "Y_FL1", "Z_FL0", "GB_Z0")
box("Lower", "Floor", "V_FLOOR0", "V_MCM1", "Y_GEARCLR", "Y_FL1", "Z_FL0", "GB_Z0")
box("Lower", "FloorA", "V_AWALL0", "V_MCM1", "Y_FL0", "Y_GEARCLR", "Z_FL0", "GB_Z0")
box("Lower", "OuterWall", "DRV_GB_NEAR", "V_MCM0", "GB_Y1 + 0.2 mm", "Y_FL1", "GB_Z0", "GB_Z1")
box("Lower", "AWall", "V_AWALL0", "V_MCM0", "Y_FL0", "GB_Y0 - 0.2 mm", "GB_Z0", "GB_Z0 + 12 mm")

# ---- cuts ----
rb = P["BEARING_BORE"] / 2
blk = P["HSG_BRG_OUT"] - P["HSG_BRG_IN"]
cyl("BearingBores", ["A", "-HSG_BRG_OUT", "AZ"], "BEARING_BORE", "2*HSG_BRG_OUT", Y,
    ["Cage", "Lower", "CapR"], 4 * math.pi * rb * rb / 2 * blk)
cmds.append({"command": "solid.box", "params": {
    "corner": ["A + V_MCM0", "(GB_Y0 + GB_Y1)/2 - HSG_WIRE_SLOT_W/2", "GB_Z0"],
    "length": "HSG_MCM_T", "width": "HSG_WIRE_SLOT_W", "height": "HSG_WIRE_SLOT_H",
    "operation": "cut", "name": "WireSlot", "targets": ["Cage"]}})
cuts.append(P["HSG_MCM_T"] * P["HSG_WIRE_SLOT_W"] * P["HSG_WIRE_SLOT_H"])
ap, ac = math.pi * (P["SCREW_PILOT"] / 2) ** 2, math.pi * (P["SCREW_CLEAR"] / 2) ** 2
k = 0
for sv in ("-", ""):
    for sy in ("-", ""):
        cyl(f"CapPilot{k}", [f"A + {sv}HSG_CAP_SCREW_V", f"{sy}Y_BRG_MID", "AZ"], "SCREW_PILOT",
            "PILOT_D", Z, ["Cage"], ap * 6)
        cyl(f"CapHole{k}", [f"A + {sv}HSG_CAP_SCREW_V", f"{sy}Y_BRG_MID", "Z_LOW"], "SCREW_CLEAR",
            "HSG_BELOW_AXLE", Z, ["CapR" if sy else "Lower"], ac * P["HSG_BELOW_AXLE"])
        k += 1
for k, y in enumerate(["Y_MS1", "Y_MS2"]):
    cyl(f"MotorEndPilot{k}", ["A + V_MCM0 + HSG_MCM_T/2", y, "GB_Z0"], "SCREW_PILOT", "PILOT_D", Z,
        ["Cage"], ap * 6)
    cyl(f"FloorHole{k}", ["A + V_MCM0 + HSG_MCM_T/2", y, "Z_FL0"], "SCREW_CLEAR", "HSG_FLOOR_T", Z,
        ["Lower"], ac * P["HSG_FLOOR_T"])
for k, v in enumerate(P["HSG_RAIL_BOLT_V"]):
    cyl(f"RailPilotL{k}", [f"A + {v} mm", "Y_RAIL", "Z_RAILMID"], "SCREW_PILOT", "HSG_PLATE_T", NY,
        ["Cage"], ap * P["HSG_PLATE_T"])
    cyl(f"RailPilotR{k}", [f"A + {v} mm", "-Y_RAIL", "Z_RAILMID"], "SCREW_PILOT", "HSG_PLATE_T", Y,
        ["Cage"], ap * P["HSG_PLATE_T"])

scparams.write("drive_housing", cmds)


# ---- expected numbers + overlap check ----
def vol(b):
    return (b[1][1] - b[1][0]) * (b[2][1] - b[2][0]) * (b[3][1] - b[3][0])


allb = boxes["Cage"] + boxes["Lower"] + boxes["CapR"]
for i, a in enumerate(allb):
    for b in allb[i + 1:]:
        ov = [min(a[j][1], b[j][1]) - max(a[j][0], b[j][0]) for j in (1, 2, 3)]
        assert min(ov) <= 1e-9, f"boxes overlap: {a[0]} / {b[0]} {ov}"
for v in P["HSG_RAIL_BOLT_V"]:
    assert -P["HSG_BRG_V"] + 2 < v < env["V_MCM1"] - 2, v
total = sum(vol(b) for b in allb) - sum(cuts)
cage = sum(vol(b) for b in boxes["Cage"])
xs = [env["A"] + x for b in allb for x in b[1]]
ys = [y for b in allb for y in b[2]]
zs = [z for b in allb for z in b[3]]
print(f"expect: 3 bodies, volume {total:.3f} (Cage boxes {cage:.1f}), bbox "
      f"[{min(xs):.3f}, {min(ys):.3f}, {min(zs):.3f}] - [{max(xs):.3f}, {max(ys):.3f}, {max(zs):.3f}]")
print(f"floor starts v {env['V_FLOOR0']:.3f}; A-wall starts v {env['V_AWALL0']:.3f}; "
      f"gearbox y {env['GB_Y0']:.2f}..{env['GB_Y1']:.2f} z {env['GB_Z0']:.2f}..{env['GB_Z1']:.2f}")
