"""Body: classic hood as wide as the cab, with a vertical-bar grille and twin-lamp headlight pods, separate
elliptical fenders, on 4 magnet pads
-> cad/solidcraft/hood.json (print plate: hood standing on its rear face, both fenders on their inner faces, 4 pads)
   hood_assembly.json, hood_lock_left.json, hood_lock_right.json (vehicle-frame fit checks: front frame, front axle
   and steering straight / at full left / right lock, cab shell, hood, fenders, pads)
(run: python -I scripts/gen_hood.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

Hood: a 150-wide (as wide as the cab) hollow 2 mm box from the cab front (0.5 gap) to the grille at x 60, top
157 at the cowl (just under the windshield) and 154 at the front, its top edges and corners rounded r 12. The
side walls run down to z 70 with the wheel arches cut through them (the tyres sit partly under the hood); the
end walls are notched over the rails and hood pads (the bumper hides the front notch). Grille: a surround
standing 2 proud of the front face with vertical slots cut through the wall inside it (generic, no brand shape).

Headlights: a pod on the hood front each side of the grille with twin rectangular lamp windows and a light
cavity; one WS2812 bead glued inside the hood behind a hole in the front wall lights both lamps.

Fenders: like real bolt-on fenders, separate parts glued to the hood sides. Side profile: an ellipse about the
front axle (70 long, 62.5 high: crown 100, sweeping down to the grille and the step box), cut at z 70, with the
r 46 wheel arch; the crown rolls over to the outer side with an r 8 round. Solid (print with sparse infill),
so they print on their flat inner face with no supports.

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
    "HOOD_W", "HOOD_H", "HOOD_X1", "HOOD_H_FRONT", "HOOD_Z0", "HOOD_NOTCH_Z", "HOOD_NOTCH_Y", "HOOD_BAR_Z0",
    "HOOD_EDGE_R", "FENDER_Y1", "FENDER_A", "FENDER_B", "FENDER_Z0", "FENDER_ARCH_R", "FENDER_EDGE_R", "GRILLE_W",
    "GRILLE_Z0", "GRILLE_Z1", "GRILLE_FRAME", "GRILLE_PROUD", "GRILLE_SLOT", "GRILLE_PITCH", "HL_POD_D",
    "HL_POD_Y0", "HL_POD_Y1", "HL_POD_Z0", "HL_POD_Z1", "HL_LAMP_W", "HL_LAMP_H", "HL_LAMP_Y0", "HL_LAMP_Y1",
    "HL_WALL", "LED_POCKET", "HOOD_MAG_Y", "HOOD_PAD_L", "HOOD_PAD_Y1", "STEER_LOCK_DEG"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z
prism_xz, offset, area, kf, turn = GB.prism_xz, GB.offset, GB.area, GB.kf, GB.turn

T = P["BODY_WALL"]
R = P["HOOD_EDGE_R"]
XR = GB.X_CF + 0.5                                  # hood rear face, 0.5 ahead of the cab front
XF = P["HOOD_X1"]
HWC = P["HOOD_W"] / 2
HH, HHF = P["HOOD_H"], P["HOOD_H_FRONT"]
HZ0 = P["HOOD_Z0"]
NZ, NY = P["HOOD_NOTCH_Z"], P["HOOD_NOTCH_Y"]
CENTER = [(XR, HZ0), (XR, HH), (XF, HHF), (XF, HZ0)]          # clockwise in (x, z)
BZ0, BAR_W, BAR_H = P["HOOD_BAR_Z0"], 7.0, 6.0
BZ1 = BZ0 + BAR_H
# fenders
FY0, FY1 = HWC, P["FENDER_Y1"]
FA_, FB = P["FENDER_A"], P["FENDER_B"]
WCZ = FA.WCZ
FZ0 = P["FENDER_Z0"]
AR = P["FENDER_ARCH_R"]
FR = P["FENDER_EDGE_R"]
FX_END = FA_ * math.sqrt(1 - ((FZ0 - WCZ) / FB) ** 2)  # ellipse meets the fender bottom at x +-FX_END
ARCH_X = math.sqrt(AR ** 2 - (FZ0 - WCZ) ** 2)
# headlight pods on the hood front (x: back face inside the front wall, past the corner round)
PD = P["HL_POD_D"]
PY0, PY1, PZ0, PZ1 = (P[k] for k in ("HL_POD_Y0", "HL_POD_Y1", "HL_POD_Z0", "HL_POD_Z1"))
PX0, PX1 = XF - T - 3, XF + PD                     # back face reaches past the corner round's set-back
HLW = P["HL_WALL"]
LAMPS = (P["HL_LAMP_Y0"], P["HL_LAMP_Y1"])
LW, LH = P["HL_LAMP_W"], P["HL_LAMP_H"]
LZ = (PZ0 + PZ1) / 2
CAV = (XF, PX1 - HLW, PY0 + HLW, PY1 - HLW, PZ0 + HLW, PZ1 - HLW)
BEAD = P["LED_POCKET"]                              # square hole through the front wall for the bead's light
BEAD_Y = (PY0 + PY1) / 2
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


def pod_fill():
    """Pod volume behind the hood front face: into the void behind the wall, plus the corner round's set-back."""
    n, a = 400, 0.0
    dy = (PY1 - PY0) / n
    for i in range(n):
        y = PY0 + (i + 0.5) * dy
        d = y - (HWC - R)
        back = 0.0 if d <= 0 else R - math.sqrt(max(R * R - d * d, 0.0))
        a += (XF - PX0 - T + back) * dy
    return a * (PZ1 - PZ0)


def top_in(x):
    """Inner hood top surface height at x."""
    return HH - T + (HHF - HH) * (x - XR) / (XF - XR)


def z_ell(x):
    return WCZ + FB * math.sqrt(max(0.0, 1 - (x / FA_) ** 2))


# ---------------- hood ----------------
def hood():
    nm = "Hood"
    c = prism_xz(f"{nm}Outer", CENTER, -HWC, HWC, "new", nm)
    edges = []
    for sg in (1, -1):
        edges += [[(XR + XF) / 2, sg * HWC, (HH + HHF) / 2], [XF, sg * HWC, (HZ0 + HHF) / 2]]
    edges.append([XF, 0.0, HHF])
    c.append({"command": "solid.fillet", "params": {"edges": edges, "radius": E(R), "body": nm, "name": f"{nm}Round"}})
    c.append({"command": "solid.shell", "params": {"faces": [[0.0, 0.0, HZ0]], "thickness": E(T), "direction": "inside",
                                                    "body": nm, "name": f"{nm}Shell"}})
    k, ki = R * R * (1 - math.pi / 4), (R - T) ** 2 * (1 - math.pi / 4)
    sides = math.dist(CENTER[1], CENTER[2]) + (HHF - HZ0)
    phi = turn(CENTER[1], CENTER[2], CENTER[3])
    inner = offset(CENTER, [T, T, T, 0.0])
    v = area(CENTER) * 2 * HWC - 2 * sides * k - (2 * HWC - 2 * R) * R * R * kf(phi)
    v -= area(inner) * (2 * HWC - 2 * T) - 2 * sides * ki - (2 * HWC - 2 * R) * (R - T) ** 2 * kf(phi)
    # wheel arches through the side walls (the tyres sit partly under the hood)
    seg = AR ** 2 * math.acos((HZ0 - WCZ) / AR) - (HZ0 - WCZ) * math.sqrt(AR ** 2 - (HZ0 - WCZ) ** 2)
    for s, sg in (("L", 1), ("R", -1)):
        c.append(cyl(f"{nm}Arch{s}", [0, sg * (HWC - T - 1) if sg > 0 else -HWC - 1, WCZ], Y, 2 * AR, T + 2, op="cut",
                     target=nm))
        v -= T * seg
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
        ya = y0 + i * GPI
        c.append(box(f"{nm}Slot{i}", XF - T - 1, XF + 0.5, ya, ya + GS, GZ0 + GF + 1, GZ1 - GF - 1, op="cut", target=nm))
        v -= T * GS * (GZ1 - GZ0 - 2 * GF - 2)
    # headlight pods: twin lamp windows into a light cavity; the bead's light comes through the front wall
    for s, sg in (("L", 1), ("R", -1)):
        ya, yb = sorted((sg * PY0, sg * PY1))
        c.append(box(f"{nm}Pod{s}", PX0, PX1, ya, yb, PZ0, PZ1, target=nm))
        v += PD * (PY1 - PY0) * (PZ1 - PZ0) + pod_fill()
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
def fender_area():
    """Side-profile area: inside the ellipse, above FENDER_Z0 and outside the wheel arch (numeric)."""
    n, a = 4000, 0.0
    dx = 2 * FX_END / n
    for i in range(n):
        x = -FX_END + (i + 0.5) * dx
        zlo = max(FZ0, WCZ + math.sqrt(AR * AR - x * x)) if abs(x) < AR else FZ0
        a += max(0.0, z_ell(x) - zlo) * dx
    return a


def ellipse_len(x0, x1, n=4000):
    L, prev = 0.0, (x0, z_ell(x0))
    for i in range(1, n + 1):
        x = x0 + (x1 - x0) * i / n
        q = (x, z_ell(x))
        L += math.dist(prev, q)
        prev = q
    return L


def fender(side):
    sg = 1 if side == "L" else -1
    nm = f"Fender{side}"
    ym = sg * (FY0 + FY1) / 2
    sk = f"{nm}Sk"
    c = [{"command": "sketch.create", "params": {"plane": "XZ", "offset": E(ym), "name": sk}},
         {"command": "sketch.ellipse", "params": {"center": [0, -WCZ], "major": [0, -(WCZ + FB)], "minor_radius": FA_}},
         {"command": "sketch.finish", "params": {}},
         {"command": "solid.extrude", "params": {"sketch": sk, "distance": E(FY1 - FY0), "direction": "symmetric",
                                                 "operation": "new", "body_name": nm, "name": f"{nm}Ell"}}]
    c.append(box(f"{nm}Bottom", -FA_ - 1, FA_ + 1, sg * FY0 - 1, sg * FY1 + 1, WCZ - FB - 1, FZ0, op="cut", target=nm)
             if sg > 0 else
             box(f"{nm}Bottom", -FA_ - 1, FA_ + 1, -FY1 - 1, -FY0 + 1, WCZ - FB - 1, FZ0, op="cut", target=nm))
    c.append(cyl(f"{nm}Arch", [0, -FY1 - 1, WCZ], Y, 2 * AR, 2 * FY1 + 2, op="cut", target=nm))
    c.append({"command": "solid.fillet", "params": {"edges": [[0.0, sg * FY1, WCZ + FB]], "radius": E(FR), "body": nm,
                                                    "name": f"{nm}Round"}})
    v = fender_area() * (FY1 - FY0) - ellipse_len(-FX_END, FX_END) * FR * FR * (1 - math.pi / 4)
    return nm, c, v


# ---------------- pads ----------------    return nm, c, v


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
    th = math.radians(P["STEER_LOCK_DEG"])
    # arch clears the tire swept round the kingpin at any steer angle
    dy = max(abs(FA.YW + P["TIRE_W"] / 2 - FA.KY), abs(FA.YW - P["TIRE_W"] / 2 - FA.KY))
    for z in [FZ0 + 0.5 * i for i in range(int((WCZ + ro - FZ0) / 0.5) + 1)]:
        hx = math.sqrt(max(ro ** 2 - (z - WCZ) ** 2, 0.0))
        assert math.hypot(hx, dy) + 2.0 < math.sqrt(AR ** 2 - (z - WCZ) ** 2), f"tire hits the arch at z {z}"
        # the arch runs through the hood side walls too, so the tyre under the hood only has to clear the bars and
        # pads (z >= HOOD_BAR_Z0 - 2.5 = pad tops at 84.5 - 2.5): the tyre top is 75
    assert WCZ + ro + 3 < ZP0
    assert WCZ + AR + 1 < WCZ + FB - FR and FX_END <= XF + 0.01 and -FX_END > XR
    # fender crown under the hood top; front end over the arch meets the skirt
    assert WCZ + FB < HHF - R and ARCH_X < FX_END - 10
    # grille on the flat front face
    assert GW / 2 < HWC - R - 0.5 and GZ1 < HHF - R and GZ0 > NZ + 1
    # pods: lamps inside the cavity outline, beside the grille, inside the hood width, over the notch
    for ly in LAMPS:
        assert CAV[2] <= ly - LW / 2 and ly + LW / 2 <= CAV[3] and CAV[4] <= LZ - LH / 2 and LZ + LH / 2 <= CAV[5]
    assert PY0 > GW / 2 + 1 and PY1 < HWC - 1 and PY0 > NY and PZ1 < GZ1
    assert BEAD_Y - BEAD / 2 >= CAV[2] and BEAD_Y + BEAD / 2 <= CAV[3] and BEAD < CAV[5] - CAV[4]
    # magnets on the pads, clear of the screw heads, under the hood bars; pads under the end-wall notch
    assert MY - MAG_R > SCREW_Y + 2.5 and MY + MAG_R < PAD_Y1 - 0.5 and MY + BAR_W / 2 < HWC - T
    for x, _ in PADS:
        assert XR + T < x - PAD_L / 2 and x + PAD_L / 2 <= XF and x + MAG_R < XF - T
    assert PAD_Y1 < NY and NZ > ZP1 + 1 and NY < HWC - T - 1
    assert PAD_Y0 > P["SERVO_TAB_L"] / 2
    # print bed
    assert XF + PD - XR <= P["PRINT_BED"] and 2 * HWC + 20 <= P["PRINT_BED"]
    assert 10 + HH - HZ0 + 12 + 2 * (WCZ + FB - FZ0) + 8 + 10 <= P["PRINT_BED"] and 2 * FX_END + 22 + 72 <= P["PRINT_BED"]


def plate():
    checks()
    c, vh, vf = parts()
    mv = lambda b, m: {"command": "solid.move", "params": {"bodies": [b], "matrix": m, "name": f"{b}ToBed"}}
    # hood on its rear face: (x, y, z) -> (y + 10 + HWC, z - HZ0 + 10, x - XR)
    c.append(mv("Hood", [0, 1, 0, 10 + HWC, 0, 0, 1, 10 - HZ0, 1, 0, 0, -XR]))
    # fenders on their inner faces, beside the hood
    fy = 10 + HH - HZ0 + 12                         # fenders in rows below the hood
    c.append(mv("FenderL", [-1, 0, 0, 10 + FX_END, 0, 0, 1, fy - FZ0, 0, 1, 0, -FY0]))
    c.append(mv("FenderR", [1, 0, 0, 10 + FX_END, 0, 0, 1, fy + WCZ + FB - FZ0 + 8 - FZ0, 0, -1, 0, -FY0]))
    pc, pv, names = pads()
    c += pc
    for i, (n, x0, sg) in enumerate(names):
        tx = 2 * FX_END + 22 + 18 * i + PAD_L / 2
        m = [1, 0, 0, tx - x0, 0, 1, 0, fy - PAD_Y0, 0, 0, 1, -ZP0] if sg > 0 else \
            [-1, 0, 0, tx + x0, 0, -1, 0, fy - PAD_Y0, 0, 0, 1, -ZP0]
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
    print(f"hood {CENTER}, {N_SLOTS} grille slots; fender ellipse {FA_} x {FB}, ends x +-{FX_END:.2f}, arch meets z {FZ0} "
          f"at +-{ARCH_X:.2f}")
    print(f"expect hood plate: 7 bodies; Hood ~{vh:.0f}, fenders ~{vf / 2:.0f} each (estimates, tol 0.02), "
          f"pads {pv / 4:.3f} each")


if __name__ == "__main__":
    main()
