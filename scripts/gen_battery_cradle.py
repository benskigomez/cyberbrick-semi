"""Battery cradle + slide-out tray -> cad/solidcraft/battery_cradle.json
(run: python -I scripts/gen_battery_cradle.py)

The 2S 14500 pack hangs fully BELOW the rails, just ahead of the axle-1 drive housing, on a tray
that slides out sideways (+y, left side) with no tools. A side fuel tank / battery box (Phase 4)
covers the opening, so the battery is hidden and the box doubles as the access door.
Modeled in vehicle coordinates (X forward, Y left, Z up).

  Cradle - two hanger blocks between the rails (2 x M2.5x8 per side), a ceiling plate under the
           rails, end walls, and 45 deg ledges on the end walls that the tray rides on.
           Prints upside down (frame-top face on the bed): ledge slopes face down at 45 deg,
           the ceiling bridges ~33 mm between the hangers. No supports.
  Tray   - floor with 45 deg end bevels (matching the ledges), side lips that hold the pack,
           a front stop, and a pull tab on the left that also stops it going in too far.
           Prints flat as modeled.
The lead leaves the front end of the pack (BATT_LEAD_SPACE, VERIFY) and exits sideways.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

NAMES = ["WHEELBASE", "TANDEM_SPACING", "FRAME_RAIL_GAP", "FRAME_RAIL_T", "FRAME_RAIL_H",
         "RIDE_HEIGHT", "SCREW_PILOT", "FIT_SLIDE", "DRV_GB_FAR", "HSG_GB_GAP", "HSG_MCM_T",
         "BATT_L", "BATT_W", "BATT_H", "BATT_HOLE_IN", "BATT_CLR", "BATT_LEAD_SPACE",
         "CRADLE_T", "CRADLE_HSG_GAP", "TRAY_T", "TRAY_BEVEL", "TRAY_LIP_H", "TRAY_LIP_W",
         "TRAY_HANDLE_T", "TRAY_HANDLE_H"]
LOCAL = {
    "X_R1": "-(WHEELBASE - TANDEM_SPACING/2)",
    "X_CR0": "X_R1 + DRV_GB_FAR + HSG_GB_GAP + HSG_MCM_T + CRADLE_HSG_GAP",  # cradle rear face
    "X_W0": "X_CR0 + CRADLE_T",                    # rear wall inner face
    "X_B0": "X_W0 + BATT_CLR",                     # battery rear end (same as gen_frame_rails X_BATT_R)
    "X_B1": "X_B0 + BATT_L",                       # battery front end
    "X_W1": "X_B1 + BATT_LEAD_SPACE",              # front wall inner face
    "X_CR1": "X_W1 + CRADLE_T",                    # cradle front face
    "X_HR": "X_B0 + BATT_HOLE_IN",                 # rail bolt, rear hanger
    "X_HF": "X_B1 - BATT_HOLE_IN",                 # rail bolt, front hanger
    "Y_RAIL": "FRAME_RAIL_GAP/2",
    "Y_OUT": "FRAME_RAIL_GAP/2 + FRAME_RAIL_T",     # cradle half-width = rail outer face
    "Z_RB": "RIDE_HEIGHT",
    "Z_TOP": "RIDE_HEIGHT + FRAME_RAIL_H",
    "Z_RAILMID": "RIDE_HEIGHT + FRAME_RAIL_H/2",
    "Z_C0": "RIDE_HEIGHT - CRADLE_T",              # ceiling underside
    "Z_TT": "Z_C0 - BATT_CLR - BATT_H",            # tray top = battery bottom
    # ledge: TRAY_T tall, TRAY_BEVEL wide, slope matches the tray bevel with FIT_SLIDE gap at the top
    "Z_LG": "Z_TT - TRAY_T - 0.5 mm + FIT_SLIDE",
    "Y_LIP": "BATT_W/2 + BATT_CLR",                # lip inner face
    "Y_TR": "BATT_W/2 + BATT_CLR + TRAY_LIP_W",    # tray right edge / left lip outer face
    "HANG": "4 mm",                                # hanger half-length about its bolt
    "PILOT_D": "6 mm",
}
cmds = scparams.steps(NAMES, LOCAL)

P = {k: p["value"] for k, p in scparams.load().items()}
env = {k: v for k, v in P.items() if not isinstance(v, list)}


def ev(e):
    return eval(e.replace(" mm", ""), {}, env)


for k, e in LOCAL.items():
    env[k] = ev(e)

bodies = {}
vol = {"Cradle": 0.0, "Tray": 0.0}


def box(body, name, x0, x1, y0, y1, z0, z1, new_body=None):
    first = body not in bodies
    p = {"corner": [x0, y0, z0], "length": f"({x1}) - ({x0})", "width": f"({y1}) - ({y0})",
         "height": f"({z1}) - ({z0})", "name": name}
    if new_body:                      # a separate body, joined later (so its edges are easy to pick)
        p.update(operation="new", body_name=new_body)
    elif first:
        p.update(operation="new", body_name=body)
        bodies[body] = []
    else:
        p.update(operation="join", targets=[body])
    cmds.append({"command": "solid.box", "params": p})
    b = (name, [ev(x0), ev(x1)], [ev(y0), ev(y1)], [ev(z0), ev(z1)])
    assert all(r[1] > r[0] for r in b[1:]), b
    if not new_body:
        bodies[body].append(b)
    return b


def bvol(b):
    return (b[1][1] - b[1][0]) * (b[2][1] - b[2][0]) * (b[3][1] - b[3][0])


ap = math.pi * (P["SCREW_PILOT"] / 2) ** 2
tri = P["TRAY_BEVEL"] ** 2 / 2
L_LEDGE = 2 * env["Y_OUT"]

# ---- Cradle ----
box("Cradle", "HangerR", "X_CR0", "X_HR + HANG", "-Y_RAIL", "Y_RAIL", "Z_RB", "Z_TOP")
box("Cradle", "HangerF", "X_HF - HANG", "X_CR1", "-Y_RAIL", "Y_RAIL", "Z_RB", "Z_TOP")
box("Cradle", "Ceiling", "X_CR0", "X_CR1", "-Y_OUT", "Y_OUT", "Z_C0", "Z_RB")
box("Cradle", "WallR", "X_CR0", "X_W0", "-Y_OUT", "Y_OUT", "Z_LG", "Z_C0")
box("Cradle", "WallF", "X_W1", "X_CR1", "-Y_OUT", "Y_OUT", "Z_LG", "Z_C0")
# ledges: separate boxes, chamfered (slope toward the cavity), then joined
# each ledge box runs 0.5 into its wall so the chamfer leaves a sliver of top face (merged into
# the wall on join) instead of consuming the whole face; the finished shape is unchanged
for s, x0, x1, xe in (("R", "X_W0 - 0.5 mm", "X_W0 + TRAY_BEVEL", "X_W0 + TRAY_BEVEL"),
                      ("F", "X_W1 - TRAY_BEVEL", "X_W1 + 0.5 mm", "X_W1 - TRAY_BEVEL")):
    box("Cradle", f"Ledge{s}", x0, x1, "-Y_OUT", "Y_OUT", "Z_LG", "Z_LG + TRAY_T", new_body=f"Ledge{s}")
    cmds.append({"command": "solid.chamfer", "params": {
        "edges": [[ev(xe), 0, ev("Z_LG + TRAY_T")]], "distance": "TRAY_BEVEL", "body": f"Ledge{s}",
        "name": f"Ledge{s}Slope"}})
    cmds.append({"command": "solid.combine", "params": {
        "target": "Cradle", "tools": [f"Ledge{s}"], "operation": "join", "name": f"JoinLedge{s}"}})
    vol["Cradle"] += (P["TRAY_BEVEL"] * P["TRAY_T"] - tri) * L_LEDGE
for s, xb in (("R", "X_HR"), ("F", "X_HF")):
    for side, y, ax in (("L", "Y_RAIL", [0, -1, 0]), ("Rt", "-Y_RAIL", [0, 1, 0])):
        cmds.append({"command": "solid.cylinder", "params": {
            "diameter": "SCREW_PILOT", "height": "PILOT_D", "base": [xb, y, "Z_RAILMID"], "axis": ax,
            "operation": "cut", "name": f"RailPilot{s}{side}", "targets": ["Cradle"]}})
        vol["Cradle"] -= ap * 6

# ---- Tray (modeled where it sits: top at Z_TT) ----
TX0, TX1 = "X_W0 + FIT_SLIDE", "X_W1 - FIT_SLIDE"
box("Tray", "TrayFloor", TX0, TX1, "-Y_TR", "Y_OUT", "Z_TT - TRAY_T", "Z_TT")
for xe in (f"{TX0}", f"{TX1}"):
    cmds.append({"command": "solid.chamfer", "params": {
        "edges": [[ev(xe), 0, ev("Z_TT - TRAY_T")]], "distance": "TRAY_BEVEL", "body": "Tray",
        "name": "TrayBevel" + ("R" if xe == TX0 else "F")}})
L_TRAY = env["Y_OUT"] + env["Y_TR"]
vol["Tray"] -= 2 * tri * L_TRAY
box("Tray", "LipL", TX0, "X_B1 + BATT_CLR", "Y_LIP", "Y_TR", "Z_TT", "Z_TT + TRAY_LIP_H")
box("Tray", "LipR", TX0, "X_B1 + BATT_CLR", "-Y_TR", "-Y_LIP", "Z_TT", "Z_TT + TRAY_LIP_H")
box("Tray", "FrontStop", "X_B1 + BATT_CLR", "X_B1 + BATT_CLR + TRAY_LIP_W", "-Y_TR", "Y_TR",
    "Z_TT", "Z_TT + TRAY_LIP_H")
box("Tray", "PullTab", TX0, TX1, "Y_OUT", "Y_OUT + TRAY_HANDLE_T", "Z_TT - TRAY_T",
    "Z_TT + TRAY_HANDLE_H")

scparams.write("battery_cradle", cmds)

# ---- checks + expected numbers ----
for b in bodies.values():
    for i, a in enumerate(b):
        for c in b[i + 1:]:
            ov = [min(a[j][1], c[j][1]) - max(a[j][0], c[j][0]) for j in (1, 2, 3)]
            assert min(ov) <= 1e-9, f"boxes overlap: {a[0]} / {c[0]}"
        vol["Cradle" if b is bodies["Cradle"] else "Tray"] += bvol(a)
assert env["X_HR"] + 4 < env["X_HF"] - 4, "hangers overlap"
assert env["Z_LG"] + P["TRAY_T"] < env["Z_TT"] + 1e-9, "ledge top must stay below the tray top"
x_hsg = env["X_R1"] + P["DRV_GB_FAR"] + P["HSG_GB_GAP"] + P["HSG_MCM_T"]
print(f"cradle x {env['X_CR0']:.2f}..{env['X_CR1']:.2f} (drive housing motor-end face at {x_hsg:.2f}); "
      f"battery x {env['X_B0']:.2f}..{env['X_B1']:.2f}, z {env['Z_TT']:.2f}..{env['Z_TT'] + P['BATT_H']:.2f}; "
      f"rail bolts x {env['X_HR']:.2f}, {env['X_HF']:.2f}")
print(f"expect: 2 bodies, Cradle {vol['Cradle']:.3f} + Tray {vol['Tray']:.3f} = {vol['Cradle'] + vol['Tray']:.3f}, "
      f"bbox [{env['X_CR0']:.3f}, {-env['Y_OUT']:.3f}, {min(env['Z_LG'], env['Z_TT'] - P['TRAY_T']):.3f}] - "
      f"[{env['X_CR1']:.3f}, {env['Y_OUT'] + P['TRAY_HANDLE_T']:.3f}, {env['Z_TOP']:.3f}]")
