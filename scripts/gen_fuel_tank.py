"""Fuel tanks (both sides, behind the step boxes, under the sleeper)
-> cad/solidcraft/fuel_tank.json (print plate: left and right tanks standing on their rear ends)
   fuel_tank_assembly.json (vehicle-frame fit check: frame, driveline, rear axles and wheels, battery box,
   electronics bay, cab, tank)
(run: python -I scripts/gen_fuel_tank.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

The right tank is the left one mirrored (cap outboard), behind the right step box. Each is a round
tank like the classic long-nose trucks carry: 46 diameter, 88 long, from x -190 (finger room
behind the step box's red disconnect handle, which ends at x -177) back to x -278 (the first rear tyre
starts at x -290.5). Its top is level with the step box top, just under the sleeper floor; its inner side
merges into a 4.5 mm mounting plate lying flat on the rail's outer face. 2 x M2.5 x 8 from inside the
rail (heads hidden between the rails) thread into pilots in the plate; pockets in the plate clear the
splice screw heads and rivets already on the rail.

Scale detail: rolled end beads, 2 hold-down straps with their brackets down the plate, a filler cap
on the upper outer shoulder, a drain plug underneath. Solid: print with sparse infill.

Prints standing on its rear end (axis vertical): beads and straps are 0.7 ledges, the cap is at 45 deg.
PLA (body colour or aluminium grey).
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_battery_box as BB
import gen_driveline as D

P = FA.P
H = FA.H
E = H.E
NAMES = list(dict.fromkeys(BB.NAMES + [
    "FUEL_TANK_D", "FUEL_TANK_X1", "FUEL_TANK_L", "FUEL_TANK_PLATE_T", "SCREW_PILOT", "SCREW_CLEAR",
    "TIRE_OD", "WHEELBASE", "TANDEM_SPACING"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z

TD = P["FUEL_TANK_D"]
TR = TD / 2
XT1 = P["FUEL_TANK_X1"]
XT0 = XT1 - P["FUEL_TANK_L"]
PT = P["FUEL_TANK_PLATE_T"]
Y_RAIL = BB.Y_RAIL                                   # rail outer face (35)
Y_PL = Y_RAIL + PT                                   # plate outer face
YC = Y_PL + TR - 2.0                                 # tank axis: the shell sinks 2 into the plate
ZC = BB.Z_TOP - TR                                   # top level with the step box top
PZ0, PZ1 = D.Z_RAIL0, BB.Z_TOP                       # plate over the rail height
BEAD_W, BEAD_P = 2.5, 0.7                            # end beads and straps: width, proud
STRAP_W = 4.0
STRAPS = [XT1 - 12, XT0 + 12]
ZH = P["RAIL_HOLE_Z"]
SCREW_X = [XT1 - 24, XT1 - 50]
RAIL_HOLES = [(x, ZH) for x in SCREW_X]
PILOT_DEPTH = PT + 2.0                               # into the plate and the tank shell
CAP_D, CAP_H = 8.0, 2.5
CAP_X = XT1 - 22
DRAIN_D, DRAIN_H = 4.0, 1.5
HEAD_D, HEAD_H = 4.7, 1.5                            # M2.5 BHCS head (ISO 7380)

# screws: out of the halved splices and the motor plate tabs (inside the rail)
LAPS = [(P[k] - P["RAIL_LAP"] / 2, P[k] + P["RAIL_LAP"] / 2) for k in ("RAIL_SPLIT_1", "RAIL_SPLIT_2")]
for x in SCREW_X:
    assert all(not (a - P["SCREW_CLEAR"] / 2 - 1 < x < b + P["SCREW_CLEAR"] / 2 + 1) for a, b in LAPS), x
    assert not (BB.MOTOR_TAB[0] < x < BB.MOTOR_TAB[1]), x
    assert XT0 + 3 < x < XT1 - 3


def reliefs():
    """Bolt heads and rivets already on the left rail's outer face under the plate."""
    import gen_frame as F
    out = []
    for x, z in F.HOLES:
        if (x, z) in RAIL_HOLES:
            continue
        if XT0 - HEAD_D / 2 - 0.5 < x < XT1 - 4 + HEAD_D / 2 + 0.5:
            out.append(("H", x, z, HEAD_D + 0.9, HEAD_H + 0.4))
    for x, z in F.RIVETS:
        if XT0 - 2 < x < XT1 - 4 + 2:
            out.append(("R", x, z, P["RIVET_D"] + 1.0, P["RIVET_H"] + 0.4))
    for k, x, z, d, h in out:
        assert XT0 + 5 < x - d / 2 and x + d / 2 < XT1 - 5, f"rail {k} at x {x} under a plate end"
        assert h < PT - 1
    return out


def seg_area(r, d):
    """Area of the circle (radius r) on the far side of a chord at distance d from the centre."""
    if d >= r:
        return 0.0
    return r * r * math.acos(d / r) - d * math.sqrt(r * r - d * d)


def tank():
    nm = "FuelTankL"
    L = XT1 - XT0
    c = [cyl(f"{nm}Shell", [XT0, YC, ZC], X, TD, L, op="new", body=nm)]
    v = math.pi * TR ** 2 * L
    # mounting plate on the rail, merged into the shell
    c.append(box(f"{nm}Plate", XT0, XT1 - 4, Y_RAIL, Y_PL, PZ0, PZ1, target=nm))   # from the rear end: no ledge on the bed
    # plate volume outside the circle (numeric over z)
    n, a = 400, 0.0
    dz = (PZ1 - PZ0) / n
    for i in range(n):
        z = PZ0 + (i + 0.5) * dz
        h = math.sqrt(max(TR * TR - (z - ZC) ** 2, 0.0))
        y_in = YC - h if h > 0 else 1e9
        a += max(0.0, min(Y_PL, y_in) - Y_RAIL) * dz
    v += a * (XT1 - XT0 - 4)
    # end beads and straps (rings)
    rings = [(XT0, BEAD_W), (XT1 - BEAD_W, BEAD_W)] + [(x - STRAP_W / 2, STRAP_W) for x in STRAPS]
    for i, (x, w) in enumerate(rings):
        c.append(cyl(f"{nm}Ring{i}", [x, YC, ZC], X, TD + 2 * BEAD_P, w, target=nm))
        v += math.pi * ((TR + BEAD_P) ** 2 - TR ** 2) * w
    # strap brackets: a web from each strap down the plate to the rail bottom
    for i, x in enumerate(STRAPS):
        c.append(box(f"{nm}StrapBrk{i}", x - STRAP_W / 2, x + STRAP_W / 2, Y_RAIL, Y_PL + 2.5, PZ0, PZ1 - 3, target=nm))
    # filler cap on the upper outer shoulder (45 deg), drain plug underneath
    k = math.sqrt(0.5)
    c.append(cyl(f"{nm}Cap", [CAP_X, YC + (TR - 1) * k, ZC + (TR - 1) * k], [0, k, k], CAP_D, CAP_H + 1, target=nm))
    v += math.pi * (CAP_D / 2) ** 2 * CAP_H
    c.append(cyl(f"{nm}Drain", [XT0 + 20, YC, ZC - TR - DRAIN_H], Z, DRAIN_D, DRAIN_H + 1, target=nm))
    v += math.pi * (DRAIN_D / 2) ** 2 * DRAIN_H
    # screw pilots from the rail face, relief pockets
    for i, x in enumerate(SCREW_X):
        c.append(cyl(f"{nm}Pilot{i}", [x, Y_RAIL - 1, ZH], Y, P["SCREW_PILOT"], PILOT_DEPTH + 1, op="cut", target=nm))
        v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * PILOT_DEPTH
    for i, (kk, x, z, d, h) in enumerate(reliefs()):
        c.append(cyl(f"{nm}Relief{i}", [x, Y_RAIL - 1, z], Y, d, h + 1, op="cut", target=nm))
        v -= math.pi * (d / 2) ** 2 * h
    return nm, c, v


def tanks():
    """Left tank, and the right one as its mirror image (cap outboard, plate on the right rail)."""
    nm, c, v = tank()
    c.append({"command": "solid.mirror", "params": {"bodies": [nm], "plane": "XZ", "combine": False,
                                                    "body_name": "FuelTankR", "name": "FuelTankMirror"}})
    return c, v


def checks():
    ro = P["TIRE_OD"] / 2
    x_tire = -P["WHEELBASE"] + P["TANDEM_SPACING"] / 2 + ro          # front of the first rear tyre
    _, _, _, x_out = BB.handle()
    assert XT0 - 5 > x_tire, (XT0, x_tire)
    assert XT1 < x_out - 10, "finger room behind the disconnect handle"
    assert ZC + TR <= BB.Z_TOP + 0.01 and ZC - TR - DRAIN_H > 25
    for x in SCREW_X:                                 # pilots inside the plate, between the straps' brackets
        assert all(abs(x - s) > STRAP_W / 2 + P["SCREW_PILOT"] for s in STRAPS)
    assert XT1 - XT0 + 2 <= P["PRINT_BED"]


def plate():
    checks()
    c, v = tanks()
    # both standing on their rear ends. Left: (x, y, z) -> (y - Y_RAIL + 10, z - ZC + TR + 10 + BEAD_P, x - XT0)
    c.append({"command": "solid.move", "params": {"bodies": ["FuelTankL"], "matrix": [0, 1, 0, 10 - Y_RAIL, 0, 0, 1,
                                                                                     TR + 10 + BEAD_P - ZC, 1, 0, 0,
                                                                                     -XT0], "name": "FuelTankLToBed"}})
    # right: (x, y, z) -> (-y - Y_RAIL + 10, -z + ZC + TR + 10 + BEAD_P + 70, x - XT0), a proper turn (det +1)
    c.append({"command": "solid.move", "params": {"bodies": ["FuelTankR"], "matrix": [0, -1, 0, 10 - Y_RAIL, 0, 0, -1,
                                                                                     ZC + TR + 80 + BEAD_P, 1, 0, 0,
                                                                                     -XT0], "name": "FuelTankRToBed"}})
    return c, 2 * v


def assembly():
    import gen_electronics_bay as EB
    import gen_body_cab as GB
    return EB.assembly() + GB.body()[1] + tanks()[0]


def main():
    c, v = plate()
    scparams.write("fuel_tank", scparams.steps(NAMES) + c)
    scparams.write("fuel_tank_assembly", scparams.steps(NAMES) + assembly())
    print(f"tank x {XT0}..{XT1}, axis y {YC} z {ZC}, outer y {YC + TR + BEAD_P}; rail holes {RAIL_HOLES}; "
          f"reliefs {[(k, x, z) for k, x, z, d, h in reliefs()]}")
    print(f"expect fuel tank plate: 2 bodies, ~{v:.0f} mm3 together (estimate, tol 0.02)")


if __name__ == "__main__":
    main()
