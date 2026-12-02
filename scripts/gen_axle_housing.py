"""Rear axle housing + power divider -> cad/solidcraft/axle_housing.json (print plate),
axle_internals.json (spur gears + bearing sleeves plate) and axle_assembly.json (fit check)
(run: python -I scripts/gen_axle_housing.py)

One housing per rear axle, both axles identical. Housing frame: origin at the axle center,
X forward, Y left, Z up (the vehicle frame shifted to (X_Rk, 0, AXLE_Z)). The driveline runs at
y = DIFF_PINION_OFFSET.

Shape (one solid, then split on the plane z = 0, which holds the axle and pinion axes):
  drum      Y-axis cylinder AXLE_HSG_D around the diff carrier. Inside: a diamond (square turned
            45 deg about Y) around the carrier, so both halves print with 45 deg roofs instead of a
            wide vault, plus a round band where the ring gear sweeps.
  stubs     on the end walls, into the carrier's two 6700ZZ bearings (collar on the inner race);
            the housing clamps the carrier halves together.
  tubes     AXLE_TUBE_D out to bells holding two 6700ZZ per wheel end.
  nose      power divider ahead of the axle: pinion cavity, then a lip, a bearing, the spur gear
            pair (PD_T : PD_T, m PD_M, lower on the pinion shaft at z 0, upper on the input
            shaft at z PD_M*PD_T), a bearing, the front wall.
  ridge     carries the input shaft back over the diff to a bearing block at the rear
            (PD_HSG_REAR), where the interaxle shaft (axle 1) leaves.
  flanges   8 x M2.5 x 8 screws: pilot holes in the lower half, clearance in the upper.
Bearings at z 0 sit in half-pockets (clamped by the halves). The input-shaft bearings are in
closed bores in the upper half: pushed in from the gear cavity before the upper spur gear.

Shafts are 5 mm steel D-shaft; printed flanged sleeves (D-bore, OD = BRG_ID - BRG_SEAT_CLR) put
them in the 10 mm bearing bores and set the end play.
Print: upper half as built (split face down); lower half turned over (split face down).
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_diff_gears as G
import gen_diff_carrier as C

P = G.P
NAMES = C.NAMES + ["SHAFT_BORE", "SHAFT_PASS", "BRG_ID", "BRG_SEAT_CLR", "BRG_RACE_D", "BRG_LIP_HOLE",
                   "HSG_WALL", "HSG_END_GAP", "HSG_CAV_CLR", "HSG_GEAR_CLR", "AXLE_HSG_D", "AXLE_TUBE_D",
                   "AXLE_BELL_D", "HSG_FLANGE_DN", "HSG_FLANGE_UP", "PD_HSG_W", "PD_HSG_L", "PD_HSG_REAR",
                   "PD_M", "PD_T", "SPUR_FACE_W", "SLEEVE_FLANGE_T", "WHEEL_HUB_GAP", "TRACK_REAR_DUAL", "SLEEVE_W_EXT", "HUB_SET_DY", "M3_CLEAR",
                   "TIRE_W", "SCREW_PILOT", "SCREW_CLEAR", "DIFF_PINION_OFFSET"]
E = lambda v: f"{v:.6f} mm"

YP = P["DIFF_PINION_OFFSET"]
ZI = P["PD_M"] * P["PD_T"]                         # input shaft height above the axle
W = P["HSG_WALL"]
PKT = P["BRG_OD"] + 2 * P["FIT_PRESS"]             # bearing pocket
BW = P["BRG_W"]
SEAT = P["BRG_ID"] - P["BRG_SEAT_CLR"]             # stub / sleeve OD
FL = P["SLEEVE_FLANGE_T"]
RD = P["AXLE_HSG_D"] / 2
WI = C.ZC + P["HSG_END_GAP"]                       # end wall inner face
YD = WI + W                                        # drum end
DIA = C.R_C + P["HSG_CAV_CLR"]                     # diamond inscribed radius
RING_R = C.RI["od"] + P["HSG_CAV_CLR"]             # ring sweep
RING_Y0 = C.ZC - C.RI["zf"] - P["HSG_END_GAP"]     # ring band from here to WI (ring on +Y)
PX = C.PI["h"]                                     # pinion back face, ahead of the axle
PIN_R = C.PI["od"] + P["HSG_GEAR_CLR"]
SPUR_OD = P["PD_M"] * (P["PD_T"] + 2) / 2
GEAR_R = SPUR_OD + P["HSG_GEAR_CLR"]
# along X: pinion cavity .. lip .. bearing .. gear cavity (flange, gear, play, flange) .. bearing .. wall
X_LIP0 = PX + 0.5
X_B1 = X_LIP0 + 1.0                                # rear bearings (pinion P1, input I0)
X_GC0 = X_B1 + BW                                  # gear cavity
X_G0 = X_GC0 + FL                                  # spur gear faces
X_G1 = X_G0 + P["SPUR_FACE_W"]
X_GC1 = X_G1 + 0.2 + FL                            # front bearings (P2, I1)
X_FW = X_GC1 + BW                                  # front wall
X_NF = X_FW + 2.0                                  # nose front
assert abs(X_NF - P["PD_HSG_L"]) < 0.01, f"set PD_HSG_L to {X_NF:.3f}"
X_NOSE0 = 8.0                                      # nose box starts inside the drum
NZB = PIN_R + W                                    # nose bottom (below the axle)
NZT = ZI + GEAR_R + W                              # nose top
NY = P["PD_HSG_W"] / 2
X_RB = -P["PD_HSG_REAR"]                           # rear block
X_RB1 = X_RB + 8.0
RB_Y = 10.0
RB_ZT = ZI + PKT / 2 + W
RIDGE_Y = P["SHAFT_PASS"] / 2 + 2.5
RIDGE_ZT = ZI + P["SHAFT_PASS"] / 2 + 2.9
Y_END = (P["TRACK_REAR_DUAL"] - P["TIRE_W"]) / 2 - P["WHEEL_HUB_GAP"]   # tube end (bell face)
Y_BELL = Y_END - 2 * BW - 0.5
FDN, FUP = P["HSG_FLANGE_DN"], P["HSG_FLANGE_UP"]
SCREWS = [(sx * 11.0, sy * 22.0) for sx in (1, -1) for sy in (1, -1)] + \
         [(X_FW - 1.0, YP + s * (NY + 2.75)) for s in (1, -1)] + \
         [(X_RB + 4.0, YP + s * (RB_Y + 2.5)) for s in (1, -1)]

assert PKT / 2 * 2 < ZI, "upper and lower bearing pockets overlap"
assert RING_Y0 > YP + PKT / 2 - 0.5, "ring band runs into the pinion bearing pocket"


def cyl(name, base, axis, d, h, op="join", target="AxleHsg", body=None):
    p = {"diameter": E(d), "height": E(h), "base": base, "axis": axis, "operation": op, "name": name}
    if op == "new":
        p["body_name"] = body or name
    else:
        p["targets"] = [target]
    return {"command": "solid.cylinder", "params": p}


def box(name, x0, x1, y0, y1, z0, z1, op="join", target="AxleHsg", body=None):
    p = {"corner": [x0, y0, z0], "length": E(x1 - x0), "width": E(y1 - y0), "height": E(z1 - z0),
         "operation": op, "name": name}
    if op == "new":
        p["body_name"] = body or name
    else:
        p["targets"] = [target]
    return {"command": "solid.box", "params": p}


X, Y, Z = [1, 0, 0], [0, 1, 0], [0, 0, 1]


def housing():
    c = [cyl("Drum", [0, -YD, 0], Y, 2 * RD, 2 * YD, op="new", body="AxleHsg"),
         cyl("Tube", [0, -Y_BELL, 0], Y, P["AXLE_TUBE_D"], 2 * Y_BELL),
         cyl("BellL", [0, Y_BELL, 0], Y, P["AXLE_BELL_D"], Y_END - Y_BELL),
         cyl("BellR", [0, -Y_END, 0], Y, P["AXLE_BELL_D"], Y_END - Y_BELL),
         box("Nose", X_NOSE0, X_NF, YP - NY, YP + NY, -NZB, NZT),
         box("Ridge", X_RB1, X_NOSE0, YP - RIDGE_Y, YP + RIDGE_Y, 0, RIDGE_ZT),
         box("RearBlock", X_RB, X_RB1, YP - RB_Y, YP + RB_Y, 0, RB_ZT),
         box("TubeFlangeL", -14, 14, YD - 1, 26, -FDN, FUP),
         box("TubeFlangeR", -14, 14, -26, -(YD - 1), -FDN, FUP),
         box("NoseEarL", X_GC1, X_NF, YP + NY - 1, YP + NY + 5.5, -FDN, FUP),
         box("NoseEarR", X_GC1, X_NF, YP - NY - 5.5, YP - NY + 1, -FDN, FUP),
         box("RearEarL", X_RB, X_RB1, YP + RB_Y - 1, YP + RB_Y + 5, -FDN, FUP),
         box("RearEarR", X_RB, X_RB1, YP - RB_Y - 5, YP - RB_Y + 1, -FDN, FUP)]
    # ---- cavities ----
    c.append(box("CavDiamond", -DIA, DIA, -WI, WI, -DIA, DIA, op="new"))
    c.append({"command": "solid.move", "params": {"bodies": ["CavDiamond"], "axis": Y, "origin": [0, 0, 0],
                                                  "angle": "45 deg", "name": "TurnDiamond"}})
    c.append({"command": "solid.combine", "params": {"target": "AxleHsg", "tools": ["CavDiamond"], "operation": "cut",
                                                     "name": "CutDiamond"}})
    cut = lambda n, base, axis, d, h: cyl(n, base, axis, d, h, op="cut")
    c += [cut("RingBand", [0, RING_Y0, 0], Y, 2 * RING_R, WI - RING_Y0),
          cut("PinionCav", [X_NOSE0, YP, 0], X, 2 * PIN_R, X_LIP0 - X_NOSE0)]
    for zc, tag in ((0, "P"), (ZI, "I")):
        c += [cut(f"Lip{tag}", [X_LIP0 - 0.01, YP, zc], X, P["BRG_LIP_HOLE"], X_B1 - X_LIP0 + 0.02),
              cut(f"Brg{tag}1", [X_B1, YP, zc], X, PKT, BW + 0.01),
              cut(f"GearCav{tag}", [X_GC0, YP, zc], X, 2 * GEAR_R, X_GC1 - X_GC0),
              cut(f"Brg{tag}2", [X_GC1 - 0.01, YP, zc], X, PKT, BW + 0.01)]
    c += [cut("InputPass", [X_RB + BW - 0.01, YP, ZI], X, P["SHAFT_PASS"], X_NF - X_RB - BW + 1),
          cut("BrgI3", [X_RB - 1, YP, ZI], X, PKT, BW + 1),
          cut("WheelBrgL", [0, Y_BELL + 0.5, 0], Y, PKT, Y_END - Y_BELL),
          cut("WheelBrgR", [0, -Y_END - 0.5, 0], Y, PKT, Y_END - Y_BELL),
          # relief behind the inner wheel bearing: its inner race runs clear, and the wheel sleeve's flange sits here
          cut("WheelLipL", [0, Y_BELL - 0.5, 0], Y, P["BRG_LIP_HOLE"], 1.01),
          cut("WheelLipR", [0, -Y_BELL - 0.51, 0], Y, P["BRG_LIP_HOLE"], 1.01)]
    # ---- carrier bearing stubs (inner-race collar), then the axle bore through everything ----
    stub_tip = C.ZC - BW + 0.3
    for s, sg in (("L", 1), ("R", -1)):
        y_in = stub_tip if sg > 0 else -WI - 0.01
        c.append(cyl(f"Stub{s}", [0, y_in, 0], Y, SEAT, WI - stub_tip + 0.01))
        yc = C.ZC + 0.1 if sg > 0 else -WI - 0.01
        c.append(cyl(f"Collar{s}", [0, yc, 0], Y, P["BRG_RACE_D"], WI - C.ZC - 0.1 + 0.01))
    c.append(cut("AxleBore", [0, -Y_END - 1, 0], Y, P["DIFF_AXLE_HOLE"], 2 * Y_END + 2))
    # ---- screws: pilot through the flange, clearance above the split ----
    for i, (sx, sy) in enumerate(SCREWS):
        c.append(cut(f"Pilot{i}", [sx, sy, -FDN - 1], Z, P["SCREW_PILOT"], FDN + 1))
        c.append(cut(f"Clear{i}", [sx, sy, -0.01], Z, P["SCREW_CLEAR"], FUP + 1))
    # the split keeps the name on the +Z piece and gives body_names to the other
    c.append({"command": "solid.split_body", "params": {"body": "AxleHsg", "plane": "XY", "name": "SplitHalves",
                                                        "body_names": ["AxleHsgLower"]}})
    c.append({"command": "body.rename", "params": {"body": "AxleHsg", "name": "AxleHsgUpper"}})
    return c


# ---- spur gears and sleeves (print frame: axis Z, flange / gear on the bed) ----
SP_PTS, _ = G.outline(P["PD_T"], P["PD_M"], 1e-9, P["BEVEL_CLR"])


def spur(name, x0, y0, phase=0.0):
    pts = SP_PTS
    if phase:
        a = math.radians(phase)
        pts = [[x * math.cos(a) - y * math.sin(a), y * math.cos(a) + x * math.sin(a)] for x, y in pts]
    c = [{"command": "sketch.create", "params": {"plane": "XY", "name": f"{name}Sk"}},
         {"command": "sketch.line", "params": {"points": [[round(x + x0, 5), round(y + y0, 5)] for x, y in pts], "closed": True}},
         {"command": "sketch.finish", "params": {}},
         {"command": "solid.extrude", "params": {"sketch": f"{name}Sk", "profiles": [{"point": [x0 + 6, y0]}],
                                                 "distance": E(P["SPUR_FACE_W"]), "operation": "new",
                                                 "name": f"{name}Body", "body_name": name}}]
    bc, bv = G.bore_steps(name, "SHAFT_BORE", [x0, y0, 0], P["SPUR_FACE_W"])
    return c + bc, G.area(SP_PTS) * P["SPUR_FACE_W"] - bv


def set_hole_vol(rh, r_out, x_in_fn, n=4000):
    """Volume of a radial hole (radius rh, along X) through material between x_in(y) and sqrt(r_out^2 - y^2)."""
    v, dy = 0.0, 2 * rh / n
    for i in range(n):
        y = -rh + (i + 0.5) * dy
        v += 2 * math.sqrt(rh * rh - y * y) * max(0.0, math.sqrt(r_out * r_out - y * y) - x_in_fn(y)) * dy
    return v


def sleeve(name, x0, y0, body_len, hole_z=None):
    """Flanged sleeve. hole_z: a radial M3 clearance hole on the flat side (wheel sleeve: the hub set screw goes through it)."""
    c = [cyl(f"{name}Flange", [x0, y0, 0], Z, P["BRG_RACE_D"], FL, op="new", body=name),
         cyl(f"{name}Body", [x0, y0, FL - 0.01], Z, SEAT, body_len + 0.01, target=name)]
    h = FL + body_len
    bc, bv = G.bore_steps(name, "SHAFT_BORE", [x0, y0, 0], h)
    v = math.pi * (P["BRG_RACE_D"] / 2) ** 2 * FL + math.pi * (SEAT / 2) ** 2 * body_len - bv
    if hole_z is not None:
        f = G.d_flat_dist(P["SHAFT_BORE"])
        bc.append(cyl(f"{name}Set", [x0 + 1.0, y0, hole_z], X, P["M3_CLEAR"], SEAT / 2 + 1, op="cut", target=name))
        v -= set_hole_vol(P["M3_CLEAR"] / 2, SEAT / 2, lambda y: f)     # after the bore: the D-flat key would refill it
    return c + bc, v


SLEEVES = [("SleeveP", X_GC0 - PX, 1), ("SleeveS", BW, 4), ("SleeveW", 2 * BW + P["SLEEVE_W_EXT"], 2)]
W_HOLE_Z = FL + 2 * BW + P["HUB_SET_DY"]          # wheel sleeve: flange in the lip relief, set-screw hole in the hub   # name, body length, qty per axle


def internals_plate():
    c, v = [], 0.0
    for i, ph in enumerate((0.0, 0.0)):
        s, sv = spur(f"Spur{i + 1}", i * (2 * SPUR_OD + 4), 0, ph)
        c += s; v += sv
    x = 0.0
    for nm, L, q in SLEEVES:
        for k in range(q):
            s, sv = sleeve(f"{nm}{k + 1}", x, -(SPUR_OD + 12), L, W_HOLE_Z if nm == "SleeveW" else None)
            c += s; v += sv
            x += P["BRG_RACE_D"] + 3
    return c, v


# placement into the housing frame: print Z -> world axis; flange end first
def to_x(x0, y0, z0, sense=1):
    """print frame (axis +Z, base at origin) -> along +X (sense 1) or -X (sense -1) from (x0, y0, z0)."""
    if sense > 0:
        return [0, 0, 1, x0, 0, -1, 0, y0, 1, 0, 0, z0]
    return [0, 0, -1, x0, 0, 1, 0, y0, 1, 0, 0, z0]


def to_y(y0, sense=1):
    if sense > 0:
        return [1, 0, 0, 0, 0, 0, 1, y0, 0, -1, 0, 0]
    return [1, 0, 0, 0, 0, 0, -1, y0, 0, 1, 0, 0]


def bearing(name, mat_steps):
    """6700ZZ as a plain ring (OD BRG_OD, ID BRG_ID, BRG_W), built along +Z at the origin then moved."""
    return [cyl(f"{name}O", [0, 0, 0], Z, P["BRG_OD"], BW, op="new", body=name),
            cyl(f"{name}I", [0, 0, -1], Z, P["BRG_ID"], BW + 2, op="cut", target=name),
            {"command": "solid.move", "params": {"bodies": [name], "matrix": mat_steps, "name": f"Place{name}"}}]


def assembly():
    a, vg = C.diff_assembly()
    diff = ["CarrierA", "CarrierB", "Pinion", "SideA", "SideB", "Spider1", "Spider2"]
    a.append({"command": "solid.move", "params": {"bodies": diff, "axis": Z, "origin": [0, 0, 0], "angle": "180 deg",
                                                  "name": "DiffToVehicle"}})
    a += housing()
    # spur gears: gear x -> world +Z; the lower one has a tooth toward the upper (+Z), the upper a space toward -Z
    for nm, zc, ph in (("SpurP", 0.0, 0.0), ("SpurI", ZI, 180.0 / P["PD_T"])):
        s, _ = spur(nm, 0, 0, ph)
        a += s
        a.append({"command": "solid.move", "params": {"bodies": [nm], "matrix": [0, 0, 1, X_G0, 0, -1, 0, YP, 1, 0, 0, zc],
                                                      "name": f"Place{nm}"}})
    # sleeves (flange toward the gear) and bearings
    parts = []
    for zc, t in ((0.0, "P"), (ZI, "I")):
        rear_len = (X_GC0 - PX) if t == "P" else BW
        parts.append((f"Sl{t}1", rear_len, to_x(X_GC0 + FL, YP, zc, -1)))
        parts.append((f"Sl{t}2", BW, to_x(X_GC1 - FL, YP, zc, 1)))
    parts.append(("SlI3", BW, to_x(X_RB - FL, YP, ZI, 1)))
    # wheel sleeves: flange inward in the lip relief behind the inner bearing, body out into the hub
    parts.append(("SlWL", 2 * BW + P["SLEEVE_W_EXT"], to_y(Y_BELL, 1)))
    parts.append(("SlWR", 2 * BW + P["SLEEVE_W_EXT"], to_y(-Y_BELL, -1)))
    for nm, L, m in parts:
        s, _ = sleeve(nm, 0, 0, L, W_HOLE_Z if nm.startswith("SlW") else None)
        a += s
        a.append({"command": "solid.move", "params": {"bodies": [nm], "matrix": m, "name": f"Place{nm}"}})
    brg = [("BrP1", to_x(X_B1, YP, 0, 1)), ("BrP2", to_x(X_GC1, YP, 0, 1)), ("BrI1", to_x(X_B1, YP, ZI, 1)),
           ("BrI2", to_x(X_GC1, YP, ZI, 1)), ("BrI3", to_x(X_RB, YP, ZI, 1)),
           ("BrCA", to_y(C.ZC - BW, 1)), ("BrCB", to_y(-C.ZC, 1)),
           ("BrWL1", to_y(Y_END - 2 * BW, 1)), ("BrWL2", to_y(Y_END - BW, 1)),
           ("BrWR1", to_y(-Y_END, 1)), ("BrWR2", to_y(-Y_END + BW, 1))]
    for nm, m in brg:
        a += bearing(nm, m)
    return a


def main():
    h = housing()
    plate = h + [{"command": "solid.move", "params": {"bodies": ["AxleHsgLower"], "axis": X, "origin": [0, 0, 0],
                                                      "angle": "180 deg", "translate": [X_NF - X_RB + 8, 0, 0],
                                                      "name": "LowerToBed"}}]
    scparams.write("axle_housing", scparams.steps(NAMES) + plate)
    ic, iv = internals_plate()
    scparams.write("axle_internals", scparams.steps(NAMES) + ic)
    scparams.write("axle_assembly", scparams.steps(NAMES) + assembly())
    nb = 2 + sum(q for _, _, q in SLEEVES)
    print(f"drum r {RD} x +/-{YD:.2f}, diamond r {DIA}, ring band r {RING_R:.2f} y {RING_Y0:.2f}..{WI:.2f}")
    print(f"nose x {X_NOSE0}..{X_NF:.2f} y {YP - NY:.2f}..{YP + NY:.2f} z {-NZB:.2f}..{NZT:.2f}; rear block x {X_RB}..{X_RB1}"
          f" z ..{RB_ZT:.2f}; tube to y +/-{Y_END:.2f}")
    print(f"X: pinion back {PX:.2f} lip {X_LIP0:.2f} brg1 {X_B1:.2f} gear cav {X_GC0:.2f}..{X_GC1:.2f} gear {X_G0:.2f}..{X_G1:.2f}"
          f" brg2 ..{X_FW:.2f} front {X_NF:.2f}")
    print(f"ground clearance: drum {P['TIRE_OD'] / 2 - RD:.2f}, nose {P['TIRE_OD'] / 2 - NZB:.2f}; nose top above axle {NZT:.2f}"
          f" (world z {P['TIRE_OD'] / 2 + NZT:.2f})")
    print(f"shafts: pinion {X_FW - (PX - C.PI['zf'] + 1.0):.1f} long (pinion floor to front wall), input {X_NF - X_RB:.1f} + couplers,"
          f" axle ~{Y_END + 30 - 7:.0f} each (side gear to beyond the duals; set with the hubs)")
    print(f"expect axle_internals: {nb} bodies, volume {iv:.3f}")


if __name__ == "__main__":
    main()
