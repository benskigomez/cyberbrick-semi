"""Grab handles: a vertical grab bar on each side of the sleeper's front edge, just behind the cab door
-> cad/solidcraft/grab_handles.json (print plate: left and right handles lying on their sides)
   grab_handles_assembly.json (vehicle-frame fit check: the whole truck plus the handles)
(run: python -I scripts/gen_grab_handles.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

Where a classic sleeper truck has its tall grab handle: on the side, right behind the cab, at shoulder
height from the cab step. The cab's own rear corners are rounded right up to the door, so the handle sits
on the sleeper's flat side just behind its rounded front corner, above the baggage door: 2 feet and a flat
bar (5 x 3, outer edges rounded) standing 7 off the side.

Mounting, no glue: one M2.5 x 6 per foot from inside the sleeper through the side wall into a blind pilot
(gen_body_cab cuts the clearance holes from cab_screws()).

Prints lying on its side (the feet and bar are all 5 wide in x, so one flat face is on the bed). PETG
(chrome-look silver or black).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_body_cab as GB

P = FA.P
H = FA.H
E = H.E
NAMES = list(dict.fromkeys(GB.NAMES + ["GRAB_X", "GRAB_Z0", "GRAB_Z1", "SCREW_PILOT"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z

HW, T = GB.HW, GB.T
GX = P["GRAB_X"]
W = 5.0                                              # width (x) of feet and bar
ZA, ZB = P["GRAB_Z0"], P["GRAB_Z1"]
FOOT_H = 7.0                                         # foot height (z)
Y0 = HW + 0.1                                        # mounting face
BAR_T = 3.0                                          # bar thickness (y)
STAND = 7.0                                          # grip gap between the side and the bar
BY0 = HW + STAND                                     # bar inner face
BY1 = BY0 + BAR_T                                    # bar / foot outer face
EDGE_R = 1.0
SCR_DEPTH = 4.5                                      # blind pilot (M2.5 x 6: 2 wall + 0.1 + 3.9)


def handle(nm):
    """Left handle in the vehicle frame."""
    x0, x1 = GX - W / 2, GX + W / 2
    c = [box(f"{nm}Bar", x0, x1, BY0, BY1, ZA - FOOT_H / 2, ZB + FOOT_H / 2, op="new", body=nm)]
    for k, z in enumerate((ZA, ZB)):
        c.append(box(f"{nm}Foot{k}", x0, x1, Y0, BY0 + 0.5, z - FOOT_H / 2, z + FOOT_H / 2, target=nm))
    zm = (ZA + ZB) / 2
    c.append({"command": "solid.fillet", "params": {"edges": [[x0, BY1, zm], [x1, BY1, zm]], "radius": E(EDGE_R),
                                                    "body": nm, "name": f"{nm}Round"}})
    for k, z in enumerate((ZA, ZB)):
        c.append(cyl(f"{nm}Pilot{k}", [GX, Y0 - 1, z], Y, P["SCREW_PILOT"], SCR_DEPTH + 1, op="cut", target=nm))
    return c


def parts():
    c = handle("GrabL")
    c.append({"command": "solid.mirror", "params": {"bodies": ["GrabL"], "plane": "XZ", "combine": False,
                                                    "body_name": "GrabR", "name": "GrabMirror"}})
    return c


def cab_screws():
    return [(f"Grab{s}{k}", [GX, sg * (HW - T), z], [0, sg, 0]) for s, sg in (("L", 1), ("R", -1))
            for k, z in enumerate((ZA, ZB))]


def checks():
    # on the sleeper's flat side: behind its rounded front corner, clear of the baggage door groove,
    # under the roof round; screw heads (4.7) inside the sleeper
    x_flat = GB.XJS - GB.R - 0.5
    bag = GB.GROOVES["BagDoor"]
    assert GX + W / 2 < x_flat
    assert ZA - FOOT_H / 2 > max(z for _, z in bag) + 2 and ZB + FOOT_H / 2 < GB.ZR - GB.R - 1
    assert SCR_DEPTH < BY0 + 0.5 - Y0 - 0.4 and 6 - T - 0.1 < SCR_DEPTH + 0.01


def plate():
    checks()
    c = parts()
    mv = lambda b, m: {"command": "solid.move", "params": {"bodies": [b], "matrix": m, "name": f"{b}ToBed"}}
    # on the -x face: x' = y + tx, y' = z + ty, z' = x - (GX - W/2)   ([[0,1,0],[0,0,1],[1,0,0]], det +1)
    c.append(mv("GrabL", [0, 1, 0, 10 - Y0, 0, 0, 1, 10 - (ZA - FOOT_H / 2), 1, 0, 0, -(GX - W / 2)]))
    # right (y < 0): x' = -y + tx, y' = -z + ty, z' = x - (GX - W/2)  ([[0,-1,0],[0,0,-1],[1,0,0]], det +1)
    c.append(mv("GrabR", [0, -1, 0, 30 - Y0, 0, 0, -1, 10 + ZB + FOOT_H / 2, 1, 0, 0, -(GX - W / 2)]))
    return c


def assembly():
    import gen_mud_flaps as MF
    return MF.assembly() + parts()


def all_names():
    import gen_lights as L, gen_cab_steps as CS, gen_mud_flaps as MF
    return list(dict.fromkeys(L.all_names() + CS.NAMES + MF.NAMES + NAMES))


def main():
    c = plate()
    scparams.write("grab_handles", scparams.steps(NAMES) + c)
    scparams.write("grab_handles_assembly", scparams.steps(all_names()) + assembly())
    print(f"grab handles x {GX - W / 2}..{GX + W / 2}, feet z {ZA} / {ZB}, bar y {BY0}..{BY1}")


if __name__ == "__main__":
    main()
