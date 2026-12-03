"""Right step box (storage box under the right cab door, matching the left battery step box)
-> cad/solidcraft/step_box.json (print plate: box on its inner wall, cover on its inner face)
   step_box_assembly.json (vehicle-frame fit check: frame, driveline, rear wheels, battery box, electronics, cab,
   hood and fenders, both fuel tanks, step box)
(run: python -I scripts/gen_step_box.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

The left side carries the battery step box; the right side gets the same box, mirrored: the same outer
size and place (x -173..-66 under the cab door, behind the front fender, ahead of the right fuel tank),
the same magnet cover with its step tread, ribs and latch blocks, and the same 3 x M2.5 x 8 from inside
the rail (the rail holes are already in both rails). Inside it is an empty storage bay: no divider,
switch pad or handle slot. Reliefs clear the bolt heads and rivets already on the rail's outer face.

Prints: box on its inner wall (open side up), cover on its inner face. PLA (body colour or black).
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_battery_box as BB

P = BB.P
H = BB.H
E = H.E
NAMES = BB.NAMES
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z

SG = -1                                            # right side
XB, XF, XW = BB.XB, BB.XF, BB.XW
Y_RAIL, Y_IN, RIM, CT = BB.Y_RAIL, BB.Y_IN, BB.RIM, BB.CT
Z_BOT, Z_TOP, Z_IN0, Z_IN1, ZC = BB.Z_BOT, BB.Z_TOP, BB.Z_IN0, BB.Z_IN1, BB.ZC
W, FL, MD, MDEP = BB.W, BB.FL, BB.MD, BB.MDEP
MAG_X, MAG_Z, FPAD_Z = BB.MAG_X, BB.MAG_Z, BB.FPAD_Z
ZH = P["RAIL_HOLE_Z"]


def ybox(name, x0, x1, ya, yb, z0, z1, **kw):
    """A box given in left-side |y| (ya..yb), placed on the right."""
    y0, y1 = sorted((SG * ya, SG * yb))
    return box(name, x0, x1, y0, y1, z0, z1, **kw)


def ycyl(name, x, ya, z, d, h, outward=True, **kw):
    """A Y cylinder from |y| = ya going outward (or inward) by h, placed on the right."""
    yb = ya + h if outward else ya - h
    y0 = min(SG * ya, SG * yb)
    return cyl(name, [x, y0, z], Y, d, h, **kw)


def step_box():
    nm = "StepBox"
    c, v = [], 0.0

    def add(step, dv):
        nonlocal v
        c.append(step)
        v += dv

    add(ybox(f"{nm}Shell", XB, XF, Y_RAIL, RIM, Z_BOT, Z_TOP, op="new", body=nm),
        (XF - XB) * (RIM - Y_RAIL) * (Z_TOP - Z_BOT))
    add(ybox(f"{nm}Inside", XW, XF - W, Y_IN, RIM + 1, Z_IN0, Z_IN1, op="cut", target=nm),
        -(XF - W - XW) * (RIM - Y_IN) * (Z_IN1 - Z_IN0))
    for tag, x0, x1 in (("R", XB - FL, XB), ("F", XF, XF + FL)):
        for j, (z0, z1) in enumerate(((Z_BOT, Z_BOT + FPAD_Z), (Z_TOP - FPAD_Z, Z_TOP))):
            add(ybox(f"{nm}Pad{tag}{j}", x0, x1, RIM - 6, RIM, z0, z1, target=nm), FL * 6 * FPAD_Z)
    for i, mx in enumerate(MAG_X):
        for j, mz in enumerate(MAG_Z):
            add(ycyl(f"{nm}Mag{i}{j}", mx, RIM + 0.5, mz, MD, MDEP + 0.5, outward=False, op="cut", target=nm),
                -math.pi * (MD / 2) ** 2 * MDEP)
    for i, x in enumerate(BB.SCREW_X):
        add(ycyl(f"{nm}Pilot{i}", x, Y_RAIL - 0.5, ZH, P["SCREW_PILOT"], 4.5, op="cut", target=nm),
            -math.pi * (P["SCREW_PILOT"] / 2) ** 2 * 4)
    for i, (k, x, z, d, h) in enumerate(BB.reliefs()):
        add(ycyl(f"{nm}Relief{k}{i}", x, Y_RAIL - 0.5, z, d, h + 0.5, op="cut", target=nm), -math.pi * (d / 2) ** 2 * h)
    return nm, c, v


def cover():
    nm = "StepCover"
    c, v = [], 0.0

    def add(step, dv):
        nonlocal v
        c.append(step)
        v += dv

    x0, x1 = XB - FL, XF + FL
    y1 = RIM + CT
    add(ybox(f"{nm}Plate", x0, x1, RIM, y1, Z_BOT, Z_TOP, op="new", body=nm), (x1 - x0) * CT * (Z_TOP - Z_BOT))
    LX, LZ, LH = 8.0, 10.0, 1.5
    for i, mx in enumerate(MAG_X):
        for j, mz in enumerate(MAG_Z):
            add(ybox(f"{nm}Latch{i}{j}", mx - LX / 2, mx + LX / 2, y1, y1 + LH, mz - LZ / 2, mz + LZ / 2, target=nm),
                LX * LH * LZ)
            add(ycyl(f"{nm}Mag{i}{j}", mx, RIM - 0.5, mz, MD, MDEP + 0.5, op="cut", target=nm),
                -math.pi * (MD / 2) ** 2 * MDEP)
    sz0 = ZC - 1.2
    sx0, sx1 = XB + 4, XF - 4
    add(ybox(f"{nm}Step", sx0, sx1, y1, y1 + P["BATT_STEP_D"], sz0, sz0 + 2.4, target=nm),
        (sx1 - sx0) * P["BATT_STEP_D"] * 2.4)
    rx0, rx1 = MAG_X[0] + LX / 2 + 1.5, MAG_X[1] - LX / 2 - 1.5
    ribs = [z for z in (Z_BOT + 5 + 7 * k for k in range(9)) if abs(z + 0.6 - ZC) > 4 and z + 1.2 < Z_TOP - 4]
    for k, z in enumerate(ribs):
        add(ybox(f"{nm}Rib{k}", rx0, rx1, y1, y1 + 0.8, z, z + 1.2, target=nm), (rx1 - rx0) * 0.8 * 1.2)
    return nm, c, v


def mv(bodies, m, name):
    return {"command": "solid.move", "params": {"bodies": bodies, "matrix": m, "name": name}}


def plate():
    bn, bc, bv = step_box()
    cn, cc, cv = cover()
    # box on its inner wall (y = -Y_RAIL down): Xp = x, Yp = z - Z_BOT + 5, Zp = -y - Y_RAIL
    c = bc + [mv([bn], [1, 0, 0, 5 + FL - XB, 0, 0, 1, 5 - Z_BOT, 0, -1, 0, -Y_RAIL], "StepBoxToBed")]
    # cover on its inner face (y = -RIM down)
    c += cc + [mv([cn], [1, 0, 0, 5 + FL - XB, 0, 0, 1, 15 + (Z_TOP - Z_BOT) - Z_BOT, 0, -1, 0, -RIM],
                  "StepCoverToBed")]
    assert XF - XB + 2 * FL + 10 <= P["PRINT_BED"] and 2 * (Z_TOP - Z_BOT) + 25 <= P["PRINT_BED"]
    return c, bv, cv


def parts():
    return step_box()[1] + cover()[1]


def assembly():
    import gen_fuel_tank as TK
    import gen_hood as GH
    return TK.assembly() + GH.parts()[0] + GH.pads()[0] + parts()


def main():
    c, bv, cv = plate()
    scparams.write("step_box", scparams.steps(NAMES) + c)
    scparams.write("step_box_assembly", scparams.steps(list(dict.fromkeys(NAMES + __import__("gen_fuel_tank").NAMES + __import__("gen_hood").NAMES)))
                   + assembly())
    print(f"right step box x {XB}..{XF}, y {-RIM}..{-Y_RAIL}, z {Z_BOT:.1f}..{Z_TOP}")
    print(f"expect step box plate: 2 bodies; StepBox ~{bv:.0f}, StepCover ~{cv:.0f} mm3 (estimates, tol 0.01)")


if __name__ == "__main__":
    main()
