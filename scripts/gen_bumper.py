"""Front bumper
-> cad/solidcraft/bumper.json (print plate: bumper standing on its bottom face)
   bumper_assembly.json, bumper_lock_left.json, bumper_lock_right.json (vehicle-frame fit checks: front frame,
   front axle and steering straight / at full left / right lock, cab, hood, fenders, pads, bumper)
(run: python -I scripts/gen_bumper.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

A classic straight bar bumper across the frame horns: an 8 deep bar from just ahead of the rail ends,
z 60..87, so it hides the rail ends, the front crossmember and the hood's front notch (up to z 86) and
stops under the headlight pods. The centre section is straight (y +-68); the wings sweep back 9 at the
tips (y +-90, just inside the fenders). Scale detail: 2 horizontal ribs (grooves) across the face,
2 tow-hook lugs with eyes, 4 bolt heads. Generic, no brand shape.

Mounting: a bracket plate each side runs back along the rail's outer face and takes the front
crossmember's 2 rail screws (x 62 and 50 at RAIL_HOLE_Z): change those to M2.5 x 12 (through the
3 mm bracket and the 4 mm rail, 5 into the crossmember flange). Pockets in the plate clear the
rivets already on the rail. No new holes in the frame.

Prints standing on its bottom face (the brackets are vertical plates), no supports. PETG (it takes
the knocks).
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_hood as GH
import gen_frame as F

P = FA.P
H = FA.H
E = H.E
NAMES = list(dict.fromkeys(GH.NAMES + [
    "BUMPER_D", "BUMPER_Z0", "BUMPER_Z1", "BUMPER_YB", "BUMPER_YE", "BUMPER_SWEEP", "BUMPER_BRK_T",
    "FRONT_OVERHANG", "RIVET_D", "RIVET_H", "RAIL_HOLE_Z", "SCREW_CLEAR"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z
prism = FA.prism

BD = P["BUMPER_D"]
X0 = F.X_FRONT + 0.5                                # bar back face, 0.5 ahead of the rail ends
X1 = X0 + BD                                        # bar front face
Z0, Z1 = P["BUMPER_Z0"], P["BUMPER_Z1"]
YB, YE, SW = P["BUMPER_YB"], P["BUMPER_YE"], P["BUMPER_SWEEP"]
BT = P["BUMPER_BRK_T"]
ROUT = F.ROUT                                       # rail outer face |y|
BRK_X = sorted(F.END_X["CMFront"])                  # the front crossmember's rail screws (x)
BX0 = BRK_X[0] - 4                                  # bracket plate rear end
BZ0, BZ1 = Z0, F.Z1 - 0.4                           # under the hood pads on the rail tops
ZH = P["RAIL_HOLE_Z"]
RIV = [(x, z) for x, z in F.RIVETS if BX0 - 2 < x < X0 + 2]
# grooves, tow hooks, bolt heads
GRV = [(Z0 + 9, 1.2), (Z1 - 9, 1.2)]                # (z centre, height), 0.6 deep
GRV_D = 0.6
HOOK_Y, HOOK_W, HOOK_H, HOOK_L, EYE = 45.0, 6.0, 10.0, 5.0, 3.5
ZM = (Z0 + Z1) / 2
BOLTS = [(s * 58.0, z) for s in (1, -1) for z in (Z0 + 4, Z1 - 4)]


def outline():
    """Plan outline of the bar (x, y), counter-clockwise: straight centre, swept wings of constant depth."""
    L = math.hypot(SW, YE - YB)
    nx, ny = -(YE - YB) / L, -SW / L                # inward normal of the left wing (back and in)
    # back line x = X0 meets the offset left wing line: C + BD n + t u, u = (-SW, YE - YB) / L
    cx, cy = X1 + BD * nx, YB + BD * ny
    t = (X0 - cx) / (-SW / L)
    ky = cy + t * (YE - YB) / L
    tip_f = (X1 - SW, YE)
    tip_b = (X1 - SW + BD * nx, YE + BD * ny)
    left = [(X0, ky), tip_b, tip_f, (X1, YB)]
    right = [(x, -y) for x, y in reversed(left)]
    return right + left                              # (X1,-YB) ... back to (X0, ky) closes to (X0, -ky)


def area(pts):
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                   for i in range(len(pts)))) / 2


def bumper():
    nm = "Bumper"
    pts = outline()
    c = prism(f"{nm}Bar", pts, Z0, Z1, op="new", target=nm)
    v = area(pts) * (Z1 - Z0)
    # ribs: 2 grooves across the straight face
    for i, (zc, h) in enumerate(GRV):
        c.append(box(f"{nm}Groove{i}", X1 - GRV_D, X1 + 1, -YB + 3, YB - 3, zc - h / 2, zc + h / 2, op="cut", target=nm))
        v -= GRV_D * (2 * YB - 6) * h
    # tow hooks with eyes (eye along y)
    for s, sg in (("L", 1), ("R", -1)):
        y = sg * HOOK_Y
        c.append(box(f"{nm}Hook{s}", X1 - 1, X1 + HOOK_L, y - HOOK_W / 2, y + HOOK_W / 2, ZM - HOOK_H / 2,
                     ZM + HOOK_H / 2, target=nm))
        v += HOOK_L * HOOK_W * HOOK_H
        c.append(cyl(f"{nm}Eye{s}", [X1 + HOOK_L - 2.5, y - HOOK_W / 2 - 1, ZM], Y, EYE, HOOK_W + 2, op="cut", target=nm))
        v -= math.pi * (EYE / 2) ** 2 * HOOK_W
    for i, (y, z) in enumerate(BOLTS):
        c.append(cyl(f"{nm}Bolt{i}", [X1 - 0.5, y, z], X, 3.0, 1.1, target=nm))
        v += math.pi * 1.5 ** 2 * 0.6
    # brackets on the rail outer faces, screws through, rivet pockets
    for s, sg in (("L", 1), ("R", -1)):
        y0, y1 = sorted((sg * ROUT, sg * (ROUT + BT)))
        c.append(box(f"{nm}Brk{s}", BX0, X0 + 1, y0, y1, BZ0, BZ1, target=nm))
        v += (X0 - BX0) * BT * (BZ1 - BZ0)
        yb = sg * ROUT - 1 if sg > 0 else -ROUT - BT - 1
        for k, x in enumerate(BRK_X):
            c.append(cyl(f"{nm}Scr{s}{k}", [x, yb, ZH], Y, P["SCREW_CLEAR"], BT + 2, op="cut", target=nm))
            v -= math.pi * (P["SCREW_CLEAR"] / 2) ** 2 * BT
        for k, (x, z) in enumerate(RIV):
            d, h = P["RIVET_D"] + 0.8, P["RIVET_H"] + 0.4
            base = [x, ROUT - 1, z] if sg > 0 else [x, -ROUT - h, z]
            c.append(cyl(f"{nm}Riv{s}{k}", base, Y, d, h + 1, op="cut", target=nm))
            v -= math.pi * (d / 2) ** 2 * h
    return nm, c, v


def checks():
    import gen_hood as G
    # covers the hood notch, under / ahead of the pods, clear of the fenders and the grille
    assert Z1 >= G.NZ + 1 and Z1 <= G.PZ0 and X0 > G.PX1 + 1 and X0 > G.XF + G.GP + 1
    assert YE < G.FY1 and min(x for x, _ in outline()) > G.FX_END   # wing tips inside the fender line, ahead of its nose
    assert Z0 < F.Z0 - 1                                # hides the rail ends
    # brackets: rivet pockets clear of the screw holes; plate clear of the bar's wing
    for x, z in RIV:
        assert abs(z - ZH) > P["SCREW_CLEAR"] / 2 + P["RIVET_D"] / 2 + 0.5
    assert BX0 < BRK_X[0] - 3 and BZ1 < F.Z1
    assert 2 * YE + 20 <= P["PRINT_BED"]


def plate():
    checks()
    nm, c, v = bumper()
    # standing on its bottom face, centred on the bed: (x, y, z) -> (y + 128, x - BX0 + 10 ... )
    c.append({"command": "solid.move", "params": {"bodies": [nm], "matrix": [0, 1, 0, 128, -1, 0, 0, X1 + HOOK_L + 10,
                                                                            0, 0, 1, -Z0], "name": f"{nm}ToBed"}})
    return c, v


def assembly(theta):
    return GH.assembly(theta) + bumper()[1]


def main():
    c, v = plate()
    scparams.write("bumper", scparams.steps(NAMES) + c)
    lock = P["STEER_LOCK_DEG"]
    for name, th in (("bumper_assembly", 0.0), ("bumper_lock_left", lock), ("bumper_lock_right", -lock)):
        scparams.write(name, scparams.steps(NAMES) + assembly(th))
    print(f"bumper x {X0}..{X1} (+ hooks {HOOK_L}), y +-{YE}, z {Z0}..{Z1}; brackets x {BX0}..{X0}, screws x {BRK_X}, "
          f"rivet pockets {RIV}")
    print(f"expect bumper plate: 1 body, ~{v:.0f} mm3 (estimate, tol 0.01)")


if __name__ == "__main__":
    main()
