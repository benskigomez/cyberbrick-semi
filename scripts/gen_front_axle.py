"""Front axle and steering
-> cad/solidcraft/front_axle.json (PETG: I-beam with kingpin bosses and frame brackets),
   steering_parts.json (PETG: 2 knuckles, 2 front hubs, 2 hub caps, 2 race spacers, tie rod, drag link,
   servo crossmember), front_axle_assembly.json (vehicle-frame fit check, wheels straight),
   front_axle_lock_left.json / front_axle_lock_right.json (the same at full lock)
(run: python -I scripts/gen_front_axle.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle; wheel center at
z = TIRE_OD / 2, y = +-TRACK_FRONT / 2.

Axle (rigid v1, like the rear hangers): an I-beam across the frame with a kingpin boss at each end
and a bracket under each rail, screwed through the rail (2 x M2.5 x 10 at RAIL_HOLE_Z). The beam
prints standing on its bottom face: bosses, bar and brackets are prisms in Z (45 deg chamfer under
each bracket, where the tie rod passes).

Knuckle (real truck layout): a fork around the beam's boss (upper and lower arm) with a web on the
outboard side carrying the spindle. The kingpin is an M3 x 18 screw: clearance in the upper arm, turning
in the boss (KP_HOLE), threaded into the lower arm. The kingpin sits KINGPIN_INSET inside the wheel
center, so the scrub radius is small (the kit servo is a 1 kgf.cm 9 g). The lower arm carries the
tie-rod arm, its end on the Ackermann line from the kingpin to the tandem center; the left knuckle's
upper arm also carries the drag link arm. Knuckles print on their +X face (spindle lying on the bed).

Front hub: flange (the same 10-lug circle as the rear) on two 6700ZZ around the printed spindle, with a
lip between the bearings and a printed spacer between the inner races. No pilot through the wheel: the
rim centers on its 10 lug screws (M2.5 x 6). The hub cap is clamped to the spindle end by an M2.5 x 8
through it, so it clamps the inner races (collar, race, spacer, race, cap) and does not turn.

Steering: the kit 180 deg servo hangs between the rails behind the axle (hidden under the hood), output
down, held by its tabs on a crossmember plate. The supplied half-arm horn (hole at HORN_R, drilled for
an M2 screw) drives a drag link across to the left knuckle's upper arm; a tie rod behind the axle
joins the two lower arms. All link pivots are vertical screws, so the linkage works in horizontal
planes (fine for a rigid axle). Servo limits are set in the app (STEER_LOCK_DEG).
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_axle_housing as H
import gen_driveline as D
import gen_wheels as WH

P = H.P
NAMES = list(dict.fromkeys(WH.NAMES + [
    "TRACK_FRONT", "WHEELBASE", "RAIL_HOLE_Z", "STEER_LOCK_DEG", "KINGPIN_INSET", "STEER_ARM_L", "DRAG_ARM_DY",
    "KP_BOSS_D", "KP_BOSS_H", "KP_HOLE", "KP_GAP", "KNUCKLE_FORK_T", "KNUCKLE_WEB_T", "BEAM_W", "BEAM_H", "LINK_W",
    "LINK_EYE_D", "TIE_ROD_T", "DRAG_LINK_T", "LINK_GAP", "SERVO_L", "SERVO_W", "SERVO_TAB_L", "SERVO_TAB_PITCH",
    "SERVO_TAB_H", "SERVO_TAB_T", "SERVO_TOWER_H", "SERVO_SPLINE_OFF", "SERVO_TAB_PILOT", "HORN_R", "HORN_HUB_H",
    "M2_PILOT", "FRONT_HUB_CAP", "FRONT_BRACKET_L", "HANGER_WEB_T", "FRAME_RAIL_H"]))
cyl, box, X, Y, Z, E = H.cyl, H.box, H.X, H.Y, H.Z, H.E

WCZ = P["TIRE_OD"] / 2                      # wheel center height
YW = P["TRACK_FRONT"] / 2                    # wheel center (left)
KY = YW - P["KINGPIN_INSET"]                 # kingpin (left), x = 0
RB = P["KP_BOSS_D"] / 2
ZB0, ZB1 = WCZ - P["KP_BOSS_H"] / 2, WCZ + P["KP_BOSS_H"] / 2
G = P["KP_GAP"]
FT = P["KNUCKLE_FORK_T"]
ZU0, ZU1 = ZB1 + G, ZB1 + G + FT             # upper fork arm
ZL0, ZL1 = ZB0 - G - (FT - 0.5), ZB0 - G     # lower fork arm
KW = H.SEAT / 2 + 0.025                      # knuckle half width: the spindle bottom is 0.025 off the bed when printed
Y_WEB0 = KY + RB + 0.5
Y_WEB1 = Y_WEB0 + P["KNUCKLE_WEB_T"]
SEAT = H.SEAT
BW = P["BRG_W"]
RACE = P["BRG_RACE_D"] / 2
Y_COL1 = Y_WEB1 + 0.5                        # collar (inner race shoulder)
Y_B1 = Y_COL1                                # hub inner end = bearing 1 inner face
Y_LIP = Y_B1 + BW
Y_B2 = Y_LIP + 1.0
Y_B2E = Y_B2 + BW
Y_SP_END = Y_B2E - 0.1                       # spindle end (the cap clamps the race)
Y_DISC_IN = Y_B2E + 0.1                      # hub flange face = disc inner face
Y_DISC_OUT = Y_DISC_IN + WH.DT
HUB_L = Y_DISC_IN - Y_B1
PKT = H.PKT
LIP_R = P["BRG_LIP_HOLE"] / 2
HFR = P["HUB_FLANGE_D"] / 2
HFT = P["HUB_FLANGE_T"]
CONE_R0 = HFR - (HUB_L - HFT)                # 45 deg cone under the flange from the inner end
SP_PIL = 8.0                                 # spindle end pilot depth (M2.5 x 8 through the cap)
CAP_L = Y_DISC_OUT + P["FRONT_HUB_CAP"] - Y_B2E
CAP_R = 7.5                                  # in the rim's 16.25 center bore, clear of the hub bore (PKT / 2)
TIRE_Y0 = Y_DISC_OUT - WH.FLT                # steer tire flange-side face

AL = P["STEER_ARM_L"]
ACK = KY / P["WHEELBASE"]
ARM_LO = (-AL, -AL * ACK)                    # lower (tie-rod) arm end, relative to the kingpin (left)
ARM_UP = (-AL, -P["DRAG_ARM_DY"])            # left upper (drag link) arm end
ER = P["LINK_EYE_D"] / 2
LW = P["LINK_W"]
LG = P["LINK_GAP"]
TR_Z0 = ZL1 + LG
TR_Z1 = TR_Z0 + P["TIE_ROD_T"]
DL_Z0 = ZU1 + LG
DL_Z1 = DL_Z0 + P["DRAG_LINK_T"]
HR = P["HORN_R"]
HORN_Z0 = DL_Z1 + LG                         # horn arm bottom (servo output points down)
TOWER_Z = HORN_Z0 + P["HORN_HUB_H"] + 1.2    # spline 3.5 long, socket 2.3 deep: tower 1.2 above the hub
CASE_TOP = TOWER_Z + P["SERVO_TOWER_H"]
TAB_Z = CASE_TOP - P["SERVO_TAB_H"]          # tab underside = crossmember plate top
SX = -AL - HR                                # servo spline x (horn points +X to the link)
SY = P["SERVO_SPLINE_OFF"]                   # spline y; case centered on y = 0
CLR = P["FIT_LOOSE"]
CUT_X, CUT_Y = P["SERVO_W"] + 2 * CLR, P["SERVO_L"] + 2 * CLR
PLY = D.PL_Y
WEB_T = P["HANGER_WEB_T"]
Z_RAIL0 = D.Z_RAIL0
CMZ0, CMZ1 = Z_RAIL0 + 1, D.Z_RAIL1 - 1
PL_X0, PL_X1 = SX - CUT_X / 2 - 3, SX + CUT_X / 2 + 3
ZH = P["RAIL_HOLE_Z"]
BRL = P["FRONT_BRACKET_L"] / 2
BEAM_HW = P["BEAM_W"] / 2
BEAM_Z1 = ZB0 + P["BEAM_H"]
BR_CH = BRL - BEAM_HW                        # 45 deg chamfer under each bracket
BR_Z0 = BEAM_Z1 - BR_CH                      # chamfer starts this high on the bar's side
CM_HOLES_X = (SX - 5.0, SX + 5.0)
# holes the frame rails need (gen_frame.py reads this): (x, z)
RAIL_HOLES = [(-BRL / 2, ZH), (BRL / 2, ZH)] + [(x, ZH) for x in CM_HOLES_X]
HOOD_PILOTS = [(SX, s * (PLY - WEB_T / 2)) for s in (1, -1)]   # hood pads (gen_hood), down into the flange tops

assert ZL1 < TR_Z0, "tie rod above the lower arms"
assert CASE_TOP < D.Z_RAIL1 + 1.0, "servo sticks up above the frame"


# ---------- small geometry ----------
def rot(p, a):
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def hull(pts):
    pts = sorted(set((round(x, 6), round(y, 6)) for x, y in pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 1e-12:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 1e-12:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def area(pts):
    return abs(sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))) / 2


def circle_pts(cx, cy, r, a0=0.0, a1=360.0, n=48):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + (0 if a1 - a0 >= 360 else 1))]


def seg_area(r, d):
    """Circle segment beyond a chord at distance d from the center."""
    return r * r * math.acos(d / r) - d * math.sqrt(r * r - d * d)


def strip_in_circle(r, w):
    """Area of a circle of radius r inside a centered strip of half width w (w < r)."""
    return 2 * (w * math.sqrt(r * r - w * w) + r * r * math.asin(w / r))


def prism(name, pts, z0, z1, op="new", target=None):
    sk = f"{name}Sk"
    p = {"sketch": sk, "distance": E(z1 - z0), "operation": op, "name": name}
    if op == "new":
        p["body_name"] = target or name
    else:
        p["targets"] = [target]
    return [{"command": "sketch.create", "params": {"plane": "XY", "offset": E(z0), "name": sk}},
            {"command": "sketch.line", "params": {"points": [[round(x, 5), round(y, 5)] for x, y in pts], "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": p}]


def prism_xz(name, pts, y0, y1, target):
    """Profile in (x, z) extruded along Y from y0 to y1 (XZ sketch maps (u, v) to (x, -z))."""
    sk = f"{name}Sk"
    return [{"command": "sketch.create", "params": {"plane": "XZ", "offset": E((y0 + y1) / 2), "name": sk}},
            {"command": "sketch.line", "params": {"points": [[round(x, 5), round(-z, 5)] for x, z in pts], "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"sketch": sk, "distance": E(y1 - y0), "direction": "symmetric",
                                                    "operation": "join", "targets": [target], "name": name}}]


def mat_mul(a, b):
    """3x4 row-major affine matrices: a after b."""
    r = []
    for i in range(3):
        for j in range(4):
            v = sum(a[4 * i + k] * b[4 * k + j] for k in range(3))
            if j == 3:
                v += a[4 * i + 3]
            r.append(v)
    return r


def rot_z_about(px, py, a):
    c, s = math.cos(a), math.sin(a)
    return [c, -s, 0, px - c * px + s * py, s, c, 0, py - s * px - c * py, 0, 0, 1, 0]


def lift(m, dx=0.0, dz=0.0):
    return mat_mul([1, 0, 0, dx, 0, 1, 0, 0, 0, 0, 1, dz], m)


def mv(bodies, m, name):
    return {"command": "solid.move", "params": {"bodies": bodies, "matrix": [round(v, 14) for v in m], "name": name}}


# ---------- axle beam ----------
BR_PTS = [(-BEAM_HW, ZB0), (BEAM_HW, ZB0), (BEAM_HW, BR_Z0), (BRL, BEAM_Z1), (BRL, CMZ1), (-BRL, CMZ1), (-BRL, BEAM_Z1),
          (-BEAM_HW, BR_Z0)]
POCKETS = [(-(PLY - WEB_T) + 1, (PLY - WEB_T) - 1), (PLY + 1, KY - math.sqrt(RB ** 2 - (BEAM_HW - 1) ** 2) - 0.5)]
PK_Z0, PK_Z1, PK_D = ZB0 + 1.5, BEAM_Z1 - 1.5, 1.0


def beam():
    nm = "FrontAxle"
    yc = KY - math.sqrt(RB ** 2 - BEAM_HW ** 2)          # bar ends where the boss is as wide as the bar
    c = [box(f"{nm}Bar", -BEAM_HW, BEAM_HW, -yc, yc, ZB0, BEAM_Z1, op="new", body=nm)]
    v = 2 * BEAM_HW * 2 * yc * P["BEAM_H"]
    for s, sn in ((1, "L"), (-1, "R")):
        c.append(cyl(f"{nm}Boss{sn}", [0, s * KY, ZB0], Z, P["KP_BOSS_D"], P["KP_BOSS_H"], target=nm))
        v += math.pi * RB ** 2 * P["KP_BOSS_H"] - seg_area(RB, KY - yc) * P["BEAM_H"]
        y0, y1 = (PLY - WEB_T, PLY) if s > 0 else (-PLY, -PLY + WEB_T)
        c += prism_xz(f"{nm}Bracket{sn}", BR_PTS, y0, y1, nm)
        v += (area(BR_PTS) - 2 * BEAM_HW * P["BEAM_H"]) * WEB_T
    for i, (ya, yb) in enumerate([POCKETS[0], POCKETS[1], (-POCKETS[1][1], -POCKETS[1][0])]):
        for sx in (1, -1):
            x0 = BEAM_HW - PK_D if sx > 0 else -BEAM_HW - 1
            c.append(box(f"{nm}Pocket{i}{'F' if sx > 0 else 'B'}", x0, x0 + PK_D + 1, ya, yb, PK_Z0, PK_Z1, op="cut", target=nm))
            v -= PK_D * (yb - ya) * (PK_Z1 - PK_Z0)
    for s, sn in ((1, "L"), (-1, "R")):
        c.append(cyl(f"{nm}Kingpin{sn}", [0, s * KY, ZB0 - 1], Z, P["KP_HOLE"], P["KP_BOSS_H"] + 2, op="cut", target=nm))
        v -= math.pi * (P["KP_HOLE"] / 2) ** 2 * P["KP_BOSS_H"]
        yb = PLY - WEB_T - 1 if s > 0 else -PLY - 1
        for x in (-BRL / 2, BRL / 2):
            c.append(cyl(f"{nm}Pilot{sn}{'F' if x > 0 else 'B'}", [x, yb, ZH], Y, P["SCREW_PILOT"], WEB_T + 2, op="cut", target=nm))
            v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * WEB_T
    return nm, c, v


# ---------- knuckle (built in the vehicle frame, wheels straight) ----------
def fork_plan(s, arm=None):
    """Plan polygon of a fork arm (left s = 1, right s = -1), with an optional arm end (relative, left frame)."""
    pts = circle_pts(0, s * KY, KW, 0, 360, 64)
    pts = [(x, y) for x, y in pts if s * (y - s * KY) <= 1e-9] + [(KW, s * Y_WEB0), (-KW, s * Y_WEB0), (KW, s * KY), (-KW, s * KY)]
    if arm:
        ex, ey = arm[0], s * (KY + arm[1])
        pts += circle_pts(ex, ey, ER, 0, 360, 48)
    h = hull(pts)
    return h, area(h)


def knuckle(s, drag):
    sn = "L" if s > 0 else "R"
    nm = f"Knuckle{sn}"
    c, v = [], 0.0
    lo, alo = fork_plan(s, ARM_LO)
    up, aup = fork_plan(s, ARM_UP if drag else None)
    c += prism(f"{nm}Lower", lo, ZL0, ZL1, target=nm)
    v += alo * (ZL1 - ZL0)
    c += prism(f"{nm}Upper", up, ZU0, ZU1, op="join", target=nm)
    v += aup * (ZU1 - ZU0)
    y0, y1 = (Y_WEB0, Y_WEB1) if s > 0 else (-Y_WEB1, -Y_WEB0)
    c.append(box(f"{nm}Web", -KW, KW, y0, y1, ZL0, ZU1, target=nm))
    v += 2 * KW * (Y_WEB1 - Y_WEB0) * (ZU1 - ZL0)
    yc = s * Y_WEB1 if s > 0 else -Y_COL1
    c.append(cyl(f"{nm}Collar", [0, yc, WCZ], Y, P["BRG_RACE_D"], Y_COL1 - Y_WEB1, target=nm))
    c.append(box(f"{nm}CollarFlatF", KW, RACE + 1, min(s * Y_WEB1, s * Y_COL1) - 0.01, max(s * Y_WEB1, s * Y_COL1) + 0.01,
                 WCZ - RACE - 1, WCZ + RACE + 1, op="cut", target=nm))
    c.append(box(f"{nm}CollarFlatB", -RACE - 1, -KW, min(s * Y_WEB1, s * Y_COL1) - 0.01, max(s * Y_WEB1, s * Y_COL1) + 0.01,
                 WCZ - RACE - 1, WCZ + RACE + 1, op="cut", target=nm))
    v += (math.pi * RACE ** 2 - 2 * seg_area(RACE, KW)) * (Y_COL1 - Y_WEB1)
    ys = Y_COL1 if s > 0 else -Y_SP_END
    c.append(cyl(f"{nm}Spindle", [0, ys, WCZ], Y, SEAT, Y_SP_END - Y_COL1, target=nm))
    v += math.pi * (SEAT / 2) ** 2 * (Y_SP_END - Y_COL1)
    # holes: kingpin (clearance in the upper arm, M3 pilot in the lower), spindle end pilot, arm pivot pilots
    c.append(cyl(f"{nm}KpUp", [0, s * KY, ZU0 - 0.5], Z, P["M3_CLEAR"], FT + 1, op="cut", target=nm))
    v -= math.pi * (P["M3_CLEAR"] / 2) ** 2 * FT
    c.append(cyl(f"{nm}KpLo", [0, s * KY, ZL0 - 1], Z, P["M3_PILOT"], ZL1 - ZL0 + 1.5, op="cut", target=nm))
    v -= math.pi * (P["M3_PILOT"] / 2) ** 2 * (ZL1 - ZL0)
    yp = s * Y_SP_END - s * SP_PIL if s > 0 else -Y_SP_END - 1
    c.append(cyl(f"{nm}SpindlePilot", [0, yp, WCZ], Y, P["SCREW_PILOT"], SP_PIL + 1, op="cut", target=nm))
    v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * SP_PIL
    rp = P["SCREW_PILOT"] / 2
    c.append(cyl(f"{nm}TieRodPin", [ARM_LO[0], s * (KY + ARM_LO[1]), ZL0 - 1], Z, P["SCREW_PILOT"], ZL1 - ZL0 + 2, op="cut", target=nm))
    v -= math.pi * rp * rp * (ZL1 - ZL0)
    if drag:
        c.append(cyl(f"{nm}DragPin", [ARM_UP[0], s * (KY + ARM_UP[1]), ZU0 - 1], Z, P["SCREW_PILOT"], FT + 2, op="cut", target=nm))
        v -= math.pi * rp * rp * FT
    return nm, c, v


# ---------- front hub, cap, spacer (built along +Z, inner end at z 0) ----------
HUB_PTS = [(PKT / 2, 0), (CONE_R0, 0), (HFR, HUB_L - HFT), (HFR, HUB_L), (PKT / 2, HUB_L), (PKT / 2, Y_B2 - Y_B1),
           (LIP_R, Y_B2 - Y_B1), (LIP_R, Y_LIP - Y_B1), (PKT / 2, Y_LIP - Y_B1)]
CAP_PTS = [(1.35, 0), (RACE, 0), (RACE, 0.3), (CAP_R, 0.3), (CAP_R, CAP_L - 1.5), (CAP_R - 1.5, CAP_L), (2.6, CAP_L),
           (2.6, 1.0), (1.35, 1.0)]
SPACER_PTS = [((P["BRG_ID"] + 0.15) / 2, 0), (RACE, 0), (RACE, 1.0), ((P["BRG_ID"] + 0.15) / 2, 1.0)]


def front_hub(name):
    c, v = WH.revolve(name, HUB_PTS)
    for k in range(WH.NL):
        a = math.radians(360 * k / WH.NL)
        c.append(cyl(f"{name}Pilot{k}", [WH.PCD_R * math.cos(a), WH.PCD_R * math.sin(a), HUB_L - HFT], Z, P["SCREW_PILOT"],
                     HFT + 1, op="cut", target=name))
        v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * HFT
    return c, v


def cap(name):
    return WH.revolve(name, CAP_PTS)


def spacer(name):
    return WH.revolve(name, SPACER_PTS)


# ---------- links, servo crossmember ----------
def link(name, a, b, z0, z1, hole_a, hole_b):
    """Straight link between plan points a and b (built along Y, x = a[0] = b[0]), eyes at both ends."""
    x = a[0]
    ya, yb = sorted((a[1], b[1]))
    c = [box(f"{name}Bar", x - LW / 2, x + LW / 2, ya, yb, z0, z1, op="new", body=name),
         cyl(f"{name}EyeA", [x, ya, z0], Z, P["LINK_EYE_D"], z1 - z0, target=name),
         cyl(f"{name}EyeB", [x, yb, z0], Z, P["LINK_EYE_D"], z1 - z0, target=name)]
    h = z1 - z0
    v = LW * (yb - ya) * h + 2 * (math.pi * ER * ER - strip_in_circle(ER, LW / 2) / 2) * h
    for tag, yy, d in (("A", ya, hole_a), ("B", yb, hole_b)):
        c.append(cyl(f"{name}Hole{tag}", [x, yy, z0 - 1], Z, d, h + 2, op="cut", target=name))
        v -= math.pi * (d / 2) ** 2 * h
    return c, v


TR_A, TR_B = (ARM_LO[0], -(KY + ARM_LO[1])), (ARM_LO[0], KY + ARM_LO[1])
DL_A, DL_B = (SX + HR, SY), (ARM_UP[0], KY + ARM_UP[1])


def tie_rod():
    return link("TieRod", TR_A, TR_B, TR_Z0, TR_Z1, P["SCREW_CLEAR"], P["SCREW_CLEAR"])


def drag_link():
    return link("DragLink", DL_A, DL_B, DL_Z0, DL_Z1, P["M2_PILOT"], P["SCREW_CLEAR"])


def servo_cm():
    nm = "SteerCM"
    pz0, pz1 = CMZ0, TAB_Z
    c = [box(f"{nm}Plate", PL_X0, PL_X1, -PLY, PLY, pz0, pz1, op="new", body=nm),
         box(f"{nm}FlL", PL_X0, PL_X1, PLY - WEB_T, PLY, pz1, CMZ1, target=nm),
         box(f"{nm}FlR", PL_X0, PL_X1, -PLY, -PLY + WEB_T, pz1, CMZ1, target=nm),
         box(f"{nm}Cut", SX - CUT_X / 2, SX + CUT_X / 2, -CUT_Y / 2, CUT_Y / 2, pz0 - 1, pz1 + 1, op="cut", target=nm)]
    w = PL_X1 - PL_X0
    v = w * 2 * PLY * (pz1 - pz0) + 2 * w * WEB_T * (CMZ1 - pz1) - CUT_X * CUT_Y * (pz1 - pz0)
    rp = P["SERVO_TAB_PILOT"] / 2
    for k, sy in enumerate((-1, 1)):
        c.append(cyl(f"{nm}Tab{k}", [SX, sy * P["SERVO_TAB_PITCH"] / 2, pz0 - 1], Z, P["SERVO_TAB_PILOT"], pz1 - pz0 + 2,
                     op="cut", target=nm))
        v -= math.pi * rp * rp * (pz1 - pz0)
    for s, yb in (("L", PLY - WEB_T - 1), ("R", -PLY - 1)):
        for i, x in enumerate(CM_HOLES_X):
            c.append(cyl(f"{nm}P{s}{i}", [x, yb, ZH], Y, P["SCREW_PILOT"], WEB_T + 2, op="cut", target=nm))
            v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * WEB_T
    for i, (x, y) in enumerate(HOOD_PILOTS):
        c.append(cyl(f"{nm}Top{i}", [x, y, CMZ1 - D.TOP_PILOT_DEPTH], Z, P["SCREW_PILOT"], D.TOP_PILOT_DEPTH + 1, op="cut", target=nm))
        v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * D.TOP_PILOT_DEPTH
    return nm, c, v


def servo_dummy():
    """Servo + horn placeholder (reference only), built in the vehicle frame, horn pointing +X."""
    nm, hn = "Servo", "Horn"
    cx, cy = SX, 0.0
    case_h = P["SERVO_TAB_H"] + P["SERVO_TAB_T"] + 4.0          # case body (approx.) from the case bottom
    c = [box(f"{nm}Case", cx - P["SERVO_W"] / 2, cx + P["SERVO_W"] / 2, cy - P["SERVO_L"] / 2, cy + P["SERVO_L"] / 2,
             CASE_TOP - case_h, CASE_TOP, op="new", body=nm),
         box(f"{nm}Tabs", cx - P["SERVO_W"] / 2, cx + P["SERVO_W"] / 2, cy - P["SERVO_TAB_L"] / 2, cy + P["SERVO_TAB_L"] / 2,
             TAB_Z, TAB_Z + P["SERVO_TAB_T"], target=nm),
         cyl(f"{nm}Tower", [SX, SY, TOWER_Z], Z, 11.0, CASE_TOP - case_h - TOWER_Z, target=nm),
         cyl(f"{hn}Hub", [SX, SY, HORN_Z0], Z, 7.26, P["HORN_HUB_H"], op="new", body=hn),
         box(f"{hn}Arm", SX, SX + 16.05 - 1.9, SY - 1.9, SY + 1.9, HORN_Z0, HORN_Z0 + 1.55, target=hn),
         cyl(f"{hn}Tip", [SX + 14.15, SY, HORN_Z0], Z, 3.8, 1.55, target=hn)]
    return c


# ---------- linkage at a steer angle ----------
def solve(theta):
    """Left wheel angle theta (rad, + = left turn) -> right wheel angle, horn angle and link end points."""
    pl = (rot(ARM_LO, theta)[0], KY + rot(ARM_LO, theta)[1])
    lt = TR_B[1] - TR_A[1]
    a_r = (ARM_LO[0], -ARM_LO[1])

    def f(t):
        q = rot(a_r, t)
        return math.hypot(pl[0] - q[0], pl[1] - (-KY + q[1])) - lt
    tr = theta
    for _ in range(60):
        d = (f(tr + 1e-7) - f(tr - 1e-7)) / 2e-7
        tr -= f(tr) / d
    pr = (rot(a_r, tr)[0], -KY + rot(a_r, tr)[1])
    u = rot(ARM_UP, theta)
    pu = (u[0], KY + u[1])
    ld = DL_B[1] - DL_A[1]

    def g(ph):
        h = rot((HR, 0.0), ph)
        return math.hypot(pu[0] - SX - h[0], pu[1] - SY - h[1]) - ld
    ph = 0.0
    for _ in range(60):
        d = (g(ph + 1e-7) - g(ph - 1e-7)) / 2e-7
        ph -= g(ph) / d
    ht = (SX + rot((HR, 0.0), ph)[0], SY + rot((HR, 0.0), ph)[1])
    return tr, ph, pl, pr, pu, ht


def link_move(a0, b0, a, b):
    ang = math.atan2(b[1] - a[1], b[0] - a[0]) - math.atan2(b0[1] - a0[1], b0[0] - a0[0])
    c, s = math.cos(ang), math.sin(ang)
    tx = a[0] - (c * a0[0] - s * a0[1])
    ty = a[1] - (s * a0[0] + c * a0[1])
    return [c, -s, 0, tx, s, c, 0, ty, 0, 0, 1, 0]


def wheel_end(s):
    """Knuckle, bearings, spacer, hub, cap, rim, tire for one side, wheels straight. Steps, body names."""
    sn = "L" if s > 0 else "R"
    nm, kc, _ = knuckle(s, drag=s > 0)
    c, bodies = list(kc), [nm]
    ty = lambda y: lift(H.to_y(s * y, s), dz=WCZ)                  # local +Z outward from y
    for tag, y in (("1", Y_B1), ("2", Y_B2)):
        c += H.bearing(f"BrgF{sn}{tag}", ty(y))
        bodies.append(f"BrgF{sn}{tag}")
    for name, fn, y in ((f"SpacerF{sn}", spacer, Y_LIP), (f"HubF{sn}", front_hub, Y_B1), (f"CapF{sn}", cap, Y_B2E)):
        st, _ = fn(name)
        c += st + [mv([name], ty(y), f"Place{name}")]
        bodies.append(name)
    rn, tn = f"RimF{sn}", f"TireF{sn}"
    st, _ = WH.rim(rn)
    c += st + [mv([rn], lift(H.to_y(s * Y_DISC_OUT, -s), dz=WCZ), f"Place{rn}")]
    st, _ = WH.tire(tn, steer=True)
    c += st + [mv([tn], lift(H.to_y(s * TIRE_Y0, -s), dz=WCZ), f"Place{tn}")]
    return c, bodies + [rn, tn]


def assembly(theta_deg=0.0):
    import gen_frame as F                                          # (gen_frame imports this module)
    th = math.radians(theta_deg)
    tr, ph, pl, pr, pu, ht = solve(th)
    a = []
    for r in F.all_rails():
        if r[1].endswith("F"):
            a += r[2]
    for cm in F.all_crossmembers():
        if cm[0] == "CMFront":
            a += cm[1]
    _, bc, _ = beam()
    a += bc
    for s, ang in ((1, th), (-1, tr)):
        st, bodies = wheel_end(s)
        a += st
        if ang:
            a.append(mv(bodies, rot_z_about(0, s * KY, ang), f"Steer{'L' if s > 0 else 'R'}"))
    st, _ = tie_rod()
    a += st + [mv(["TieRod"], link_move(TR_A, TR_B, pr, pl), "MoveTieRod")]
    st, _ = drag_link()
    a += st + [mv(["DragLink"], link_move(DL_A, DL_B, ht, pu), "MoveDragLink")]
    _, cc, _ = servo_cm()
    a += cc + servo_dummy()
    if ph:
        a.append(mv(["Horn"], rot_z_about(SX, SY, ph), "TurnHorn"))
    return a


def to_bed(name, m):
    return mv([name], m, f"{name}ToBed")


def main():
    nm, bc, bv = beam()
    scparams.write("front_axle", scparams.steps(NAMES) + bc + [mv([nm], [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, -ZB0], "FrontAxleToBed")])

    c, vol, n = [], 0.0, 0
    # knuckles on their +X face: Xp = z, Yp = y, Zp = KW - x
    for i, (s, drag) in enumerate(((1, True), (-1, False))):
        kn, kc, kv = knuckle(s, drag)
        c += kc + [to_bed(kn, [0, 0, 1, -ZL0 + 5 + 26 * i, 0, 1, 0, -s * KY + 40, -1, 0, 0, KW])]
        vol, n = vol + kv, n + 1
    for i in range(2):
        for name, fn, x0, y0, flip in ((f"HubF{i + 1}", front_hub, 70 + 34 * i, 15, False), (f"CapF{i + 1}", cap, 70 + 34 * i, 50, True),
                                       (f"SpacerF{i + 1}", spacer, 70 + 34 * i, 68, False)):
            st, v = fn(name)
            m = [1, 0, 0, x0, 0, -1, 0, y0, 0, 0, -1, CAP_L] if flip else [1, 0, 0, x0, 0, 1, 0, y0, 0, 0, 1, 0]
            c += st + [to_bed(name, m)]
            vol, n = vol + v, n + 1
    for name, fn, z0, y0 in (("TieRod", tie_rod, TR_Z0, 95), ("DragLink", drag_link, DL_Z0, 110)):
        st, v = fn()
        x = TR_A[0] if name == "TieRod" else DL_A[0]
        yc = (TR_A[1] + TR_B[1]) / 2 if name == "TieRod" else (DL_A[1] + DL_B[1]) / 2
        # lay the link along X: Xp = y, Yp = -x, Zp = z
        c += st + [to_bed(name, [0, 1, 0, 130 - yc, -1, 0, 0, y0 + x, 0, 0, 1, -z0])]
        vol, n = vol + v, n + 1
    cn, cc, cv = servo_cm()
    c += cc + [to_bed(cn, [0, 1, 0, 130, -1, 0, 0, 160 + (PL_X0 + PL_X1) / 2, 0, 0, 1, -CMZ0])]
    vol, n = vol + cv, n + 1
    scparams.write("steering_parts", scparams.steps(NAMES) + c)

    scparams.write("front_axle_assembly", scparams.steps(NAMES) + assembly(0.0))
    lock = P["STEER_LOCK_DEG"]
    x_in = min(abs(rot(ARM_LO, math.radians(d))[0]) for d in (lock, -lock)) - LW / 2   # tie rod's closest approach
    z_ch = BR_Z0 + min(x_in, BRL) - BEAM_HW
    assert TR_Z1 < z_ch - 0.5, f"tie rod top {TR_Z1} hits the bracket chamfer ({z_ch:.2f} at |x| {x_in:.2f})"
    scparams.write("front_axle_lock_left", scparams.steps(NAMES) + assembly(lock))
    scparams.write("front_axle_lock_right", scparams.steps(NAMES) + assembly(-lock))

    print(f"kingpin y {KY}; fork arms z {ZL0:.2f}..{ZL1:.2f} / {ZU0:.2f}..{ZU1:.2f}; web y {Y_WEB0}..{Y_WEB1}")
    print(f"spindle y {Y_COL1}..{Y_SP_END}; bearings {Y_B1}..{Y_LIP}, {Y_B2}..{Y_B2E}; disc {Y_DISC_IN}..{Y_DISC_OUT}; hub length {HUB_L:.2f}")
    print(f"tie rod z {TR_Z0:.2f}..{TR_Z1:.2f}, length {TR_B[1] - TR_A[1]:.3f}; drag link z {DL_Z0:.2f}..{DL_Z1:.2f}, "
          f"length {DL_B[1] - DL_A[1]:.3f}")
    print(f"servo spline ({SX:.2f}, {SY}); horn z {HORN_Z0:.2f}; case top {CASE_TOP:.2f}; tab underside {TAB_Z:.2f}")
    for d in (lock, -lock):
        tr, ph, *_ = solve(math.radians(d))
        print(f"left {d:+.0f} deg -> right {math.degrees(tr):+.2f} deg, horn {math.degrees(ph):+.2f} deg")
    print(f"rail holes (x, z): {RAIL_HOLES}")
    print(f"expect front_axle: 1 body, volume {bv:.3f}")
    print(f"expect steering_parts: {n} bodies, volume {vol:.3f}")


if __name__ == "__main__":
    main()
