"""Frame crossmembers -> cad/solidcraft/crossmembers.json  (run: python -I scripts/gen_crossmembers.py)

Three printed crossmembers between the rails, modeled in vehicle coordinates (X forward, Y left,
Z up; front axle at x = 0). Each takes 2 x M2.5x8 per rail (horizontal, through the rail web
into CM_PAD_T-deep pilots), at +/- CM_BOLT_DX from its center, so it can't pivot.

  CM_Front - I-section (end pads + web + top/bottom flanges, like a real channel crossmember),
             flush with the rail front ends.
  CM_Fifth - solid block centered on the tandem, under the fifth wheel, with two cheeks hanging
             down that carry the tandem idler's 3 mm steel pin (gen_idler.py); 4 vertical pilots
             on top for the fifth-wheel mount (provisional, Phase 5).
  CM_Rear  - I-section flush with the rail rear ends, plus a light bar across the rail ends with
             two WS2812 tail-light pockets (lead slot behind each: VERIFY lead exit).

Print: CM_Front / CM_Rear standing on their front/rear face (the I-section is then all vertical
walls; CM_Rear on the light-bar face, pockets down), CM_Fifth upside down (top on the bed,
cheeks standing up). No supports.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

NAMES = ["FRONT_OVERHANG", "WHEELBASE", "TANDEM_SPACING", "FRAME_REAR_OVERHANG", "FRAME_RAIL_GAP",
         "FRAME_RAIL_H", "RIDE_HEIGHT", "FIFTH_WHEEL_OFFSET", "SCREW_PILOT",
         "CM_L", "CM_BOLT_DX", "CM_PAD_T", "CM_FLANGE_T", "CM_WEB_T", "TIRE_OD", "GEAR_M",
         "RING_T", "IDLER_T", "GEAR_CD_EXTRA", "IDLER_W", "IDLER_Y0", "IDLER_PIN_HOLE",
         "IDLER_SIDE_CLR", "IDLER_CHEEK_T", "IDLER_CHEEK_BELOW",
         "FW_MOUNT_DX", "FW_MOUNT_DY", "LIGHTBAR_T", "LIGHTBAR_W", "LIGHTBAR_Z0",
         "TAIL_LIGHT_Y", "TAIL_LIGHT_Z", "LED_POCKET", "LED_POCKET_DEPTH",
         "LED_LEAD_SLOT_W", "LED_LEAD_SLOT_H"]
LOCAL = {
    "RAIL_FRONT": "FRONT_OVERHANG - 3 mm",
    "RAIL_REAR": "-(WHEELBASE + TANDEM_SPACING/2 + FRAME_REAR_OVERHANG)",
    "X_CMF": "RAIL_FRONT - CM_L/2",
    "X_CM5": "-WHEELBASE",                                  # tandem center = idler pin
    "IDL_A": "GEAR_M*(RING_T + IDLER_T)/2 + GEAR_CD_EXTRA",  # ring-idler center distance
    "Z_IDL": "TIRE_OD/2 + sqrt(IDL_A^2 - (TANDEM_SPACING/2)^2)",
    "Y_CK0": "IDLER_Y0 - IDLER_SIDE_CLR",                    # right cheek inner face
    "Y_CK1": "IDLER_Y0 + IDLER_W + IDLER_SIDE_CLR",          # left cheek inner face
    "X_CMR": "RAIL_REAR + CM_L/2",
    "Y_RAIL": "FRAME_RAIL_GAP/2",
    "Y_PAD": "FRAME_RAIL_GAP/2 - CM_PAD_T",
    "Z_RB": "RIDE_HEIGHT",
    "Z_TOP": "RIDE_HEIGHT + FRAME_RAIL_H",
    "Z_RAILMID": "RIDE_HEIGHT + FRAME_RAIL_H/2",
    "PILOT_D": "6 mm",
}
cmds = scparams.steps(NAMES, LOCAL)

P = {k: p["value"] for k, p in scparams.load().items()}
env = {k: v for k, v in P.items() if not isinstance(v, list)}


def ev(e):
    return eval(e.replace(" mm", "").replace("^", "**"), {"sqrt": math.sqrt}, env)


for k, e in LOCAL.items():
    env[k] = ev(e)

bodies = {}       # body -> list of (name, [x0,x1], [y0,y1], [z0,z1]) for the overlap check
removed = []


def box(body, name, x0, x1, y0, y1, z0, z1):
    first = body not in bodies
    p = {"corner": [x0, y0, z0], "length": f"({x1}) - ({x0})", "width": f"({y1}) - ({y0})",
         "height": f"({z1}) - ({z0})", "operation": "new" if first else "join", "name": name}
    if first:
        p["body_name"] = body
        bodies[body] = []
    else:
        p["targets"] = [body]
    cmds.append({"command": "solid.box", "params": p})
    b = (name, [ev(x0), ev(x1)], [ev(y0), ev(y1)], [ev(z0), ev(z1)])
    assert all(r[1] > r[0] for r in b[1:]), b
    bodies[body].append(b)


def cut_box(body, name, x0, x1, y0, y1, z0, z1):
    cmds.append({"command": "solid.box", "params": {
        "corner": [x0, y0, z0], "length": f"({x1}) - ({x0})", "width": f"({y1}) - ({y0})",
        "height": f"({z1}) - ({z0})", "operation": "cut", "name": name, "targets": [body]}})
    removed.append((ev(x1) - ev(x0)) * (ev(y1) - ev(y0)) * (ev(z1) - ev(z0)))


ap = math.pi * (P["SCREW_PILOT"] / 2) ** 2


def pilot(body, name, base, axis, depth_expr, depth):
    cmds.append({"command": "solid.cylinder", "params": {
        "diameter": "SCREW_PILOT", "height": depth_expr, "base": base, "axis": axis,
        "operation": "cut", "name": name, "targets": [body]}})
    removed.append(ap * depth)


def i_section(body, xc):
    x0, x1 = f"{xc} - CM_L/2", f"{xc} + CM_L/2"
    box(body, f"{body}_PadL", x0, x1, "Y_PAD", "Y_RAIL", "Z_RB", "Z_TOP")
    box(body, f"{body}_PadR", x0, x1, "-Y_RAIL", "-Y_PAD", "Z_RB", "Z_TOP")
    box(body, f"{body}_FlangeB", x0, x1, "-Y_PAD", "Y_PAD", "Z_RB", "Z_RB + CM_FLANGE_T")
    box(body, f"{body}_FlangeT", x0, x1, "-Y_PAD", "Y_PAD", "Z_TOP - CM_FLANGE_T", "Z_TOP")
    box(body, f"{body}_Web", f"{xc} - CM_WEB_T/2", f"{xc} + CM_WEB_T/2", "-Y_PAD", "Y_PAD",
        "Z_RB + CM_FLANGE_T", "Z_TOP - CM_FLANGE_T")


def rail_pilots(body, xc):
    for s, dx in (("a", "+"), ("b", "-")):
        pilot(body, f"{body}_RailL{s}", [f"{xc} {dx} CM_BOLT_DX", "Y_RAIL", "Z_RAILMID"], [0, -1, 0],
              "CM_PAD_T", P["CM_PAD_T"])
        pilot(body, f"{body}_RailR{s}", [f"{xc} {dx} CM_BOLT_DX", "-Y_RAIL", "Z_RAILMID"], [0, 1, 0],
              "CM_PAD_T", P["CM_PAD_T"])


# ---- CM_Front ----
i_section("CM_Front", "X_CMF")
rail_pilots("CM_Front", "X_CMF")

# ---- CM_Fifth ----
box("CM_Fifth", "CM_Fifth_Block", "X_CM5 - CM_L/2", "X_CM5 + CM_L/2", "-Y_RAIL", "Y_RAIL", "Z_RB", "Z_TOP")
for s, y0, y1 in (("L", "Y_CK1", "Y_CK1 + IDLER_CHEEK_T"), ("R", "Y_CK0 - IDLER_CHEEK_T", "Y_CK0")):
    box("CM_Fifth", f"Cheek{s}", "X_CM5 - CM_L/2", "X_CM5 + CM_L/2", y0, y1,
        "Z_IDL - IDLER_CHEEK_BELOW", "Z_RB")
rail_pilots("CM_Fifth", "X_CM5")
cmds.append({"command": "solid.cylinder", "params": {
    "diameter": "IDLER_PIN_HOLE", "height": "Y_CK1 - Y_CK0 + 2*IDLER_CHEEK_T",
    "base": ["X_CM5", "Y_CK0 - IDLER_CHEEK_T", "Z_IDL"], "axis": [0, 1, 0], "operation": "cut",
    "name": "IdlerPinHole", "targets": ["CM_Fifth"]}})
removed.append(math.pi * (P["IDLER_PIN_HOLE"] / 2) ** 2 * 2 * P["IDLER_CHEEK_T"])
k = 0
for sx in ("+", "-"):
    for sy in ("", "-"):
        pilot("CM_Fifth", f"CM_Fifth_FW{k}", [f"X_CM5 {sx} FW_MOUNT_DX", f"{sy}FW_MOUNT_DY", "Z_TOP"],
              [0, 0, -1], "PILOT_D", 6)
        k += 1

# ---- CM_Rear + light bar ----
i_section("CM_Rear", "X_CMR")
box("CM_Rear", "LightBar", "RAIL_REAR - LIGHTBAR_T", "RAIL_REAR", "-LIGHTBAR_W/2", "LIGHTBAR_W/2",
    "LIGHTBAR_Z0", "Z_TOP")
rail_pilots("CM_Rear", "X_CMR")
for s, sy in (("L", ""), ("R", "-")):
    yc = f"{sy}TAIL_LIGHT_Y"
    cut_box("CM_Rear", f"TailPocket{s}", "RAIL_REAR - LIGHTBAR_T",
            "RAIL_REAR - LIGHTBAR_T + LED_POCKET_DEPTH", f"{yc} - LED_POCKET/2", f"{yc} + LED_POCKET/2",
            "TAIL_LIGHT_Z - LED_POCKET/2", "TAIL_LIGHT_Z + LED_POCKET/2")
    cut_box("CM_Rear", f"TailLead{s}", "RAIL_REAR - LIGHTBAR_T + LED_POCKET_DEPTH", "RAIL_REAR",
            f"{yc} - LED_LEAD_SLOT_W/2", f"{yc} + LED_LEAD_SLOT_W/2",
            "TAIL_LIGHT_Z - LED_LEAD_SLOT_H/2", "TAIL_LIGHT_Z + LED_LEAD_SLOT_H/2")

scparams.write("crossmembers", cmds)

# ---- checks + expected numbers ----
assert P["LED_POCKET_DEPTH"] < P["LIGHTBAR_T"]
assert P["TAIL_LIGHT_Y"] - P["LED_POCKET"] / 2 > env["Y_RAIL"] + 3, "pocket lead slot must clear the rail"
assert abs(P["FW_MOUNT_DX"]) + P["SCREW_PILOT"] / 2 < P["CM_L"] / 2 - 1
total = 0.0
lo, hi = [1e9] * 3, [-1e9] * 3
for body, bl in bodies.items():
    for i, a in enumerate(bl):
        for b in bl[i + 1:]:
            ov = [min(a[j][1], b[j][1]) - max(a[j][0], b[j][0]) for j in (1, 2, 3)]
            assert min(ov) <= 1e-9, f"boxes overlap: {a[0]} / {b[0]}"
        total += (a[1][1] - a[1][0]) * (a[2][1] - a[2][0]) * (a[3][1] - a[3][0])
        for j in range(3):
            lo[j] = min(lo[j], a[j + 1][0]); hi[j] = max(hi[j], a[j + 1][1])
total -= sum(removed)
assert env["Z_IDL"] - P["IDLER_CHEEK_BELOW"] > 0 and P["IDLER_CHEEK_BELOW"] > P["IDLER_PIN_HOLE"] / 2 + 1.5
print(f"idler pin x {env['X_CM5']:.2f} z {env['Z_IDL']:.3f}; cheeks y {env['Y_CK0'] - P['IDLER_CHEEK_T']:.2f}..{env['Y_CK0']:.2f} and {env['Y_CK1']:.2f}..{env['Y_CK1'] + P['IDLER_CHEEK_T']:.2f}")
print(f"crossmember centers x: front {env['X_CMF']:.2f}, fifth {env['X_CM5']:.2f}, rear {env['X_CMR']:.2f}")
print(f"expect: 3 bodies, volume {total:.3f}, bbox {[round(v, 3) for v in lo]} - {[round(v, 3) for v in hi]}")
