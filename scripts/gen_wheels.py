"""Wheels: disc rims, TPU tires (drive and steer tread), rear wheel hubs
-> cad/solidcraft/wheel_rims.json (PETG, 10 rims), tires_drive.json (TPU, 8), tires_steer.json (TPU, 2),
   wheel_hubs.json (PETG, 4 rear hubs), wheel_assembly.json (one rear axle with hubs, duals and tires)
(run: python -I scripts/gen_wheels.py)

One rim design for all 10 wheels, like a real truck's disc wheels: a disc at one end of the barrel
(mounting face), the barrel and tire seat behind it, a half-gap flange at the disc end. Rear duals are two rims
mounted back to back (the two flanges make DUAL_GAP between the tires); a steer wheel is one rim, dish
outward. WHEEL_LUGS M2.5 BHCS through the disc(s) into the hub flange: their heads are the lug nuts.
The tire is pressed onto the seat (TIRE_STRETCH) and a ridge near the seat's free end locks into a groove
in the tire bore.

Rear hub: on the 5 mm D-shaft outboard of the wheel bearings. Its inner end bears on the outer bearing's
inner race; the wheel sleeve (gen_axle_housing.py, flange inward behind the inner bearing) runs out into the
hub, and the hub's M3 set screw goes through the sleeve onto the shaft flat. That clamps both bearings
between sleeve flange and hub and holds the axle shaft in both directions. The front hubs come with the
steering (Phase 2); the front wheels use the same rim.

Print frames: axis Z. Rim: mounting face on the bed (z 0), barrel up. Tire: flange side z 0. Hub: inner end
on the bed. Vehicle (left wheel end): rim z = 0 at the dual center y = Y_DC; hub z = 0 at the bell face.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_axle_housing as H
import gen_driveline as D

P = H.P
NAMES = list(dict.fromkeys(H.NAMES + ["TIRE_OD", "TIRE_SEAT_D", "DUAL_GAP", "TIRE_STRETCH", "TIRE_SHOULDER_R",
                                      "TREAD_DEPTH", "LUG_DEPTH", "LUG_W", "LUG_L", "LUG_COUNT", "RIM_WALL",
                                      "RIM_FLANGE_D", "RIM_DISC_T", "RIM_RIDGE_H", "HAND_HOLE_D", "WHEEL_PCD",
                                      "WHEEL_LUGS", "HUB_D", "HUB_FLANGE_D", "HUB_FLANGE_T", "HUB_CAP", "M3_PILOT"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z
E = H.E

TW = P["TIRE_W"]
RO = P["TIRE_OD"] / 2
RS = P["TIRE_SEAT_D"] / 2
RT = RS - P["TIRE_STRETCH"] / 2                     # tire bore radius
RI = RS - P["RIM_WALL"]
RF = P["RIM_FLANGE_D"] / 2
FLT = P["DUAL_GAP"] / 2
RIM_W = TW + FLT
DT = P["RIM_DISC_T"]
RB = (P["HUB_D"] + P["FIT_SLIDE"]) / 2              # wheel center bore
RH = P["RIM_RIDGE_H"]
ZR0, ZR1 = RIM_W - 3.5, RIM_W - 1.5                 # ridge on the seat (rim frame)
CH = 2.0                                            # disc-to-barrel chamfer inside
PCD_R = P["WHEEL_PCD"] / 2
NL = int(P["WHEEL_LUGS"])
HH_R = 14.0                                         # hand holes: radius, between lugs
SH = P["TIRE_SHOULDER_R"]

Y_END = H.Y_END                                     # bell face
Y_DC = Y_END + P["WHEEL_HUB_GAP"] + TW + FLT        # dual center (mounting faces of the two rims)
HR = P["HUB_D"] / 2
HFR = P["HUB_FLANGE_D"] / 2
HFT = P["HUB_FLANGE_T"]
HZ_F1 = Y_DC - DT - Y_END                           # hub flange face (against the inner rim's disc), hub frame
HZ_F0 = HZ_F1 - HFT
HZ_C0 = HZ_F0 - (HFR - HR)                          # 45 deg cone under the flange
HZ_CAP = Y_DC + DT + P["HUB_CAP"] - Y_END
NUB_R, NUB_L = P["BRG_RACE_D"] / 2, 0.8             # bears on the outer bearing's inner race only
SLV_BORE = P["BRG_ID"] + 0.05                       # over the wheel sleeve's extension
SLV_END = P["SLEEVE_W_EXT"] + 0.2                   # sleeve end + 0.2
SET_Z = P["HUB_SET_DY"]
DB0, DB1 = SLV_END, SLV_END + 8.0                   # hub D-bore
SHAFT_TIP_Y = Y_END + DB1 - 0.5
SIDE_BORE_Y = 4.4                                   # inside the side gear's D-bore (y 4.24..6.25, gen_diff_carrier)
PIL_Z0 = 13.5

assert NUB_R <= P["BRG_RACE_D"] / 2 and HFR < RI - CH and PCD_R + 2.35 < RI - CH
assert HZ_C0 > SET_Z + 2.5, "set screw runs into the flange cone"


def area_centroid(pts):
    """Polygon in (r, z): area and centroid r (for Pappus: V = 2 pi * A * r_c)."""
    a = cr = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        c = x0 * y1 - x1 * y0
        a += c
        cr += (x0 + x1) * c
    a /= 2
    return abs(a), cr / (6 * a)


def revolve(name, pts, op="new", target=None):
    """Profile (r, z) revolved about world Z (an XZ sketch maps (u, v) to (x, -z))."""
    sk = f"{name}Sk"
    p = {"sketch": sk, "axis": "Z", "operation": op, "name": name}
    if op == "new":
        p["body_name"] = name
    else:
        p["targets"] = [target]
    a, rc = area_centroid(pts)
    return ([{"command": "sketch.create", "params": {"plane": "XZ", "name": sk}},
             {"command": "sketch.line", "params": {"points": [[round(r, 5), round(-z, 5)] for r, z in pts], "closed": True}},
             {"command": "sketch.finish", "params": {}},
             {"command": "solid.revolve", "params": p}], 2 * math.pi * a * rc)


def arc(cx, cz, r, a0, a1, n=8):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


# ---- rim ----
RIM_PTS = [(RB, 0), (RF, 0), (RF, FLT), (RS, FLT), (RS, ZR0), (RS + RH, ZR0 + RH), (RS + RH, ZR1 - RH), (RS, ZR1),
           (RS, RIM_W), (RI, RIM_W), (RI, DT + CH), (RI - CH, DT), (RB, DT)]


def rim(name):
    c, v = revolve(name, RIM_PTS)
    for k in range(NL):
        a = math.radians(360 * k / NL)
        c.append(cyl(f"{name}Lug{k}", [PCD_R * math.cos(a), PCD_R * math.sin(a), -1], Z, P["SCREW_CLEAR"], DT + 2,
                     op="cut", target=name))
        v -= math.pi * (P["SCREW_CLEAR"] / 2) ** 2 * DT
    for k in range(5):
        a = math.radians(180 / NL + 72 * k)
        c.append(cyl(f"{name}Hand{k}", [HH_R * math.cos(a), HH_R * math.sin(a), -1], Z, P["HAND_HOLE_D"], DT + 2,
                     op="cut", target=name))
        v -= math.pi * (P["HAND_HOLE_D"] / 2) ** 2 * DT
    return c, v


# ---- tire ----
def tire_pts(steer):
    g0, g1 = ZR0 - FLT, ZR1 - FLT                   # groove under the rim ridge (tire frame)
    pts = [(RT + 0.5, 0)] + arc(RO - SH, SH, SH, -90, 0)
    if steer:
        for zc in (TW / 4, TW / 2, 3 * TW / 4):
            d = P["TREAD_DEPTH"]
            pts += [(RO, zc - 0.75), (RO - d, zc - 0.75), (RO - d, zc + 0.75), (RO, zc + 0.75)]
    pts += arc(RO - SH, TW - SH, SH, 0, 90)
    pts += [(RT + 0.5, TW), (RT, TW - 0.5), (RT, g1 + 0.1), (RT + RH, g1 - RH + 0.1), (RT + RH, g0 + RH - 0.1),
            (RT, g0 - 0.1), (RT, 0.5)]
    return pts


def lug_cut_volume(pts, z0, z1, n_z=3000, n_y=200):
    """Volume of one lug groove: box x >= RO - LUG_DEPTH, |y| <= LUG_W/2, z0..z1, inside the tire profile."""
    outer = [p for p in pts if p[0] >= RO - SH - 1e-9]          # the tread side of the profile, z ascending

    def r_out(z):
        for (ra, za), (rb, zb) in zip(outer, outer[1:]):
            if za <= z <= zb and zb > za:
                return ra + (rb - ra) * (z - za) / (zb - za)
        return 0.0
    x0, w = RO - P["LUG_DEPTH"], P["LUG_W"] / 2
    v, dz, dy = 0.0, (z1 - z0) / n_z, 2 * w / n_y
    for i in range(n_z):
        r = r_out(z0 + (i + 0.5) * dz)
        s = 0.0
        for j in range(n_y):
            y = -w + (j + 0.5) * dy
            s += max(0.0, math.sqrt(max(r * r - y * y, 0.0)) - x0) * dy
        v += s * dz
    return v


def tire(name, steer, x0=0.0, y0=0.0):
    pts = tire_pts(steer)
    c, v = revolve(name, pts)
    if not steer:
        n = int(P["LUG_COUNT"])
        L, w, d = P["LUG_L"], P["LUG_W"] / 2, P["LUG_DEPTH"]
        for row, (za, zb, ph) in enumerate(((-1.0, L, 0.0), (TW - L, TW + 1.0, 180.0 / n))):
            sk = f"{name}Lug{row}Sk"
            c.append({"command": "sketch.create", "params": {"plane": "XY", "offset": E(za), "name": sk}})
            prof = []
            for k in range(n):
                a = math.radians(ph + 360.0 * k / n)
                ca, sa = math.cos(a), math.sin(a)
                quad = [(RO - d, -w), (RO + 1.5, -w), (RO + 1.5, w), (RO - d, w)]
                c.append({"command": "sketch.line", "params": {
                    "points": [[round(u * ca - t * sa, 5), round(u * sa + t * ca, 5)] for u, t in quad], "closed": True}})
                um = RO - d / 2 + 0.6
                prof.append({"point": [round(um * ca, 5), round(um * sa, 5)]})
            c.append({"command": "sketch.finish", "params": {}})
            c.append({"command": "solid.extrude", "params": {"sketch": sk, "profiles": prof, "distance": E(zb - za),
                                                             "operation": "cut", "targets": [name], "name": f"{name}Lugs{row}"}})
        v -= n * (lug_cut_volume(pts, 0.0, L) + lug_cut_volume(pts, TW - L, TW))
    return c, v


# ---- rear hub ----
HUB_PTS = [(0, 0), (NUB_R, 0), (NUB_R, NUB_L), (HR, NUB_L), (HR, HZ_C0), (HFR, HZ_F0), (HFR, HZ_F1), (HR, HZ_F1),
           (HR, HZ_CAP - 1.5), (HR - 1.5, HZ_CAP), (0, HZ_CAP)]


def hub(name):
    c, v = revolve(name, HUB_PTS)
    c.append(cyl(f"{name}SleeveBore", [0, 0, -1], Z, SLV_BORE, SLV_END + 1, op="cut", target=name))
    v -= math.pi * (SLV_BORE / 2) ** 2 * SLV_END
    bc, bv, f = D.d_bore(name, [0, 0, DB0], DB1 - DB0, P["SHAFT_D"], P["SHAFT_FLAT"], P["SHAFT_BORE"])
    c += bc
    v -= bv
    # set screw on the flat side (+X), through the hub wall into the sleeve-bore
    c.append(cyl(f"{name}Set", [SLV_BORE / 2 - 1.0, 0, SET_Z], X, P["M3_PILOT"], HR - SLV_BORE / 2 + 2, op="cut", target=name))
    v -= H.set_hole_vol(P["M3_PILOT"] / 2, HR, lambda y: math.sqrt((SLV_BORE / 2) ** 2 - y * y))
    for k in range(NL):
        a = math.radians(360 * k / NL)
        c.append(cyl(f"{name}Pilot{k}", [PCD_R * math.cos(a), PCD_R * math.sin(a), PIL_Z0], Z, P["SCREW_PILOT"],
                     HZ_F1 - PIL_Z0 + 1, op="cut", target=name))
        v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * (HZ_F1 - PIL_Z0)
    return c, v


def copy_grid(name, n, pitch, cols):
    """Copies of a finished body on a grid (the original stays at slot 0)."""
    c, names = [], [name]
    for i in range(1, n):
        nm = f"{name}_{i + 1}"
        c.append({"command": "solid.move", "params": {"bodies": [name], "translate": [pitch * (i % cols), pitch * (i // cols), 0],
                                                      "copy": True, "body_names": [nm], "name": f"Copy{nm}"}})
        names.append(nm)
    return c, names


def mv(bodies, m, name):
    return {"command": "solid.move", "params": {"bodies": bodies, "matrix": m, "name": name}}


def assembly():
    """One rear axle in the housing frame: housing, diff, bearings, sleeves (gen_axle_housing) + hubs, duals, tires."""
    a = H.assembly()
    for side, s in (("L", 1), ("R", -1)):
        hb, _ = hub(f"Hub{side}")
        a += hb + [mv([f"Hub{side}"], H.to_y(s * Y_END, s), f"PlaceHub{side}")]
        for pos, sense in (("In", -1), ("Out", 1)):
            rn = f"Rim{side}{pos}"
            rc, _ = rim(rn)
            a += rc + [mv([rn], H.to_y(s * Y_DC, s * sense), f"Place{rn}")]
            tn = f"Tire{side}{pos}"
            tc, _ = tire(tn, steer=False)
            a += tc + [mv([tn], H.to_y(s * (Y_DC + sense * FLT), s * sense), f"Place{tn}")]
    return a


def main():
    rc, rv = rim("Rim")
    gc, _ = copy_grid("Rim", 10, 50, 4)
    scparams.write("wheel_rims", scparams.steps(NAMES) + rc + gc)
    dc, dv = tire("TireD", steer=False)
    gc, _ = copy_grid("TireD", 8, 80, 3)
    scparams.write("tires_drive", scparams.steps(NAMES) + dc + gc)
    sc, sv = tire("TireS", steer=True)
    gc, _ = copy_grid("TireS", 2, 80, 2)
    scparams.write("tires_steer", scparams.steps(NAMES) + sc + gc)
    hc, hv = hub("Hub")
    gc, _ = copy_grid("Hub", 4, 36, 4)
    scparams.write("wheel_hubs", scparams.steps(NAMES) + hc + gc)
    scparams.write("wheel_assembly", scparams.steps(NAMES) + assembly())
    print(f"rim: width {RIM_W}, seat r {RS}, barrel id {2 * RI}, center bore {2 * RB}; tire bore {2 * RT}")
    print(f"dual center y {Y_DC}; hub z: nub 0..{NUB_L}, cone {HZ_C0}..{HZ_F0}, flange ..{HZ_F1}, cap {HZ_CAP} "
          f"(y {Y_END + HZ_CAP}); D-bore z {DB0}..{DB1}")
    print(f"axle shaft: y {SIDE_BORE_Y}..{SHAFT_TIP_Y} = {SHAFT_TIP_Y - SIDE_BORE_Y:.1f} long; "
          f"lug screws M2.5 x {2 * DT + HZ_F1 - PIL_Z0 - 1:.1f}+ (use 10)")
    print(f"expect wheel_rims: 10 bodies, volume {10 * rv:.3f}")
    print(f"expect tires_drive: 8 bodies, volume {8 * dv:.3f}")
    print(f"expect tires_steer: 2 bodies, volume {2 * sv:.3f}")
    print(f"expect wheel_hubs: 4 bodies, volume {4 * hv:.3f}")
    print("expect wheel_assembly: 39 bodies")


if __name__ == "__main__":
    main()
