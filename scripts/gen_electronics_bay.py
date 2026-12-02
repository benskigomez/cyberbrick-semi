"""Electronics bay: tray on the rails under the sleeper, carrying the receiver shield + core board
-> cad/solidcraft/electronics_tray.json (print plate: the tray + the cab mount)
   electronics_bay_assembly.json (vehicle-frame fit check: frame + driveline + battery box + tray + receiver dummy)
(run: python -I scripts/gen_electronics_bay.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

The receiver hides in the sleeper (scale-look rule). A flat PETG tray lies on the rail tops between the
splice-2 crossmember and the motor mount, held by 4 x M2.5 x 10 driven down into pilots in the tops of
the crossmember's end flanges and the motor-mount tabs (both sit just under the rail top). Nothing under
it moves: the motor is ahead, under the cab; the propshaft runs 15 below.

The receiver shield mounts like on the official Truck: core board down, hanging between 4 posts at the
shield's corner holes (the core clears posts at the holes, checked against the official STEP), connectors
up, so every SH1.0 / XH plug is reachable once the sleeper body is lifted off. M2.5 x 6 through each
corner hole into the post.

Wire slots: front (motor leads, steering servo, front lights come up from between the rails ahead of the
motor plate), rear (tail lights, down through the splice-2 crossmember's arch), left (battery cable from
the power switch, which leaves the battery box under the left rail). Zip-tie slot pairs hold the front and
rear bundles flat on the tray. Prints flat, posts up.

Body mounts: the cab/sleeper shell (gen_body_cab.py) stands on 4 magnet columns. The rear pair lands on
magnet pockets in this tray, the front pair on the cab mount: a small plate on the rail tops over the
splice-1 crossmember, screwed into its flange-top pilots like the tray.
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
NAMES = list(dict.fromkeys(FA.NAMES + [
    "EB_T", "EB_X0", "EB_X1", "RX_L", "RX_W", "RX_H", "RX_HOLE_L", "RX_HOLE_W", "RX_X", "RX_STANDOFF",
    "EB_WIRE_SLOT_W", "SCREW_PILOT", "SCREW_CLEAR", "FRAME_RAIL_T", "RAIL_SPLIT_1", "RAIL_SPLIT_2", "MAGNET_D",
    "MAGNET_DEPTH", "CAB_MOUNT_Y", "CAB_MOUNT_X_REAR", "CAB_MOUNT_L"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z

T = P["EB_T"]
X0, X1 = P["EB_X0"], P["EB_X1"]
YW = D.RAIL_IN + P["FRAME_RAIL_T"]                  # tray covers the rail tops to their outer faces
Z0 = D.Z_RAIL1
Z1 = Z0 + T
RXC = (P["RX_X"], 0.0)
POST_D = 6.0                                        # matches the shield's corner pads
POST_H = P["RX_STANDOFF"]
PILOT_DEP = 6.0
Z_BOARD = Z1 + POST_H
RX_HOLES = [(RXC[0] + sx * P["RX_HOLE_L"] / 2, RXC[1] + sy * P["RX_HOLE_W"] / 2) for sx in (-1, 1) for sy in (-1, 1)]
SW = P["EB_WIRE_SLOT_W"] / 2
SLOTS = {                                           # name: (x0, x1, y0, y1)
    "Front": (D.PL_X1 + 3, X1 - 4, -SW, SW),
    "Rear": (P["RAIL_SPLIT_2"] + D.P["CM_T"] / 2 + 2, P["RAIL_SPLIT_2"] + D.P["CM_T"] / 2 + 12, -SW, SW),
    "Batt": (-246.0, -233.0, 17.0, 28.0),
}
TIE_W, TIE_L, TIE_DY = 1.6, 3.2, 4.5                # zip-tie slot pairs either side of a bundle
TIES = [(-197.0, 0.0), (-238.0, 0.0)]
MY = P["CAB_MOUNT_Y"]
BODY_MAG_REAR = [(P["CAB_MOUNT_X_REAR"], s * MY) for s in (1, -1)]   # body magnets in the tray (sleeper columns)
CM_X = P["RAIL_SPLIT_1"]                            # front cab-mount plate, on the splice-1 crossmember
CM_L = P["CAB_MOUNT_L"]
BODY_MAG_FRONT = [(CM_X, s * MY) for s in (1, -1)]
MAG_R, MAG_DEP = P["MAGNET_D"] / 2, P["MAGNET_DEPTH"]


def screws():
    import gen_frame as F
    return list(F.CM_TRAY_PILOTS) + list(D.TRAY_PILOTS)


def tray():
    nm = "ElecTray"
    c = [box(f"{nm}Plate", X0, X1, -YW, YW, Z0, Z1, op="new", body=nm)]
    v = (X1 - X0) * 2 * YW * T
    for k, (x0, x1, y0, y1) in SLOTS.items():
        c.append(box(f"{nm}Slot{k}", x0, x1, y0, y1, Z0 - 1, Z1 + 1, op="cut", target=nm))
        v -= (x1 - x0) * (y1 - y0) * T
    for i, (x, y) in enumerate(TIES):
        for s in (-1, 1):
            yc = y + s * TIE_DY
            c.append(box(f"{nm}Tie{i}{'L' if s > 0 else 'R'}", x - TIE_L / 2, x + TIE_L / 2, yc - TIE_W / 2, yc + TIE_W / 2,
                         Z0 - 1, Z1 + 1, op="cut", target=nm))
            v -= TIE_L * TIE_W * T
    for i, (x, y) in enumerate(screws()):
        c.append(cyl(f"{nm}Screw{i}", [x, y, Z0 - 1], Z, P["SCREW_CLEAR"], T + 2, op="cut", target=nm))
        v -= math.pi * (P["SCREW_CLEAR"] / 2) ** 2 * T
    for i, (x, y) in enumerate(RX_HOLES):
        c.append(cyl(f"{nm}Post{i}", [x, y, Z1], Z, POST_D, POST_H, target=nm))
        v += math.pi * (POST_D / 2) ** 2 * POST_H
        c.append(cyl(f"{nm}PostPilot{i}", [x, y, Z_BOARD - PILOT_DEP], Z, P["SCREW_PILOT"], PILOT_DEP + 1, op="cut", target=nm))
        v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * PILOT_DEP
    for i, (x, y) in enumerate(BODY_MAG_REAR):
        c.append(cyl(f"{nm}Mag{i}", [x, y, Z1 - MAG_DEP], Z, P["MAGNET_D"], MAG_DEP + 1, op="cut", target=nm))
        v -= math.pi * MAG_R ** 2 * MAG_DEP
    return nm, c, v


def cab_mount():
    """Front body mount: plate on the rail tops over the splice-1 crossmember, 2 x M2.5 x 10 into its flange-top
    pilots, 2 magnet pockets for the cab's front columns."""
    import gen_frame as F
    nm = "CabMount"
    c = [box(f"{nm}Plate", CM_X - CM_L / 2, CM_X + CM_L / 2, -YW, YW, Z0, Z1, op="new", body=nm)]
    v = CM_L * 2 * YW * T
    for i, (x, y) in enumerate(F.CM_CAB_PILOTS):
        c.append(cyl(f"{nm}Screw{i}", [x, y, Z0 - 1], Z, P["SCREW_CLEAR"], T + 2, op="cut", target=nm))
        v -= math.pi * (P["SCREW_CLEAR"] / 2) ** 2 * T
    for i, (x, y) in enumerate(BODY_MAG_FRONT):
        c.append(cyl(f"{nm}Mag{i}", [x, y, Z1 - MAG_DEP], Z, P["MAGNET_D"], MAG_DEP + 1, op="cut", target=nm))
        v -= math.pi * MAG_R ** 2 * MAG_DEP
    return nm, c, v


def receiver_dummy():
    """Shield board, connector space above, core envelope between the posts (from the official STEP): not printed."""
    x, y = RXC
    hl, hw = P["RX_L"] / 2, P["RX_W"] / 2
    zt = Z_BOARD + 1.6
    core_in = P["RX_HOLE_L"] / 2 - POST_D / 2 - 0.1     # the real core's corners clear the posts
    return [box("RxBoard", x - hl, x + hl, y - hw, y + hw, Z_BOARD, zt, op="new"),
            box("RxConnectors", x - hl, x + hl, y - hw, y + hw, zt, zt + 9.2, op="new"),
            box("RxCore", x - core_in, x + core_in, y - 14.5, y + 12.5, Z_BOARD - 10.65, Z_BOARD, op="new")]


def checks():
    sc = screws()
    for k, (x0, x1, y0, y1) in SLOTS.items():
        for (x, y) in sc + RX_HOLES:
            r = POST_D / 2 if (x, y) in RX_HOLES else P["SCREW_CLEAR"] / 2 + 1.0
            assert not (x0 - r < x < x1 + r and y0 - r < y < y1 + r), f"slot {k} hits a hole at {x, y}"
        assert X0 + 2 <= x0 and x1 <= X1 - 2, f"slot {k} breaks the tray edge"
    # receiver footprint stays off the wire slots, and the core clears the tray
    rx0, rx1 = RXC[0] - P["RX_L"] / 2, RXC[0] + P["RX_L"] / 2
    for k, (x0, x1, y0, y1) in SLOTS.items():
        assert x1 < rx0 or x0 > rx1, f"receiver over slot {k}"
    assert Z_BOARD - 10.65 > Z1 + 1.0, "core board too close to the tray"
    # body magnets: off the slots, the screw heads (r 2.5) and the receiver
    for (x, y) in BODY_MAG_REAR:
        assert X0 + 4 < x - MAG_R and all(math.hypot(x - sx, y - sy) > MAG_R + 2.5 + 1.5 for sx, sy in sc)
        assert all(not (x0 - MAG_R - 1 < x < x1 + MAG_R + 1 and y0 - MAG_R - 1 < y < y1 + MAG_R + 1)
                   for (x0, x1, y0, y1) in SLOTS.values())
        assert x < rx0 - 10
    # the front slot is ahead of the motor plate, the rear one ahead of the crossmember web
    assert SLOTS["Front"][0] > D.PL_X1 and SLOTS["Rear"][0] > P["RAIL_SPLIT_2"] + D.P["CM_T"] / 2
    for x, y in sc:
        assert X0 + 4 < x < X1 - 4 and abs(y) < D.RAIL_IN - 1.5


def plate():
    checks()
    n, c, v = tray()
    c.append({"command": "solid.move", "params": {"bodies": [n], "matrix": [1, 0, 0, 10 - X0, 0, 1, 0, 10 + YW, 0, 0, 1, -Z0],
                                                  "name": "ElecTrayToBed"}})
    m, cm, vm = cab_mount()
    cm.append({"command": "solid.move", "params": {"bodies": [m], "matrix": [1, 0, 0, 130 - (CM_X - CM_L / 2), 0, 1, 0, 10 + YW,
                                                                           0, 0, 1, -Z0], "name": "CabMountToBed"}})
    return c + cm, v + vm


def assembly():
    import gen_battery_box as BB
    a = BB.assembly()
    a += tray()[1] + cab_mount()[1] + receiver_dummy()
    return a


def main():
    c, v = plate()
    scparams.write("electronics_tray", scparams.steps(NAMES) + c)
    scparams.write("electronics_bay_assembly", scparams.steps(NAMES) + assembly())
    print(f"tray x {X0}..{X1}, y +-{YW}, z {Z0}..{Z1}; screws {screws()}")
    print(f"receiver center {RXC}, holes {RX_HOLES}, board z {Z_BOARD}..{Z_BOARD + 1.6}, top of plugs {Z_BOARD + 1.6 + 9.2:.1f}")
    print(f"slots {SLOTS}")
    print(f"expect electronics_tray: 2 bodies (tray + cab mount), volume {v:.3f}")
    print("expect electronics_bay_assembly: 40 + 2 + 3 = 45 bodies")


if __name__ == "__main__":
    main()
