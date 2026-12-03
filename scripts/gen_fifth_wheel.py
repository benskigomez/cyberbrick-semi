"""Fifth wheel: rail brackets, tilting top plate with a spring lock bar and release handle, kingpin test puck
-> cad/solidcraft/fifth_wheel.json (print plate: plate, lock bar, keeper, handle, 2 brackets, kingpin puck)
   fifth_wheel_assembly.json (vehicle-frame fit check: frame + driveline + fifth wheel + puck, coupled)
(run: python -I scripts/gen_fifth_wheel.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

Like a real one: two mounting brackets sit on the rail tops (top leg on the rail, side leg bolted
through the rail's outer face with 2 x M2.5 x 6 into rail pilots), each with a pedestal for the tilt
pivot. The top plate hangs on 2 x M3 x 12 pivot screws (through the pedestal, threaded into a lug
under the plate) and rocks fore-aft until it lands on the pads at the bracket ends. The pivot is a
little ahead of the kingpin, so the empty plate rests rear-down, ready for the trailer apron to ride up
its beveled rear horns. The kingpin comes in through a V throat.

Lock: a bar slides across the throat just behind the kingpin, in a channel under the plate. The
kit spring (0.5 x 5 x 20) on the bar's square release rod pushes it closed. A kingpin coming in hits
the bar's 45 deg rear face and pushes it open, then the spring snaps it shut behind the pin. The pull
load goes into the channel's thick rear wall. To uncouple, pull the handle on the left (driver's) side
and drive away. A keeper strip screwed under the channel holds the bar and spring in.

Brackets print on their outer face (identical, the right one is the left turned 180 deg). The plate
prints upside down (the top on the bed), the bar and keeper flat, the handle on its grip, the puck
pin up.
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
    "WHEELBASE", "FIFTH_WHEEL_OFFSET", "FIFTH_WHEEL_H", "FIFTH_WHEEL_W", "KINGPIN_D", "KINGPIN_L", "KINGPIN_CLR",
    "FW_T", "FW_PIVOT_DX", "FW_PIVOT_DZ", "FW_PED_R", "FW_LUG_T", "FW_LUG_R", "FW_LUG_GAP", "FW_BRKT_T",
    "FW_BRKT_L", "FW_LEG_T", "FW_LEG_L", "FW_LEG_Z0", "FW_HOLE_DX", "FW_TILT_DEG", "FW_PAD_L", "FW_THROAT_L",
    "FW_THROAT_REAR_W", "FW_LEAD_CH", "FW_CORNER", "FW_HORN_CH", "FW_BAR_W", "FW_BAR_H", "FW_BAR_TIP",
    "FW_BAR_END", "FW_TRAVEL", "FW_SPRING_D", "FW_SPRING_L", "FW_ROD", "FW_WALL", "FW_PULL_WALL",
    "FW_KEEPER_T", "KP_HOLE", "M3_PILOT", "SCREW_PILOT", "SCREW_CLEAR", "FIT_PRESS", "RAIL_HOLE_Z"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z
E = lambda v: f"{v:.6f} mm"

# ---- key positions ----
XK = -(P["WHEELBASE"] - P["FIFTH_WHEEL_OFFSET"])     # kingpin center
XP = XK + P["FW_PIVOT_DX"]                           # tilt pivot
ZT = P["FIFTH_WHEEL_H"]                              # plate top
ZB = ZT - P["FW_T"]                                  # plate bottom
ZP = ZB - P["FW_PIVOT_DZ"]                           # pivot axis
HW = P["FIFTH_WHEEL_W"] / 2                          # plate half size (square)
RIN = D.RAIL_IN
ROUT = RIN + P["FRAME_RAIL_T"]
Z_RT = D.Z_RAIL1                                     # rail top
YO = ROUT + P["FW_LEG_T"]                            # bracket outer face
ZL = Z_RT + P["FW_BRKT_T"]                           # bracket top leg top
ZH = P["RAIL_HOLE_Z"]
TILT = math.radians(P["FW_TILT_DEG"])

# ---- kingpin, throat, lock bar ----
KR = P["KINGPIN_D"] / 2
TW = KR + P["KINGPIN_CLR"]                           # throat half width
X_TH = XK - P["FW_THROAT_L"]                         # V starts
X_RE = XK - HW                                       # plate rear edge
VW = P["FW_THROAT_REAR_W"] / 2
X_BF = XK - TW                                       # bar front (holding) face
X_BR = X_BF - P["FW_BAR_W"]                          # bar rear face
Y_TIP = -P["FW_BAR_TIP"]
Y_BE = P["FW_BAR_END"]
Y_CH = Y_TIP + P["FW_BAR_W"]                         # 45 deg lead-in ends on the rear face here
Y_W0 = 5.0                                           # channel walls start (outside the throat and V)
SL = 0.3                                             # bar slide clearance per side
X_CR = X_BR - SL                                     # channel rear inner face
X_CF = X_BF + SL                                     # channel front inner face
X_RW = X_CR - P["FW_PULL_WALL"]                      # rear wall outer face
X_FW = X_CF + P["FW_WALL"]                           # front wall outer face
Y_EW = Y_BE + P["FW_SPRING_L"]                       # end wall inner face
Y_EW1 = Y_EW + P["FW_WALL"]
Z_KT = 88.3                                          # keeper top under the bar
Z_BAR0 = Z_KT + 0.1
Z_BAR1 = Z_BAR0 + P["FW_BAR_H"]
ROD = P["FW_ROD"]
RC = (X_BR + X_BF) / 2                               # rod / spring center x
Z_ROD1 = Z_BAR0 + ROD
ZS = (Z_BAR0 + Z_ROD1) / 2                           # spring center z
Z_KS = ZS - P["FW_SPRING_D"] / 2 - 0.2               # keeper top under the spring
Z_K0 = Z_KS - P["FW_KEEPER_T"]                       # keeper bottom
BOSS = 5.0
X_BO = X_RW - BOSS                                   # keeper screw bosses behind the rear wall
BOSS_Y = (Y_W0 + 2.5, 17.5)                          # boss y start (first one clear of the V)
BOSS_C = [(X_BO + BOSS / 2, y + BOSS / 2) for y in BOSS_Y]
SOCK = 6.0                                           # handle socket depth
Y_ROD1 = Y_EW1 + SOCK - 0.1                          # rod end
Y_GRIP0 = 40.0                                       # handle grip (outside the pivot screw head)
GRIP_T = 2.5
STEM = 5.0
# handle-to-rod joint without glue: a neck on the rod end, a keyed slot in the handle that drops onto it from
# above and is held down by gravity (the slot opens downward); the key's shoulders take the pull and the spring
NECK = 1.6                                           # neck section (square)
Y_N0 = Y_EW1 + 2.0                                   # neck start / end (outside the end wall)
Y_N1 = Y_N0 + 2.0
KEY_CLR = 0.15

# ---- lugs, pedestals, brackets ----
LT, LR = P["FW_LUG_T"], P["FW_LUG_R"]
Y_LUG1 = RIN - P["FW_LUG_GAP"]
Y_LUG0 = Y_LUG1 - LT
PR = P["FW_PED_R"]
BL, LL = P["FW_BRKT_L"] / 2, P["FW_LEG_L"] / 2
PAD = P["FW_PAD_L"]
# pad top: where the plate bottom at the pad's outer end lands after FW_TILT_DEG
Z_PAD = ZP + (ZB - ZP) * math.cos(TILT) - BL * math.sin(TILT)
RAIL_PILOTS = [(XP - P["FW_HOLE_DX"], ZH), (XP + P["FW_HOLE_DX"], ZH)]
M3_HEAD_D, M3_HEAD_H = 5.7, 1.65                     # ISO 7380 M3


def prism_xz(name, pts, y0, y1, op, target):
    """(x, z) profile extruded along Y from y0 to y1 (XZ sketch maps (u, v) to (x, -z))."""
    sk = f"{name}Sk"
    p = {"sketch": sk, "distance": E(y1 - y0), "direction": "symmetric", "operation": op, "name": name}
    if op == "new":
        p["body_name"] = target
    else:
        p["targets"] = [target]
    return [{"command": "sketch.create", "params": {"plane": "XZ", "offset": E((y0 + y1) / 2), "name": sk}},
            {"command": "sketch.line", "params": {"points": [[round(x, 5), round(-z, 5)] for x, z in pts], "closed": True}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": p}]


def plate_outline():
    """Plan outline of the top plate (CCW), with the V throat and the slot ending round at the kingpin."""
    c, hc = P["FW_CORNER"], P["FW_HORN_CH"]
    xf, xr = XK + HW, X_RE
    pts = [(xf, -HW + c), (xf, HW - c), (xf - c, HW), (xr + hc, HW), (xr, HW - hc), (xr, VW), (X_TH, TW)]
    pts += FA.circle_pts(XK, 0, TW, 90, -90, 24)
    pts += [(X_TH, -TW), (xr, -VW), (xr, -HW + hc), (xr + hc, -HW), (xf - c, -HW)]
    return pts


def top_plate():
    nm = "FWPlate"
    pts = plate_outline()
    c = FA.prism(nm, pts, ZB, ZT, op="new", target=nm)
    v = FA.area(pts) * P["FW_T"]

    def add(steps, dv):
        nonlocal v
        c.extend(steps if isinstance(steps, list) else [steps])
        v += dv

    # lead-in bevel along the rear horns' top edge
    ch = P["FW_LEAD_CH"]
    y_hc = HW - P["FW_HORN_CH"]
    for s, (ya, yb) in (("L", (VW, y_hc)), ("R", (-y_hc, -VW))):
        add(prism_xz(f"{nm}Lead{s}", [(X_RE - 0.01, ZT + 0.01), (X_RE + ch + 0.01, ZT + 0.01), (X_RE - 0.01, ZT - ch - 0.01)],
                     ya, yb, "cut", nm), -0.5 * ch * ch * (yb - ya))
    # lock-bar channel (left): rear (pull) wall, front wall, end wall; stepped bottoms (bar zone / spring zone)
    for k, (y0, y1, zb) in enumerate(((Y_W0, Y_BE, Z_KT), (Y_BE, Y_EW, Z_KS))):
        add(box(f"{nm}RearWall{k}", X_RW, X_CR, y0, y1, zb, ZB, target=nm), (X_CR - X_RW) * (y1 - y0) * (ZB - zb))
        add(box(f"{nm}FrontWall{k}", X_CF, X_FW, y0, y1, zb, ZB, target=nm), (X_FW - X_CF) * (y1 - y0) * (ZB - zb))
    add(box(f"{nm}EndWall", X_RW, X_FW, Y_EW, Y_EW1, Z_KS, ZB, target=nm), (X_FW - X_RW) * (Y_EW1 - Y_EW) * (ZB - Z_KS))
    s = ROD + 0.6
    z_slot = Z_ROD1 + 0.3
    add(box(f"{nm}RodSlot", RC - s / 2, RC + s / 2, Y_EW - 0.5, Y_EW1 + 0.5, Z_KS - 0.5, z_slot, op="cut", target=nm),
        -s * (Y_EW1 - Y_EW) * (z_slot - Z_KS))
    # keeper screw bosses behind the rear wall, with pilots
    for k, ((bx, by), y0) in enumerate(zip(BOSS_C, BOSS_Y)):
        zb = Z_KT if y0 + BOSS <= Y_BE else Z_KS
        assert y0 >= Y_BE or y0 + BOSS <= Y_BE
        add(box(f"{nm}Boss{k}", X_BO, X_RW, y0, y0 + BOSS, zb, ZB, target=nm), BOSS * BOSS * (ZB - zb))
        dep = ZB - 1.0 - zb
        add(cyl(f"{nm}BossPilot{k}", [bx, by, zb - 0.01], Z, P["SCREW_PILOT"], dep + 0.01, op="cut", target=nm),
            -math.pi * (P["SCREW_PILOT"] / 2) ** 2 * dep)
    # pivot lugs, each with an M3 pilot
    for s in (1, -1):
        y0 = Y_LUG0 if s > 0 else -Y_LUG1
        t = "L" if s > 0 else "R"
        add(box(f"{nm}Lug{t}", XP - LR, XP + LR, y0, y0 + LT, ZP, ZB, target=nm), 2 * LR * LT * (ZB - ZP))
        add(cyl(f"{nm}LugRound{t}", [XP, y0, ZP], Y, 2 * LR, LT, target=nm), 0.5 * math.pi * LR ** 2 * LT)
        add(cyl(f"{nm}LugPilot{t}", [XP, y0 - 0.5, ZP], Y, P["M3_PILOT"], LT + 1, op="cut", target=nm),
            -math.pi * (P["M3_PILOT"] / 2) ** 2 * LT)
    return nm, c, v


def lock_bar():
    nm = "FWLockBar"
    pts = [(X_BF, Y_TIP), (X_BF, Y_BE), (X_BR, Y_BE), (X_BR, Y_CH)]
    c = FA.prism(nm, pts, Z_BAR0, Z_BAR1, op="new", target=nm)
    v = FA.area(pts) * P["FW_BAR_H"]
    c.append(box(f"{nm}Rod", RC - ROD / 2, RC + ROD / 2, Y_BE, Y_ROD1, Z_BAR0, Z_ROD1, target=nm))
    v += ROD * ROD * (Y_ROD1 - Y_BE)
    zr, h = (Z_BAR0 + Z_ROD1) / 2, (ROD - NECK) / 2      # neck: trim the rod to NECK square between Y_N0 and Y_N1
    for k, (xa, xb, za, zb) in enumerate(((RC - ROD, RC + ROD, Z_ROD1 - h, Z_ROD1 + 1),
                                          (RC - ROD, RC + ROD, Z_BAR0 - 1, Z_BAR0 + h),
                                          (RC - ROD, RC - NECK / 2, Z_BAR0 - 1, Z_ROD1 + 1),
                                          (RC + NECK / 2, RC + ROD, Z_BAR0 - 1, Z_ROD1 + 1))):
        c.append(box(f"{nm}Neck{k}", xa, xb, Y_N0, Y_N1, za, zb, op="cut", target=nm))
    v -= (ROD * ROD - NECK * NECK) * (Y_N1 - Y_N0)
    return nm, c, v


def keeper():
    nm = "FWKeeper"
    parts = [(X_RW, X_FW, Y_W0, Y_BE, Z_KT), (X_BO, X_RW, BOSS_Y[0], Y_BE, Z_KT), (X_BO, X_FW, Y_BE, Y_EW1, Z_KS)]
    c, v = [], 0.0
    for i, (x0, x1, y0, y1, zt) in enumerate(parts):
        c.append(box(f"{nm}B{i}", x0, x1, y0, y1, Z_K0, zt, op="new" if i == 0 else "join", target=nm, body=nm))
        v += (x1 - x0) * (y1 - y0) * (zt - Z_K0)
    for k, (bx, by) in enumerate(BOSS_C):
        zt = Z_KT if by < Y_BE else Z_KS
        c.append(cyl(f"{nm}Hole{k}", [bx, by, Z_K0 - 0.5], Z, P["SCREW_CLEAR"], zt - Z_K0 + 1, op="cut", target=nm))
        v -= math.pi * (P["SCREW_CLEAR"] / 2) ** 2 * (zt - Z_K0)
    return nm, c, v


def handle():
    nm = "FWHandle"
    zs0, zs1 = ZS - STEM / 2, ZS + STEM / 2
    gw = 6.0
    c = [box(f"{nm}Stem", RC - STEM / 2, RC + STEM / 2, Y_EW1, Y_GRIP0, zs0, zs1, op="new", body=nm),
         box(f"{nm}Grip", RC - gw, RC + gw, Y_GRIP0, Y_GRIP0 + GRIP_T, zs0, zs1, target=nm)]
    s = ROD + 2 * P["FIT_PRESS"]
    zr = (Z_BAR0 + Z_ROD1) / 2
    # keyed slot, open at the bottom: rod width outside the key, neck width (+ clearance) at the key
    s = ROD + 2 * KEY_CLR
    sk = NECK + 2 * KEY_CLR
    ya, yb = Y_N0 + KEY_CLR, Y_N1 - KEY_CLR
    c.append(box(f"{nm}SlotA", RC - s / 2, RC + s / 2, Y_EW1 - 0.5, ya, zs0 - 1, zr + s / 2, op="cut", target=nm))
    c.append(box(f"{nm}SlotB", RC - s / 2, RC + s / 2, yb, Y_EW1 + SOCK, zs0 - 1, zr + s / 2, op="cut", target=nm))
    c.append(box(f"{nm}Key", RC - sk / 2, RC + sk / 2, ya - 0.01, yb + 0.01, zs0 - 1, zr + sk / 2, op="cut",
                 target=nm))
    v = STEM * STEM * (Y_GRIP0 - Y_EW1) + 2 * gw * GRIP_T * STEM         - s * (zr + s / 2 - zs0) * (SOCK - (yb - ya)) - sk * (zr + sk / 2 - zs0) * (yb - ya)
    return nm, c, v


def bracket(nm):
    """Left bracket in the vehicle frame (the right one is this turned 180 deg about Z through the pivot)."""
    c = [box(f"{nm}Top", XP - BL, XP + BL, RIN, YO, Z_RT, ZL, op="new", body=nm),
         box(f"{nm}Leg", XP - LL, XP + LL, ROUT, YO, P["FW_LEG_Z0"], Z_RT, target=nm),
         box(f"{nm}Ped", XP - PR, XP + PR, RIN, YO, ZL, ZP, target=nm),
         cyl(f"{nm}PedRound", [XP, RIN, ZP], Y, 2 * PR, YO - RIN, target=nm)]
    w = YO - RIN
    v = 2 * BL * w * P["FW_BRKT_T"] + 2 * LL * P["FW_LEG_T"] * (Z_RT - P["FW_LEG_Z0"]) + 2 * PR * w * (ZP - ZL) \
        + 0.5 * math.pi * PR ** 2 * w
    for s in (-1, 1):
        x0 = XP + s * BL - (PAD if s > 0 else 0)
        c.append(box(f"{nm}Pad{'F' if s > 0 else 'R'}", x0, x0 + PAD, RIN, YO, ZL, Z_PAD, target=nm))
        v += PAD * w * (Z_PAD - ZL)
    c.append(cyl(f"{nm}Pivot", [XP, RIN - 0.5, ZP], Y, P["KP_HOLE"], w + 1, op="cut", target=nm))
    v -= math.pi * (P["KP_HOLE"] / 2) ** 2 * w
    for k, (x, z) in enumerate(RAIL_PILOTS):
        c.append(cyl(f"{nm}Hole{k}", [x, ROUT - 0.5, z], Y, P["SCREW_CLEAR"], P["FW_LEG_T"] + 1, op="cut", target=nm))
        v -= math.pi * (P["SCREW_CLEAR"] / 2) ** 2 * P["FW_LEG_T"]
    return c, v


PUCK, PUCK_T = 40.0, 3.0


def puck():
    """Kingpin test puck (stands in for the trailer's upper coupler), coupled position."""
    nm = "KingpinPuck"
    zp0 = ZT - P["KINGPIN_L"]
    c = [box(f"{nm}Plate", XK - PUCK / 2, XK + PUCK / 2, -PUCK / 2, PUCK / 2, ZT, ZT + PUCK_T, op="new", body=nm),
         cyl(f"{nm}Pin", [XK, 0, zp0], Z, P["KINGPIN_D"], P["KINGPIN_L"] + 0.01, target=nm)]
    v = PUCK * PUCK * PUCK_T + math.pi * KR ** 2 * P["KINGPIN_L"]
    return nm, c, v


def mv(bodies, m, name):
    m = [round(a, 14) for a in m]
    return {"command": "solid.move", "params": {"bodies": bodies, "matrix": m, "name": name}}


def turn_right(nm):
    """Left bracket -> right bracket: 180 deg about Z through (XP, 0)."""
    return mv([nm], [-1, 0, 0, 2 * XP, 0, -1, 0, 0, 0, 0, 1, 0], f"{nm}ToRight")


def checks():
    # the lock bar
    assert X_BF < XK - KR, "bar front face must clear the kingpin"
    assert Y_TIP + P["FW_TRAVEL"] > TW + 0.5, "open bar tip must clear the throat"
    assert Y_CH <= Y_W0 + 1e-9, "lead-in must end before the channel walls start"
    assert P["FW_SPRING_L"] - P["FW_TRAVEL"] >= 7.5, "open spring too short"
    assert Y_BE - Y_W0 >= 7, "closed bar guided over too short a length"
    # channel walls and bosses stay out of the throat and V (the kingpin passes under the plate there)
    def v_half(x):
        if x >= X_TH:
            return TW
        return TW + (VW - TW) * (X_TH - x) / (X_TH - X_RE)
    assert X_RW > X_TH or Y_W0 > v_half(X_RW) + 0.2
    assert BOSS_Y[0] > v_half(X_BO) + 0.3, f"boss in the V: {BOSS_Y[0]} vs {v_half(X_BO):.2f}"
    assert BOSS_Y[1] >= Y_BE and BOSS_Y[1] + BOSS <= Y_EW, "second boss must sit in the spring zone"
    # spring fits the channel and the plate
    assert X_CR < RC - P["FW_SPRING_D"] / 2 and RC + P["FW_SPRING_D"] / 2 < X_CF, "spring wider than the channel"
    assert ZS + P["FW_SPRING_D"] / 2 < ZB, "spring hits the plate"
    assert ROD * math.sqrt(2) < P["FW_SPRING_D"] - 1.0, "rod too big for the spring"
    # lugs vs channel, pedestals vs plate, pads vs tilt
    assert XP - LR >= X_FW - 1e-9, "lug overlaps the channel front wall"
    assert ZP + PR < ZB - 0.8, "pedestal too close to the plate bottom"
    assert ZP - LR >= ZL + 0.9, "lug too close to the bracket top leg"
    # handle clears the pivot screw head
    assert RC + 6.0 < XP - M3_HEAD_D / 2 - 0.3 or Y_GRIP0 > YO + M3_HEAD_H + 0.3
    assert RC + STEM / 2 < XP - PR - 0.3, "handle stem hits the pedestal"
    # bracket side leg stays clear of the axle-hanger bolt head / rivets and the hanger holes
    for xa in (D.X_R1, D.X_R2):
        for dx in (8.0, -8.0):
            assert abs(XP - (xa + dx)) > LL + 2.5, f"side leg reaches the hanger bolt at {xa + dx}"
    assert ZB - ZP > 0 and Z_PAD > ZL


def plate():
    checks()
    pn, pc, pv = top_plate()
    bn, bc, bv = lock_bar()
    kn, kc, kv = keeper()
    hn, hc, hv = handle()
    b1, v1 = bracket("FWBracketL")
    b2, _ = bracket("FWBracketR")
    un, uc, uv = puck()
    c = pc + [mv([pn], [1, 0, 0, 50 - XK, 0, -1, 0, 50, 0, 0, -1, ZT], "FWPlateToBed")]
    c += bc + [mv([bn], [1, 0, 0, 170 - X_BR, 0, 1, 0, 10 - Y_TIP, 0, 0, 1, -Z_BAR0], "FWLockBarToBed")]
    c += kc + [mv([kn], [1, 0, 0, 185 - X_BO, 0, 1, 0, 10 - Y_W0, 0, 0, 1, -Z_K0], "FWKeeperToBed")]
    zs0 = ZS - STEM / 2
    c += hc + [mv([hn], [1, 0, 0, 216 - RC, 0, 0, 1, 10 - zs0, 0, -1, 0, Y_GRIP0 + GRIP_T], "FWHandleToBed")]
    # brackets on their outer face: Xp = x, Yp = z, Zp = YO - y
    for nm, steps, y0 in (("FWBracketL", b1, 10), ("FWBracketR", b2, 45)):
        c += steps + [mv([nm], [1, 0, 0, 100 - (XP - BL), 0, 0, 1, y0 - P["FW_LEG_Z0"], 0, -1, 0, YO], f"{nm}ToBed")]
    c += uc + [mv([un], [1, 0, 0, 100 - (XK - PUCK / 2), 0, -1, 0, 105, 0, 0, -1, ZT + PUCK_T], "KingpinPuckToBed")]
    vol = pv + bv + kv + hv + 2 * v1 + uv
    return c, vol, (pv, bv, kv, hv, v1, uv)


def assembly():
    import gen_frame as F
    a = F.assembly()
    a += top_plate()[1] + lock_bar()[1] + keeper()[1] + handle()[1]
    a += bracket("FWBracketL")[0]
    a += bracket("FWBracketR")[0] + [turn_right("FWBracketR")]
    a += puck()[1]
    return a


def main():
    c, vol, (pv, bv, kv, hv, v1, uv) = plate()
    scparams.write("fifth_wheel", scparams.steps(NAMES) + c)
    scparams.write("fifth_wheel_assembly", scparams.steps(NAMES) + assembly())
    print(f"kingpin x {XK}, pivot x {XP} z {ZP}; plate x {X_RE}..{XK + HW}, z {ZB}..{ZT}")
    print(f"bar x {X_BR:.2f}..{X_BF:.2f}, y {Y_TIP}..{Y_BE} (rod to {Y_ROD1:.2f}), z {Z_BAR0:.2f}..{Z_BAR1:.2f}")
    print(f"channel x {X_RW:.2f}..{X_FW:.2f}, end wall y {Y_EW:.2f}..{Y_EW1:.2f}; keeper z {Z_K0:.2f}..{Z_KT:.2f}/{Z_KS:.2f}")
    print(f"bosses {BOSS_C}; spring center x {RC:.2f} z {ZS:.2f}")
    print(f"bracket x {XP - BL}..{XP + BL}, leg {XP - LL}..{XP + LL}; pad top {Z_PAD:.3f}; rail pilots {RAIL_PILOTS}")
    print(f"volumes: plate {pv:.3f}, bar {bv:.3f}, keeper {kv:.3f}, handle {hv:.3f}, bracket {v1:.3f} x2, puck {uv:.3f}")
    print(f"expect fifth_wheel: 7 bodies, volume {vol:.3f}")


if __name__ == "__main__":
    main()
