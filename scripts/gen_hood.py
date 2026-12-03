"""Body: classic tapered hood with a vertical-bar grille and twin-lamp headlight pods, separate elliptical
fenders, on 4 magnet pads
-> cad/solidcraft/hood.json (print plate: hood standing on its rear face, both fenders on their inner faces, 4 pads)
   hood_assembly.json, hood_lock_left.json, hood_lock_right.json (vehicle-frame fit checks: front frame, front axle
   and steering straight / at full left / right lock, cab shell, hood, fenders, pads)
(run: python -I scripts/gen_hood.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

Hood: a hollow 2 mm box from the cab front (0.5 gap) to the grille at x 60, as wide as the cab at the cowl
(150) and tapering to 136 at the grille; top 157 at the cowl (just under the windshield) and 154 at the
front; top edges and front corners rounded r 12. The side walls run down to z 70 with the wheel arches cut
through them (the tyres sit partly under the hood); the end walls are notched over the rails and hood pads
(the bumper hides the front notch). Grille: a 100 x 53 surround standing 2 proud of the front face with
vertical slots cut through the wall inside it (generic, no brand shape).

Headlights: a pod each side of the grille with twin rectangular lamp windows and a light cavity; it reaches
back past the tapered, rounded hood corner and overhangs it a little, above the fender nose, like a lamp
bracket. One WS2812 bead glued inside the hood behind a hole lights both lamps.

Fenders: like real bolt-on fenders, separate parts bolted to the hood sides; their inner faces follow the
hood taper. No glue: 3 x M2.5 x 8 per fender go from inside the hood, square through the tapered side wall,
into blind pilots in the solid fender (ahead of, over and behind the wheel arch). Side profile: an ellipse about the front axle (70 long, 62.5 high: crown 100), down to z 70 ahead
of the wheel and following the arch down to z 45 behind it, toward the step box; r 46 wheel arch; the crown
rolls over to the outer side with an r 8 round. Solid (print with sparse infill), flat on the inner face.

Mounting: 2 bars inside the hood at y +-33 carry 4 magnets onto 4 identical pads screwed to the rail tops
(front crossmember and steering servo crossmember flange-top pilots). Lift the hood (with its fenders)
straight off.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_body_cab as GB
import gen_frame as F

P = FA.P
H = FA.H
E = H.E
NAMES = list(dict.fromkeys(GB.NAMES + [
    "HOOD_W", "HOOD_H", "HOOD_X1", "HOOD_H_FRONT", "HOOD_Z0", "HOOD_TAPER", "HOOD_NOTCH_Z", "HOOD_NOTCH_Y",
    "HOOD_BAR_Z0", "HOOD_EDGE_R", "FENDER_Y1", "FENDER_A", "FENDER_B", "FENDER_Z0", "FENDER_Z0_REAR", "FENDER_ARCH_R",
    "FENDER_EDGE_R", "GRILLE_W", "GRILLE_Z0", "GRILLE_Z1", "GRILLE_FRAME", "GRILLE_PROUD", "GRILLE_SLOT",
    "GRILLE_PITCH", "HL_POD_D", "HL_POD_BACK", "HL_POD_Y0", "HL_POD_Y1", "HL_POD_Z0", "HL_POD_Z1", "HL_LAMP_W",
    "HL_LAMP_H", "HL_LAMP_Y0", "HL_LAMP_Y1", "HL_WALL", "LED_POCKET", "HOOD_MAG_Y", "HOOD_PAD_L", "HOOD_PAD_Y1",
    "STEER_LOCK_DEG", "SCREW_CLEAR", "SCREW_PILOT"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z
prism_xz, offset, area, kf, turn = GB.prism_xz, GB.offset, GB.area, GB.kf, GB.turn
prism_xy = FA.prism

T = P["BODY_WALL"]
R = P["HOOD_EDGE_R"]
XR = GB.X_CF + 0.5                                  # hood rear face, 0.5 ahead of the cab front
XF = P["HOOD_X1"]
HWC = P["HOOD_W"] / 2                               # half width at the cowl
TK = P["HOOD_TAPER"] / (XF - XR)                    # taper per mm of x
HH, HHF = P["HOOD_H"], P["HOOD_H_FRONT"]
HZ0 = P["HOOD_Z0"]
NZ, NY = P["HOOD_NOTCH_Z"], P["HOOD_NOTCH_Y"]
CENTER = [(XR, HZ0), (XR, HH), (XF, HHF), (XF, HZ0)]          # clockwise in (x, z)
BZ0, BAR_W, BAR_H = P["HOOD_BAR_Z0"], 7.0, 6.0
BZ1 = BZ0 + BAR_H


def side(x):
    """Hood side face |y| at x (plan taper)."""
    return HWC - TK * (x - XR)


HWF = side(XF)                                      # half width at the grille
# fenders
FY1 = P["FENDER_Y1"]
FA_, FB = P["FENDER_A"], P["FENDER_B"]
WCZ = FA.WCZ
FZ0, FZR = P["FENDER_Z0"], P["FENDER_Z0_REAR"]
AR = P["FENDER_ARCH_R"]
FR = P["FENDER_EDGE_R"]
FX_END = FA_ * math.sqrt(1 - ((FZ0 - WCZ) / FB) ** 2)  # ellipse meets the front bottom at x FX_END
ARCH_X = math.sqrt(AR ** 2 - (FZ0 - WCZ) ** 2)
ARCH_XR = math.sqrt(AR ** 2 - (FZR - WCZ) ** 2)     # arch meets the rear bottom at x -ARCH_XR
# headlight pods
PD = P["HL_POD_D"]
PY0, PY1, PZ0, PZ1 = (P[k] for k in ("HL_POD_Y0", "HL_POD_Y1", "HL_POD_Z0", "HL_POD_Z1"))
PX0, PX1 = XF - P["HL_POD_BACK"], XF + PD
HLW = P["HL_WALL"]
LAMPS = (P["HL_LAMP_Y0"], P["HL_LAMP_Y1"])
LW, LH = P["HL_LAMP_W"], P["HL_LAMP_H"]
LZ = (PZ0 + PZ1) / 2
CAV = (XF, PX1 - HLW, PY0 + HLW, PY1 - HLW, PZ0 + HLW, PZ1 - HLW)
BEAD = P["LED_POCKET"]                              # square hole for the bead's light
BEAD_Y = (PY0 + PY1) / 2 - 4                     # inboard of the tapered side wall; opens into the shared cavity
# grille
GW, GZ0, GZ1, GF, GP = P["GRILLE_W"], P["GRILLE_Z0"], P["GRILLE_Z1"], P["GRILLE_FRAME"], P["GRILLE_PROUD"]
GS, GPI = P["GRILLE_SLOT"], P["GRILLE_PITCH"]
GHI = GW / 2 - GF                                   # inner half width of the surround
N_SLOTS = int((2 * GHI + GS) // GPI) - 1
# pads and magnets
MY = P["HOOD_MAG_Y"]
PADS = [(FA.HOOD_PILOTS[0][0], "Rear"), (F.CM_HOOD_PILOTS[0][0], "Front")]
SCREW_Y = FA.HOOD_PILOTS[0][1]
PAD_L, PAD_Y0, PAD_Y1 = P["HOOD_PAD_L"], FA.PLY - FA.WEB_T, P["HOOD_PAD_Y1"]
ZP0, ZP1 = FA.CMZ1 + 1, BZ0                         # pads on the rail tops (82), up to the bar bottoms
MAG_R, MAG_DEP = GB.MAG_R, GB.MAG_DEP
# fender screws (x, z): ahead of the arch, over it, behind it; square to the tapered side wall
FENDER_SCREWS = [(47.0, 77.0), (-2.0, 92.0), (-51.0, 75.0)]
FS_DEPTH = 7.5                                      # pilot from the fender's inner face (M2.5 x 8: 2 wall + 6)


def top_in(x):
    """Inner hood top surface height at x."""
    return HH - T + (HHF - HH) * (x - XR) / (XF - XR)


def z_ell(x):
    return WCZ + FB * math.sqrt(max(0.0, 1 - (x / FA_) ** 2))


def in_plan(x, y, d):
    """Inside the hood's plan section (between the bars and the top rounds) offset inward by d."""
    ys, xf, r = side(x) - d, XF - d, R - d
    y = abs(y)
    if x > xf or y > ys:
        return False
    if x > xf - r and y > ys - r:
        return (x - (xf - r)) ** 2 + (y - (ys - r)) ** 2 <= r * r
    return True


def side_normal(sg):
    """Outward unit normal of the tapered hood side on side sg."""
    n = math.hypot(TK, 1.0)
    return [TK / n, sg / n, 0.0]


def fender_screw_holes(nm, sg, target, d, x_off, depth):
    """Cylinders square to the side face at each FENDER_SCREWS point, starting x_off along the normal."""
    c = []
    nx, ny, _ = side_normal(sg)
    for i, (x, z) in enumerate(FENDER_SCREWS):
        y = sg * side(x)
        c.append(cyl(f"{nm}{i}", [x + nx * x_off, y + ny * x_off, z], [nx, ny, 0.0], d, depth, op="cut",
                     target=target))
    return c


def taper_tool(name, sg, target, inner=False):
    """Plan prism outside (or, inner=True, inside) the hood side line on one side, cut from target."""
    x0, x1 = XR - 5, XF + 15
    far = (HWC + 25) if not inner else 0.0
    pts = [(x0, sg * side(x0)), (x1, sg * side(x1)), (x1, sg * far), (x0, sg * far)]
    return prism_xy(name, pts, -1, 200, op="cut", target=target)


# ---------------- hood ----------------
def hood():
    nm = "Hood"
    c = prism_xz(f"{nm}Outer", CENTER, -HWC, HWC, "new", nm)
    for s, sg in (("L", 1), ("R", -1)):
        c += taper_tool(f"{nm}Taper{s}", sg, nm)
    xm = (XR + XF) / 2
    edges = []
    for sg in (1, -1):
        edges += [[xm, sg * side(xm), (HH + HHF) / 2], [XF, sg * HWF, (HZ0 + HHF) / 2]]
    edges.append([XF, 0.0, HHF])
    c.append({"command": "solid.fillet", "params": {"edges": edges, "radius": E(R), "body": nm, "name": f"{nm}Round"}})
    c.append({"command": "solid.shell", "params": {"faces": [[0.0, 0.0, HZ0]], "thickness": E(T), "direction": "inside",
                                                    "body": nm, "name": f"{nm}Shell"}})
    wa = 2 * HWC - P["HOOD_TAPER"]                  # mean width
    k, ki = R * R * (1 - math.pi / 4), (R - T) ** 2 * (1 - math.pi / 4)
    sides = math.dist(CENTER[1], CENTER[2]) + (HHF - HZ0)
    phi = turn(CENTER[1], CENTER[2], CENTER[3])
    inner = offset(CENTER, [T, T, T, 0.0])
    v = area(CENTER) * wa - 2 * sides * k - (2 * HWF - 2 * R) * R * R * kf(phi)
    v -= area(inner) * (wa - 2 * T) - 2 * sides * ki - (2 * HWF - 2 * R) * (R - T) ** 2 * kf(phi)
    # wheel arches through the side walls (the tyres sit partly under the hood)
    seg = AR ** 2 * math.acos((HZ0 - WCZ) / AR) - (HZ0 - WCZ) * math.sqrt(AR ** 2 - (HZ0 - WCZ) ** 2)
    ya = side(AR) - T - 1.5
    for s, sg in (("L", 1), ("R", -1)):
        c.append(cyl(f"{nm}Arch{s}", [0, ya if sg > 0 else -HWC - 1, WCZ], Y, 2 * AR, HWC + 1 - ya, op="cut", target=nm))
        v -= T * seg
    # fender screw clearance holes through the side walls (screws from inside)
    for s, sg in (("L", 1), ("R", -1)):
        c += fender_screw_holes(f"{nm}FScr{s}", sg, nm, P["SCREW_CLEAR"], -T - 1, T + 2)
        v -= 3 * math.pi * (P["SCREW_CLEAR"] / 2) ** 2 * T
    # end-wall notches over the rails
    c.append(box(f"{nm}NotchF", XF - T - 1, XF + 1, -NY, NY, HZ0 - 1, NZ, op="cut", target=nm))
    c.append(box(f"{nm}NotchR", XR - 1, XR + T + 1, -NY, NY, HZ0 - 1, NZ, op="cut", target=nm))
    v -= 2 * T * 2 * NY * (NZ - HZ0)
    # grille: surround proud of the front face, vertical slots through the wall inside it
    c.append(box(f"{nm}GrilleFrame", XF - 1, XF + GP, -GW / 2, GW / 2, GZ0, GZ1, target=nm))
    c.append(box(f"{nm}GrilleOpen", XF, XF + GP + 1, -GHI, GHI, GZ0 + GF, GZ1 - GF, op="cut", target=nm))
    v += GP * (GW * (GZ1 - GZ0) - 2 * GHI * (GZ1 - GZ0 - 2 * GF))
    y0 = -(N_SLOTS * GPI - (GPI - GS)) / 2
    for i in range(N_SLOTS):
        ya_ = y0 + i * GPI
        c.append(box(f"{nm}Slot{i}", XF - T - 1, XF + 0.5, ya_, ya_ + GS, GZ0 + GF + 1, GZ1 - GF - 1, op="cut", target=nm))
        v -= T * GS * (GZ1 - GZ0 - 2 * GF - 2)
    # headlight pods: twin lamp windows into a light cavity; the bead's light comes through a hole from inside
    n, dd, wall = 0, 0.25, 0
    xs = [PX0 + (i + 0.5) * dd for i in range(int((XF - PX0) / dd))]
    ys = [PY0 + (j + 0.5) * dd for j in range(int((PY1 - PY0) / dd))]
    for x in xs:
        for y in ys:
            if in_plan(x, y, 0.0) and not in_plan(x, y, T):
                wall += 1
    pod_add = ((PX1 - PX0) * (PY1 - PY0) - wall * dd * dd) * (PZ1 - PZ0)
    for s, sg in (("L", 1), ("R", -1)):
        ya_, yb = sorted((sg * PY0, sg * PY1))
        c.append(box(f"{nm}Pod{s}", PX0, PX1, ya_, yb, PZ0, PZ1, target=nm))
        v += pod_add
        cx0, cx1, cy0, cy1, cz0, cz1 = CAV
        ca, cb = sorted((sg * cy0, sg * cy1))
        c.append(box(f"{nm}Cavity{s}", cx0, cx1, ca, cb, cz0, cz1, op="cut", target=nm))
        v -= (cx1 - cx0) * (cy1 - cy0) * (cz1 - cz0)
        for i, ly in enumerate(LAMPS):
            y = sg * ly
            c.append(box(f"{nm}Lamp{s}{i}", cx1 - 0.5, PX1 + 1, y - LW / 2, y + LW / 2, LZ - LH / 2, LZ + LH / 2,
                         op="cut", target=nm))
            v -= HLW * LW * LH
        y = sg * BEAD_Y
        c.append(box(f"{nm}BeadHole{s}", PX0 - 0.5, XF + 0.5, y - BEAD / 2, y + BEAD / 2, LZ - BEAD / 2,
                     LZ + BEAD / 2, op="cut", target=nm))
        v -= (XF - PX0) * BEAD * BEAD
    # magnet bars with a rib up to the hood top
    rib = [(XR + 1, BZ1 - 0.5), (XR + 1, top_in(XR + 1) + 1), (XF - 12, top_in(XF - 12) + 1), (XF - 12, BZ1 - 0.5)]
    for s, sg in (("L", 1), ("R", -1)):
        y = sg * MY
        c.append(box(f"{nm}Bar{s}", XR, XF - 1, y - BAR_W / 2, y + BAR_W / 2, BZ0, BZ1, target=nm))
        v += BAR_W * BAR_H * (XF - XR - 2 * T) + BAR_W * (NZ - BZ0) * (T + 1)
        c += prism_xz(f"{nm}Rib{s}", rib, y - 1, y + 1, "join", nm)
        v += 2 * ((top_in(XR + T) + top_in(XF - 12)) / 2 - BZ1) * (XF - 12 - XR - T)
        for x, k_ in PADS:
            c.append(cyl(f"{nm}Mag{k_}{s}", [x, y, BZ0 - 1], Z, P["MAGNET_D"], MAG_DEP + 1, op="cut", target=nm))
            v -= math.pi * MAG_R ** 2 * MAG_DEP
    return nm, c, v


# ---------------- fenders ----------------
def zlo(x):
    """Fender bottom at x: z 70 ahead of the axle, 45 behind it, and never inside the wheel arch."""
    z = FZ0 if x >= 0 else FZR
    if abs(x) < AR:
        z = max(z, WCZ + math.sqrt(AR * AR - x * x))
    return z


def fender_volume():
    n, v = 6000, 0.0
    dx = (FX_END - XR) / n
    for i in range(n):
        x = XR + (i + 0.5) * dx
        v += max(0.0, z_ell(x) - zlo(x)) * (FY1 - side(x)) * dx
    L = 0.0
    prev = (XR, z_ell(XR))
    for i in range(1, n + 1):
        x = XR + (FX_END - XR) * i / n
        L += math.dist(prev, (x, z_ell(x)))
        prev = (x, z_ell(x))
    L += z_ell(XR) - FZR                            # rear outer edge
    return v - L * FR * FR * (1 - math.pi / 4)


def fender(side_):
    sg = 1 if side_ == "L" else -1
    nm = f"Fender{side_}"
    y0 = HWF - 10
    ym = sg * (y0 + FY1) / 2
    sk = f"{nm}Sk"
    c = [{"command": "sketch.create", "params": {"plane": "XZ", "offset": E(ym), "name": sk}},
         {"command": "sketch.ellipse", "params": {"center": [0, -WCZ], "major": [0, -(WCZ + FB)], "minor_radius": FA_}},
         {"command": "sketch.finish", "params": {}},
         {"command": "solid.extrude", "params": {"sketch": sk, "distance": E(FY1 - y0), "direction": "symmetric",
                                                 "operation": "new", "body_name": nm, "name": f"{nm}Ell"}}]
    ya, yb = sorted((sg * (y0 - 1), sg * (FY1 + 1)))
    c.append(box(f"{nm}BottomF", 0, FA_ + 1, ya, yb, WCZ - FB - 1, FZ0, op="cut", target=nm))
    c.append(box(f"{nm}BottomR", -FA_ - 1, 0, ya, yb, WCZ - FB - 1, FZR, op="cut", target=nm))
    c.append(box(f"{nm}RearTrim", -FA_ - 1, XR, ya, yb, WCZ - FB - 1, WCZ + FB + 1, op="cut", target=nm))
    c.append(cyl(f"{nm}Arch", [0, -FY1 - 1, WCZ], Y, 2 * AR, 2 * FY1 + 2, op="cut", target=nm))
    c += taper_tool(f"{nm}Inner", sg, nm, inner=True)  # inner face on the tapered hood side
    c.append({"command": "solid.fillet", "params": {"edges": [[0.0, sg * FY1, WCZ + FB],
                                                              [XR, sg * FY1, (FZR + z_ell(XR)) / 2]],
                                                    "radius": E(FR), "body": nm, "name": f"{nm}Round"}})
    c += fender_screw_holes(f"{nm}Pilot", sg, nm, P["SCREW_PILOT"], -1.0, FS_DEPTH + 1)
    return nm, c, fender_volume()


# ---------------- pads ----------------
def pad(name, x0, sg):
    y0, y1 = sorted((sg * PAD_Y0, sg * PAD_Y1))
    c = [box(f"{name}Plate", x0 - PAD_L / 2, x0 + PAD_L / 2, y0, y1, ZP0, ZP1, op="new", body=name),
         cyl(f"{name}Screw", [x0, sg * SCREW_Y, ZP0 - 1], Z, P["SCREW_CLEAR"], ZP1 - ZP0 + 2, op="cut", target=name),
         cyl(f"{name}Mag", [x0, sg * MY, ZP1 - MAG_DEP], Z, P["MAGNET_D"], MAG_DEP + 1, op="cut", target=name)]
    v = PAD_L * (PAD_Y1 - PAD_Y0) * (ZP1 - ZP0) - math.pi * (P["SCREW_CLEAR"] / 2) ** 2 * (ZP1 - ZP0) \
        - math.pi * MAG_R ** 2 * MAG_DEP
    return c, v


def pads():
    c, v, names = [], 0.0, []
    for x0, k in PADS:
        for s, sg in (("L", 1), ("R", -1)):
            n = f"HoodPad{k}{s}"
            pc, pv = pad(n, x0, sg)
            c += pc
            v += pv
            names.append((n, x0, sg))
    return c, v, names


def parts():
    nm, c, vh = hood()
    vf = 0.0
    for s in ("L", "R"):
        _, fc, fv = fender(s)
        c += fc
        vf += fv
    return c, vh, vf


def checks():
    ro = P["TIRE_OD"] / 2
    # arch clears the tire swept round the kingpin at any steer angle, down to the fender's rear bottom
    dy = max(abs(FA.YW + P["TIRE_W"] / 2 - FA.KY), abs(FA.YW - P["TIRE_W"] / 2 - FA.KY))
    for z in [FZR + 0.5 * i for i in range(int((WCZ + ro - FZR) / 0.5) + 1)]:
        hx = math.sqrt(max(ro ** 2 - (z - WCZ) ** 2, 0.0))
        assert math.hypot(hx, dy) + 2.0 < math.sqrt(AR ** 2 - (z - WCZ) ** 2), f"tire hits the arch at z {z}"
    # the arch runs through the hood side walls too; under the hood the tyre top (75) clears the pads and bars
    assert WCZ + ro + 3 < ZP0
    assert WCZ + AR + 1 < WCZ + FB - FR and FX_END <= XF + 0.01 and FA_ > -XR
    # fender crown under the hood top; front end over the arch; rear tail behind the arch
    assert WCZ + FB < HHF - R and ARCH_X < FX_END - 10 and -ARCH_XR > XR + 10
    # fender screws: inside the fender (above its bottom, under the crown, clear of the arch) with the head
    # (4.7) on the hood wall above its bottom edge and clear of the arch cut and the rear wall
    for x, z in FENDER_SCREWS:
        assert zlo(x) + 3 < z < z_ell(x) - 3 and math.hypot(x, z - WCZ) > AR + 3.5
        assert z - 2.35 > HZ0 + 0.3 and x - 2.35 > XR + T + 0.3 and FY1 - side(x) > FS_DEPTH + 2
    # grille on the flat front face
    assert GW / 2 < HWF - R - 0.5 and GZ1 < HHF - R and GZ0 > NZ + 1
    # pods: lamps inside the cavity, beside the grille, above the fender nose, over the hood corner
    for ly in LAMPS:
        assert CAV[2] <= ly - LW / 2 and ly + LW / 2 <= CAV[3] and CAV[4] <= LZ - LH / 2 and LZ + LH / 2 <= CAV[5]
    assert PY0 > GW / 2 + 1 and PY1 < FY1 - FR and PY0 > NY and PZ1 < GZ1 and z_ell(PX0) < PZ0 - 1
    assert XF - P["HL_POD_BACK"] < XF - R and BEAD_Y + BEAD / 2 < side(PX0) - T - 0.5
    assert BEAD_Y - BEAD / 2 >= CAV[2] and BEAD_Y + BEAD / 2 <= CAV[3] and BEAD < CAV[5] - CAV[4]
    # magnets on the pads, clear of the screw heads, under the hood bars; pads under the end-wall notch
    assert MY - MAG_R > SCREW_Y + 2.5 and MY + MAG_R < PAD_Y1 - 0.5 and MY + BAR_W / 2 < HWF - T
    for x, _ in PADS:
        assert XR + T < x - PAD_L / 2 and x + PAD_L / 2 <= XF and x + MAG_R < XF - T
    assert PAD_Y1 < NY and NZ > ZP1 + 1 and NY < HWF - T - 1
    assert PAD_Y0 > P["SERVO_TAB_L"] / 2
    # print bed (hood standing; fenders and pads below it)
    assert XF + PD - XR <= P["PRINT_BED"] and 2 * HWC + 20 <= P["PRINT_BED"]
    assert 10 + (HH - HZ0) + 10 + 2 * (WCZ + FB - FZR) + 8 + 10 <= P["PRINT_BED"]


def fender_bed(sg, ty):
    """Fender lying on its tapered glue face: turn the face square to X, then lay it down."""
    ph = math.atan(TK)
    c, s = math.cos(ph), math.sin(ph)
    corners = [(XR, sg * HWC), (XR, sg * FY1), (FX_END, sg * HWF), (FX_END, sg * FY1)]
    if sg > 0:     # x' = -(c x - s y) + tx, y' = z + ty, z' = (s x + c y) - (s XR + c HWC)
        xs = [-(c * x - s * y) for x, y in corners]
        return [-c, s, 0, 10 - min(xs), 0, 0, 1, ty, s, c, 0, -(s * XR + c * HWC)]
    # right: x' = (c x + s y) + tx, z' = (s x - c y) - (s XR + c HWC)
    xs = [c * x + s * y for x, y in corners]
    return [c, s, 0, 10 - min(xs), 0, 0, 1, ty, s, -c, 0, -(s * XR + c * HWC)]


def plate():
    checks()
    c, vh, vf = parts()
    mv = lambda b, m: {"command": "solid.move", "params": {"bodies": [b], "matrix": m, "name": f"{b}ToBed"}}
    # hood on its rear face: (x, y, z) -> (y + 10 + HWC, z - HZ0 + 10, x - XR)
    c.append(mv("Hood", [0, 1, 0, 10 + HWC, 0, 0, 1, 10 - HZ0, 1, 0, 0, -XR]))
    fy = 10 + (HH - HZ0) + 10                       # fenders in rows below the hood
    fh = WCZ + FB - FZR
    c.append(mv("FenderL", fender_bed(1, fy - FZR)))
    c.append(mv("FenderR", fender_bed(-1, fy + fh + 8 - FZR)))
    pc, pv, names = pads()
    c += pc
    for i, (n, x0, sg) in enumerate(names):
        tx = 10 + (XF - XR) + 25 + PAD_L / 2
        ty = fy + 18 * i
        m = [1, 0, 0, tx - x0, 0, 1, 0, ty - PAD_Y0, 0, 0, 1, -ZP0] if sg > 0 else \
            [-1, 0, 0, tx + x0, 0, -1, 0, ty - PAD_Y0, 0, 0, 1, -ZP0]
        c.append(mv(n, m))
    return c, vh, vf, pv


def assembly(theta):
    return FA.assembly(theta) + GB.body()[1] + parts()[0] + pads()[0]


def main():
    c, vh, vf, pv = plate()
    scparams.write("hood", scparams.steps(NAMES) + c)
    lock = P["STEER_LOCK_DEG"]
    for name, th in (("hood_assembly", 0.0), ("hood_lock_left", lock), ("hood_lock_right", -lock)):
        scparams.write(name, scparams.steps(NAMES) + assembly(th))
    print(f"hood {CENTER}, half width {HWC} -> {HWF:.2f}, {N_SLOTS} grille slots; fender ellipse {FA_} x {FB}, "
          f"front end x {FX_END:.2f}, rear trim x {XR}, bottom {FZ0} / {FZR}")
    print(f"expect hood plate: 7 bodies; Hood ~{vh:.0f}, fenders ~{vf / 2:.0f} each (estimates, tol 0.02), "
          f"pads {pv / 4:.3f} each")


if __name__ == "__main__":
    main()
