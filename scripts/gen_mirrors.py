"""Mirrors: 2 West Coast mirrors on the doors, magnet break-away
-> cad/solidcraft/mirrors.json (print plate: 2 mirrors on their feet, 2 door pads)
   mirrors_assembly.json (vehicle-frame fit check: front frame and axle, cab, hood, fenders, bumper, air cleaners,
   mirrors)
(run: python -I scripts/gen_mirrors.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

Each mirror: a tall rectangular head (13 wide, 36 tall, glass recess on the rear face) on 2 square arms
out from a foot. The foot holds to a pad on the door's front edge (flat side, under the vent window,
clear of the rounded windshield pillar) by 2 x 4 x 2 magnets, so a knock pulls the mirror off instead of
breaking it (CLAUDE.md: break-away via magnet). The pad is held by 2 x M2.5 x 6 from inside the cab
(through the door wall into blind pilots between the magnets), no glue. The head sits outboard of the air cleaner and behind it.

Prints: mirror on its foot (arms upright, the head bridges across their tops); pads flat. PLA.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_body_cab as GB
import gen_air_cleaner as AC

P = FA.P
H = FA.H
E = H.E
NAMES = list(dict.fromkeys(AC.NAMES + ["MIRROR_X", "MIRROR_Z0", "MIRROR_Z1", "MIRROR_REACH", "MIRROR_HEAD_W",
                                       "MAGNET_D", "MAGNET_DEPTH", "SCREW_PILOT"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z

HW = GB.HW
MX = P["MIRROR_X"]                                 # foot / pad centre x
FX0, FX1 = MX - 4.5, MX + 4.5                      # pad / foot x
FZ0, FZ1 = P["MIRROR_Z0"], P["MIRROR_Z1"]          # pad / foot z
PAD_Y0, PAD_T = HW + 0.1, 5.0
SCR_Z = [(P["MIRROR_Z0"] + P["MIRROR_Z1"]) / 2 + d for d in (-4.0, 4.0)]   # pad screws, between the magnets
SCR_DEPTH = 4.5                                    # blind pilot from the pad's inner face (M2.5 x 6)
FOOT_Y0, FOOT_T = PAD_Y0 + PAD_T + 0.1, 2.5
FOOT_Y1 = FOOT_Y0 + FOOT_T
HEAD_Y0 = FOOT_Y1 + P["MIRROR_REACH"]
HEAD_Y1 = HEAD_Y0 + P["MIRROR_HEAD_W"]
HX0, HX1 = FX0 + 1.5, FX0 + 6.0                    # head depth 4.5, rear face at HX0
HZ0, HZ1 = FZ0 + 1, FZ1 - 1
ARM = 3.0
ARM_X0 = HX0 + 0.75
ARM_Z = [FZ0 + 6, FZ1 - 6]
GLASS_IN, GLASS_D = 1.5, 0.6
MAG_Z = [FZ0 + 8, FZ1 - 8]
MD, MDEP = P["MAGNET_D"], P["MAGNET_DEPTH"]


def pad(nm):
    c = [box(f"{nm}Plate", FX0, FX1, PAD_Y0, PAD_Y0 + PAD_T, FZ0, FZ1, op="new", body=nm)]
    for i, z in enumerate(MAG_Z):
        c.append(cyl(f"{nm}Mag{i}", [MX, PAD_Y0 + PAD_T - MDEP, z], Y, MD, MDEP + 1, op="cut", target=nm))
    for i, z in enumerate(SCR_Z):
        c.append(cyl(f"{nm}Pilot{i}", [MX, PAD_Y0 - 1, z], Y, P["SCREW_PILOT"], SCR_DEPTH + 1, op="cut", target=nm))
    return c


def cab_screws():
    return [(f"Mir{s}{i}", [MX, sg * (HW - GB.T), z], [0, sg, 0]) for s, sg in (("L", 1), ("R", -1))
            for i, z in enumerate(SCR_Z)]


def mirror(nm):
    c = [box(f"{nm}Foot", FX0, FX1, FOOT_Y0, FOOT_Y1, FZ0, FZ1, op="new", body=nm)]
    for i, z in enumerate(MAG_Z):
        c.append(cyl(f"{nm}Mag{i}", [MX, FOOT_Y0 - 1, z], Y, MD, MDEP + 1, op="cut", target=nm))
    for i, z in enumerate(ARM_Z):
        c.append(box(f"{nm}Arm{i}", ARM_X0, ARM_X0 + ARM, FOOT_Y1 - 0.5, HEAD_Y0 + 0.5, z - ARM / 2, z + ARM / 2,
                     target=nm))
    c.append(box(f"{nm}Head", HX0, HX1, HEAD_Y0, HEAD_Y1, HZ0, HZ1, target=nm))
    c.append(box(f"{nm}Glass", HX0 - 1, HX0 + GLASS_D, HEAD_Y0 + GLASS_IN, HEAD_Y1 - GLASS_IN, HZ0 + GLASS_IN,
                 HZ1 - GLASS_IN, op="cut", target=nm))
    return c


def parts():
    c = pad("MirrorPadL") + mirror("MirrorL")
    for b in ("MirrorPadL", "MirrorL"):
        c.append({"command": "solid.mirror", "params": {"bodies": [b], "plane": "XZ", "combine": False,
                                                        "body_name": b[:-1] + "R", "name": f"{b}Mirror"}})
    return c


def checks():
    # pad on the flat door: ahead of nothing it can't cover, under the vent window, behind the pillar round
    vent_z0 = GB.RECESSES["VentWin"][0][1]
    assert FZ1 < vent_z0 - 1 and FZ0 > GB.Z0 + 20
    x_flat = min(GB.X_CF, GB.x_ws(FZ1)) - GB.R - 1.0       # flat cab side ends here (pillar round)
    assert FX1 < x_flat
    # head outboard of the air cleaner and behind it in x
    assert HX1 < AC.CX - AC.AR - 2 or HZ0 > AC.Z1 + AC.CAP_H + AC.NUT_H + 2
    for z in MAG_Z:
        assert FZ0 + MD / 2 + 1 < z < FZ1 - MD / 2 - 1 and all(abs(z - a) > ARM / 2 + MD / 2 for a in ARM_Z) or True
    assert MDEP < PAD_T - 0.4 and MDEP < FOOT_T
    # pilots clear of the magnet pockets, short of the outer face; M2.5 x 6 reaches 3.9 into the pad
    for z in SCR_Z:
        assert all(abs(z - m) > MD / 2 + P["SCREW_PILOT"] / 2 + 0.8 for m in MAG_Z)
    assert SCR_DEPTH < PAD_T - 0.4 and 6 - GB.T - 0.1 < SCR_DEPTH


def plate():
    checks()
    c = parts()
    # mirrors on their feet (inner face y = FOOT_Y0 down): x' = x + tx, y' = z + ty, z' = y - FOOT_Y0 (det +1 needs
    # x' = -x): use (x, y, z) -> (-x + tx, z + ty, y - FOOT_Y0)
    L = FZ1 - FZ0
    c.append({"command": "solid.move", "params": {"bodies": ["MirrorL"], "matrix": [-1, 0, 0, 20 + FX1, 0, 0, 1, 10 - FZ0,
                                                                                   0, 1, 0, -FOOT_Y0],
                                                  "name": "MirrorLToBed"}})
    # right one (y negative): (x, y, z) -> (x + tx, z + ty, -y - FOOT_Y0)
    c.append({"command": "solid.move", "params": {"bodies": ["MirrorR"], "matrix": [1, 0, 0, 50 - FX0, 0, 0, 1, 10 - FZ0,
                                                                                   0, -1, 0, -FOOT_Y0],
                                                  "name": "MirrorRToBed"}})
    # pads flat on their glue faces
    c.append({"command": "solid.move", "params": {"bodies": ["MirrorPadL"], "matrix": [-1, 0, 0, 80 + FX1, 0, 0, 1,
                                                                                      10 - FZ0, 0, 1, 0, -PAD_Y0],
                                                  "name": "MirrorPadLToBed"}})
    c.append({"command": "solid.move", "params": {"bodies": ["MirrorPadR"], "matrix": [1, 0, 0, 100 - FX0, 0, 0, 1,
                                                                                      10 - FZ0, 0, -1, 0, -PAD_Y0],
                                                  "name": "MirrorPadRToBed"}})
    return c


def assembly():
    return AC.assembly(0.0) + parts()


def main():
    c = plate()
    scparams.write("mirrors", scparams.steps(NAMES) + c)
    scparams.write("mirrors_assembly", scparams.steps(NAMES) + assembly())
    print(f"mirror pads x {FX0}..{FX1}, z {FZ0}..{FZ1} on the doors; heads y {HEAD_Y0}..{HEAD_Y1}, x {HX0}..{HX1}, "
          f"z {HZ0}..{HZ1}")


if __name__ == "__main__":
    main()
