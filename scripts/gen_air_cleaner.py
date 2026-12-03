"""Air cleaners: 2 vertical canisters on the cab cowl sides, beside the hood
-> cad/solidcraft/air_cleaner.json (print plate: left and right cleaners standing upright)
   air_cleaner_assembly.json, air_cleaner_lock_left.json, air_cleaner_lock_right.json (vehicle-frame fit checks:
   front frame, front axle and steering straight / at full left / right lock, cab, hood, fenders, pads, bumper,
   air cleaners)
(run: python -I scripts/gen_air_cleaner.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

Classic long-nose trucks carry their air cleaners outside the hood at the cowl. Here each is a Ø26 x 55
canister standing just outside the hood side, centred 3 ahead of the cab front, so half of it is beside
the hood and half beside the cab door's front edge. It is mounted on the CAB, not the hood: a flat pad
on the cab side ahead of the door, with 2 bosses and clamp bands to the canister. No glue: 2 x M2.5 x 8
go from inside the cab through the side wall into pilots running through the pad and bosses into the
canister. The hood lifts
straight off past it (the canister stays outboard of the hood side), and it lifts off with the body.
Its bottom (a small dust cup) stays above the fender crown.

Scale detail: domed top cap with a wing nut, 2 clamp bands, dust cup, an intake stub pointing at the hood
side. Prints standing upright (pad vertical), no supports. PLA (black or body colour).
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_body_cab as GB
import gen_hood as GH
import gen_bumper as BU

P = FA.P
H = FA.H
E = H.E
NAMES = list(dict.fromkeys(BU.NAMES + ["AIR_D", "AIR_H", "AIR_X", "AIR_Z0", "SCREW_PILOT"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z

AD, AH = P["AIR_D"], P["AIR_H"]
AR = AD / 2
CX = P["AIR_X"]
HW = GB.HW                                         # cab side |y|
GAP = 1.5                                          # canister to the cab / hood side
CY = HW + GAP + AR                                 # canister axis |y|
Z0 = P["AIR_Z0"]
Z1 = Z0 + AH
CUP_D, CUP_H = 18.0, 3.0
CAP_D, CAP_H, CAP_R = AD + 2, 3.0, 1.2
NUT_D, NUT_H = 6.0, 1.6
BAND_W, BAND_P = 2.5, 0.6
PAD_X0, PAD_X1 = -73.0, GB.X_CF - 0.5             # glue pad on the cab side, ahead of the door groove (x -75)
PAD_Y0, PAD_T = HW + 0.1, 1.5
PAD_Z0, PAD_Z1 = Z0 + 9, Z1 - 6
WEBS = [(Z0 + 12, 7.0), (Z1 - 17, 7.0)]            # bosses (z0, height); each takes a screw from inside the cab
SCR_X = PAD_X0 + 5                                 # screw x: head clear of the cab front wall's inner face
SCR_DEPTH = 8.0                                    # pilot from the pad face (M2.5 x 8: 2 wall + 6 thread)
PIPE_D, PIPE_X, PIPE_Z = 9.0, -54.0, Z0 + 26


def cleaner(nm):
    """Left air cleaner in the vehicle frame."""
    c = [cyl(f"{nm}Body", [CX, CY, Z0], Z, AD, AH, op="new", body=nm)]
    v = math.pi * AR ** 2 * AH
    c.append(cyl(f"{nm}Cup", [CX, CY, Z0 - CUP_H], Z, CUP_D, CUP_H + 0.5, target=nm))
    v += math.pi * (CUP_D / 2) ** 2 * CUP_H
    c.append(cyl(f"{nm}Cap", [CX, CY, Z1 - 0.5], Z, CAP_D, CAP_H + 0.5, target=nm))
    v += math.pi * (CAP_D / 2) ** 2 * CAP_H
    c.append({"command": "solid.fillet", "params": {"edges": [[CX + CAP_D / 2, CY, Z1 + CAP_H]], "radius": E(CAP_R),
                                                    "body": nm, "name": f"{nm}CapRound"}})
    v -= 2 * math.pi * (CAP_D / 2 - CAP_R * (1 - math.pi / 4)) * CAP_R * CAP_R * (1 - math.pi / 4)
    c.append(cyl(f"{nm}Nut", [CX, CY, Z1 + CAP_H - 0.3], Z, NUT_D, NUT_H + 0.3, target=nm))
    v += math.pi * (NUT_D / 2) ** 2 * NUT_H
    for i, (z0, h) in enumerate(WEBS):
        c.append(cyl(f"{nm}Band{i}", [CX, CY, z0], Z, AD + 2 * BAND_P, BAND_W, target=nm))
        v += math.pi * ((AR + BAND_P) ** 2 - AR ** 2) * BAND_W
    # glue pad on the cab side and 2 webs out to the canister
    c.append(box(f"{nm}Pad", PAD_X0, PAD_X1, PAD_Y0, PAD_Y0 + PAD_T, PAD_Z0, PAD_Z1, target=nm))
    v += (PAD_X1 - PAD_X0) * PAD_T * (PAD_Z1 - PAD_Z0)
    for i, (z0, h) in enumerate(WEBS):
        c.append(box(f"{nm}Web{i}", PAD_X0 + 1, PAD_X1, PAD_Y0, CY, z0, z0 + h, target=nm))
    for i, (z0, h) in enumerate(WEBS):
        c.append(cyl(f"{nm}Pilot{i}", [SCR_X, PAD_Y0 - 1, z0 + h / 2], Y, P["SCREW_PILOT"], SCR_DEPTH + 1, op="cut",
                     target=nm))
    # intake stub toward the hood side (ends 1.2 off it)
    y_end = GH.side(PIPE_X + PIPE_D / 2) + 1.2
    c.append(cyl(f"{nm}Pipe", [PIPE_X, y_end, PIPE_Z], Y, PIPE_D, CY - y_end, target=nm))
    return nm, c, v


def parts():
    nm, c, v = cleaner("AirCleanerL")
    c.append({"command": "solid.mirror", "params": {"bodies": [nm], "plane": "XZ", "combine": False,
                                                    "body_name": "AirCleanerR", "name": "AirCleanerMirror"}})
    return c, v


def cab_screws():
    """Screws through the cab side wall (gen_body_cab cuts the clearance holes)."""
    return [(f"AC{s}{i}", [SCR_X, sg * (HW - GB.T), z0 + h / 2], [0, sg, 0])
            for s, sg in (("L", 1), ("R", -1)) for i, (z0, h) in enumerate(WEBS)]


def fender_top(x, y):
    """Fender top surface height at (x, |y|) (ellipse crown with the r FENDER_EDGE_R roll to the outer side)."""
    if x < GH.XR or y > GH.FY1:
        return -1e9
    z = GH.z_ell(x)
    d = y - (GH.FY1 - GH.FR)
    if d > 0:
        z -= GH.FR - math.sqrt(max(GH.FR ** 2 - d * d, 0.0))
    return z


def checks():
    # bottom (cup and body) above the fender everywhere under it
    for r, z in ((CUP_D / 2, Z0 - CUP_H), (AR, Z0)):
        for i in range(73):
            a = 2 * math.pi * i / 72
            for k in range(1, 6):
                x, y = CX + r * k / 5 * math.cos(a), CY + r * k / 5 * math.sin(a)
                assert fender_top(x, y) + 1.0 < z, (x, y, z, fender_top(x, y))
    # outboard of the cab and the hood; the pad on the cab's flat side, ahead of the door groove, under the vent window
    assert CY - AR >= HW + 1 and PAD_X0 > GB.X_CF - 12 + 1 and PAD_Z1 < 166 and PAD_Z0 > GB.Z0
    for x in (CX - AR, CX, CX + AR):
        if x >= GH.XR:
            assert CY - AR > GH.side(x) + 1
    # canister top under the hood top; clear of the mirror zone above
    assert Z1 + CAP_H + NUT_H < GH.HH
    assert AH + CAP_H + NUT_H + CUP_H + 2 <= P["PRINT_BED"]
    # screws: head (4.7) clear of the cab front wall inside, pilot inside the boss, thread reaches the canister
    assert SCR_X + 2.35 < GB.X_CF - GB.T - 0.3 and PAD_X0 + 1 < SCR_X - P["SCREW_PILOT"] / 2 - 1
    assert CY - math.sqrt(AR ** 2 - (SCR_X - CX) ** 2) < PAD_Y0 + SCR_DEPTH - 1


def plate():
    checks()
    c, v = parts()
    # upright: left at (20 - (CX - AR), 15 - (CY - AR)), right beside it
    c.append({"command": "solid.move", "params": {"bodies": ["AirCleanerL"], "matrix": [1, 0, 0, 20 - PAD_X0, 0, 1, 0,
                                                                                       15 - PAD_Y0, 0, 0, 1,
                                                                                       CUP_H - Z0],
                                                  "name": "AirCleanerLToBed"}})
    c.append({"command": "solid.move", "params": {"bodies": ["AirCleanerR"], "matrix": [1, 0, 0, 20 - PAD_X0, 0, 1, 0,
                                                                                       65 + CY + AR, 0, 0, 1,
                                                                                       CUP_H - Z0],
                                                  "name": "AirCleanerRToBed"}})
    return c, 2 * v


def assembly(theta):
    return BU.assembly(theta) + parts()[0]


def main():
    c, v = plate()
    scparams.write("air_cleaner", scparams.steps(NAMES) + c)
    lock = P["STEER_LOCK_DEG"]
    for name, th in (("air_cleaner_assembly", 0.0), ("air_cleaner_lock_left", lock), ("air_cleaner_lock_right", -lock)):
        scparams.write(name, scparams.steps(NAMES) + assembly(th))
    print(f"air cleaners at x {CX}, y +-{CY}, z {Z0 - CUP_H}..{Z1 + CAP_H + NUT_H}; pad x {PAD_X0}..{PAD_X1}, "
          f"z {PAD_Z0}..{PAD_Z1}")
    print(f"expect air cleaner plate: 2 bodies, ~{v:.0f} mm3 together (estimate without webs and pipe, low)")


if __name__ == "__main__":
    main()
