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
         "RX_L", "RX_W", "RX_H", "MOTOR_GB_D", "MOTOR_L", "MOTOR_OUT_BEHIND_CAB", "PD_M", "PD_T",
         "PROP_D", "AXLE_HSG_D", "AXLE_HSG_W", "AXLE_TUBE_D", "PD_HSG_W", "PD_HSG_L", "BATT_BOX_GAP",
         "DIFF_PINION_OFFSET", "PD_HSG_REAR", "HSG_GEAR_CLR", "HSG_WALL", "MOTOR_SHAFT_OFFSET"]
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
    "Z_PROP": "TIRE_OD/2 + PD_M*PD_T",             # driveline height: input shafts above the axles
    "X_MOT1": "FRONT_OVERHANG - BBC - MOTOR_OUT_BEHIND_CAB",   # motor output end
    "X_PD1F": "-(WHEELBASE - TANDEM_SPACING/2) + PD_HSG_L",    # axle-1 power divider front face
    "Z_PD_TOP": "TIRE_OD/2 + PD_M*PD_T + PD_M*(PD_T + 2)/2 + HSG_GEAR_CLR + HSG_WALL",  # housing nose top
    "Y_BB0": "FRAME_RAIL_GAP/2 + FRAME_RAIL_T + BATT_BOX_GAP", # battery inner face (left side)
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
# Battery standing on edge in a side battery box outside the left rail, under the sleeper (the real
# place for truck batteries); receiver on the frame inside the sleeper.
box("Battery", ["X_CAB_BACK - 10 - BATT_L", "Y_BB0", "Z_FRAME_TOP - BATT_W"], "BATT_L", "BATT_H", "BATT_W")
box("Receiver", ["X_CAB_BACK - SLEEPER_L/2 - RX_L/2", "-RX_W/2", "Z_FRAME_TOP"], "RX_L", "RX_W", "RX_H")



def cyl(name, base, axis, d, h):
    cmds.append({"command": "solid.cylinder", "params": {
        "diameter": d, "height": h, "axis": axis, "base": base, "operation": "new",
        "name": name, "body_name": name}})


# Driveline (placeholders, real-truck layout): motor lengthwise between the rails like a transmission,
# propshaft back to rear axle 1, a power divider on each rear axle (input shaft at Z_PROP, 1:1 spur
# drop to the bevel pinion), axle 1's input passes through to a level interaxle shaft to axle 2.
# The whole driveline runs DIFF_PINION_OFFSET left of center: the ring gear (diff carrier half A) is on
# the left, and the pinion axis sits that far off the diff center (gen_diff_carrier.py).
XF = [1, 0, 0]
# the JGB37-520 output shaft is MOTOR_SHAFT_OFFSET above the gearbox center: the motor hangs below the shaft line
cyl("Motor", ["X_MOT1", "DIFF_PINION_OFFSET", "Z_PROP - MOTOR_SHAFT_OFFSET"], XF, "MOTOR_GB_D", "MOTOR_L")
cyl("Propshaft", ["X_PD1F", "DIFF_PINION_OFFSET", "Z_PROP"], XF, "PROP_D", "X_MOT1 - X_PD1F")
for ax in ("R1", "R2"):
    cyl(f"DiffHsg_{ax}", [f"X_{ax}", "-AXLE_HSG_W/2", "AXLE_Z"], [0, 1, 0], "AXLE_HSG_D", "AXLE_HSG_W")
    cyl(f"AxleTube_{ax}", [f"X_{ax}", "-(TRACK_R_ACT/2 - TIRE_W/2)", "AXLE_Z"], [0, 1, 0], "AXLE_TUBE_D",
        "TRACK_R_ACT - TIRE_W")
    # power divider: housing nose ahead of the axle + input-shaft ridge / rear bearing block (gen_axle_housing.py)
    box(f"PowerDiv_{ax}", [f"X_{ax} - PD_HSG_REAR", "DIFF_PINION_OFFSET - PD_HSG_W/2", "AXLE_Z + AXLE_HSG_D/2"],
        "PD_HSG_L + PD_HSG_REAR", "PD_HSG_W", "Z_PD_TOP - (AXLE_Z + AXLE_HSG_D/2)")
cyl("Interaxle", ["X_R2 + PD_HSG_L", "DIFF_PINION_OFFSET", "Z_PROP"], XF, "PROP_D", "TANDEM_SPACING - PD_HSG_L - PD_HSG_REAR")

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
zp = v["TIRE_OD"] / 2 + v["PD_M"] * v["PD_T"]
xr1 = -(v["WHEELBASE"] - v["TANDEM_SPACING"] / 2)
xm1 = v["FRONT_OVERHANG"] - v["BBC"] - v["MOTOR_OUT_BEHIND_CAB"]
cylv = lambda dd, h: math.pi * dd * dd / 4 * h
mot = cylv(v["MOTOR_GB_D"], v["MOTOR_L"])
prop = cylv(v["PROP_D"], xm1 - (xr1 + v["PD_HSG_L"])) + cylv(v["PROP_D"], v["TANDEM_SPACING"] - v["PD_HSG_L"] - v["PD_HSG_REAR"])
pdtop = zp + v["PD_M"] * (v["PD_T"] + 2) / 2 + v["HSG_GEAR_CLR"] + v["HSG_WALL"]
pdh = pdtop - (v["TIRE_OD"] / 2 + v["AXLE_HSG_D"] / 2)
axl = 2 * (cylv(v["AXLE_HSG_D"], v["AXLE_HSG_W"]) + cylv(v["AXLE_TUBE_D"], tr_ := ((v["TRACK_REAR_DUAL"] if v["REAR_DUALS"] else v["TRACK_REAR"]) - v["TIRE_W"]))
           + (v["PD_HSG_L"] + v["PD_HSG_REAR"]) * v["PD_HSG_W"] * pdh)
total = 10 * tire_v + 2 * rail + hood + cab + slp + fw + bat + rx + mot + prop + axl
zg = v["TIRE_OD"] / 2 - v["AXLE_HSG_D"] / 2
print(f"driveline z {zp}; motor x {xm1:.1f}..{xm1 + v['MOTOR_L']:.1f}, z {zp - v['MOTOR_SHAFT_OFFSET'] - v['MOTOR_GB_D']/2:.1f}..{zp - v['MOTOR_SHAFT_OFFSET'] + v['MOTOR_GB_D']/2:.1f} "
      f"(rails {v['RIDE_HEIGHT']}..{ztop}); diff ground clearance {zg}; power-divider top {pdtop}")
assert pdh > 0 and v["MOTOR_GB_D"] < v["FRAME_RAIL_GAP"]
tr = v["TRACK_REAR_DUAL"] if v["REAR_DUALS"] else v["TRACK_REAR"]
rear_y = tr / 2 + v["REAR_DUALS"] * (v["TIRE_W"] + v["DUAL_GAP"]) + v["TIRE_W"] / 2
ymax = max(rear_y, v["TRACK_FRONT"] / 2 + v["TIRE_W"] / 2, v["BODY_W"] / 2)
print(f"tire top + fender clearance {v['TIRE_OD'] + v['FENDER_CLEAR']} vs frame top {ztop} (hood sits on the frame; "
      f"front fenders must clear the tire); overall length {v['FRONT_OVERHANG'] - x_rear}")
print(f"expect: 27 bodies, volume {total:.2f}, bbox x [{x_rear}, {v['FRONT_OVERHANG']}] "
      f"y +/-{ymax:.3f} z [0, {v['CAB_ROOF_H']}]")
