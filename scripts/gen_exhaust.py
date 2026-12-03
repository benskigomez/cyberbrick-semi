"""Exhaust stacks: 2 vertical stacks behind the sleeper's back corners
-> cad/solidcraft/exhaust.json (print plate: left and right stacks standing upright)
   exhaust_assembly.json (vehicle-frame fit check: frame, driveline, rear wheels, boxes, tanks, electronics, cab,
   fifth wheel, stacks)
(run: python -I scripts/gen_exhaust.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

Classic twin stacks: Ø12 pipes standing just behind the sleeper's flat back face, inboard of its rounded
corners, from z 90 (a slip-joint flange just above the sleeper floor line) to a slash-cut top 34 above the
roof, open toward the rear. A ribbed heat shield, 2 clamp bands at the 2 brackets. Each bracket is a
standoff with a 45 deg underside (prints without supports) ending in a pad on the sleeper back, so
the stacks lift off with the body and need no frame mounting. No glue: an M2.5 x 10 per bracket goes
from inside the sleeper through the back wall, the pad and the standoff into the pipe.

Prints standing upright (172 tall, thin: use a brim). PLA (silver / chrome-look).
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
E = H.E
NAMES = list(dict.fromkeys(GB.NAMES + ["STACK_D", "STACK_Y", "STACK_Z0", "STACK_TOP", "STACK_GAP", "STACK_SLASH_DEG", "SCREW_PILOT"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z
prism_xz = GB.prism_xz

SD = P["STACK_D"]
SR = SD / 2
SY = P["STACK_Y"]
Z0, ZT = P["STACK_Z0"], P["STACK_TOP"]
X_BACK = GB.X_SR                                   # sleeper back face
PAD_T = 1.5
X_PAD0 = X_BACK - 0.1 - PAD_T                     # pad back face (glue face at X_BACK - 0.1)
SX = X_PAD0 - P["STACK_GAP"] - SR                  # stack axis x
SLASH = math.radians(P["STACK_SLASH_DEG"])
FL_D, FL_H = SD + 4, 2.0                           # slip-joint flange
SH_D, SH_Z0, SH_Z1 = SD + 2, 150.0, 205.0          # heat shield
RIB_D, RIB_H, RIB_P = SH_D + 1.2, 0.8, 6.0
BRK = [128.0, 210.0]                               # bracket centre heights
BRK_HZ, BRK_HY = 6.0, 5.0                          # pad / standoff half height, half width
BORE_D, BORE_L = SD - 3, 12.0
SCR_DEPTH = 9.0                                    # pilot from the pad face (M2.5 x 10: 2 wall + 8 thread)


def stack(nm):
    """Left stack in the vehicle frame."""
    c = [cyl(f"{nm}Pipe", [SX, SY, Z0], Z, SD, ZT + 10 - Z0, op="new", body=nm)]
    c.append(cyl(f"{nm}Flange", [SX, SY, Z0], Z, FL_D, FL_H, target=nm))
    c.append(cyl(f"{nm}Shield", [SX, SY, SH_Z0], Z, SH_D, SH_Z1 - SH_Z0, target=nm))
    z = SH_Z0 + 3
    i = 0
    while z + RIB_H < SH_Z1 - 2:
        c.append(cyl(f"{nm}Rib{i}", [SX, SY, z], Z, RIB_D, RIB_H, target=nm))
        z += RIB_P
        i += 1
    for k, zc in enumerate(BRK):
        c.append(cyl(f"{nm}Clamp{k}", [SX, SY, zc - 1.5], Z, SD + 1.6, 3.0, target=nm))
        # standoff with a 45 deg underside, and the glue pad
        x_s = SX + SR - 1.0                        # inside the pipe wall
        d = X_PAD0 - x_s                           # standoff length: its underside rises 45 deg from the pipe
        pts = [(x_s, zc - BRK_HZ - d), (X_PAD0, zc - BRK_HZ), (X_PAD0, zc + BRK_HZ), (x_s, zc + BRK_HZ)]
        c += prism_xz(f"{nm}Brk{k}", pts, SY - BRK_HY, SY + BRK_HY, "join", nm)
        c.append(box(f"{nm}Pad{k}", X_PAD0, X_PAD0 + PAD_T, SY - BRK_HY - 1, SY + BRK_HY + 1, zc - BRK_HZ, zc + BRK_HZ,
                     target=nm))
    # slash-cut top, open to the rear, and the bore
    t = math.tan(SLASH)
    w = SD
    cut = [(SX - w, ZT - w * t), (SX + w, ZT + w * t), (SX + w, ZT + 40), (SX - w, ZT + 40)]
    c += prism_xz(f"{nm}Slash", cut, SY - w, SY + w, "cut", nm)
    c.append(cyl(f"{nm}Bore", [SX, SY, ZT - BORE_L], Z, BORE_D, BORE_L + 20, op="cut", target=nm))
    for k, zc in enumerate(BRK):
        c.append(cyl(f"{nm}Pilot{k}", [X_PAD0 + PAD_T + 1, SY, zc], [-1, 0, 0], P["SCREW_PILOT"], SCR_DEPTH + 1,
                     op="cut", target=nm))
    return nm, c


def cab_screws():
    """Screws through the sleeper back wall (gen_body_cab cuts the clearance holes)."""
    return [(f"Stk{s}{k}", [X_BACK + GB.T, sg * SY, zc], [-1, 0, 0]) for s, sg in (("L", 1), ("R", -1))
            for k, zc in enumerate(BRK)]


def parts():
    nm, c = stack("StackL")
    c.append({"command": "solid.mirror", "params": {"bodies": [nm], "plane": "XZ", "combine": False,
                                                    "body_name": "StackR", "name": "StackMirror"}})
    return c


def checks():
    # behind the sleeper, on its flat back (inboard of the r 10 corner rounds), pads under the top round
    assert SY + BRK_HY + 1 < GB.HW - GB.R - 0.5 and max(BRK) + BRK_HZ < GB.ZR - GB.R - 0.5
    assert Z0 > GB.Z0 + 2 and ZT > GB.ZR + 20
    # clear of the first rear tyre (its top is at z TIRE_OD) and inside the body width
    assert Z0 > P["TIRE_OD"] + 5 and SY + SR < GB.HW
    assert ZT + SD * math.tan(SLASH) - Z0 <= P["PRINT_BED"]
    # pilot ends inside the pipe, below the top bore; the screw tip (10 from the head) stays inside the pilot
    assert X_PAD0 + PAD_T - SCR_DEPTH > SX - SR + 2 and max(BRK) < ZT - BORE_L - 3
    assert X_BACK + GB.T - 10 > X_PAD0 + PAD_T - SCR_DEPTH


def plate():
    checks()
    c = parts()
    h = ZT + SD * math.tan(SLASH) - Z0
    for k, (nm, ty) in enumerate((("StackL", 20 - SY + 0.0), ("StackR", 50 + SY))):
        c.append({"command": "solid.move", "params": {"bodies": [nm], "matrix": [1, 0, 0, 20 - X_PAD0 + 0.0, 0, 1, 0, ty,
                                                                                0, 0, 1, -Z0],
                                                      "name": f"{nm}ToBed"}})
    return c, h


def assembly():
    import gen_step_box as SB
    import gen_fifth_wheel as FW
    fw = FW.top_plate()[1] + FW.lock_bar()[1] + FW.keeper()[1] + FW.handle()[1] + FW.bracket("FWBracketL")[0] +         FW.bracket("FWBracketR")[0] + [FW.turn_right("FWBracketR")]
    return SB.assembly() + fw + parts()


def main():
    c, h = plate()
    scparams.write("exhaust", scparams.steps(NAMES) + c)
    import gen_step_box as SB, gen_fuel_tank as TK, gen_hood as GH
    import gen_fifth_wheel as FW
    names = list(dict.fromkeys(NAMES + SB.NAMES + TK.NAMES + GH.NAMES + FW.NAMES))
    scparams.write("exhaust_assembly", scparams.steps(names) + assembly())
    print(f"stacks at x {SX:.2f}, y +-{SY}, z {Z0}..{ZT} (slash to {ZT + SD * math.tan(SLASH):.1f}); print height {h:.1f}")


if __name__ == "__main__":
    main()
