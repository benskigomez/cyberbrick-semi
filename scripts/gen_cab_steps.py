"""Cab entry steps: an upper step under each door, hung from the cab body
-> cad/solidcraft/cab_steps.json (print plate: left and right steps on their outer faces)
   cab_steps_assembly.json (vehicle-frame fit check: the whole truck plus the steps)
(run: python -I scripts/gen_cab_steps.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

The battery box (left) and the storage box (right) carry the lower step tread at about z 51; the cab floor
is at 84.5. This adds the upper step just under the door, like the step hangers on a real conventional:
a slotted tread (anti-slip) under the cab's bottom edge, outboard of the box cover, on 2 hanger plates
that lie on the cab side below the door and are stiffened by gussets under the tread.

Mounting, no glue: one M2.5 x 6 per hanger from inside the cab through the side wall into a blind pilot.
The steps lift off with the body (they hang from it and clear the boxes below).

Prints on the hangers' outer face (the tread stands up as a wall; gussets recede, no supports). PETG.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_body_cab as GB

P = FA.P
H = FA.H
NAMES = list(dict.fromkeys(GB.NAMES + ["CAB_STEP_X0", "CAB_STEP_X1", "CAB_STEP_Z", "CAB_STEP_Y0", "SCREW_PILOT"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z
E = H.E

HW, T = GB.HW, GB.T
X0, X1 = P["CAB_STEP_X0"], P["CAB_STEP_X1"]
ZT = P["CAB_STEP_Z"]
TT = 2.5                                             # tread thickness
Y0 = P["CAB_STEP_Y0"]
HB_T = 5.0                                           # hanger plate thickness (screw boss)
HY0 = HW + 0.1
YO = HY0 + HB_T                                      # hanger and tread outer face
HB_W = 6.0                                           # hanger width (x)
HB_Z1 = GB.Z0 + 6.5                                  # hanger top (cab skirt, under the door groove line)
SCR_Z = GB.Z0 + 3.5
SCR_DEPTH = 4.5                                      # blind pilot (M2.5 x 6: 2 wall + 0.1 + 3.9)
LIP = 1.5                                            # nosing lip down the tread's outer edge
G_Z0 = ZT - TT - 11.5                                # gusset bottom
SLOT_L, SLOT_W, SLOT_P = 5.0, 2.0, 7.0
SLOT_Y = [Y0 + 3.5, Y0 + 8.0, Y0 + 12.5]


def hangers_x():
    return [(X0, X0 + HB_W), (X1 - HB_W, X1)]


def prism_yz(name, pts, x0, x1, op, target):
    """(y, z) profile extruded along +X from x0 to x1 (a YZ sketch maps (u, v) to (y, z), offset = x)."""
    sk = f"{name}Sk"
    p = {"sketch": sk, "distance": E(x1 - x0), "operation": op, "name": name}
    if op == "new":
        p["body_name"] = target
    else:
        p["targets"] = [target]
    return [{"command": "sketch.create", "params": {"plane": "YZ", "offset": E(x0), "name": sk}},
            {"command": "sketch.line", "params": {"points": [[round(y, 5), round(z, 5)] for y, z in pts], "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": p}]


def step(nm):
    """Left step in the vehicle frame."""
    c = [box(f"{nm}Tread", X0, X1, Y0, YO, ZT - TT, ZT, op="new", body=nm),
         box(f"{nm}Lip", X0, X1, YO - LIP, YO, ZT - TT - 2.0, ZT - TT + 0.5, target=nm)]
    for k, (a, b) in enumerate(hangers_x()):
        c.append(box(f"{nm}Hanger{k}", a, b, HY0, YO, ZT - TT, HB_Z1, target=nm))
        # gusset under the tread (y, z): corner at the outer face / tread bottom
        g = [(YO, G_Z0), (YO, ZT - TT + 0.5), (Y0 + 2.5, ZT - TT + 0.5)]
        c += prism_yz(f"{nm}Gusset{k}", g, a, b, "join", nm)
        c.append(cyl(f"{nm}Pilot{k}", [(a + b) / 2, HY0 - 1, SCR_Z], Y, P["SCREW_PILOT"], SCR_DEPTH + 1, op="cut",
                     target=nm))
    xs = [X0 + HB_W + 3.0 + i * SLOT_P for i in range(int((X1 - X0 - 2 * HB_W - 6.0 - SLOT_L) // SLOT_P) + 1)]
    for i, x in enumerate(xs):
        for j, y in enumerate(SLOT_Y):
            c.append(box(f"{nm}Slot{i}{j}", x, x + SLOT_L, y - SLOT_W / 2, y + SLOT_W / 2, ZT - TT - 1, ZT + 1,
                         op="cut", target=nm))
    return c, xs


def parts():
    c, _ = step("CabStepL")
    c.append({"command": "solid.mirror", "params": {"bodies": ["CabStepL"], "plane": "XZ", "combine": False,
                                                    "body_name": "CabStepR", "name": "CabStepMirror"}})
    return c


def cab_screws():
    return [(f"Step{s}{k}", [(a + b) / 2, sg * (HW - T), SCR_Z], [0, sg, 0]) for s, sg in (("L", 1), ("R", -1))
            for k, (a, b) in enumerate(hangers_x())]


def checks():
    import gen_battery_box as BB
    door = GB.GROOVES["Door"]
    assert min(x for x, _ in door) < X0 and X1 < max(x for x, _ in door)
    # tread under the cab bottom, outboard of the box cover and its latch blocks, above the box tread
    assert ZT < GB.Z0 - 3 and Y0 > BB.RIM + BB.CT + 0.5
    for mx in BB.MAG_X:
        assert not (X0 - 4 < mx < X1 + 4)
    assert G_Z0 > BB.ZC + 1.2 + 5
    # screw head (4.7) inside the cab above its bottom edge, pilot short of the outer face, under the door line
    assert SCR_Z - 2.35 > GB.Z0 + 0.5 and SCR_DEPTH < HB_T - 0.4 and 6 - T - 0.1 < SCR_DEPTH + 0.01
    assert HB_Z1 < min(z for _, z in door)


def plate():
    checks()
    c = parts()
    mv = lambda b, m: {"command": "solid.move", "params": {"bodies": [b], "matrix": m, "name": f"{b}ToBed"}}
    # left on its outer face (y = YO down): x' = x + tx, y' = z + ty, z' = -y + YO
    c.append(mv("CabStepL", [1, 0, 0, 10 - X0, 0, 0, 1, 10 - G_Z0, 0, -1, 0, YO]))
    # right (outer face y = -YO): x' = x + tx, y' = -z + ty, z' = y + YO
    c.append(mv("CabStepR", [1, 0, 0, 10 - X0, 0, 0, -1, 40 + HB_Z1 + 10, 0, 1, 0, YO]))
    return c


def assembly():
    import gen_lights as L
    return L.assembly() + parts()


def main():
    c = plate()
    scparams.write("cab_steps", scparams.steps(NAMES) + c)
    import gen_lights as L
    scparams.write("cab_steps_assembly", scparams.steps(list(dict.fromkeys(L.all_names() + NAMES))) + assembly())
    _, xs = step("x")
    print(f"cab steps x {X0}..{X1}, tread y {Y0}..{YO}, z {ZT - TT}..{ZT}; hangers {hangers_x()} to z {HB_Z1}, "
          f"screws z {SCR_Z}; {len(xs) * len(SLOT_Y)} slots")


if __name__ == "__main__":
    main()
