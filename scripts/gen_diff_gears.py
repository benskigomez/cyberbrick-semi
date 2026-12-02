"""Diff bevel gears -> cad/solidcraft/diff_gears.json (print layout) and diff_mesh.json (mesh check)
(run: python -I scripts/gen_diff_gears.py)

Straight bevel gears for the 1:14 rear axles (both axles use the same set):
  Ring    RING_T   x DIFF_M,  meshes the Pinion  (shaft angle 90 deg)
  Pinion  PINION_T x DIFF_M,  on the power divider's lower shaft
  Side    SIDE_T   x SPIDER_M, one per axle shaft (2 per diff)
  Spider  SPIDER_T x SPIDER_M, on a 3 mm steel cross pin (2 per diff)

SolidCraft has no bevel-gear command, so each gear is built as:
  1. the tooth outline at the large end, in the plane of the back face (z = 0): Tredgold's
     approximation, i.e. the involute profile of the virtual spur gear (Zv = Z / cos d,
     Rv = R / cos d) mapped onto that plane (radial offsets x cos d, angles x Rv / R);
  2. a loft from that outline to the cone apex (z = R / tan d), so every flank is a straight
     line through the apex, as on a real straight-bevel gear;
  3. a cut that keeps the face width (z <= F cos d), a turned-OD cut, then the bore.
Expected volume: Simpson integral over z of the scaled outline clipped to the turned OD, minus the bore.
Modeled in PRINT orientation: back face on the bed (z = 0), axis Z, teeth up.
Hubs and mounting (ring bolted to the diff carrier, pinion keyed to its shaft) come with the
housing step. The point lists are numbers, so change a gear by editing params and rerunning.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

P = {k: p["value"] for k, p in scparams.load().items()}
NAMES = ["DIFF_M", "RING_T", "PINION_T", "DIFF_FACE_W", "SPIDER_M", "SIDE_T", "SPIDER_T",
         "SPIDER_FACE_W", "BEVEL_PA_DEG", "BEVEL_CLR", "PINION_BORE", "SIDE_BORE", "SPIDER_BORE"]
PA = math.radians(P["BEVEL_PA_DEG"])


def inv(a):
    return math.tan(a) - a


def outline(z, m, delta, clr, n_flank=7):
    """Closed tooth outline (list of [x, y]) at the large end, in the back-face plane.

    A virtual-gear point at radius r lies on the back cone at actual radius R + e cos d and
    e sin d closer to the apex (e = r - rv). It is projected along its line to the apex onto the
    back-face plane, so the lofted flank through the apex passes through the true back-cone point.
    """
    R = m * z / 2
    c, sn = math.cos(delta), math.sin(delta)
    H = R / math.tan(delta)
    zv = z / c
    rv = m * zv / 2                      # virtual pitch radius = R / cos d
    rb = rv * math.cos(PA)
    ra, rf = rv + m, rv - 1.25 * m
    psi = math.pi / (2 * zv) - (clr / 2) / rv          # half tooth angle at the pitch circle
    r0 = max(rb, rf)
    flank = []                           # (r, half-angle) from root to tip, virtual gear
    if rf < rb:
        flank.append((rf, psi + inv(PA)))
    for i in range(n_flank):
        r = r0 + (ra - r0) * i / (n_flank - 1)
        flank.append((r, psi + inv(PA) - inv(math.acos(min(1.0, rb / r)))))
    def to_plane(r, th):
        e = r - rv
        return (R + e * c) * H / (H - e * sn), th * rv / R
    pitch = 2 * math.pi / z
    pts = []
    for k in range(z):
        t0 = k * pitch
        tooth = [to_plane(r, -h) for r, h in flank]                        # right flank, root -> tip
        tooth += [to_plane(r, h) for r, h in reversed(flank)]             # left flank, tip -> root
        for rr, th in tooth:
            pts.append([rr * math.cos(t0 + th), rr * math.sin(t0 + th)])
        # root midpoint between this tooth and the next
        rroot = (R - 1.25 * m * c) * H / (H + 1.25 * m * sn)
        pts.append([rroot * math.cos(t0 + pitch / 2), rroot * math.sin(t0 + pitch / 2)])
    return [[round(x, 5), round(y, 5)] for x, y in pts], R


def area(pts):
    return abs(sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts)))) / 2


def gear(name, z, m, delta, face, bore, x_off):
    """Steps that build one bevel gear (back face at z=0, apex up) and its expected volume."""
    pts, R = outline(z, m, delta, P["BEVEL_CLR"])
    h = R / math.tan(delta)              # apex height
    zf = face * math.cos(delta)          # face width, axial
    r_od = R + m * math.cos(delta)       # turned outside diameter (true tip radius at the heel)
    sk, ap = f"{name}Outline", f"{name}Apex"
    cmds = [
        {"command": "sketch.create", "params": {"plane": "XY", "name": sk}},
        {"command": "sketch.line", "params": {"points": [[x + x_off, y] for x, y in pts], "closed": True}},
        {"command": "sketch.finish", "params": {}},
        {"command": "sketch.create", "params": {"plane": "XY", "offset": f"{h:.6f} mm", "name": ap}},
        {"command": "sketch.point", "params": {"point": [x_off, 0], "connect": False}},
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.loft", "params": {"sections": [{"sketch": sk}, {"sketch": ap, "point": "p1"}],
                                             "operation": "new", "name": f"{name}Teeth", "body_name": name}},
        {"command": "solid.box", "params": {"corner": [x_off - R - 5, -R - 5, f"{zf:.6f} mm"],
                                            "length": 2 * R + 10, "width": 2 * R + 10, "height": h,
                                            "operation": "cut", "targets": [name], "name": f"{name}Face"}},
        {"command": "sketch.create", "params": {"plane": "XY", "name": f"{name}TurnSk"}},
        {"command": "sketch.circle.center", "params": {"center": [x_off, 0], "radius": round(r_od, 6)}},
        {"command": "sketch.circle.center", "params": {"center": [x_off, 0], "radius": round(R + 5, 6)}},
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.extrude", "params": {"sketch": f"{name}TurnSk", "profiles": [{"point": [x_off + (r_od + R + 5) / 2, 0]}],
                                                "distance": f"{zf:.6f} mm", "operation": "cut", "targets": [name],
                                                "name": f"{name}TurnedOD"}},
        {"command": "solid.cylinder", "params": {"diameter": bore, "height": f"{zf:.6f} mm",
                                                 "base": [x_off, 0, 0], "axis": [0, 0, 1],
                                                 "operation": "cut", "targets": [name], "name": f"{name}Bore"}},
    ]
    v = clipped_cone_volume(pts, h, zf, r_od) - math.pi * (P[bore] / 2) ** 2 * zf
    tip = max(math.hypot(x, y) for x, y in pts)
    return cmds, v, dict(R=R, h=h, zf=zf, tip=tip, od=r_od, delta=math.degrees(delta), pts=len(pts))


def clip(poly, circ):
    """Sutherland-Hodgman: polygon clipped by a convex polygon (counter-clockwise)."""
    out = poly
    for i in range(len(circ)):
        a, b = circ[i - 1], circ[i]
        inp, out = out, []
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        for j in range(len(inp)):
            p, q = inp[j - 1], inp[j]
            sp, sq = side(p), side(q)
            if sq >= 0:
                if sp < 0:
                    t = sp / (sp - sq); out.append([p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])])
                out.append(q)
            elif sp >= 0:
                t = sp / (sp - sq); out.append([p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])])
    return out


def clipped_cone_volume(pts, h, zf, r_od, n=40):
    """Loft-to-apex solid between z=0 and zf, inside the cylinder r_od (Simpson over z)."""
    k = 2048
    circ = [[r_od * math.cos(2 * math.pi * i / k) / math.cos(math.pi / k),
             r_od * math.sin(2 * math.pi * i / k) / math.cos(math.pi / k)] for i in range(k)]
    if area_signed(pts) < 0:
        pts = pts[::-1]
    f = []
    for i in range(n + 1):
        sc = 1 - (zf * i / n) / h
        f.append(area(clip([[x * sc, y * sc] for x, y in pts], circ)))
    dz = zf / n
    return dz / 3 * (f[0] + f[-1] + 4 * sum(f[1:-1:2]) + 2 * sum(f[2:-1:2]))


def area_signed(pts):
    return sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts))) / 2


d_pin = math.atan2(P["PINION_T"], P["RING_T"])
d_spi = math.atan2(P["SPIDER_T"], P["SIDE_T"])
SPECS = [("Ring", P["RING_T"], P["DIFF_M"], math.pi / 2 - d_pin, P["DIFF_FACE_W"], "PINION_BORE"),
         ("Pinion", P["PINION_T"], P["DIFF_M"], d_pin, P["DIFF_FACE_W"], "PINION_BORE"),
         ("Side", P["SIDE_T"], P["SPIDER_M"], math.pi / 2 - d_spi, P["SPIDER_FACE_W"], "SIDE_BORE"),
         ("Spider", P["SPIDER_T"], P["SPIDER_M"], d_spi, P["SPIDER_FACE_W"], "SPIDER_BORE")]
# ring bore placeholder: the ring bolts to the carrier; use a large center hole later. For now the
# ring gets the pinion bore size (replaced in the housing step).

info = {}
layout = scparams.steps(NAMES)
x, total = 0.0, 0.0
for name, z, m, dl, face, bore in SPECS:
    R = m * z / 2
    x += R + 4
    c, v, inf = gear(name, z, m, dl, face, bore, x)
    layout += c
    total += v
    info[name] = (v, inf, x)
    x += R + 4
scparams.write("diff_gears", layout)

# mesh check: each pair with apexes at the origin. Ring axis Y, pinion axis X; side axis Y, spider axis X.
mesh = scparams.steps(NAMES)
for name, z, m, dl, face, bore in SPECS:
    c, v, inf = gear(name, z, m, dl, face, bore, 0.0)
    mesh += c
    h = inf["h"]
    if name in ("Pinion", "Spider"):
        mat = [0, 0, 1, -h, 1, 0, 0, 0, 0, 1, 0, 0]          # gear Z -> world X, apex at origin
    else:
        mat = [0, 1, 0, 0, 0, 0, 1, -h, 1, 0, 0, 0]          # gear Z -> world Y
    mesh.append({"command": "solid.move", "params": {"bodies": [name], "matrix": mat, "name": f"Place{name}"}})
# put the side/spider pair 60 mm below the ring/pinion pair so the two pairs don't touch
mesh.append({"command": "solid.move", "params": {"bodies": ["Side", "Spider"], "translate": [0, 0, -60],
                                                 "name": "LowerPair"}})
scparams.write("diff_mesh", mesh)

for n, (v, inf, xo) in info.items():
    print(f"{n:7s} R {inf['R']:.3f} OD r {inf['od']:.3f} outline tip r {inf['tip']:.3f} cone {inf['delta']:.2f} deg apex h {inf['h']:.3f} "
          f"face z {inf['zf']:.3f} pts {inf['pts']} vol {v:.3f}")
print(f"expect diff_gears: 4 bodies, volume {total:.3f}")
print(f"expect diff_mesh: 4 bodies, volume {total:.3f}")
