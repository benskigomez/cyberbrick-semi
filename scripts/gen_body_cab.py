"""Body: cab + high-roof sleeper, one magnet-mounted shell
-> cad/solidcraft/body_cab.json (print plate: the shell, upside down on its roof)
   body_cab_assembly.json (vehicle-frame fit check: frame + driveline + battery box + electronics bay + body)
(run: python -I scripts/gen_body_cab.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

A conventional long-nose tractor with an integrated high-roof sleeper: the cab and sleeper share one flat
roof (CAB_ROOF_H), so the whole thing is one 2 mm shell (x -290 .. -63, 185 wide) that prints upside down
on that roof with no supports: the walls are vertical, the windshield leans 21 deg and the roof cap 36 deg
from vertical. Every outer edge is rounded (BODY_EDGE_R) except the open bottom.

Its bottom edge is at the electronics tray's top (z 84.5), a small air-ride gap above the rails. It sits
on 4 square columns that run from the roof down inside the shell, each with a 4 x 2 magnet in its foot:
the rear pair lands on magnets in the electronics tray, the front pair on the cab-mount plate over the
splice-1 crossmember (both in gen_electronics_bay.py). Lift it straight up to reach the receiver.

Scale detail: windshield as 2 recessed panes with a center post, recessed door and sleeper windows (paint
them or stick tint film in), door and baggage-door panel lines, cab/sleeper seam. Mirrors, grab handles,
steps, roof lights and the hood are separate parts (later).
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
    "CAB_WS_Z1", "CAB_WS_LEAN_DEG", "CAB_ROOF_CAP_L", "BODY_COL", "BODY_GROOVE_W", "BODY_GROOVE_D", "BODY_RECESS_D"]))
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
X_WT = X_CF - (WZ1 - WZ0) * TL                      # windshield top
X_RF = X_WT - P["CAB_ROOF_CAP_L"]                   # roof cap meets the flat roof
PROFILE = [(X_SR, Z0), (X_SR, ZR), (X_RF, ZR), (X_WT, WZ1), (X_CF, WZ0), (X_CF, Z0)]   # clockwise in (x, z)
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
    return math.acos((u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v)))


def kf(phi):
    return math.tan(phi / 2) - phi / 2


# ---- side detail (x, z) polygons, on both sides ----
DOOR = [(-140.0, 92.0), (X_CF - 8, 92.0), (X_CF - 8, WZ0), (x_ws(222) - 8, 222.0), (-140.0, 222.0)]
DOOR_WIN = [(-134.0, 172.0), (x_ws(172) - 14, 172.0), (x_ws(216) - 14, 216.0), (-134.0, 216.0)]
BAG_DOOR = [(-205.0, 92.0), (-172.0, 92.0), (-172.0, 140.0), (-205.0, 140.0)]
SLP_WIN = [(-268.0, 200.0), (-222.0, 200.0), (-222.0, 226.0), (-268.0, 226.0)]
GROOVES = {"Door": DOOR, "BagDoor": BAG_DOOR}
RECESSES = {"DoorWin": DOOR_WIN, "SlpWin": SLP_WIN}


def shell():
    nm = "CabBody"
    c = prism_xz(f"{nm}Outer", PROFILE, -HW, HW, "new", nm)
    edges = []
    for i in range(len(PROFILE) - 1):                # every edge but the bottom one (pts[5] -> pts[0])
        (x0, z0), (x1, z1) = PROFILE[i], PROFILE[i + 1]
        edges += [[(x0 + x1) / 2, s * HW, (z0 + z1) / 2] for s in (1, -1)]
    edges += [[x, 0.0, z] for x, z in PROFILE[1:5]]
    c.append({"command": "solid.fillet", "params": {"edges": edges, "radius": E(R), "body": nm, "name": f"{nm}Round"}})
    c.append({"command": "solid.shell", "params": {"faces": [[(X_SR + X_CF) / 2, 0.0, Z0]], "thickness": E(T),
                                                    "direction": "inside", "body": nm, "name": f"{nm}Shell"}})
    inner = offset(PROFILE, [T, T, T, T, T, 0.0])
    v = area(PROFILE) * W - area(inner) * (W - 2 * T)
    # rounds: each takes (R^2 - (R - T)^2) * (tan(phi/2) - phi/2) per mm of edge (outer round minus inner)
    k = R * R - (R - T) ** 2
    side_len = sum(math.dist(PROFILE[i], PROFILE[i + 1]) for i in range(len(PROFILE) - 1))
    v -= 2 * side_len * k * kf(math.pi / 2)
    for i in range(1, 5):
        v -= (W - 2 * R) * k * kf(turn(PROFILE[i - 1], PROFILE[i], PROFILE[i + 1]))
    return nm, c, v


def details(nm):
    c, v = [], 0.0
    # windshield: 2 recessed panes either side of a center post
    ax, az = X_CF, WZ0
    L = math.hypot(X_WT - X_CF, WZ1 - WZ0)
    u = ((X_WT - X_CF) / L, (WZ1 - WZ0) / L)
    n = (u[1], -u[0])                                 # outward (forward / up)
    pt = lambda s, d: (ax + u[0] * s + n[0] * d, az + u[1] * s + n[1] * d)
    s0, s1 = 8.0, L - 6.0
    ws = [pt(s0, -RD), pt(s1, -RD), pt(s1, 5.0), pt(s0, 5.0)]
    y_in, y_out = 2.0, HW - R - 2.5
    for s, (a, b) in (("L", (y_in, y_out)), ("R", (-y_out, -y_in))):
        c += prism_xz(f"{nm}Ws{s}", ws, a, b, "cut", nm)
        v -= (s1 - s0) * RD * (b - a)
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
        a, b = span(GD, 1.5)
        c.append(box(f"{nm}Seam{side}", X_CB - GW / 2, X_CB + GW / 2, a, b, Z0 - 1, ZR - R - 0.5, op="cut", target=nm))
        v -= GW * GD * (ZR - R - 0.5 - Z0)
    c.append(box(f"{nm}SeamRoof", X_CB - GW / 2, X_CB + GW / 2, -(HW - R), HW - R, ZR - GD, ZR + 1, op="cut", target=nm))
    v -= GW * GD * (W - 2 * R)
    return c, v


def z_inner_top(x):
    """Inner roof surface height at x (flat roof or roof cap)."""
    if x <= X_RF:
        return ZR - T
    (xa, za), (xb, zb) = offset(PROFILE, [T, T, T, T, T, 0.0])[2:4]
    return za + (zb - za) * (x - xa) / (xb - xa)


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
    # every column sits under the flat roof or the cap, inside the shell and clear of the receiver
    for x, y in COLS:
        assert X_SR + T + 2 < x - COL / 2 and x + COL / 2 < X_CF - T - 2 and abs(y) + COL / 2 < HW - T - 2
        assert not (EB.RXC[0] - P["RX_L"] / 2 - 3 < x < EB.RXC[0] + P["RX_L"] / 2 + 3)
    # roof cap and windshield print upside down without supports (< 45 deg from vertical)
    assert math.degrees(math.atan2(X_WT - X_RF, ZR - WZ1)) < 45 and P["CAB_WS_LEAN_DEG"] < 45
    # windshield base above the hood top; details stay on the flat side (clear of the rounds)
    assert WZ0 > P["HOOD_H"]
    flat = offset(PROFILE, [R + 1] * 5 + [0.5])
    xs, zs = [p[0] for p in flat], [p[1] for p in flat]
    for poly in list(GROOVES.values()) + list(RECESSES.values()):
        for (x, z) in poly:
            assert min(xs) <= x <= max(xs) and z <= ZR - R - 1
            if z > WZ0:
                assert x <= x_ws(z) - (R + 1) / math.cos(math.radians(P["CAB_WS_LEAN_DEG"])), (x, z)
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
    print(f"profile {[(round(x, 3), round(z, 3)) for x, z in PROFILE]}")
    print(f"cab front {X_CF}, windshield top x {X_WT:.3f}, roof cap from x {X_RF:.3f}; columns {COLS}")
    print(f"expect body_cab: 1 body, volume ~{v:.1f} (rounds estimated: tol 0.005), "
          f"bbox [10, 10, 0]..[{10 + X_CF - X_SR}, {10 + W}, {ZR - Z0}]")
    print("expect body_cab_assembly: 45 + 1 = 46 bodies")


if __name__ == "__main__":
    main()
