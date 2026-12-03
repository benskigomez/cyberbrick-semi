"""Battery box (side step box outside the left rail) with the power switch and a disconnect handle
-> cad/solidcraft/battery_box.json (print plate: box, cover, disconnect handle)
   battery_box_assembly.json (vehicle-frame fit check: frame + driveline + box + pack and switch dummies)
(run: python -I scripts/gen_battery_box.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

Where classic long-nose trucks carry batteries: a step box hung on the outside of the left rail, right
under the cab door and behind the front fender (the fuel tank goes behind it, under the sleeper). The 3S pack stands on edge (BATT_W vertical, BATT_H across). The
box's inner wall lies flat on the rail's outer face and is held by 3 x M2.5 x 8 driven from inside the
rail (heads hidden between the rails); pockets in that wall clear the bolt heads and rivets already on
the rail. The top stays under the body (frame top - FIT_LOOSE).

Inside, from the rear: back wall, the CyberBrick power switch board standing across the box with its
slide knob pointing back through a slot in the back wall, the board's standoff pad on a divider, the
pack's lead space, the pack, front wall. A printed red "battery disconnect" handle presses on the knob
and sticks out of the back wall like the real cut-off switch, so the truck switches on without opening
anything. The switch's output lead leaves through a hole in the inner wall below the rail and runs
up between the rails to the receiver in the sleeper.

The outer side is a cover held by 4 magnets in pads at the box ends (pull it off to swap the pack).
The cover carries the scale detail: ribbed panel, a step tread, latch blocks over the magnets.
Prints: box on its inner wall (open side up), cover on its inner face, handle on its grip.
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
    "BATT_L", "BATT_W", "BATT_H", "BATT_CLR", "BATT_BOX_REAR", "BATT_BOX_WALL", "BATT_BOX_IN_WALL",
    "BATT_LEAD_SPACE", "BATT_BOX_FLANGE", "BATT_COVER_T", "BATT_STEP_D", "SW_PCB_L", "SW_PCB_W", "SW_PCB_T",
    "SW_BODY_H", "SW_KNOB", "SW_KNOB_H", "SW_KNOB_U", "SW_TRAVEL", "SW_HOLE_U", "SW_PEG_U", "SW_PIN_L",
    "SW_STANDOFF", "SW_CAP_W", "SW_CAP_PROUD", "WIRE_HOLE_D", "MAGNET_D", "MAGNET_DEPTH", "FIT_LOOSE",
    "FIT_PRESS", "RIVET_D", "RIVET_H", "RAIL_HOLE_Z", "RAIL_SPLIT_1", "RAIL_SPLIT_2", "RAIL_LAP"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z
Xn, Yn = [-1, 0, 0], [0, -1, 0]

W, WI = P["BATT_BOX_WALL"], P["BATT_BOX_IN_WALL"]
CLR = P["BATT_CLR"]
FL = P["BATT_BOX_FLANGE"]
CT = P["BATT_COVER_T"]
MD, MDEP = P["MAGNET_D"], P["MAGNET_DEPTH"]
HEAD_D, HEAD_H = 4.7, 1.5                  # M2.5 BHCS head (ISO 7380)

# ---- y (across): rail outer face, inner wall, interior, rim ----
Y_RAIL = D.RAIL_IN + P["FRAME_RAIL_T"]      # 35, rail outer face
Y_IN = Y_RAIL + WI                         # interior starts
RIM = Y_IN + P["BATT_H"] + 2 * CLR         # open side (cover face)

# ---- z: top just under the body, interior = pack height + clearance ----
Z_TOP = D.Z_RAIL1 - P["FIT_LOOSE"]
Z_IN1 = Z_TOP - W
Z_IN0 = Z_IN1 - (P["BATT_W"] + 2 * CLR)
Z_BOT = Z_IN0 - W
ZC = (Z_IN0 + Z_IN1) / 2                   # switch board center height

# ---- x (along), rear to front ----
XB = P["BATT_BOX_REAR"]                    # back wall outer face
XW = XB + W                                # back wall inner face
G_SW = 1.5                                 # switch body top to the back wall
X_BODY = XW + G_SW                         # switch body top (knob points -x)
X_PCB_F = X_BODY + P["SW_BODY_H"]          # board face (switch side)
X_PCB_B = X_PCB_F + P["SW_PCB_T"]          # board back (pins side)
XD = X_PCB_B + P["SW_STANDOFF"]            # divider rear face
X_PK0 = XD + W + P["BATT_LEAD_SPACE"]      # pack bay rear
X_PK1 = X_PK0 + P["BATT_L"] + 2 * CLR      # pack bay front
XF = X_PK1 + W                             # front wall outer face

# ---- switch board in the box: tab edge against the inner wall, u = distance from the tab edge ----
YB = Y_IN + 0.15


def yu(u):
    return YB + u


KNOB_ON, KNOB_OFF = P["SW_KNOB_U"], P["SW_KNOB_U"] - P["SW_TRAVEL"]   # knob center, the two ends (VERIFY)
CAP_W, CAP_H = P["SW_CAP_W"], 6.5
SLOT_Y0, SLOT_Y1 = yu(KNOB_OFF) - CAP_W / 2 - 0.3, yu(KNOB_ON) + CAP_W / 2 + 0.3
SLOT_HZ = CAP_H / 2 + 0.3
PAD_U1, PAD_HZ = 7.5, 6.5                  # standoff pad: u 0..7.5 (clear of the switch pins at u > 8.8)
PEG_D, PEG_L = 1.8, 1.4
FPAD_Z = 16.0
MAG_Z = (Z_BOT + 8, Z_TOP - 8)
MAG_X = ((XB - FL + XW) / 2, (XF + FL + XF - W) / 2)   # middle of pad + end wall
NOTCH_W, NOTCH_H = 10.0, 8.0               # lead notch at the divider's top outer corner
WIRE_X, WIRE_Z = (XW + X_PCB_F) / 2, D.Z_RAIL0 - P["WIRE_HOLE_D"] / 2 - 4   # under the rail

# ---- box screws through the rail (from inside), clear of the motor plate tabs and existing holes ----
ZH = P["RAIL_HOLE_Z"]
SCREW_X = [X_PK0 + 6, XF - W - 10.5, XF - W - 4]   # front pair just ahead of the RAIL_SPLIT_1 lap
LAPS = [(P[k] - P["RAIL_LAP"] / 2, P[k] + P["RAIL_LAP"] / 2) for k in ("RAIL_SPLIT_1", "RAIL_SPLIT_2")]
for x in SCREW_X:                          # a hole in a halved splice would split across the two rail pieces
    assert all(not (a - P["SCREW_CLEAR"] / 2 - 1 < x < b + P["SCREW_CLEAR"] / 2 + 1) for a, b in LAPS), f"box screw at x {x} in a rail lap"
RAIL_HOLES = [(x, ZH) for x in SCREW_X]
MOTOR_TAB = (D.PL_X0 - 4, D.PL_X1 + D.TAB_L + 4)
for x in SCREW_X:
    assert not (MOTOR_TAB[0] < x < MOTOR_TAB[1]), f"box screw at x {x} hits the motor plate tab"
    assert X_PK0 < x < X_PK1, "box screws must be in the pack bay (the inner wall is free there)"
assert Z_BOT > 15, f"battery box floor {Z_BOT} too close to the ground"
assert SLOT_Y1 < RIM - 1 and SLOT_Y0 > Y_IN + 1, "handle slot runs into a wall"
assert WIRE_Z + P["WIRE_HOLE_D"] / 2 < D.Z_RAIL0 - 1, "wire hole must be below the rail"


def reliefs():
    """Bolt heads and rivets already on the left rail's outer face, inside the box's x span."""
    import gen_frame as F
    out = []
    for x, z in F.HOLES:
        if (x, z) in RAIL_HOLES:
            continue
        if XB - HEAD_D / 2 - 0.5 < x < XF + HEAD_D / 2 + 0.5:
            out.append(("H", x, z, HEAD_D + 0.9, HEAD_H + 0.4))
    for x, z in F.RIVETS:
        if XB - 2 < x < XF + 2:
            out.append(("R", x, z, P["RIVET_D"] + 1.0, P["RIVET_H"] + 0.4))
    for k, x, z, d, h in out:
        assert XB + 1 < x - d / 2 and x + d / 2 < XF - 1, f"rail {k} at x {x} is under a box end wall"
        assert Z_BOT + 1 < z - d / 2 and z + d / 2 < Z_TOP - 1
    return out


def battery_box():
    nm = "BattBox"
    c, v = [], 0.0

    def add(step, dv):
        nonlocal v
        c.append(step)
        v += dv

    L, Wy, Hz = XF - XB, RIM - Y_RAIL, Z_TOP - Z_BOT
    add(box(f"{nm}Shell", XB, XF, Y_RAIL, RIM, Z_BOT, Z_TOP, op="new", body=nm), L * Wy * Hz)
    ix0, ix1 = XW, X_PK1
    add(box(f"{nm}Inside", ix0, ix1, Y_IN, RIM + 1, Z_IN0, Z_IN1, op="cut", target=nm),
        -(ix1 - ix0) * (RIM - Y_IN) * (Z_IN1 - Z_IN0))
    add(box(f"{nm}Divider", XD, XD + W, Y_IN, RIM, Z_IN0, Z_IN1, target=nm), W * (RIM - Y_IN) * (Z_IN1 - Z_IN0))
    add(box(f"{nm}LeadNotch", XD - 0.1, XD + W + 0.1, RIM - NOTCH_W, RIM + 1, Z_IN1 - NOTCH_H, Z_IN1, op="cut",
            target=nm), -W * NOTCH_W * NOTCH_H)
    # switch standoff pad, pegs, board screw pilot
    add(box(f"{nm}Pad", X_PCB_B, XD, Y_IN, yu(PAD_U1), ZC - PAD_HZ, ZC + PAD_HZ, target=nm),
        P["SW_STANDOFF"] * (yu(PAD_U1) - Y_IN) * 2 * PAD_HZ)
    for i, dz in enumerate((-4, 4)):
        add(cyl(f"{nm}Peg{i}", [X_PCB_B, yu(P["SW_PEG_U"]), ZC + dz], Xn, PEG_D, PEG_L, target=nm),
            math.pi * (PEG_D / 2) ** 2 * PEG_L)
    add(cyl(f"{nm}SwPilot", [X_PCB_B - 0.5, yu(P["SW_HOLE_U"]), ZC], X, P["SCREW_PILOT"], P["SW_STANDOFF"] + W + 1,
            op="cut", target=nm), -math.pi * (P["SCREW_PILOT"] / 2) ** 2 * (P["SW_STANDOFF"] + W))
    # magnet pads at both ends (beside the rim, clear of the handle)
    for tag, x0, x1 in (("R", XB - FL, XB), ("F", XF, XF + FL)):
        for j, (z0, z1) in enumerate(((Z_BOT, Z_BOT + FPAD_Z), (Z_TOP - FPAD_Z, Z_TOP))):
            add(box(f"{nm}Pad{tag}{j}", x0, x1, RIM - 6, RIM, z0, z1, target=nm), FL * 6 * FPAD_Z)
    for i, mx in enumerate(MAG_X):
        for j, mz in enumerate(MAG_Z):
            add(cyl(f"{nm}Mag{i}{j}", [mx, RIM + 0.5, mz], Yn, MD, MDEP + 0.5, op="cut", target=nm),
                -math.pi * (MD / 2) ** 2 * MDEP)
    # handle slot through the back wall
    add(box(f"{nm}Slot", XB - 0.1, XW + 0.1, SLOT_Y0, SLOT_Y1, ZC - SLOT_HZ, ZC + SLOT_HZ, op="cut", target=nm),
        -W * (SLOT_Y1 - SLOT_Y0) * 2 * SLOT_HZ)
    # wire hole through the inner wall, below the rail
    add(cyl(f"{nm}Wire", [WIRE_X, Y_RAIL - 0.5, WIRE_Z], Y, P["WIRE_HOLE_D"], WI + 1, op="cut", target=nm),
        -math.pi * (P["WIRE_HOLE_D"] / 2) ** 2 * WI)
    # screw pilots from the rail face, and reliefs for what is already on the rail
    for i, x in enumerate(SCREW_X):
        add(cyl(f"{nm}Pilot{i}", [x, Y_RAIL - 0.5, ZH], Y, P["SCREW_PILOT"], 4.5, op="cut", target=nm),
            -math.pi * (P["SCREW_PILOT"] / 2) ** 2 * 4)
    for i, (k, x, z, d, h) in enumerate(reliefs()):
        add(cyl(f"{nm}Relief{k}{i}", [x, Y_RAIL - 0.5, z], Y, d, h + 0.5, op="cut", target=nm),
            -math.pi * (d / 2) ** 2 * h)
    return nm, c, v


def cover():
    nm = "BattCover"
    c, v = [], 0.0

    def add(step, dv):
        nonlocal v
        c.append(step)
        v += dv

    x0, x1 = XB - FL, XF + FL
    y1 = RIM + CT
    add(box(f"{nm}Plate", x0, x1, RIM, y1, Z_BOT, Z_TOP, op="new", body=nm), (x1 - x0) * CT * (Z_TOP - Z_BOT))
    LX, LZ, LH = 8.0, 10.0, 1.5                       # latch blocks over the magnets
    for i, mx in enumerate(MAG_X):
        for j, mz in enumerate(MAG_Z):
            add(box(f"{nm}Latch{i}{j}", mx - LX / 2, mx + LX / 2, y1, y1 + LH, mz - LZ / 2, mz + LZ / 2, target=nm),
                LX * LH * LZ)
            add(cyl(f"{nm}Mag{i}{j}", [mx, RIM - 0.5, mz], Y, MD, MDEP + 0.5, op="cut", target=nm),
                -math.pi * (MD / 2) ** 2 * MDEP)
    # step tread across the middle, ribbed panel above and below it
    sz0 = ZC - 1.2
    sx0, sx1 = XB + 4, XF - 4
    add(box(f"{nm}Step", sx0, sx1, y1, y1 + P["BATT_STEP_D"], sz0, sz0 + 2.4, target=nm),
        (sx1 - sx0) * P["BATT_STEP_D"] * 2.4)
    rx0, rx1 = MAG_X[0] + LX / 2 + 1.5, MAG_X[1] - LX / 2 - 1.5
    ribs = [z for z in (Z_BOT + 5 + 7 * k for k in range(9)) if abs(z + 0.6 - ZC) > 4 and z + 1.2 < Z_TOP - 4]
    for k, z in enumerate(ribs):
        add(box(f"{nm}Rib{k}", rx0, rx1, y1, y1 + 0.8, z, z + 1.2, target=nm), (rx1 - rx0) * 0.8 * 1.2)
    return nm, c, v, len(ribs)


def handle():
    nm = "SwHandle"
    kc = yu(KNOB_ON)
    x_in = X_BODY - 0.05                     # inner end, just off the switch body
    x_out = XB - P["SW_CAP_PROUD"]
    fin_t, fin_w, fin_h = 2.0, 2.5, 10.0
    c = [box(f"{nm}Stem", x_out + fin_t, x_in, kc - CAP_W / 2, kc + CAP_W / 2, ZC - CAP_H / 2, ZC + CAP_H / 2,
             op="new", body=nm),
         box(f"{nm}Grip", x_out, x_out + fin_t, kc - fin_w / 2, kc + fin_w / 2, ZC - fin_h / 2, ZC + fin_h / 2,
             target=nm)]
    s, dep = P["SW_KNOB"] + P["FIT_PRESS"], P["SW_KNOB_H"] + 0.1
    c.append(box(f"{nm}Socket", x_in - dep, x_in + 0.5, kc - s / 2, kc + s / 2, ZC - s / 2, ZC + s / 2, op="cut",
                 target=nm))
    v = (x_in - x_out - fin_t) * CAP_W * CAP_H + fin_t * fin_w * fin_h - s * s * dep
    return nm, c, v, x_out


def dummies():
    """Pack and switch (board, slide switch, knob, connectors, pin zone) for the fit check: not printed."""
    c = [box("Pack", X_PK0 + CLR, X_PK1 - CLR, Y_IN + CLR, RIM - CLR, Z_IN0 + CLR, Z_IN1 - CLR, op="new"),
         box("SwPCB", X_PCB_F, X_PCB_B, YB, yu(P["SW_PCB_W"]), ZC - P["SW_PCB_L"] / 2, ZC + P["SW_PCB_L"] / 2, op="new")]
    for i, (u, dz, d) in enumerate(((P["SW_HOLE_U"], 0, 2.7), (P["SW_PEG_U"], -4, 2.0), (P["SW_PEG_U"], 4, 2.0))):
        c.append(cyl(f"SwPCBHole{i}", [X_PCB_F - 0.5, yu(u), ZC + dz], X, d, P["SW_PCB_T"] + 1, op="cut", target="SwPCB"))
    c += [box("SwBody", X_BODY, X_PCB_F, yu(7.66), yu(20.36), ZC - 3.35, ZC + 3.35, op="new"),
          box("SwKnob", X_BODY - P["SW_KNOB_H"], X_BODY, yu(KNOB_ON) - P["SW_KNOB"] / 2, yu(KNOB_ON) + P["SW_KNOB"] / 2,
              ZC - P["SW_KNOB"] / 2, ZC + P["SW_KNOB"] / 2, op="new"),
          box("SwConnTop", X_PCB_F - 6.0, X_PCB_F, yu(9), yu(19), ZC + 5, ZC + 15.5, op="new"),
          box("SwConnBot", X_PCB_F - 6.0, X_PCB_F, yu(9), yu(19), ZC - 15.5, ZC - 5, op="new"),
          box("SwPins", X_PCB_B, X_PCB_B + P["SW_PIN_L"], yu(8.9), yu(20.4), ZC - 3.4, ZC + 3.4, op="new")]
    return c


def mv(bodies, m, name):
    return {"command": "solid.move", "params": {"bodies": bodies, "matrix": m, "name": name}}


def plate():
    bn, bc, bv = battery_box()
    cn, cc, cv, nr = cover()
    hn, hc, hv, x_out = handle()
    L = XF - XB + 2 * FL
    # box on its inner wall (y = Y_RAIL down): Xp = x, Yp = -z, Zp = y - Y_RAIL
    c = bc + [mv([bn], [1, 0, 0, 5 + FL - XB, 0, 0, -1, 5 + Z_TOP, 0, 1, 0, -Y_RAIL], "BattBoxToBed")]
    # cover on its inner face (y = RIM down)
    c += cc + [mv([cn], [1, 0, 0, 5 + FL - XB, 0, 0, -1, 15 + (Z_TOP - Z_BOT) + Z_TOP, 0, 1, 0, -RIM], "BattCoverToBed")]
    # handle on its grip (x = x_out down): Xp = y, Yp = z, Zp = x - x_out
    kc = yu(KNOB_ON)
    c += hc + [mv([hn], [0, 1, 0, 5 + L + 15 - kc, 0, 0, 1, 20 - ZC, 1, 0, 0, -x_out], "SwHandleToBed")]
    return c, bv + cv + hv, (bv, cv, hv, nr, L)


def assembly():
    import gen_frame as F
    a = F.assembly()
    a += battery_box()[1] + cover()[1] + handle()[1] + dummies()
    return a


def main():
    c, vol, (bv, cv, hv, nr, L) = plate()
    scparams.write("battery_box", scparams.steps(NAMES) + c)
    scparams.write("battery_box_assembly", scparams.steps(NAMES) + assembly())
    print(f"box x {XB:.2f}..{XF:.2f} (pads to {XB - FL:.2f}..{XF + FL:.2f}), y {Y_RAIL}..{RIM:.2f} (cover to {RIM + CT:.2f}, "
          f"step to {RIM + CT + P['BATT_STEP_D']:.2f}), z {Z_BOT:.2f}..{Z_TOP:.2f}")
    print(f"switch board x {X_PCB_F:.2f}..{X_PCB_B:.2f}, center z {ZC:.2f}; divider {XD:.2f}; pack bay {X_PK0:.2f}..{X_PK1:.2f}")
    print(f"handle slot y {SLOT_Y0:.2f}..{SLOT_Y1:.2f}; wire hole x {WIRE_X:.2f} z {WIRE_Z:.2f}; ribs {nr}")
    print(f"rail holes (x, z): {RAIL_HOLES}; reliefs: {[(k, x, z) for k, x, z, d, h in reliefs()]}")
    print(f"volumes: box {bv:.3f}, cover {cv:.3f}, handle {hv:.3f}")
    print(f"expect battery_box: 3 bodies, volume {vol:.3f}")
    print("expect battery_box_assembly: 30 + 3 + 7 = 40 bodies")


if __name__ == "__main__":
    main()
