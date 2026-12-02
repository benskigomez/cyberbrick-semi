"""Body: hood with fenders, grille and headlights, on 4 magnet pads
-> cad/solidcraft/hood.json (print plate: the hood standing on its rear face + 4 hood pads)
   hood_assembly.json, hood_lock_left.json, hood_lock_right.json (vehicle-frame fit checks: front frame, front axle and
   steering straight / at full left / right lock, cab shell, hood, pads)
(run: python -I scripts/gen_hood.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

A long square-nose hood in one hollow 2 mm piece: the 142-wide centre hood (top 156 at the cowl, 146 at
the front, 45 deg nose chamfer) and the fenders out to the cab width, their tops sweeping down from 124 to
98, skirts down to z 70 ahead of and behind the wheel arch. The arch (r 46 about the axle) is closed by a
2 mm wheel-well liner. Generic grille: 10 horizontal slots in the front face. Headlights: a bezel recess on
each fender front with a 5 mm window; the WS2812 bead is glued behind it from below.

It lifts off like the cab: 2 bars along the inside at y +-33 (with a stiffening rib up to the hood top) carry
4 magnets, which land on 4 identical pads screwed to the rail tops: the front pair into new pilots in the
front crossmember's flange tops, the rear pair into the steering servo crossmember's. Prints standing on its
flat rear face (the cowl side, hidden against the cab): every wall is then vertical or a top surface, the
front of the arch overhangs 47 deg at most, the grille is the last layers.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_body_cab as GB

P = FA.P
H = FA.H
E = H.E
NAMES = list(dict.fromkeys(GB.NAMES + [
    "HOOD_W", "HOOD_H", "HOOD_X1", "HOOD_H_FRONT", "HOOD_NOSE", "HOOD_Z0", "FENDER_Z0", "FENDER_H_REAR", "FENDER_X_MID",
    "FENDER_H_MID", "FENDER_H_FRONT", "FENDER_ARCH_R", "HOOD_EDGE_R", "GRILLE_W", "GRILLE_Z0", "GRILLE_SLOTS",
    "GRILLE_PITCH", "GRILLE_D", "HEADLIGHT_W", "HEADLIGHT_H", "HEADLIGHT_Y", "HEADLIGHT_Z", "HEADLIGHT_WIN",
    "HOOD_MAG_Y", "HOOD_PAD_L", "HOOD_PAD_Y1", "STEER_LOCK_DEG"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z
prism_xz, offset, area = GB.prism_xz, GB.offset, GB.area

T = P["BODY_WALL"]
R = P["HOOD_EDGE_R"]
XR = GB.X_CF + 0.5                                  # hood rear face, 0.5 ahead of the cab front
XF = P["HOOD_X1"]
HWC = P["HOOD_W"] / 2                               # centre hood half width
HW = GB.HW                                          # fenders out to the cab width
ZC0 = P["HOOD_Z0"]
ZF0 = P["FENDER_Z0"]
XN = XF - P["HOOD_NOSE"]
CENTER = [(XR, ZC0), (XR, P["HOOD_H"]), (XN, P["HOOD_H_FRONT"]), (XF, P["HOOD_H_FRONT"] - P["HOOD_NOSE"]), (XF, ZC0)]
FENDER = [(XR, ZF0), (XR, P["FENDER_H_REAR"]), (P["FENDER_X_MID"], P["FENDER_H_MID"]), (XF, P["FENDER_H_FRONT"]), (XF, ZF0)]
AR = P["FENDER_ARCH_R"]
WCZ = FA.WCZ
ARCH_X = math.sqrt(AR ** 2 - (ZF0 - WCZ) ** 2)      # arch meets the skirt bottom at x +-ARCH_X
MY = P["HOOD_MAG_Y"]
import gen_frame as F                               # (after FA: gen_frame imports it)
PADS = [(FA.HOOD_PILOTS[0][0], "Rear"), (F.CM_HOOD_PILOTS[0][0], "Front")]
SCREW_Y = FA.HOOD_PILOTS[0][1]
PAD_L, PAD_Y0, PAD_Y1 = P["HOOD_PAD_L"], FA.PLY - FA.WEB_T, P["HOOD_PAD_Y1"]
ZP0, ZP1 = FA.CMZ1 + 1, ZC0                         # pads on the rail tops (82), up to the hood bottom
BAR_W, BAR_H = 7.0, 6.0
GW = P["GRILLE_W"]
SLOT_H = P["GRILLE_PITCH"] - 1.2
MAG_R, MAG_DEP = GB.MAG_R, GB.MAG_DEP


def outer():
    nm = "Hood"
    c = prism_xz(f"{nm}Centre", CENTER, -HWC, HWC, "new", nm)
    for s, sg in (("L", 1), ("R", -1)):
        a, b = sorted((sg * (HWC - 0.01), sg * HW))
        c += prism_xz(f"{nm}Fender{s}", FENDER, a, b, "join", nm)
    edges = []
    for sg in (1, -1):
        y = sg * HWC
        edges += [[(CENTER[1][0] + CENTER[2][0]) / 2, y, (CENTER[1][1] + CENTER[2][1]) / 2],
                  [(CENTER[2][0] + CENTER[3][0]) / 2, y, (CENTER[2][1] + CENTER[3][1]) / 2],
                  [XF, y, (FENDER[3][1] + CENTER[3][1]) / 2]]
        y = sg * HW
        edges += [[(FENDER[1][0] + FENDER[2][0]) / 2, y, (FENDER[1][1] + FENDER[2][1]) / 2],
                  [(FENDER[2][0] + FENDER[3][0]) / 2, y, (FENDER[2][1] + FENDER[3][1]) / 2],
                  [XF, y, (ZF0 + FENDER[3][1]) / 2]]
        ym = sg * (HWC + HW) / 2
        edges += [[FENDER[2][0], ym, FENDER[2][1]], [XF, ym, FENDER[3][1]]]
    edges += [[CENTER[2][0], 0.0, CENTER[2][1]], [CENTER[3][0], 0.0, CENTER[3][1]]]
    c.append({"command": "solid.fillet", "params": {"edges": edges, "radius": E(R), "body": nm, "fit": "reduce",
                                                    "name": f"{nm}Round"}})
    # wheel arch through both fenders (the centre hood is above it)
    c.append(cyl(f"{nm}Arch", [0, -HW - 1, WCZ], Y, 2 * AR, 2 * HW + 2, op="cut", target=nm))
    faces = [[0.0, 0.0, ZC0]] + [[sx * (ARCH_X + XF) / 2 if sx > 0 else (XR - ARCH_X) / 2, sy * (HWC + HW) / 2, ZF0]
                                 for sx in (1, -1) for sy in (1, -1)]
    c.append({"command": "solid.shell", "params": {"faces": faces, "thickness": E(T), "direction": "inside", "body": nm,
                                                    "name": f"{nm}Shell"}})
    return nm, c


def approx_volume():
    """Shell estimate: prisms minus offset voids, corrected for the open centre/fender joint and the edge rounds
    (corner blends and the liner's curvature left out): checked with a 1.5 % tolerance."""
    vc = area(CENTER) * 2 * HWC - area(offset(CENTER, [T, T, T, T, 0.0])) * (2 * HWC - 2 * T)
    seg = AR ** 2 * math.acos((ZF0 - WCZ) / AR) - (ZF0 - WCZ) * ARCH_X     # arch area above the skirt line
    fo = area(FENDER) - seg
    fi = area(offset(FENDER, [T, T, T, T, 0.0])) - (AR + T) ** 2 * math.acos((ZF0 - WCZ) / (AR + T)) \
        + (ZF0 - WCZ) * math.sqrt((AR + T) ** 2 - (ZF0 - WCZ) ** 2)
    wf = HW - HWC
    vf = fo * wf - fi * (wf - T)
    v = vc + 2 * vf
    # the centre hood has no side wall where a fender joins it (ZC0 up to the fender top, inside the walls) ...
    fin = offset(FENDER, [T, T, T, T, 0.0])
    ov = [(fin[0][0], ZC0)] + [p for p in fin[1:4]] + [(fin[4][0], ZC0)]
    v -= 2 * T * area(ov)
    # ... but the fender has an inner wall at y = HWC below the centre hood bottom (less the arch)
    band = (XF - XR) * (ZC0 - ZF0) - seg
    v += 2 * T * band
    # rounds: (R^2 - (R - T)^2) * (tan(phi/2) - phi/2) per mm of edge
    k = R * R - (R - T) ** 2
    kf = lambda phi: math.tan(phi / 2) - phi / 2
    d = math.dist
    side = d(CENTER[1], CENTER[2]) + d(CENTER[2], CENTER[3]) + (CENTER[3][1] - FENDER[3][1]) \
        + d(FENDER[1], FENDER[2]) + d(FENDER[2], FENDER[3]) + (FENDER[3][1] - ZF0)
    v -= 2 * side * k * kf(math.pi / 2)
    v -= 2 * HWC * k * (kf(GB.turn(CENTER[1], CENTER[2], CENTER[3])) + kf(GB.turn(CENTER[2], CENTER[3], CENTER[4])))
    v -= 2 * wf * k * (kf(GB.turn(FENDER[1], FENDER[2], FENDER[3])) + kf(GB.turn(FENDER[2], FENDER[3], FENDER[4])))
    return v


def details(nm):
    c, v = [], 0.0
    # grille slots
    for k in range(int(P["GRILLE_SLOTS"])):
        z0 = P["GRILLE_Z0"] + k * P["GRILLE_PITCH"]
        c.append(box(f"{nm}Grille{k}", XF - P["GRILLE_D"], XF + 1, -GW / 2, GW / 2, z0, z0 + SLOT_H, op="cut", target=nm))
        v -= P["GRILLE_D"] * GW * SLOT_H
    # headlights: bezel recess 0.8 deep + window through the wall
    hw, hh, hy, hz, w = P["HEADLIGHT_W"], P["HEADLIGHT_H"], P["HEADLIGHT_Y"], P["HEADLIGHT_Z"], P["HEADLIGHT_WIN"]
    for s, sg in (("L", 1), ("R", -1)):
        y = sg * hy
        c.append(box(f"{nm}Lamp{s}", XF - 0.8, XF + 1, y - hw / 2, y + hw / 2, hz - hh / 2, hz + hh / 2, op="cut", target=nm))
        c.append(box(f"{nm}LampWin{s}", XF - T - 1, XF, y - w / 2, y + w / 2, hz - w / 2, hz + w / 2, op="cut", target=nm))
        v -= 0.8 * hw * hh + (T - 0.8) * w * w
    # magnet bars along the inside with a rib up to the hood top
    rib = offset(CENTER, [1.0, 1.0, 1.0, 1.0, BAR_H])
    rib_in = offset(CENTER, [T, T, T, T, BAR_H])
    for s, sg in (("L", 1), ("R", -1)):
        y = sg * MY
        c.append(box(f"{nm}Bar{s}", XR, XF - 1, y - BAR_W / 2, y + BAR_W / 2, ZC0, ZC0 + BAR_H, target=nm))
        v += (XF - XR - 2 * T) * BAR_W * BAR_H
        c += prism_xz(f"{nm}Rib{s}", rib, y - 1, y + 1, "join", nm)
        v += area(rib_in) * 2
        for x, k in PADS:
            c.append(cyl(f"{nm}Mag{k}{s}", [x, y, ZC0 - 1], Z, P["MAGNET_D"], MAG_DEP + 1, op="cut", target=nm))
            v -= math.pi * MAG_R ** 2 * MAG_DEP
    return c, v


def pad(name, x0, sg):
    y0, y1 = sorted((sg * PAD_Y0, sg * PAD_Y1))
    c = [box(f"{name}Plate", x0 - PAD_L / 2, x0 + PAD_L / 2, y0, y1, ZP0, ZP1, op="new", body=name),
         cyl(f"{name}Screw", [x0, sg * SCREW_Y, ZP0 - 1], Z, P["SCREW_CLEAR"], ZP1 - ZP0 + 2, op="cut", target=name),
         cyl(f"{name}Mag", [x0, sg * MY, ZP1 - MAG_DEP], Z, P["MAGNET_D"], MAG_DEP + 1, op="cut", target=name)]
    v = PAD_L * (PAD_Y1 - PAD_Y0) * (ZP1 - ZP0) - math.pi * (P["SCREW_CLEAR"] / 2) ** 2 * (ZP1 - ZP0) - math.pi * MAG_R ** 2 * MAG_DEP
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


def hood():
    nm, c = outer()
    d, dv = details(nm)
    return nm, c + d, approx_volume() + dv


def checks():
    # arch clears the tire swept round the kingpin at any steer angle: tire points within RO of the axle, |y - KY| <= dy
    ro = P["TIRE_OD"] / 2
    dy = max(abs(FA.YW + P["TIRE_W"] / 2 - FA.KY), abs(FA.YW - P["TIRE_W"] / 2 - FA.KY))
    for z in [ZF0 + 0.5 * i for i in range(int((WCZ + ro - ZF0) / 0.5) + 1)]:
        hx = math.sqrt(max(ro ** 2 - (z - WCZ) ** 2, 0.0))
        swept = math.hypot(hx, dy)
        arch = math.sqrt(AR ** 2 - (z - WCZ) ** 2)
        assert swept + 2.0 < arch, f"tire sweeps {swept:.1f} at z {z} vs arch {arch:.1f}"
    assert WCZ + AR + 1 < FENDER[2][1] - R and WCZ + ro + 3 < ZC0
    # arch front overhang when printed on the rear face (<= 48 deg)
    assert math.degrees(math.acos((ZF0 - WCZ) / AR)) >= 42
    # grille and lamps on the flat front face (clear of the rounds)
    zg1 = P["GRILLE_Z0"] + P["GRILLE_SLOTS"] * P["GRILLE_PITCH"]
    assert GW / 2 < HWC - R - 1 and zg1 < CENTER[3][1] - R and P["GRILLE_Z0"] > ZC0 + 2
    assert HWC + 1 < P["HEADLIGHT_Y"] - P["HEADLIGHT_W"] / 2 and P["HEADLIGHT_Y"] + P["HEADLIGHT_W"] / 2 < HW - R - 0.5
    assert P["HEADLIGHT_Z"] + P["HEADLIGHT_H"] / 2 < FENDER[3][1] - R and P["HEADLIGHT_Z"] - P["HEADLIGHT_H"] / 2 > ZF0 + 2
    # magnets on the pads, clear of the screw heads, under the centre hood; pads off the servo
    assert MY - MAG_R > SCREW_Y + 2.5 and MY + MAG_R < PAD_Y1 - 0.5 and MY + BAR_W / 2 < HWC - T
    for x, _ in PADS:
        assert XR + T < x - PAD_L / 2 and x + PAD_L / 2 <= XF and x + MAG_R < XF - T
    assert PAD_Y0 > P["SERVO_TAB_L"] / 2
    # fits the bed standing on the rear face
    assert XF - XR <= P["PRINT_BED"] and 2 * HW <= P["PRINT_BED"] - 20


def plate():
    checks()
    nm, c, v = hood()
    c.append({"command": "solid.move", "params": {"bodies": [nm], "matrix": [0, 1, 0, 10 + HW, 0, 0, 1, 10 - ZF0, 1, 0, 0, -XR],
                                                  "name": "HoodToBed"}})
    pc, pv, names = pads()
    c += pc
    for i, (n, x0, sg) in enumerate(names):
        tx = 10 + 18 * i + PAD_L / 2
        if sg > 0:
            m = [1, 0, 0, tx - x0, 0, 1, 0, 110 - PAD_Y0, 0, 0, 1, -ZP0]
        else:
            m = [-1, 0, 0, tx + x0, 0, -1, 0, 110 - PAD_Y0, 0, 0, 1, -ZP0]
        c.append({"command": "solid.move", "params": {"bodies": [n], "matrix": m, "name": f"{n}ToBed"}})
    return c, v, pv


def assembly(theta):
    return FA.assembly(theta) + GB.body()[1] + hood()[1] + pads()[0]


def main():
    c, v, pv = plate()
    scparams.write("hood", scparams.steps(NAMES) + c)
    lock = P["STEER_LOCK_DEG"]
    for name, th in (("hood_assembly", 0.0), ("hood_lock_left", lock), ("hood_lock_right", -lock)):
        scparams.write(name, scparams.steps(NAMES) + assembly(th))
    print(f"centre {[(round(x, 2), z) for x, z in CENTER]}")
    print(f"fender {[(round(x, 2), z) for x, z in FENDER]}; arch r {AR}, meets the skirt at x +-{ARCH_X:.2f}")
    print(f"pads {PADS}, magnets y +-{MY}")
    print(f"expect hood: 5 bodies, hood ~{v:.0f} (estimate, tol 0.015) + pads {pv:.3f}; "
          f"bbox [10, 10, 0]..[{10 + 2 * HW}, {10 + PAD_Y1 - PAD_Y0 + 100:.2f}, {XF - XR}]")


if __name__ == "__main__":
    main()
