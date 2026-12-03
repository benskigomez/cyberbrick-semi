"""Body: classic cab + flat-top sleeper, one magnet-mounted shell
-> cad/solidcraft/body_cab.json (print plate: the shell, upside down on its roof)
   body_cab_assembly.json (vehicle-frame fit check: frame + driveline + battery box + electronics bay + body)
(run: python -I scripts/gen_body_cab.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

A classic long-nose cab with a flat-top sleeper the same height behind it, 150 wide. They look like two
separate boxes, each with its own rounded corners and a 4 mm gap between them; a recessed neck (inset 6.5
on the sides and roof) joins them, so they print as one 2 mm shell, upside down on the flat roof with no
supports. The windshield leans back 20 deg, 2 recessed panes either side of a centre post, and the roof
line above it is rounded r 18 (an arc in the side profile); the hood top meets the glass base. (The sun visor
was removed for now, 2026-12-02; CAB_VISOR_* are kept. The plan V of the panes, CAB_WS_V, is 0: SolidCraft
cannot shell a V windshield under the rounded roof line.)

Its bottom edge is at the electronics tray's top (z 84.5), a small air-ride gap above the rails. It sits
on 4 square columns that run from the roof down inside the shell, each with a 4 x 2 magnet in its foot:
the rear pair lands on magnets in the electronics tray, the front pair on the cab-mount plate over the
splice-1 crossmember (both in gen_electronics_bay.py). Lift it straight up to reach the receiver.

Scale detail: 2-piece windshield with a centre post; door with a main window and a vent wing; door and
baggage-door panel lines; sleeper window. Mirrors, grab handles, roof lights and the hood are separate parts.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_electronics_bay as EB
import gen_fifth_wheel as FW

P = FA.P
H = FA.H
E = H.E
NAMES = list(dict.fromkeys(EB.NAMES + [
    "BODY_W", "FRONT_OVERHANG", "BBC", "CAB_L", "SLEEPER_L", "CAB_ROOF_H", "BODY_WALL", "BODY_EDGE_R", "CAB_WS_Z0",
    "CAB_WS_Z1", "CAB_WS_LEAN_DEG", "CAB_ROOF_FRONT_R", "CAB_WS_V", "CAB_NECK_L", "CAB_NECK_D", "BODY_COL",
    "BODY_GROOVE_W", "BODY_GROOVE_D", "BODY_RECESS_D", "MARKER_BAR_L", "MARKER_BEAD_Y", "SCREW_CLEAR"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z
prism_xz = FW.prism_xz

T = P["BODY_WALL"]
R = P["BODY_EDGE_R"]
W = P["BODY_W"]
HW = W / 2
Z0 = EB.Z1                                          # body bottom = tray / cab-mount top
ZR = P["CAB_ROOF_H"]
X_CB = P["FRONT_OVERHANG"] - P["BBC"]               # back of the cab (sleeper joint)
X_CF = X_CB + P["CAB_L"]                            # cab front (firewall, hood rear)
X_SR = X_CB - P["SLEEPER_L"]                        # sleeper rear
TL = math.tan(math.radians(P["CAB_WS_LEAN_DEG"]))
WZ0, WZ1 = P["CAB_WS_Z0"], P["CAB_WS_Z1"]
X_WT = X_CF - (ZR - WZ0) * TL                       # windshield line meets the roof
NL, NK = P["CAB_NECK_L"], P["CAB_NECK_D"]
XJC, XJS = X_CB + NL / 2, X_CB - NL / 2             # cab rear face, sleeper front face
# rounded roof line above the windshield: an arc tangent to the roof and to the glass line
RR = P["CAB_ROOF_FRONT_R"]
_TH = math.radians(P["CAB_WS_LEAN_DEG"])
_D = RR / math.tan(math.radians(90 + P["CAB_WS_LEAN_DEG"]) / 2)
A0 = (X_WT - _D, ZR)                                # arc meets the flat roof
A1 = (X_WT + _D * math.sin(_TH), ZR - _D * math.cos(_TH))   # arc meets the glass line
ARC_C = (A0[0], ZR - RR)
_m = (math.cos(_TH), 1 + math.sin(_TH))
_ml = math.hypot(*_m)
ARC_M = (ARC_C[0] + RR * _m[0] / _ml, ARC_C[1] + RR * _m[1] / _ml)
_a0, _a1 = math.pi / 2, _TH
ARC_PTS = [(ARC_C[0] + RR * math.cos(_a0 + (_a1 - _a0) * i / 12), ARC_C[1] + RR * math.sin(_a0 + (_a1 - _a0) * i / 12))
           for i in range(1, 12)]
CAB = [(XJC, Z0), (XJC, ZR), A0] + ARC_PTS + [A1, (X_CF, WZ0), (X_CF, Z0)]   # clockwise in (x, z), arc sampled
SLEEPER = [(X_SR, Z0), (X_SR, ZR), (XJS, ZR), (XJS, Z0)]
GW, GD, RD = P["BODY_GROOVE_W"], P["BODY_GROOVE_D"], P["BODY_RECESS_D"]
COL = P["BODY_COL"]
MAG_R, MAG_DEP = EB.MAG_R, EB.MAG_DEP
COLS = EB.BODY_MAG_REAR + EB.BODY_MAG_FRONT


def area(pts):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2


def offset(pts, d):
    """(x, z) polygon offset inward (either winding): d is one distance or one per edge (edge i = pts[i] -> pts[i+1])."""
    n = len(pts)
    ds = d if isinstance(d, (list, tuple)) else [d] * n
    cw = sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1])) < 0
    sg = 1.0 if cw else -1.0                            # right-hand normal is inward for a clockwise polygon
    lines = []
    for i in range(n):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
        L = math.hypot(x1 - x0, z1 - z0)
        nx, nz = sg * (z1 - z0) / L, -sg * (x1 - x0) / L
        lines.append(((x0 + nx * ds[i], z0 + nz * ds[i]), (x1 - x0, z1 - z0)))
    out = []
    for i in range(n):
        (p, u), (q, v) = lines[i - 1], lines[i]
        den = u[0] * v[1] - u[1] * v[0]
        s = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / den
        out.append((p[0] + u[0] * s, p[1] + u[1] * s))
    return out


def x_ws(z):
    """Windshield line x at height z (z >= CAB_WS_Z0)."""
    return X_CF - (z - WZ0) * TL


def turn(a, b, c):
    """Exterior turning angle at b (rad)."""
    u = (b[0] - a[0], b[1] - a[1])
    v = (c[0] - b[0], c[1] - b[1])
    return math.acos(max(-1.0, min(1.0, (u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v)))))


def kf(phi):
    return math.tan(phi / 2) - phi / 2


# ---- 2-pane windshield: each half of the glass plane turned about the centre-post line (in the plane) ----
_L = math.hypot(X_WT - X_CF, ZR - WZ0)
UX, UZ = (X_WT - X_CF) / _L, (ZR - WZ0) / _L       # windshield direction, up the glass
SV = P["CAB_WS_V"]
TA = SV * UZ / HW                                   # tan of the pane turn
ALPHA = math.atan(TA)
ZC = WZ0 + 0.3                                      # V tool bottom, just above the glass base (only when CAB_WS_V > 0)


def plane_x(y, z):
    """x of the windshield pane surface at (y, z)."""
    return x_ws(z) - abs(y) * TA / UZ


def ws_rot(beta):
    """Rotation by beta about the centre-post line (through (X_CF, 0, WZ0) along the glass), as a 3x4 matrix."""
    u = (UX, 0.0, UZ)
    cb, sb = math.cos(beta), math.sin(beta)
    K = [[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]
    Rm = [[cb * (i == j) + sb * K[i][j] + (1 - cb) * u[i] * u[j] for j in range(3)] for i in range(3)]
    A = (X_CF, 0.0, WZ0)
    tv = [A[i] - sum(Rm[i][j] * A[j] for j in range(3)) for i in range(3)]
    return [Rm[0][0], Rm[0][1], Rm[0][2], tv[0], Rm[1][0], Rm[1][1], Rm[1][2], tv[1], Rm[2][0], Rm[2][1], Rm[2][2], tv[2]]


def on_pane(name, pts, y0, y1, sg, target):
    """An (x, z) slab drawn on the flat glass plane, turned onto the left (sg 1) or right pane, then cut."""
    return prism_xz(name, pts, y0, y1, "new", name) + [
        {"command": "solid.move", "params": {"bodies": [name], "matrix": ws_rot(sg * ALPHA), "name": f"{name}Turn"}},
        {"command": "solid.combine", "params": {"target": target, "tools": [name], "operation": "cut",
                                                "name": f"{name}Cut"}}]


# ---- side detail (x, z) polygons, on both sides ----
ZT = A1[1]                                          # V tool top: where the roof arc starts
DOOR = [(-146.0, 92.0), (X_CF - 12, 92.0), (X_CF - 12, WZ0), (plane_x(HW, 212) - 12, 212.0), (-146.0, 212.0)]
DOOR_WIN = [(-140.0, 166.0), (-111.0, 166.0), (-111.0, 206.0), (-140.0, 206.0)]
VENT_WIN = [(-107.0, 166.0), (plane_x(HW, 166) - 18, 166.0), (plane_x(HW, 206) - 18, 206.0), (-107.0, 206.0)]
BAG_DOOR = [(-205.0, 92.0), (-172.0, 92.0), (-172.0, 140.0), (-205.0, 140.0)]
SLP_WIN = [(-268.0, 178.0), (-226.0, 178.0), (-226.0, 202.0), (-268.0, 202.0)]
GROOVES = {"Door": DOOR, "BagDoor": BAG_DOOR}
RECESSES = {"DoorWin": DOOR_WIN, "VentWin": VENT_WIN, "SlpWin": SLP_WIN}


def rounded_box(nm, prof, trans):
    """(x, z) profile extruded +-HW, its side edges (all but the bottom) and the given transverse corners rounded."""
    c = prism_xz(f"{nm}Outer", prof, -HW, HW, "new", nm)
    edges = []
    for i in range(len(prof) - 1):
        (x0, z0), (x1, z1) = prof[i], prof[i + 1]
        edges += [[(x0 + x1) / 2, s * HW, (z0 + z1) / 2] for s in (1, -1)]
    edges += [[prof[i][0], 0.0, prof[i][1]] for i in trans]
    c.append({"command": "solid.fillet", "params": {"edges": edges, "radius": E(R), "body": nm, "name": f"{nm}Round"}})
    return c


def rounded_volume(prof, trans, r, w):
    """Volume of a rounded prism: rounds take (1 - pi/4) r^2 per mm on side edges, r^2 kf(phi) on transverse ones."""
    side = sum(math.dist(prof[i], prof[i + 1]) for i in range(len(prof) - 1))
    v = area(prof) * w - 2 * side * r * r * (1 - math.pi / 4)
    n = len(prof)
    for i in trans:
        v -= (w - 2 * r) * r * r * kf(turn(prof[i - 1], prof[i], prof[(i + 1) % n]))
    return v


# Rounded: roof sides, rear corners, roof-rear edge, A-pillars. SolidCraft refuses the V roof-front edge (the
# edge stays sharp) and cannot shell with the lower front corners rounded (they are hidden behind the hood).
CAB_EDGE_SETS = {"full": ("roof", "rear", "roof_rear", "pillar")}
CAB_EDGES = "full"
ROOF_FRONT_R = 0.0                                  # (the roof-front round is the CAB_ROOF_FRONT_R arc in the profile)


def cab_outer(nm):
    """Cab prism, its glass turned into 2 panes (a V in plan, meeting at the centre post), then rounded."""
    tool = [(x_ws(ZC), ZC), (x_ws(ZT), ZT), (X_CF + 40, ZT), (X_CF + 40, ZC)]
    sk = f"{nm}OuterSk"
    q = lambda pt: [round(pt[0], 5), round(-pt[1], 5)]
    c = [{"command": "sketch.create", "params": {"plane": "XZ", "offset": 0, "name": sk}},
         {"command": "sketch.line", "params": {"points": [q(A1), q((X_CF, WZ0)), q((X_CF, Z0)), q((XJC, Z0)), q((XJC, ZR)),
                                                          q(A0)], "closed": False}},
         {"command": "sketch.arc.three_point", "params": {"start": q(A0), "through": q(ARC_M), "end": q(A1)}},
         {"command": "sketch.finish", "params": {}},
         {"command": "solid.extrude", "params": {"sketch": sk, "distance": E(W), "direction": "symmetric",
                                                 "operation": "new", "body_name": nm, "name": f"{nm}Outer"}}]
    if SV:                                          # plan V (off while the roof line is rounded: see CAB_WS_V)
        c += on_pane(f"{nm}VL", tool, -10, HW + 20, 1, nm)
        c += on_pane(f"{nm}VR", tool, -(HW + 20), 10, -1, nm)
    zm = (ZC + ZT) / 2
    picks = {
        "roof": [[(XJC + A0[0]) / 2, s * HW, ZR] for s in (1, -1)] + [[ARC_M[0], s * HW, ARC_M[1]] for s in (1, -1)],
        "rear": [[XJC, s * HW, (Z0 + ZR) / 2] for s in (1, -1)],
        "front": [[X_CF, s * HW, (Z0 + WZ0) / 2] for s in (1, -1)],
        "pillar": [[plane_x(HW, zm), s * HW, zm] for s in (1, -1)],
        "roof_front": [[plane_x(HW / 2, ZR), s * HW / 2, ZR] for s in (1, -1)],
        "roof_rear": [[XJC, 0.0, ZR]],
    }
    edges = [e for k in CAB_EDGE_SETS[CAB_EDGES] for e in picks[k]]
    c.append({"command": "solid.fillet", "params": {"edges": edges, "radius": E(R), "body": nm, "name": f"{nm}Round"}})
    if ROOF_FRONT_R:
        c.append({"command": "solid.fillet", "params": {"edges": picks["roof_front"], "radius": E(ROOF_FRONT_R),
                                                        "body": nm, "name": f"{nm}RoofFrontRound"}})
    return c


def shell():
    """Cab and sleeper boxes, each rounded on its own, joined by the recessed neck, then shelled."""
    nm = "CabBody"
    c = []
    hn, zn1 = HW - NK, ZR - NK
    for b, prof, trans, x0 in ((nm, CAB, [1, 2], XJC), ("Sleeper", SLEEPER, [1, 2], XJS)):
        if b == nm:
            c += cab_outer(nm)
        else:
            c += rounded_box(b, prof, trans)
        c.append({"command": "solid.shell", "params": {"faces": [[(prof[0][0] + prof[-1][0]) / 2, 0.0, Z0]],
                                                        "thickness": E(T), "direction": "inside", "body": b,
                                                        "name": f"{b}Shell"}})
        xa, xb = (x0 - 1, x0 + T + 1) if b == nm else (x0 - T - 1, x0 + 1)
        c.append(box(f"{b}NeckOpen", xa, xb, -(hn - T), hn - T, Z0 - 1, zn1 - T, op="cut", target=b))
    c.append({"command": "solid.combine", "params": {"target": nm, "tools": ["Sleeper"], "operation": "join",
                                                     "touching": "one_body", "name": f"{nm}Join"}})
    # neck: 2 side plates and a roof plate bridging the gap, each reaching half a wall into both end walls
    xa, xb = XJS - T / 2, XJC + T / 2
    for s, sg in (("L", 1), ("R", -1)):
        y0, y1 = sorted((sg * (hn - T), sg * hn))
        c.append(box(f"{nm}Neck{s}", xa, xb, y0, y1, Z0, zn1, op="join", target=nm))
    c.append(box(f"{nm}NeckTop", xa, xb, -hn, hn, zn1 - T, zn1, op="join", target=nm))
    # estimate: rounded solids minus rounded inner voids, plus the neck ring, less the end walls it opens
    v = rounded_volume(CAB, [1], R, W) + rounded_volume(SLEEPER, [1, 2], R, W)
    v -= rounded_volume(offset(CAB, [T] * (len(CAB) - 1) + [0.0]), [1], R - T, W - 2 * T)
    v -= rounded_volume(offset(SLEEPER, [T, T, T, 0.0]), [1, 2], R - T, W - 2 * T)
    hn, zn = HW - NK, ZR - NK - Z0
    v += (2 * hn * zn - 2 * (hn - T) * (zn - T)) * NL
    v -= 2 * T * 2 * (hn - T) * (zn - T)
    return nm, c, v


def marker_x():
    """Roof marker bar x range (gen_lights): on the flat roof just behind the rounded roof front."""
    x1 = A0[0] - 0.5
    return x1 - P["MARKER_BAR_L"], x1


def marker_holes():
    """Lead holes through the roof under the 2 marker beads: (x0, x1, y0, y1)."""
    x0, _ = marker_x()
    return [(x0 + 2.5, x0 + 7.0, s * P["MARKER_BEAD_Y"] - 4.0, s * P["MARKER_BEAD_Y"] + 4.0) for s in (1, -1)]


def wall_screws():
    """Clearance holes for the screws that hold the add-on parts to the body from inside (no glue).
    Each part generator lists (key, point on the wall's inner face, outward axis) in its cab_screws()."""
    import gen_air_cleaner, gen_mirrors, gen_exhaust, gen_lights, gen_cab_steps, gen_grab_handles
    out = []
    for m in (gen_air_cleaner, gen_mirrors, gen_exhaust, gen_lights, gen_cab_steps, gen_grab_handles):
        out += m.cab_screws()
    return out


def details(nm):
    c, v = [], 0.0
    for key, pt, ax in wall_screws():                              # add-on parts screwed on from inside
        base = [pt[i] - ax[i] for i in range(3)]
        c.append(cyl(f"{nm}Scr{key}", base, ax, P["SCREW_CLEAR"], T + 2, op="cut", target=nm))
        v -= math.pi * (P["SCREW_CLEAR"] / 2) ** 2 * T
    for i, (x0, x1, y0, y1) in enumerate(marker_holes()):          # marker bead leads into the cab
        c.append(box(f"{nm}MarkerHole{i}", x0, x1, y0, y1, ZR - T - 1, ZR + 1, op="cut", target=nm))
        v -= (x1 - x0) * (y1 - y0) * T
    # windshield: 2 recessed panes either side of a center post, from 8 above the base up to CAB_WS_Z1
    L = math.hypot(X_WT - X_CF, ZR - WZ0)
    u = ((X_WT - X_CF) / L, (ZR - WZ0) / L)
    n = (u[1], -u[0])                                 # outward (forward / up)
    pt = lambda s, d: (X_CF + u[0] * s + n[0] * d, WZ0 + u[1] * s + n[1] * d)
    s0, s1 = 8.0, (WZ1 - WZ0) / u[1]
    ws = [pt(s0, -RD), pt(s1, -RD), pt(s1, 5.0), pt(s0, 5.0)]
    y_in, y_out = 2.0, HW - R - 2.5
    for s, sg, (a, b) in (("L", 1, (y_in, y_out)), ("R", -1, (-y_out, -y_in))):
        c += on_pane(f"{nm}Ws{s}", ws, a, b, sg, nm)
        v -= (s1 - s0) * RD * (b - a) / math.cos(ALPHA)
    # side grooves (cut the outline, put the panel back) and window recesses, both sides
    for side, sg in (("L", 1), ("R", -1)):
        yo = sg * HW
        span = lambda d0, d1: (min(yo - sg * d0, yo + sg * d1), max(yo - sg * d0, yo + sg * d1))
        for k, poly in GROOVES.items():
            a, b = span(GD, 1.5)
            c += prism_xz(f"{nm}{k}{side}Cut", poly, a, b, "cut", nm)
            inner = offset(poly, GW)
            a, b = span(GD, 0.0)
            c += prism_xz(f"{nm}{k}{side}Panel", inner, a, b, "join", nm)
            v -= (area(poly) - area(inner)) * GD
        for k, poly in RECESSES.items():
            a, b = span(RD, 1.5)
            c += prism_xz(f"{nm}{k}{side}", poly, a, b, "cut", nm)
            v -= area(poly) * RD
    return c, v


def z_inner_top(x):
    """Inner roof surface height: flat roof, then the roof arc (inner radius RR - T)."""
    if x <= A0[0]:
        return ZR - T
    return ARC_C[1] + math.sqrt(max((RR - T) ** 2 - (x - ARC_C[0]) ** 2, 0.0))


def columns(nm):
    c, v = [], 0.0
    h = COL / 2
    for i, (x, y) in enumerate(COLS):
        x0, x1 = x - h, x + h
        za, zb = z_inner_top(x0), z_inner_top(x1)
        pts = [(x0, Z0), (x1, Z0), (x1, zb + 1.0), (x0, za + 1.0)]
        c += prism_xz(f"{nm}Col{i}", pts, y - h, y + h, "join", nm)
        v += COL * COL * ((za + zb) / 2 - Z0)
        c.append(cyl(f"{nm}Mag{i}", [x, y, Z0 - 1], Z, P["MAGNET_D"], MAG_DEP + 1, op="cut", target=nm))
        v -= math.pi * MAG_R ** 2 * MAG_DEP
    return c, v


def body():
    nm, c, v = shell()
    d, dv = details(nm)
    k, kv = columns(nm)
    return nm, c + d + k, v + dv + kv


def checks():
    # every column under the flat roof, inside the shell, out of the neck and clear of the receiver
    for x, y in COLS:
        assert X_SR + T + 2 < x - COL / 2 and x + COL / 2 < X_WT - T - 2 and abs(y) + COL / 2 < HW - T - 2
        assert x + COL / 2 < XJS - T - 2 or x - COL / 2 > XJC + T + 2, "column in the neck"
        assert not (EB.RXC[0] - P["RX_L"] / 2 - 3 < x < EB.RXC[0] + P["RX_L"] / 2 + 3)
    # prints upside down without supports; neck on the flat end faces; glass below the roof round
    assert P["CAB_WS_LEAN_DEG"] < 45 and NK > R + 0.25
    assert WZ0 >= P["HOOD_H"] and WZ1 < ZT - 1 and ZT > ZC + 20
    # details stay on the flat sides (clear of the rounds), each on its own box
    for poly in list(GROOVES.values()) + list(RECESSES.values()):
        prof = CAB if poly[0][0] > X_CB else SLEEPER
        x_lo, x_hi = min(p[0] for p in prof), max(p[0] for p in prof)
        for (x, z) in poly:
            assert x_lo + R + 1 <= x <= x_hi and Z0 < z <= ZR - R - 1, (x, z)
            if prof is SLEEPER:
                assert x <= x_hi - R - 1, (x, z)
            elif z > WZ0:
                assert x <= plane_x(HW, z) - (R + 1) / math.cos(math.radians(P["CAB_WS_LEAN_DEG"])), (x, z)
    # fits the bed upside down
    assert X_CF - X_SR <= P["PRINT_BED"] - 20 and W <= P["PRINT_BED"] - 20 and ZR - Z0 <= P["PRINT_BED"]


def plate():
    checks()
    nm, c, v = body()
    c.append({"command": "solid.move", "params": {"bodies": [nm], "matrix": [1, 0, 0, 10 - X_SR, 0, -1, 0, 10 + HW,
                                                                           0, 0, -1, ZR], "name": "CabBodyToBed"}})
    return c, v


def assembly():
    return EB.assembly() + body()[1]


def main():
    c, v = plate()
    scparams.write("body_cab", scparams.steps(NAMES) + c)
    scparams.write("body_cab_assembly", scparams.steps(NAMES) + assembly())
    print(f"cab {[(round(x, 3), round(z, 3)) for x, z in CAB]}, sleeper {SLEEPER}")
    print(f"windshield meets the roof at x {X_WT:.3f}; columns {COLS}")
    print(f"expect body_cab: 1 body, volume ~{v:.1f} (estimate, the V glass not counted: tol 0.02), "
          f"bbox [10, 10, 0]..[{10 + X_CF - X_SR}, {10 + W}, {ZR - Z0}]")
    print("expect body_cab_assembly: 45 + 1 = 46 bodies")


if __name__ == "__main__":
    main()
