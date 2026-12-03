"""Mud flaps: one behind each set of rear duals, hung from the frame rails
-> cad/solidcraft/mud_flaps.json (print plate: left and right flaps on their rear faces)
   mud_flaps_assembly.json (vehicle-frame fit check: the whole truck plus the flaps)
(run: python -I scripts/gen_mud_flaps.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

A plain flap (generic: recessed panel inside a raised border, no text) just behind the rear axle's tyres,
covering both duals, from 16 off the ground up to the frame. A hanger arm runs along its top edge in from
the outer end to a mount plate lying on the rail's outer face, between the rear crossmember's flange and
the rear LED hub clip.

Mounting, no glue: 2 x M2.5 x 8 from between the rails through the rail into blind pilots in the mount
plate, like the fuel tanks (the frame generator adds the rail holes from RAIL_HOLES).

Prints on the flap's rear face (border down; plate and arm stand up from it). PETG or TPU-look black PLA.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_driveline as D

P = FA.P
H = FA.H
E = H.E
NAMES = list(dict.fromkeys(FA.NAMES + ["MUDFLAP_Z0", "MUDFLAP_Y1", "MUDFLAP_T", "SCREW_PILOT", "RAIL_HOLE_Z",
                                       "HUB_CLIP_REAR_X"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z

ROUT = D.RAIL_IN + P["FRAME_RAIL_T"]               # 35, rail outer face
X_TYRE = D.X_R2 - P["TIRE_OD"] / 2                 # back of the rear axle's tyres
FT = P["MUDFLAP_T"]
FX1 = X_TYRE - 1.5                                 # flap front face
FX0 = FX1 - FT                                     # flap rear face (print bed)
FY0, FY1 = ROUT + 0.1, P["MUDFLAP_Y1"]
FZ0 = P["MUDFLAP_Z0"]
FZ1 = D.Z_RAIL0 + 10.0                             # flap top, up beside the rail
BORDER, RECESS = 3.0, 0.6
PX1 = FX0 + 13.5                                   # mount plate on the rail's outer face
PT = 6.0
PZ0, PZ1 = D.Z_RAIL0 + 1, D.Z_RAIL1 - 4
ZH = P["RAIL_HOLE_Z"]
SCREW_X = [FX0 + 5.0, FX0 + 10.0]
RAIL_HOLES = [(x, ZH) for x in SCREW_X]
SCR_DEPTH = 5.0                                    # blind pilot (M2.5 x 8: 4 rail + 4 thread)
ARM_X1 = FX1 + 4.0
ARM_Z0, ARM_Z1 = FZ1 - 6.0, FZ1


def flap(nm):
    """Left flap in the vehicle frame."""
    c = [box(f"{nm}Flap", FX0, FX1, FY0, FY1, FZ0, FZ1, op="new", body=nm),
         box(f"{nm}Plate", FX0, PX1, FY0, FY0 + PT, PZ0, PZ1, target=nm),
         box(f"{nm}Arm", FX1 - 0.5, ARM_X1, FY0, FY1, ARM_Z0, ARM_Z1, target=nm),
         box(f"{nm}Panel", FX0 - 1, FX0 + RECESS, FY0 + PT + BORDER, FY1 - BORDER, FZ0 + BORDER, ARM_Z0 - BORDER,
             op="cut", target=nm)]
    for k, x in enumerate(SCREW_X):
        c.append(cyl(f"{nm}Pilot{k}", [x, FY0 - 1, ZH], Y, P["SCREW_PILOT"], SCR_DEPTH + 1, op="cut", target=nm))
    return c


def parts():
    c = flap("MudFlapL")
    c.append({"command": "solid.mirror", "params": {"bodies": ["MudFlapL"], "plane": "XZ", "combine": False,
                                                    "body_name": "MudFlapR", "name": "MudFlapMirror"}})
    return c


def checks():
    import gen_frame as F
    import gen_lights as L
    # behind the tyres, ahead of the tail bar's brackets; the screw heads (inside the rail) clear the rear
    # crossmember's flange and the rear hub clip
    assert FX0 > L.TB_X1 - 0.01 and FX1 < X_TYRE - 1
    xf = F.X_REAR + F.EL                               # rear crossmember flange front end
    assert min(SCREW_X) - 2.35 > xf + 0.3 and max(SCREW_X) + 2.35 < L.P["HUB_CLIP_REAR_X"] - L.CLIP_L / 2 - 0.3
    assert PX1 < L.P["HUB_CLIP_REAR_X"] - L.CLIP_L / 2 - 0.5
    for x, z in F.RIVETS:
        assert not (FX0 - 3 < x < PX1 + 3), (x, z)
    # pilots in the plate, the M2.5 x 8 tip (4 past the rail) inside them; the flap covers the duals
    assert SCR_DEPTH < PT - 0.5 and 8 - P["FRAME_RAIL_T"] <= SCR_DEPTH
    assert FY1 >= 92.5 and PZ0 + 2 < ZH < PZ1 - 2


def plate():
    checks()
    c = parts()
    mv = lambda b, m: {"command": "solid.move", "params": {"bodies": [b], "matrix": m, "name": f"{b}ToBed"}}
    # left on its rear face: x' = y - FY0 + 10, y' = z - FZ0 + 10, z' = x - FX0
    c.append(mv("MudFlapL", [0, 1, 0, 10 - FY0, 0, 0, 1, 10 - FZ0, 1, 0, 0, -FX0]))
    # right (y < 0): x' = -y - FY0 + 80, y' = -z + FZ1 + 10, z' = x - FX0  (det +1)
    c.append(mv("MudFlapR", [0, -1, 0, 80 - FY0, 0, 0, -1, 10 + FZ1, 1, 0, 0, -FX0]))
    return c


def assembly():
    import gen_cab_steps as CS
    return CS.assembly() + parts()


def main():
    c = plate()
    scparams.write("mud_flaps", scparams.steps(NAMES) + c)
    import gen_lights as L, gen_cab_steps as CS
    scparams.write("mud_flaps_assembly", scparams.steps(list(dict.fromkeys(L.all_names() + CS.NAMES + NAMES)))
                   + assembly())
    print(f"mud flaps x {FX0}..{FX1}, y {FY0}..{FY1}, z {FZ0}..{FZ1}; plate x {FX0}..{PX1}; rail holes {RAIL_HOLES}")


if __name__ == "__main__":
    main()
