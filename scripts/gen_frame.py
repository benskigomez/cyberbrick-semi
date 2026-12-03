"""Frame rails and crossmembers
-> cad/solidcraft/frame_rails.json (PETG plate: 6 rail pieces), frame_crossmembers.json (PETG plate: 4 crossmembers),
   frame_assembly.json (vehicle-frame fit check with the whole driveline from gen_driveline.py)
(run: python -I scripts/gen_frame.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

Rails: solid FRAME_RAIL_T x FRAME_RAIL_H bars (from outside a printed C-channel looks the same, and the flat
inner face takes the hangers, motor plate and crossmembers). Each rail is 557 long, too long for the bed,
so it is cut in 3 pieces at RAIL_SPLIT_1 / RAIL_SPLIT_2 with a halved splice: over RAIL_LAP the front
piece keeps its upper half and the rear piece its lower half, so the two tongues stack and their ends
bear on each other's shoulders. A crossmember sits at each joint; its end flange is the splice plate,
with 2 screws into each tongue. Every screw is an M2.5 x 10 BHCS from outside into a pilot in the
part behind the rail, so the bolt heads on the rail face are the real fasteners (plus a few dummy rivets).
Rails print on their inner face (outer face and rivets up), so the layers run the length of the rail.

Crossmembers: a web across the frame with a cutout for the driveline (and wires) and an end flange
against each rail. Splice crossmembers at the two joints, a front one at the frame horns and a rear one at
the frame end. The motor mount plate (gen_driveline.py) is the fifth crossmember. All print standing on
their bottom face (every piece is a prism in Z).
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_driveline as D
import gen_front_axle as FA
import gen_battery_box as BB
import gen_fifth_wheel as FW
import gen_fuel_tank as TANK
import gen_mud_flaps as MFLAP
import gen_rear_fenders as RFEND

P = D.P
H = D.H
NAMES = list(dict.fromkeys(D.NAMES + ["RAIL_SPLIT_1", "RAIL_SPLIT_2", "RAIL_LAP", "RAIL_JOINT_GAP", "CM_T",
                                      "CM_FLANGE_T", "CM_END_L", "CM_CUT_D", "RIVET_D", "RIVET_H",
                                      "FRAME_REAR_OVERHANG", "RAIL_HOLE_Z"]))
box, cyl, X, Y, Z = H.box, H.cyl, H.X, H.Y, H.Z

T, HR = P["FRAME_RAIL_T"], P["FRAME_RAIL_H"]
RIN, ROUT = D.RAIL_IN, D.RAIL_IN + T
Z0, Z1 = D.Z_RAIL0, D.Z_RAIL1
ZM = (Z0 + Z1) / 2
X_FRONT = P["FRONT_OVERHANG"] - 3
X_REAR = -(P["WHEELBASE"] + P["TANDEM_SPACING"] / 2 + P["FRAME_REAR_OVERHANG"])
S1, S2 = P["RAIL_SPLIT_1"], P["RAIL_SPLIT_2"]
L2, G = P["RAIL_LAP"] / 2, P["RAIL_JOINT_GAP"]
ZH = P["RAIL_HOLE_Z"]
SPL_DX, SPL_DZ = 8.0, HR / 4                      # splice screws at S +- 8, ZM +- 5
RC = P["SCREW_CLEAR"] / 2
RR = P["RIVET_D"] / 2
CMZ0, CMZ1 = Z0 + 1, Z1 - 1
PLY = D.PL_Y                                       # crossmember half width (rail inner face - FIT_SLIDE)
FT = P["CM_FLANGE_T"]
EL = P["CM_END_L"]

# ---- screw holes through the rails (x, z) and dummy rivets ----
HOLES, RIVETS = [], []
for xa in (D.X_R1, D.X_R2):                        # axle hangers
    for dx in (8.0, -8.0):
        HOLES.append((xa + dx, ZH))
        RIVETS += [(xa + dx, ZH - 6), (xa + dx, ZH + 6)]
for hx, hz in D.TAB_HOLES:                         # motor mount tabs
    HOLES.append((hx, hz))
    RIVETS.append((hx - 6, hz))
for s in (S1, S2):                                 # splices
    HOLES += [(s + dx, ZM + dz) for dx in (-SPL_DX, SPL_DX) for dz in (-SPL_DZ, SPL_DZ)]
for hx, hz in FA.RAIL_HOLES:                       # front axle brackets, steering servo crossmember
    HOLES.append((hx, hz))
for hx, hz in BB.RAIL_HOLES:                       # battery box (screws from inside the rail)
    HOLES.append((hx, hz))
for hx, hz in TANK.RAIL_HOLES:                     # fuel tank, left rail only (screws from inside the rail)
    HOLES.append((hx, hz))
for hx, hz in MFLAP.RAIL_HOLES:                    # mud flap mount plates (screws from inside the rail)
    HOLES.append((hx, hz))
for hx, hz in RFEND.RAIL_HOLES:                    # tandem fender mount plates (screws from inside the rail)
    HOLES.append((hx, hz))
PILOTS = list(FW.RAIL_PILOTS)                     # fifth-wheel brackets: M2.5 x 6 from outside into the rail
END_X = {"CMFront": (X_FRONT - 6, X_FRONT - 18), "CMRear": (X_REAR + 6, X_REAR + 18)}
for xs in END_X.values():
    for x in xs:
        HOLES.append((x, ZH))
        RIVETS += [(x, ZH - 6), (x, ZH + 6)]

# ---- rail pieces: name, rear boundary, front boundary (a split or the frame end) ----
PIECES = [("F", S1, X_FRONT), ("M", S2, S1), ("R", X_REAR, S2)]


def piece_boxes(xa, xb):
    """Material boxes (x0, x1, z0, z1) of a piece between xa (rear) and xb (front)."""
    bx = []
    f0 = xa + L2 if xa != X_REAR else xa
    f1 = xb - L2 if xb != X_FRONT else xb
    bx.append((f0, f1, Z0, Z1))
    if xa != X_REAR:                               # rear end: upper tongue over the joint
        bx.append((xa - L2 + G, xa + L2, ZM + G / 2, Z1))
    if xb != X_FRONT:                              # front end: lower tongue
        bx.append((xb - L2, xb + L2 - G, Z0, ZM - G / 2))
    return bx


def inside(bx, x, z, r):
    return any(x0 + r <= x <= x1 - r and z0 + r <= z <= z1 - r for x0, x1, z0, z1 in bx)


def rail_piece(tag, xa, xb, side):
    """Steps and volume for one rail piece in the vehicle frame (side +1 left, -1 right)."""
    nm = f"Rail{'L' if side > 0 else 'R'}{tag}"
    y0, y1 = (RIN, ROUT) if side > 0 else (-ROUT, -RIN)
    bx = piece_boxes(xa, xb)
    c, v = [], 0.0
    for i, (x0, x1, z0, z1) in enumerate(bx):
        c.append(box(f"{nm}B{i}", x0, x1, y0, y1, z0, z1, op="new" if i == 0 else "join", target=nm, body=nm))
        v += (x1 - x0) * T * (z1 - z0)
    n_h = n_r = 0
    for k, (x, z) in enumerate(HOLES):
        if inside(bx, x, z, RC):
            c.append(cyl(f"{nm}H{k}", [x, y0 - 1, z], Y, P["SCREW_CLEAR"], T + 2, op="cut", target=nm))
            v -= math.pi * RC ** 2 * T
            n_h += 1
    for k, (x, z) in enumerate(PILOTS):
        if inside(bx, x, z, RC):
            c.append(cyl(f"{nm}P{k}", [x, y0 - 1, z], Y, P["SCREW_PILOT"], T + 2, op="cut", target=nm))
            v -= math.pi * (P["SCREW_PILOT"] / 2) ** 2 * T
            n_h += 1
    for k, (x, z) in enumerate(RIVETS):
        if inside(bx, x, z, RR):
            yb = ROUT if side > 0 else -ROUT - P["RIVET_H"]
            c.append(cyl(f"{nm}Rv{k}", [x, yb, z], Y, P["RIVET_D"], P["RIVET_H"], target=nm))
            v += math.pi * RR ** 2 * P["RIVET_H"]
            n_r += 1
    xmin = min(b[0] for b in bx)
    xmax = max(b[1] for b in bx)
    return nm, c, v, n_h, n_r, xmin, xmax


def all_rails():
    out = []
    for tag, xa, xb in PIECES:
        for side in (1, -1):
            out.append((side,) + rail_piece(tag, xa, xb, side))
    hits = sum(r[4] for r in out) // 2
    assert hits == len(HOLES) + len(PILOTS), f"{hits} of {len(HOLES) + len(PILOTS)} holes land in a rail piece"
    return out


# ---- crossmembers ----
CM_TRAY_PILOTS = [(S2, s * (PLY - FT / 2)) for s in (1, -1)]   # electronics tray screws, flange tops of CMSplice2
CM_CAB_PILOTS = [(S1, s * (PLY - FT / 2)) for s in (1, -1)]     # front cab-mount plate (gen_electronics_bay)
CM_HOOD_PILOTS = [(X_FRONT - 14, s * (PLY - FT / 2)) for s in (1, -1)]   # front hood pads (gen_hood)
def crossmember(nm, xw0, xw1, xf0, xf1, holes, top=()):
    c = [box(f"{nm}Web", xw0, xw1, -PLY, PLY, CMZ0, CMZ1, op="new", body=nm),
         box(f"{nm}FlL", xf0, xf1, PLY - FT, PLY, CMZ0, CMZ1, target=nm),
         box(f"{nm}FlR", xf0, xf1, -PLY, -PLY + FT, CMZ0, CMZ1, target=nm)]
    h = CMZ1 - CMZ0
    tw = xw1 - xw0
    r = P["CM_CUT_D"] / 2
    d = CMZ0 - D.ZP
    seg = r * r * math.acos(d / r) - d * math.sqrt(r * r - d * d) if d < r else 0.0
    c.append(cyl(f"{nm}Cut", [xw0 - 1, D.YP, D.ZP], X, P["CM_CUT_D"], tw + 2, op="cut", target=nm))
    v = tw * 2 * PLY * h + 2 * (xf1 - xf0) * FT * h - 2 * tw * FT * h - seg * tw
    rp = P["SCREW_PILOT"] / 2
    for i, (x, z) in enumerate(holes):
        for s, yb in (("L", PLY - FT - 1), ("R", -PLY - 1)):
            c.append(cyl(f"{nm}P{s}{i}", [x, yb, z], Y, P["SCREW_PILOT"], FT + 2, op="cut", target=nm))
            v -= math.pi * rp * rp * FT
    for i, (x, y) in enumerate(top):                # vertical pilots in the flange tops (electronics tray)
        c.append(cyl(f"{nm}Top{i}", [x, y, CMZ1 - D.TOP_PILOT_DEPTH], Z, P["SCREW_PILOT"], D.TOP_PILOT_DEPTH + 1,
                     op="cut", target=nm))
        v -= math.pi * rp * rp * D.TOP_PILOT_DEPTH
    return c, v, (xf0 + xf1) / 2


def all_crossmembers():
    t = P["CM_T"]
    spl = lambda s: [(s + dx, ZM + dz) for dx in (-SPL_DX, SPL_DX) for dz in (-SPL_DZ, SPL_DZ)]
    return [("CMFront",) + crossmember("CMFront", X_FRONT - t, X_FRONT, X_FRONT - EL, X_FRONT, [(x, ZH) for x in END_X["CMFront"]],
                                          CM_HOOD_PILOTS),
            ("CMSplice1",) + crossmember("CMSplice1", S1 - t / 2, S1 + t / 2, S1 - L2, S1 + L2, spl(S1), CM_CAB_PILOTS),
            ("CMSplice2",) + crossmember("CMSplice2", S2 - t / 2, S2 + t / 2, S2 - L2, S2 + L2, spl(S2), CM_TRAY_PILOTS),
            ("CMRear",) + crossmember("CMRear", X_REAR, X_REAR + t, X_REAR, X_REAR + EL, [(x, ZH) for x in END_X["CMRear"]])]


def mv(bodies, m, name):
    return {"command": "solid.move", "params": {"bodies": bodies, "matrix": m, "name": name}}


def rails_plate():
    c, v = [], 0.0
    for i, (side, nm, s, sv, nh, nr, xmin, xmax) in enumerate(all_rails()):
        c += s
        v += sv
        ox, oy = 5 - xmin, 5 + 28 * i
        if side > 0:    # inner face (y = RIN) on the bed: Xp = x, Yp = -z, Zp = y - RIN
            m = [1, 0, 0, ox, 0, 0, -1, oy + Z1, 0, 1, 0, -RIN]
        else:           # Xp = x, Yp = z, Zp = -y - RIN
            m = [1, 0, 0, ox, 0, 0, 1, oy - Z0, 0, -1, 0, -RIN]
        c.append(mv([nm], m, f"{nm}ToBed"))
    return c, v


def cm_plate():
    c, v = [], 0.0
    for i, (nm, s, sv, xc) in enumerate(all_crossmembers()):
        c += s
        v += sv
        c.append({"command": "solid.move", "params": {"bodies": [nm], "translate": [20 + 40 * i - xc, 0, -CMZ0],
                                                      "name": f"{nm}ToBed"}})
    return c, v


def assembly():
    a = D.assembly(rails=False)
    for r in all_rails():
        a += r[2]
    for cm in all_crossmembers():
        a += cm[1]
    return a


def main():
    rc, rv = rails_plate()
    scparams.write("frame_rails", scparams.steps(NAMES) + rc)
    cc, cv = cm_plate()
    scparams.write("frame_crossmembers", scparams.steps(NAMES) + cc)
    scparams.write("frame_assembly", scparams.steps(NAMES) + assembly())
    for side, nm, s, sv, nh, nr, xmin, xmax in all_rails():
        print(f"{nm}: x {xmin:.3f}..{xmax:.3f} (length {xmax - xmin:.2f}), {nh} holes, {nr} rivets, {sv:.1f} mm3")
    print(f"holes through each rail (x, z): {sorted(HOLES)}")
    print(f"expect frame_rails: 6 bodies, volume {rv:.3f}")
    print(f"expect frame_crossmembers: 4 bodies, volume {cv:.3f}")
    print("expect frame_assembly: 30 bodies")


if __name__ == "__main__":
    main()
