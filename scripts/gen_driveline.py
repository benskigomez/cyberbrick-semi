"""Driveline couplers, motor mount and axle hangers
-> cad/solidcraft/driveline_parts.json (PETG plate), coupler_spiders.json (TPU plate),
   driveline_assembly.json (fit check in the vehicle frame)
(run: python -I scripts/gen_driveline.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle. The driveline runs at
y = DIFF_PINION_OFFSET, z = Z_PROP (straight and level: motor shaft, propshaft, both input shafts).

Couplers: jaw couplings. Two PETG hubs (D-bore + M3 set screw onto the flat, 3 jaws each) with a
6-leg TPU spider between them: it takes small misalignment and softens shocks on the printed gears.
  C1  motor shaft (6 D) -> propshaft rod (5 D)
  C2  propshaft rod -> axle 1 input shaft
  C3  axle 1 input shaft (rear end) -> axle 2 input shaft (the interaxle)
The propshaft is a 5 mm D-shaft rod with a printed tube (PROP_D) over it for looks.

Motor mount: a crossmember plate between the rails, behind the gearbox face (M3 screws into the
gearbox, MOTOR_HOLES on MOTOR_HOLE_PCD, all VERIFY), with tabs screwed through the rails.
The JGB37-520 shaft is MOTOR_SHAFT_OFFSET off the gearbox center: the motor hangs below the shaft line.

Axle hangers (rigid v1, one each side of each rear axle): pads on the housing's tube flanges (the
two flange screws go through them, M2.5 x 12), a bridge over the tube and a web screwed through the
rail (2 x M2.5 x 10 at RAIL_HOLE_Z). Every piece is a prism across the frame, so a hanger prints on
its rail face with no supports.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_axle_housing as H

P = H.P
NAMES = H.NAMES + ["MOTOR_SHAFT_D", "MOTOR_SHAFT_FLAT", "MOTOR_SHAFT_L", "MOTOR_SHAFT_OFFSET", "MOTOR_HOLE_PCD",
                   "MOTOR_HOLES", "MOTOR_BOSS_D", "M3_CLEAR", "M3_PILOT", "MOTOR_PLATE_T", "COUPLER_D", "COUPLER_HUB_L",
                   "COUPLER_JAW_L", "COUPLER_GAP", "COUPLER_CLR", "COUPLER_SHAFT_GAP", "RAIL_HOLE_Z", "HANGER_W",
                   "HANGER_WEB_T", "PROP_D", "MOTOR_GB_D", "MOTOR_L", "FRAME_RAIL_GAP", "FRAME_RAIL_T",
                   "FRAME_RAIL_H", "RIDE_HEIGHT", "WHEELBASE", "TANDEM_SPACING", "FRONT_OVERHANG", "BBC",
                   "MOTOR_OUT_BEHIND_CAB", "TIRE_OD", "FIT_SLIDE"]
NAMES = list(dict.fromkeys(NAMES))
E = H.E
cyl, box = H.cyl, H.box
X, Y, Z = H.X, H.Y, H.Z

YP = P["DIFF_PINION_OFFSET"]
AXZ = P["TIRE_OD"] / 2
ZP = AXZ + P["PD_M"] * P["PD_T"]
X_R1 = -(P["WHEELBASE"] - P["TANDEM_SPACING"] / 2)
X_R2 = -(P["WHEELBASE"] + P["TANDEM_SPACING"] / 2)
XM = P["FRONT_OVERHANG"] - P["BBC"] - P["MOTOR_OUT_BEHIND_CAB"]      # gearbox output face
Z_MC = ZP - P["MOTOR_SHAFT_OFFSET"]                                  # gearbox / motor center
RAIL_IN = P["FRAME_RAIL_GAP"] / 2
Z_RAIL0 = P["RIDE_HEIGHT"]
Z_RAIL1 = Z_RAIL0 + P["FRAME_RAIL_H"]

CR = P["COUPLER_D"] / 2
LB, JL, G0 = P["COUPLER_HUB_L"], P["COUPLER_JAW_L"], P["COUPLER_GAP"]
CPL_L = 2 * LB + JL + G0
JAW_R0 = 3.75                                   # jaws and spider legs start here
CORE_R = 3.5                                    # spider core
JAW_R1 = CR - 0.1                               # jaws / legs stop just inside the hub OD (a jaw corner
                                                # exactly on the base edge circle breaks the kernel's join)
CLR_DEG = math.degrees(P["COUPLER_CLR"] / CR)
JAW_HALF = 18.0                                 # 3 jaws per hub, 36 deg each; 6 legs of 24 deg between
LEG_HALF = 12.0 - CLR_DEG
SG = P["COUPLER_SHAFT_GAP"]

# ---- coupler stations along X (vehicle frame) ----
XS = XM - P["MOTOR_SHAFT_L"]                    # motor shaft end
C1 = dict(a_base=(XS, XS + LB), b_base=(XS - JL - G0 - LB, XS - JL - G0), spider=XS - JL - 0.25)
XE = X_R1 + P["PD_HSG_L"] + SG + LB             # axle 1 input shaft front end
C2 = dict(a_base=(XE - LB, XE), b_base=(XE + JL + G0, XE + JL + G0 + LB), spider=XE + 0.25)
X1R = X_R1 - P["PD_HSG_REAR"] - P["SLEEVE_FLANGE_T"]       # axle 1 rear sleeve flange
X2F = X_R2 + P["PD_HSG_L"]                                   # axle 2 nose front
g3 = (X1R - X2F - CPL_L) / 2
C3 = dict(a_base=(X1R - g3 - LB, X1R - g3), b_base=(X2F + g3, X2F + g3 + LB), spider=X1R - g3 - LB - JL - 0.25)
ROD = (C2["b_base"][0], C1["b_base"][1])        # propshaft rod: C2 hub face .. C1 hub face
TUBE = (ROD[0] + LB + 1.5, ROD[1] - LB - 1.5)
assert g3 > 1.0, f"interaxle gap too small for the coupler ({g3:.2f})"


def arc(r, a0, a1, n):
    return [[r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), r * math.sin(math.radians(a0 + (a1 - a0) * i / n))]
            for i in range(n + 1)]


def sector(r0, r1, c, half, n=8):
    return arc(r1, c - half, c + half, n) + arc(r0, c + half, c - half, n)


def shoelace(pts):
    return abs(sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))) / 2


def d_bore(name, base, h, shaft_d, flat, bore_d):
    """D-bore up +Z from base (flat on the +X side). Returns steps, removed volume."""
    r = bore_d / 2
    f = flat - shaft_d / 2 + (bore_d - shaft_d) / 2
    c = [cyl(f"{name}Bore", base, Z, bore_d, h, op="cut", target=name),
         box(f"{name}DFlat", base[0] + f, base[0] + r + 1.0, base[1] - r - 0.3, base[1] + r + 0.3, base[2], base[2] + h,
             target=name)]
    return c, (math.pi * r * r - (r * r * math.acos(f / r) - f * math.sqrt(r * r - f * f))) * h, f


def hub(name, x0, y0, motor=False, phase=0.0):
    """Print frame: base on the bed (z 0..LB), jaws up (z LB..LB+JL). Steps, volume."""
    c = [cyl(f"{name}Base", [x0, y0, 0], Z, P["COUPLER_D"], LB, op="new", body=name),
         {"command": "sketch.create", "params": {"plane": "XY", "offset": E(LB), "name": f"{name}JawSk"}}]
    v = math.pi * CR ** 2 * LB
    for k in range(3):
        pts = sector(JAW_R0, JAW_R1, phase + 120 * k, JAW_HALF)
        c.append({"command": "sketch.line", "params": {"points": [[round(x + x0, 5), round(y + y0, 5)] for x, y in pts],
                                                       "closed": True}})
        v += shoelace(pts) * JL
    c.append({"command": "sketch.finish", "params": {}})
    prof = [{"point": [x0 + (JAW_R0 + JAW_R1) / 2 * math.cos(math.radians(phase + 120 * k)),
                       y0 + (JAW_R0 + JAW_R1) / 2 * math.sin(math.radians(phase + 120 * k))]} for k in range(3)]
    c.append({"command": "solid.extrude", "params": {"sketch": f"{name}JawSk", "profiles": prof, "distance": E(JL),
                                                     "operation": "join", "targets": [name], "name": f"{name}Jaws"}})
    if motor:
        bc, bv, f = d_bore(name, [x0, y0, 0], LB, P["MOTOR_SHAFT_D"], P["MOTOR_SHAFT_FLAT"], P["MOTOR_SHAFT_D"] + 0.15)
    else:
        bc, bv, f = d_bore(name, [x0, y0, 0], LB, P["SHAFT_D"], P["SHAFT_FLAT"], P["SHAFT_BORE"])
    c += bc
    v -= bv
    # M3 set screw onto the flat, between two jaws' roots (the flat faces +X; jaws at phase, +-120)
    c.append(cyl(f"{name}SetScrew", [x0 + f, y0, LB / 2], X, P["M3_PILOT"], CR - f + 1, op="cut", target=name))
    rs = P["M3_PILOT"] / 2
    v -= math.pi * rs * rs * (math.sqrt(CR ** 2 - rs ** 2 / 2) - f)       # ends: flat plane, outer cylinder (approx.)
    return c, v


def spider(name, x0, y0):
    # one outline: 6 legs (r CORE_R..CR) joined by arcs of the core
    pts = []
    for k in range(6):
        c = 30 + 60 * k
        pts += arc(CORE_R, c - 60 + LEG_HALF, c - LEG_HALF, 6)
        pts += arc(JAW_R1, c - LEG_HALF, c + LEG_HALF, 6)
    pts = [[round(x + x0, 5), round(y + y0, 5)] for x, y in pts]
    h = JL
    c = [{"command": "sketch.create", "params": {"plane": "XY", "name": f"{name}Sk"}},
         {"command": "sketch.line", "params": {"points": pts, "closed": True}},
         {"command": "sketch.finish", "params": {}},
         {"command": "solid.extrude", "params": {"sketch": f"{name}Sk", "profiles": [{"point": [x0, y0]}], "distance": E(h),
                                                 "operation": "new", "name": f"{name}Body", "body_name": name}}]
    return c, shoelace(pts) * h


def prop_tube(name, x0, y0):
    L = TUBE[1] - TUBE[0]
    c = [cyl(f"{name}Body", [x0, y0, 0], Z, P["PROP_D"], L, op="new", body=name)]
    bc, bv, _ = d_bore(name, [x0, y0, 0], L, P["SHAFT_D"], P["SHAFT_FLAT"], P["SHAFT_BORE"])
    return c + bc, math.pi * (P["PROP_D"] / 2) ** 2 * L - bv


# ---- motor mount plate (vehicle frame) ----
PL_X0, PL_X1 = XM - P["MOTOR_PLATE_T"], XM
PL_Y = RAIL_IN - P["FIT_SLIDE"]
PL_Z0, PL_Z1 = Z_MC - P["MOTOR_HOLE_PCD"] / 2 - 4.5, Z_RAIL1 - 2
TAB_T, TAB_L = 6.0, 16.0
TAB_Z0, TAB_Z1 = Z_RAIL0 + 2, Z_RAIL1 - 2
TAB_HOLES = [(PL_X0 + TAB_L - 6, P["RAIL_HOLE_Z"] - 5), (PL_X0 + TAB_L - 6, P["RAIL_HOLE_Z"] + 5)]
TOP_PILOT_DEPTH = 7.0                              # electronics tray screws (M2.5 x 10) down into the tab tops
TRAY_PILOTS = [(PL_X0 + 5, s * (PL_Y - TAB_T / 2)) for s in (1, -1)]


def motor_plate():
    n = "MotorMount"
    c = [box(f"{n}Plate", PL_X0, PL_X1, -PL_Y, PL_Y, PL_Z0, PL_Z1, op="new", body=n),
         box(f"{n}TabL", PL_X0, PL_X0 + TAB_L, PL_Y - TAB_T, PL_Y, TAB_Z0, TAB_Z1, target=n),
         box(f"{n}TabR", PL_X0, PL_X0 + TAB_L, -PL_Y, -PL_Y + TAB_T, TAB_Z0, TAB_Z1, target=n),
         cyl(f"{n}Boss", [PL_X0 - 1, YP, ZP], X, P["MOTOR_BOSS_D"] + 1, P["MOTOR_PLATE_T"] + 2, op="cut", target=n)]
    v = ((PL_X1 - PL_X0) * 2 * PL_Y * (PL_Z1 - PL_Z0) + 2 * (TAB_L - P["MOTOR_PLATE_T"]) * TAB_T * (TAB_Z1 - TAB_Z0)
         - math.pi * ((P["MOTOR_BOSS_D"] + 1) / 2) ** 2 * P["MOTOR_PLATE_T"])
    for k in range(int(P["MOTOR_HOLES"])):
        a = math.radians(30 + 60 * k)
        y, z = YP + P["MOTOR_HOLE_PCD"] / 2 * math.cos(a), Z_MC + P["MOTOR_HOLE_PCD"] / 2 * math.sin(a)
        c.append(cyl(f"{n}M3_{k}", [PL_X0 - 1, y, z], X, P["M3_CLEAR"], P["MOTOR_PLATE_T"] + 2, op="cut", target=n))
        v -= math.pi * (P["M3_CLEAR"] / 2) ** 2 * P["MOTOR_PLATE_T"]
    for i, (hx, hz) in enumerate(TAB_HOLES):
        for s, y0 in (("L", PL_Y - TAB_T - 1), ("R", -PL_Y - 1)):
            c.append(cyl(f"{n}Rail{s}{i}", [hx, y0, hz], Y, P["SCREW_PILOT"], TAB_T + 2, op="cut", target=n))
            v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * TAB_T
    for i, (x, y) in enumerate(TRAY_PILOTS):
        c.append(cyl(f"{n}Top{i}", [x, y, TAB_Z1 - TOP_PILOT_DEPTH], Z, P["SCREW_PILOT"], TOP_PILOT_DEPTH + 1, op="cut", target=n))
        v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * TOP_PILOT_DEPTH
    return c, v


# ---- axle hanger (housing frame: origin at the axle center) ----
HW = P["HANGER_W"] / 2
HY0, HY1 = 19.0, RAIL_IN                         # across the frame
FL_TOP = P["HSG_FLANGE_UP"]                      # housing flange top
TUBE_TOP = P["AXLE_TUBE_D"] / 2
BR0, BR1 = TUBE_TOP + 0.5, TUBE_TOP + 4.5        # bridge over the tube
WEB_T = P["HANGER_WEB_T"]
WEB_Z1 = Z_RAIL1 - 2 - AXZ
RAIL_HZ = P["RAIL_HOLE_Z"] - AXZ
PAD_X0 = TUBE_TOP + 0.5
SCR = [(sx * 11.0, 22.0) for sx in (1, -1)]      # the housing's tube-flange screws (gen_axle_housing.SCREWS)
assert all((abs(a), abs(b)) == (11.0, 22.0) for a, b in H.SCREWS[:4])
assert PAD_X0 + 0.5 < 11.0 - P["SCREW_CLEAR"] / 2 + 1.5 and HW > 11.0 + 2.75


def hanger(name, side):
    s = side
    yy = lambda a, b: (a, b) if s > 0 else (-b, -a)
    y0, y1 = yy(HY0, HY1)
    wy0, wy1 = yy(HY1 - WEB_T, HY1)
    c = [box(f"{name}PadF", PAD_X0, HW, y0, y1, FL_TOP, BR0, op="new", body=name),
         box(f"{name}PadR", -HW, -PAD_X0, y0, y1, FL_TOP, BR0, target=name),
         box(f"{name}Bridge", -HW, HW, y0, y1, BR0, BR1, target=name),
         box(f"{name}Web", -HW, HW, wy0, wy1, BR1, WEB_Z1, target=name)]
    v = (2 * (HW - PAD_X0) * (BR0 - FL_TOP) + 2 * HW * (BR1 - BR0)) * (HY1 - HY0) + 2 * HW * WEB_T * (WEB_Z1 - BR1)
    for i, (sx, sy) in enumerate(SCR):
        c.append(cyl(f"{name}Screw{i}", [sx, s * sy, FL_TOP - 1], Z, P["SCREW_CLEAR"], BR0 - FL_TOP + 2, op="cut", target=name))
        c.append(cyl(f"{name}Head{i}", [sx, s * sy, BR0], Z, 5.5, BR1 - BR0 + 1, op="cut", target=name))
        v -= math.pi * ((P["SCREW_CLEAR"] / 2) ** 2 * (BR0 - FL_TOP) + 2.75 ** 2 * (BR1 - BR0))
    for i, hx in enumerate((8.0, -8.0)):
        c.append(cyl(f"{name}Rail{i}", [hx, wy0 - 1, RAIL_HZ], Y, P["SCREW_PILOT"], WEB_T + 2, op="cut", target=name))
        v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * WEB_T
    return c, v


def move(bodies, matrix, name):
    return {"command": "solid.move", "params": {"bodies": bodies, "matrix": matrix, "name": name}}


def petg_plate():
    """One truck's PETG parts: motor mount, 4 hangers, 6 hubs, prop tube."""
    c, v = [], 0.0
    s, sv = motor_plate(); c += s; v += sv
    # plate face (x = PL_X0) on the bed: Xp = -(z - PL_Z1), Yp = y, Zp = x - PL_X0
    c.append(move(["MotorMount"], [0, 0, -1, PL_Z1, 0, 1, 0, 0, 1, 0, 0, -PL_X0], "MotorMountToBed"))
    for i, (side, tag) in enumerate(((1, "L1"), (1, "L2"), (-1, "R1"), (-1, "R2"))):
        nm = f"Hanger{tag}"
        s, sv = hanger(nm, side); c += s; v += sv
        xo, yo = 70 + 36 * i, 0
        if side > 0:    # rail face y = RAIL_IN on the bed: Xp = x, Yp = z, Zp = RAIL_IN - y
            m = [1, 0, 0, xo, 0, 0, 1, yo, 0, -1, 0, RAIL_IN]
        else:           # Xp = x, Yp = -z, Zp = y + RAIL_IN
            m = [1, 0, 0, xo, 0, 0, -1, yo + 50, 0, 1, 0, RAIL_IN]
        c.append(move([nm], m, f"{nm}ToBed"))
    for i in range(6):
        s, sv = hub("HubM" if i == 0 else f"Hub5_{i}", -20 + 20 * i, -55, motor=(i == 0)); c += s; v += sv
    s, sv = prop_tube("PropTube", 110, -55); c += s; v += sv
    return c, v, 12


def tpu_plate():
    c, v = [], 0.0
    for i in range(3):
        s, sv = spider(f"Spider{i + 1}", 20 * i, 0); c += s; v += sv
    return c, v


def to_x(x0, sense):
    return H.to_x(x0, YP, ZP, sense)


def assembly(rails=True):
    """Vehicle frame: (placeholder) rails, both axle housings, motor stand-in, mount, hangers, couplers, prop tube."""
    a = H.housing()
    a.append({"command": "solid.move", "params": {"bodies": ["AxleHsgUpper", "AxleHsgLower"], "translate": [X_R1, 0, AXZ],
                                                  "name": "HsgToR1"}})
    a.append({"command": "solid.move", "params": {"bodies": ["AxleHsgUpper", "AxleHsgLower"], "translate": [X_R2 - X_R1, 0, 0],
                                                  "copy": True, "body_names": ["AxleHsgUpperR2", "AxleHsgLowerR2"],
                                                  "name": "HsgCopyR2"}})
    x_rear = -(P["WHEELBASE"] + P["TANDEM_SPACING"] / 2 + 64)
    for s, y0 in ((("L", RAIL_IN), ("R", -RAIL_IN - P["FRAME_RAIL_T"])) if rails else ()):
        a.append(box(f"Rail{s}", x_rear, -100, y0, y0 + P["FRAME_RAIL_T"], Z_RAIL0, Z_RAIL1, op="new"))
    a.append(cyl("MotorGB", [XM, YP, Z_MC], X, P["MOTOR_GB_D"], P["MOTOR_L"], op="new"))
    s, _ = motor_plate(); a += s
    for x_ax, tag in ((X_R1, "1"), (X_R2, "2")):
        for side, st in ((1, "L"), (-1, "R")):
            nm = f"Hanger{st}{tag}"
            s, _ = hanger(nm, side); a += s
            a.append({"command": "solid.move", "params": {"bodies": [nm], "translate": [x_ax, 0, AXZ], "name": f"Place{nm}"}})
    for cn, cp, motor_end in (("C1", C1, True), ("C2", C2, False), ("C3", C3, False)):
        ha, hb = f"{cn}HubA", f"{cn}HubB"
        s, _ = hub(ha, 0, 0, motor=motor_end); a += s
        s, _ = hub(hb, 0, 0, phase=60.0); a += s
        s, _ = spider(f"{cn}Spider", 0, 0); a += s
        # A: jaws toward -X for C1, toward +X for C2/C3 -- choose by which base is forward
        if cp["a_base"][0] > cp["b_base"][0]:       # A is forward: jaws point -X
            ma, mb = to_x(cp["a_base"][1], -1), to_x(cp["b_base"][0], 1)
        else:
            ma, mb = to_x(cp["a_base"][0], 1), to_x(cp["b_base"][1], -1)
        a += [move([ha], ma, f"Place{ha}"), move([hb], mb, f"Place{hb}"), move([f"{cn}Spider"], to_x(cp["spider"], 1), f"Place{cn}Spider")]
    s, _ = prop_tube("PropTube", 0, 0); a += s
    a.append(move(["PropTube"], to_x(TUBE[0], 1), "PlacePropTube"))
    return a


def main():
    pc, pv, nb = petg_plate()
    scparams.write("driveline_parts", scparams.steps(NAMES) + pc)
    tc, tv = tpu_plate()
    scparams.write("coupler_spiders", scparams.steps(NAMES) + tc)
    scparams.write("driveline_assembly", scparams.steps(NAMES) + assembly())
    print(f"motor: face x {XM}, shaft end {XS}, gearbox center z {Z_MC} (body z {Z_MC - P['MOTOR_GB_D'] / 2:.1f}.."
          f"{Z_MC + P['MOTOR_GB_D'] / 2:.1f}); plate x {PL_X0}..{PL_X1} z {PL_Z0:.1f}..{PL_Z1}")
    print(f"coupler length {CPL_L}; C1 {C1}; C2 {C2}; C3 {C3} (gap {g3:.2f})")
    print(f"cut lengths: propshaft rod {ROD[1] - ROD[0]:.1f} (x {ROD[0]:.2f}..{ROD[1]:.2f}), tube {TUBE[1] - TUBE[0]:.2f}; "
          f"axle 1 input {XE - C3['a_base'][0]:.2f}; axle 2 input {C3['b_base'][1] - (X_R2 - P['PD_HSG_REAR'] - P['SLEEVE_FLANGE_T']):.2f}")
    print(f"expect driveline_parts: {nb} bodies, volume {pv:.3f}")
    print(f"expect coupler_spiders: 3 bodies, volume {tv:.3f}")


if __name__ == "__main__":
    main()
