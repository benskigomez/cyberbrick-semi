"""SEMI_LAYOUT skeleton -> cad/solidcraft/semi_layout.json  (run: python -I scripts/gen_layout.py)

Envelope bodies only (not printable parts): where things go, driven by params.
Frame: origin on the ground, centered between the front wheels, X forward, Y left, Z up.
Front axle at x = 0; tandem center at x = -WHEELBASE.
Bodies: tires (front, rear singles, rear dual-outer add-ons), frame rails, hood/cab/sleeper
envelopes, fifth-wheel plate, battery and receiver placeholders. 1:14 (2026-12-02); the drivetrain
(JGB37-520 motor, printed diffs) gets added once it is designed.
Prints the expected volume and bbox for the build check.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

NAMES = ["TIRE_OD", "TIRE_W", "TRACK_FRONT", "TRACK_REAR", "REAR_DUALS", "TRACK_REAR_DUAL", "DUAL_GAP",
         "WHEELBASE", "TANDEM_SPACING", "FRAME_RAIL_GAP", "FRAME_RAIL_H", "FRAME_RAIL_T",
         "RIDE_HEIGHT", "BODY_W", "CAB_ROOF_H", "FIFTH_WHEEL_OFFSET", "FIFTH_WHEEL_H",
         "FIFTH_WHEEL_W", "FRONT_OVERHANG", "BBC", "CAB_L", "SLEEPER_L", "HOOD_W", "HOOD_H",
         "FENDER_CLEAR", "FRAME_REAR_OVERHANG", "BATT_L", "BATT_W", "BATT_H",
         "RX_L", "RX_W", "RX_H"]
cmds = scparams.steps(NAMES, {
    "X_R1": "-(WHEELBASE - TANDEM_SPACING/2)",     # rear axle 1
    "X_R2": "-(WHEELBASE + TANDEM_SPACING/2)",     # rear axle 2
    "X_FRAME_REAR": "-(WHEELBASE + TANDEM_SPACING/2 + FRAME_REAR_OVERHANG)",
    "X_CAB_BACK": "FRONT_OVERHANG - BBC",
    "Z_FRAME_TOP": "RIDE_HEIGHT + FRAME_RAIL_H",
    "AXLE_Z": "TIRE_OD/2",
    # REAR_DUALS switches the layout: 0 = singles at TRACK_REAR (outer duals coincide with the
    # inner tires, i.e. hidden duplicates); 1 = inner tires at TRACK_REAR_DUAL + outer duals.
    "TRACK_R_ACT": "TRACK_REAR + REAR_DUALS*(TRACK_REAR_DUAL - TRACK_REAR)",
})


def tire(name, x, yc):
    cmds.append({"command": "solid.cylinder", "params": {
        "diameter": "TIRE_OD", "height": "TIRE_W", "axis": [0, 1, 0],
        "base": [x, f"{yc} - TIRE_W/2", "TIRE_OD/2"], "operation": "new",
        "name": name, "body_name": name}})


def box(name, corner, l, w, h):
    cmds.append({"command": "solid.box", "params": {
        "length": l, "width": w, "height": h, "corner": corner, "operation": "new",
        "name": name, "body_name": name}})


tire("Tire_FL", 0, "TRACK_FRONT/2")
tire("Tire_FR", 0, "-TRACK_FRONT/2")
for ax in ("R1", "R2"):
    tire(f"Tire_{ax}L", f"X_{ax}", "TRACK_R_ACT/2")
    tire(f"Tire_{ax}R", f"X_{ax}", "-TRACK_R_ACT/2")
    tire(f"Dual_{ax}L", f"X_{ax}", "(TRACK_R_ACT/2 + REAR_DUALS*(TIRE_W + DUAL_GAP))")
    tire(f"Dual_{ax}R", f"X_{ax}", "-(TRACK_R_ACT/2 + REAR_DUALS*(TIRE_W + DUAL_GAP))")

rail_len = "FRONT_OVERHANG - 3 - X_FRAME_REAR"
box("Rail_L", ["X_FRAME_REAR", "FRAME_RAIL_GAP/2", "RIDE_HEIGHT"], rail_len, "FRAME_RAIL_T", "FRAME_RAIL_H")
box("Rail_R", ["X_FRAME_REAR", "-FRAME_RAIL_GAP/2 - FRAME_RAIL_T", "RIDE_HEIGHT"], rail_len, "FRAME_RAIL_T", "FRAME_RAIL_H")

# Hood sits on the frame top (80), above tire top + FENDER_CLEAR (81 -> checked in the print below).
box("Env_Hood", ["X_CAB_BACK + CAB_L", "-HOOD_W/2", "Z_FRAME_TOP"],
    "BBC - CAB_L", "HOOD_W", "HOOD_H - Z_FRAME_TOP")
box("Env_Cab", ["X_CAB_BACK", "-BODY_W/2", "Z_FRAME_TOP"], "CAB_L", "BODY_W", "CAB_ROOF_H - Z_FRAME_TOP")
box("Env_Sleeper", ["X_CAB_BACK - SLEEPER_L", "-BODY_W/2", "Z_FRAME_TOP"], "SLEEPER_L", "BODY_W",
    "CAB_ROOF_H - Z_FRAME_TOP")
box("FifthWheel", ["-(WHEELBASE - FIFTH_WHEEL_OFFSET) - FIFTH_WHEEL_W/2", "-FIFTH_WHEEL_W/2",
                   "FIFTH_WHEEL_H - 3"], "FIFTH_WHEEL_W", "FIFTH_WHEEL_W", 3)
# Placeholders until the 1:14 drivetrain is designed: battery between the rails under the sleeper
# (hidden by the fuel tanks / battery box), receiver on the frame inside the sleeper.
box("Battery", ["X_CAB_BACK - SLEEPER_L + 10", "-BATT_W/2", "Z_FRAME_TOP - BATT_H"], "BATT_L", "BATT_W", "BATT_H")
box("Receiver", ["X_CAB_BACK - SLEEPER_L/2 - RX_L/2", "-RX_W/2", "Z_FRAME_TOP"], "RX_L", "RX_W", "RX_H")

scparams.write("semi_layout", cmds)

# expected numbers
v = {k: p["value"] for k, p in scparams.load().items()}
tire_v = math.pi * (v["TIRE_OD"] / 2) ** 2 * v["TIRE_W"]
x_rear = -(v["WHEELBASE"] + v["TANDEM_SPACING"] / 2 + v["FRAME_REAR_OVERHANG"])
rail = (v["FRONT_OVERHANG"] - 3 - x_rear) * v["FRAME_RAIL_T"] * v["FRAME_RAIL_H"]
ztop = v["RIDE_HEIGHT"] + v["FRAME_RAIL_H"]
hood = (v["BBC"] - v["CAB_L"]) * v["HOOD_W"] * (v["HOOD_H"] - ztop)
cab = v["CAB_L"] * v["BODY_W"] * (v["CAB_ROOF_H"] - ztop)
slp = v["SLEEPER_L"] * v["BODY_W"] * (v["CAB_ROOF_H"] - ztop)
fw = v["FIFTH_WHEEL_W"] ** 2 * 3
bat = v["BATT_L"] * v["BATT_W"] * v["BATT_H"]
rx = v["RX_L"] * v["RX_W"] * v["RX_H"]
total = 10 * tire_v + 2 * rail + hood + cab + slp + fw + bat + rx
tr = v["TRACK_REAR_DUAL"] if v["REAR_DUALS"] else v["TRACK_REAR"]
rear_y = tr / 2 + v["REAR_DUALS"] * (v["TIRE_W"] + v["DUAL_GAP"]) + v["TIRE_W"] / 2
ymax = max(rear_y, v["TRACK_FRONT"] / 2 + v["TIRE_W"] / 2, v["BODY_W"] / 2)
print(f"tire top + fender clearance {v['TIRE_OD'] + v['FENDER_CLEAR']} vs frame top {ztop} (hood sits on the frame; "
      f"front fenders must clear the tire); overall length {v['FRONT_OVERHANG'] - x_rear}")
print(f"expect: 18 bodies, volume {total:.2f}, bbox x [{x_rear}, {v['FRONT_OVERHANG']}] "
      f"y +/-{ymax:.3f} z [0, {v['CAB_ROOF_H']}]")
