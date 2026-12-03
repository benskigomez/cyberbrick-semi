"""Tandem fenders: one full-length fender over each side's rear duals, both axles
-> cad/solidcraft/rear_fenders.json (print plate: left and right fenders on their outer edges)
   rear_fenders_assembly.json (vehicle-frame fit check: the whole truck, fifth wheel and the fenders)
(run: python -I scripts/gen_rear_fenders.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

Classic full tandem fender: a 2.5 thick sheet over both rear axles, curving round each axle's tyres with
3.5 clearance and flat between them (top z 81, under the fifth wheel plate and the sleeper floor). The
front end turns down ahead of axle 1 (35 deg), the rear end behind axle 2 (50 deg, above the mud flap's
hanger). It spans the duals (y 47..95).

Support: a web drops from the fender's flat between the two axles' tyres to a mount plate on the rail's
outer face, just behind the fifth wheel bracket leg. Mounting, no glue: 2 x M2.5 x 8 from between the
rails through the rail into blind pilots in the plate (the frame generator adds the rail holes).

Prints on the fender's outer edge (the side profile stands up as an extrusion, the web rises from the
bed with it; the mount plate overhangs the web by 2-4 only). PETG (black or body colour).
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_driveline as D

P = FA.P
H = FA.H
E = H.E
NAMES = list(dict.fromkeys(FA.NAMES + ["RFENDER_CLR", "RFENDER_T", "RFENDER_Y0", "RFENDER_Y1", "RFENDER_FRONT_DEG",
                                       "RFENDER_REAR_DEG", "SCREW_PILOT", "RAIL_HOLE_Z", "TIRE_OD"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z

X1, X2 = D.X_R1, D.X_R2                             # axle 1 (front), axle 2 (rear)
ZA = D.AXZ
RT = P["TIRE_OD"] / 2
RI = RT + P["RFENDER_CLR"]
RO = RI + P["RFENDER_T"]
FY0, FY1 = P["RFENDER_Y0"], P["RFENDER_Y1"]
AF, AR = math.radians(P["RFENDER_FRONT_DEG"]), math.radians(P["RFENDER_REAR_DEG"])
ROUT = D.RAIL_IN + P["FRAME_RAIL_T"]                # 35
# web and rail plate, between the axles' tyres and behind the fifth wheel bracket leg
WEB_X = (-380.0, -374.0)
PL_X = (-384.0, -372.0)
PT = 6.0
PZ0, PZ1 = D.Z_RAIL0 + 1, D.Z_RAIL1 - 4
ZH = P["RAIL_HOLE_Z"]
SCREW_X = [-381.0, -375.0]
RAIL_HOLES = [(x, ZH) for x in SCREW_X]
SCR_DEPTH = 5.0                                     # M2.5 x 8: 4 rail + 4 thread


def pt(xc, r, a, front):
    """Point at radius r, angle a above horizontal, ahead of (front) or behind the axle at xc."""
    return (xc + (1 if front else -1) * r * math.cos(a), ZA + r * math.sin(a))


def profile_cmds(nm, ym, w, op, target):
    """Side profile (x, z) as lines + 3-point arcs on an XZ sketch ((u, v) -> (x, -z)), extruded +-w/2 about ym."""
    q = lambda p: [round(p[0], 5), round(-p[1], 5)]
    am1, am2 = (AF + math.pi / 2) / 2, (math.pi / 2 + AR) / 2
    pf_o, pf_i = pt(X1, RO, AF, True), pt(X1, RI, AF, True)
    pr_o, pr_i = pt(X2, RO, AR, False), pt(X2, RI, AR, False)
    t1_o, t1_i, t2_o, t2_i = (X1, ZA + RO), (X1, ZA + RI), (X2, ZA + RO), (X2, ZA + RI)
    sk = f"{nm}Sk"
    c = [{"command": "sketch.create", "params": {"plane": "XZ", "offset": E(ym), "name": sk}},
         {"command": "sketch.arc.three_point", "params": {"start": q(pf_o), "through": q(pt(X1, RO, am1, True)),
                                                          "end": q(t1_o)}},
         {"command": "sketch.line", "params": {"points": [q(t1_o), q(t2_o)], "closed": False}},
         {"command": "sketch.arc.three_point", "params": {"start": q(t2_o), "through": q(pt(X2, RO, am2, False)),
                                                          "end": q(pr_o)}},
         {"command": "sketch.line", "params": {"points": [q(pr_o), q(pr_i)], "closed": False}},
         {"command": "sketch.arc.three_point", "params": {"start": q(pr_i), "through": q(pt(X2, RI, am2, False)),
                                                          "end": q(t2_i)}},
         {"command": "sketch.line", "params": {"points": [q(t2_i), q(t1_i)], "closed": False}},
         {"command": "sketch.arc.three_point", "params": {"start": q(t1_i), "through": q(pt(X1, RI, am1, True)),
                                                          "end": q(pf_i)}},
         {"command": "sketch.line", "params": {"points": [q(pf_i), q(pf_o)], "closed": False}},
         {"command": "sketch.finish", "params": {}}]
    p = {"sketch": sk, "distance": E(w), "direction": "symmetric", "operation": op, "name": nm}
    if op == "new":
        p["body_name"] = target
    else:
        p["targets"] = [target]
    c.append({"command": "solid.extrude", "params": p})
    return c


def profile_area():
    sec = lambda a: (RO * RO - RI * RI) / 2 * a
    return sec(math.pi / 2 - AF) + sec(math.pi / 2 - AR) + (X1 - X2) * (RO - RI)


def fender(nm):
    """Left fender in the vehicle frame."""
    c = profile_cmds(f"{nm}Sheet", (FY0 + FY1) / 2, FY1 - FY0, "new", nm)
    z_top_in = ZA + RI
    c.append(box(f"{nm}Web", WEB_X[0], WEB_X[1], ROUT + PT - 0.5, FY1, PZ0, z_top_in + 0.5, target=nm))
    c.append(box(f"{nm}Plate", PL_X[0], PL_X[1], ROUT + 0.1, ROUT + 0.1 + PT, PZ0, PZ1, target=nm))
    for k, x in enumerate(SCREW_X):
        c.append(cyl(f"{nm}Pilot{k}", [x, ROUT - 0.9, ZH], Y, P["SCREW_PILOT"], SCR_DEPTH + 1, op="cut", target=nm))
    v = profile_area() * (FY1 - FY0) + (WEB_X[1] - WEB_X[0]) * (FY1 - ROUT - PT + 0.5) * (z_top_in + 0.5 - PZ0) \
        + (PL_X[1] - PL_X[0]) * PT * (PZ1 - PZ0) - (WEB_X[1] - WEB_X[0]) * 0.5 * (PZ1 - PZ0) \
        - (WEB_X[1] - WEB_X[0]) * (FY1 - FY0) * 0.5 \
        - len(SCREW_X) * math.pi * (P["SCREW_PILOT"] / 2) ** 2 * SCR_DEPTH
    return c, v


def parts():
    c, _ = fender("RearFenderL")
    c.append({"command": "solid.mirror", "params": {"bodies": ["RearFenderL"], "plane": "XZ", "combine": False,
                                                    "body_name": "RearFenderR", "name": "RearFenderMirror"}})
    return c


def checks():
    import gen_frame as F
    import gen_fifth_wheel as W
    import gen_fuel_tank as TK
    import gen_mud_flaps as MF
    import gen_body_cab as GB
    # web between the 2 axles' tyres, plate behind the fifth wheel leg, screw heads clear of other rail screws
    assert X2 + RT + 3 < WEB_X[0] and WEB_X[1] < X1 - RT - 3
    assert PL_X[1] < W.XP - W.LL - 0.3 and PL_X[0] > X2 + RT - 50
    for x, z in F.HOLES + F.RIVETS:
        if (x, z) not in RAIL_HOLES:
            assert not (PL_X[0] - 3 < x < PL_X[1] + 3), (x, z)
    assert SCR_DEPTH < PT - 0.5 and 8 - P["FRAME_RAIL_T"] <= SCR_DEPTH and PZ0 + 2 < ZH < PZ1 - 2
    # top under the sleeper floor and the fifth wheel brackets' tops; ends clear of the fuel tank and the
    # mud flap's hanger arm; inner edge outboard of the fifth wheel bracket
    assert ZA + RO < GB.Z0 - 2 and ZA + RO < D.Z_RAIL1 + 0.5
    assert pt(X1, RO, AF, True)[0] < TK.XT0 - 5
    xr, zr = pt(X2, RO, AR, False)
    assert xr > MF.ARM_X1 + 3 or zr < MF.ARM_Z0 - 2
    assert FY0 > W.YO + 3 and FY1 >= 92.5 and (X1 + RO * math.cos(AF)) - (X2 - RO * math.cos(AR)) <= P["PRINT_BED"]


def plate():
    checks()
    c = parts()
    mv = lambda b, m: {"command": "solid.move", "params": {"bodies": [b], "matrix": m, "name": f"{b}ToBed"}}
    x0 = X2 - RO * math.cos(AR)
    # left on its outer edge (y = FY1 down): x' = x + tx, y' = z + ty, z' = -y + FY1
    c.append(mv("RearFenderL", [1, 0, 0, 10 - x0, 0, 0, 1, 10 - PZ0, 0, -1, 0, FY1]))
    # right (outer edge y = -FY1): x' = x + tx, y' = -z + ty, z' = y + FY1
    c.append(mv("RearFenderR", [1, 0, 0, 10 - x0, 0, 0, -1, 40 + ZA + RO, 0, 1, 0, FY1]))
    return c


def assembly():
    import gen_grab_handles as GH
    import gen_fifth_wheel as FW
    fw = (FW.top_plate()[1] + FW.lock_bar()[1] + FW.keeper()[1] + FW.handle()[1] + FW.bracket("FWBracketL")[0]
          + FW.bracket("FWBracketR")[0] + [FW.turn_right("FWBracketR")])
    return GH.assembly() + fw + parts()


def all_names():
    import gen_grab_handles as GH
    import gen_fifth_wheel as FW
    return list(dict.fromkeys(GH.all_names() + FW.NAMES + NAMES))


def main():
    c = plate()
    scparams.write("rear_fenders", scparams.steps(NAMES) + c)
    scparams.write("rear_fenders_assembly", scparams.steps(all_names()) + assembly())
    _, v = fender("x")
    print(f"tandem fenders x {X2 - RO * math.cos(AR):.1f}..{X1 + RO * math.cos(AF):.1f}, top z {ZA + RO}, y {FY0}..{FY1}; "
          f"rail holes {RAIL_HOLES}")
    print(f"expect rear_fenders: 2 bodies, ~{v:.0f} each (estimate)")


if __name__ == "__main__":
    main()
