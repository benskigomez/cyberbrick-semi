"""Diff carrier -> cad/solidcraft/diff_carrier.json (print plate) and diff_assembly.json (check)
(run: python -I scripts/gen_diff_carrier.py)

Two printed halves, split on the spider-pin plane:
  CarrierA  the ring gear (RING_T, printed in one piece with the carrier, so no ring bolts), the
            side-gear-A cup, and two pin bosses that hold the 3 mm steel spider pin (press fit)
            and reach PIN_BOSS_DROP past the split.
  CarrierB  the side-gear-B cup, with notches that take A's bosses: the bosses key B to A, the
            pin carries the drive, and the two 6700ZZ bearings (one in a pocket in each outer
            face, on stub tubes of the axle housing) clamp the halves together. The walls are
            too thin for screws.
Inside: a cavity swept by each side gear (radius side OD + GEAR_SWEEP_CLR, SIDE_THRUST_GAP behind
the gear) and a relief swept by each spider about the pin.

Print frame (both halves): outer face on the bed (z = 0), axle axis Z, split plane at z = ZC
(the diff center), spider pin along Y. The ring sits at the bed of A, teeth up, as in
gen_diff_gears.py. ZC = side apex height + thrust gap + end wall + bearing width, and the
ring's apex lands at DIFF_PINION_OFFSET from the diff center: the pinion axis is that far off
the carrier's middle, toward the ring.

The carrier must stay inside the pinion's toe (radius CARRIER_R < pinion toe distance); this
script checks it, and checks the param DIFF_PINION_OFFSET against the geometry.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_diff_gears as G

P = G.P
NAMES = G.NAMES + ["CARRIER_R", "CARRIER_END_WALL", "SIDE_THRUST_GAP", "GEAR_SWEEP_CLR", "SPIDER_SWEEP_CLR",
                   "SPIDER_PIN_HOLE", "PIN_BOSS_W", "PIN_BOSS_DROP", "BRG_OD", "BRG_W", "FIT_PRESS", "FIT_SLIDE"]

# ---- gear geometry (same numbers gen_diff_gears builds) ----
def info(spec, phase=0.0, name=None, x_off=0.0):
    n, z, m, dl, face, bore = spec
    return G.gear(name or n, z, m, dl, face, bore, x_off, phase)

_, ring_v, RI = info(G.RING)
_, _, SI = info(G.SIDE)
_, _, SPI = info(G.SPIDER)
_, _, PI = info(G.PINION)

R_C = P["CARRIER_R"]
CAV_R = SI["od"] + P["GEAR_SWEEP_CLR"]                      # side gear sweep
CAV_H = SI["h"] + P["SIDE_THRUST_GAP"]                      # center -> side-gear thrust face
REL_R = SPI["od"] + P["SPIDER_SWEEP_CLR"]                   # spider sweep about the pin
REL_OUT = SPI["h"] + P["SPIDER_SWEEP_CLR"]                  # center -> boss inner face
# the relief is only needed where the spider pokes out of the side cavity
REL_IN = math.floor((CAV_H - P["SPIDER_SWEEP_CLR"]) * SPI["h"] / SPI["od"] * 2) / 2
POCKET_D = P["BRG_OD"] + 2 * P["FIT_PRESS"]
ZC = CAV_H + P["CARRIER_END_WALL"] + P["BRG_W"]             # outer face -> diff center
YA = ZC - RI["h"]                                           # pinion axis offset
BW = P["PIN_BOSS_W"] / 2
BOSS_OUT = round(math.sqrt((R_C - 0.2) ** 2 - BW ** 2), 2)  # boss end, inside the carrier radius
DROP = P["PIN_BOSS_DROP"]
NC = P["FIT_SLIDE"]                                         # notch clearance
PIN_TOE = RI["R"] - P["DIFF_FACE_W"] * math.cos(math.radians(PI["delta"]))   # pinion toe, from ring axis

assert abs(YA - P["DIFF_PINION_OFFSET"]) < 0.01, f"set DIFF_PINION_OFFSET to {YA:.3f}"
assert R_C < PIN_TOE - 0.8, f"carrier radius {R_C} too close to the pinion toe {PIN_TOE:.2f}"
assert REL_OUT < BOSS_OUT - 2.5 and REL_OUT > SPI["h"]
assert math.hypot(REL_OUT, REL_R) < R_C - 1.2, "spider relief too close to the carrier skin"
assert ZC - P["BRG_W"] - CAV_H >= 2.0

E = lambda v: f"{v:.6f} mm"


def cyl(name, base, axis, d, h, op, target, body=None):
    p = {"diameter": E(d), "height": E(h), "base": base, "axis": axis, "operation": op, "name": name}
    if op != "new":
        p["targets"] = [target]
    if body:
        p["body_name"] = body
    return {"command": "solid.cylinder", "params": p}


def box(name, corner, l, w, h, op, target):
    return {"command": "solid.box", "params": {"corner": corner, "length": E(l), "width": E(w), "height": E(h),
                                               "operation": op, "targets": [target], "name": name}}


def common_cuts(b, x0):
    """Bearing pocket, axle passage, side-gear cavity, spider reliefs."""
    return [
        cyl(f"{b}BrgPocket", [x0, 0, -1], [0, 0, 1], POCKET_D, P["BRG_W"] + 1, "cut", b),
        cyl(f"{b}AxlePass", [x0, 0, -1], [0, 0, 1], P["DIFF_AXLE_HOLE"], ZC + 2, "cut", b),
        cyl(f"{b}SideCav", [x0, 0, ZC - CAV_H], [0, 0, 1], 2 * CAV_R, CAV_H + 1, "cut", b),
    ]


def reliefs(b, x0):
    return [cyl(f"{b}SpiderRelief{s}", [x0, sg * REL_IN, ZC], [0, sg, 0], 2 * REL_R, REL_OUT - REL_IN, "cut", b)
            for s, sg in (("L", 1), ("R", -1))]


def half_a(x0=0.0):
    b = "CarrierA"
    c, _, _ = info(G.RING, G.mesh_phase(P["RING_T"], True), b, x0)      # the ring, back face on the bed
    c.append(cyl(f"{b}Case", [x0, 0, 1], [0, 0, 1], 2 * R_C, ZC - 1, "join", b))
    c += common_cuts(b, x0)
    for s, sg in (("L", 1), ("R", -1)):
        y0 = REL_OUT if sg > 0 else -BOSS_OUT
        c.append(box(f"{b}Boss{s}", [x0 - BW, y0, ZC - 1], 2 * BW, BOSS_OUT - REL_OUT, DROP + 1, "join", b))
    c += reliefs(b, x0)
    c.append(cyl(f"{b}PinHole", [x0, -(R_C + 0.5), ZC], [0, 1, 0], P["SPIDER_PIN_HOLE"], 2 * R_C + 1, "cut", b))
    return c


def half_b(x0=0.0):
    b = "CarrierB"
    c = [cyl(f"{b}Case", [x0, 0, 0], [0, 0, 1], 2 * R_C, ZC, "new", b, body=b)]
    c += common_cuts(b, x0)
    c += reliefs(b, x0)
    for s, sg in (("L", 1), ("R", -1)):
        y0 = REL_OUT - NC if sg > 0 else -(R_C + 1)
        c.append(box(f"{b}Notch{s}", [x0 - BW - NC, y0, ZC - DROP - NC], 2 * (BW + NC),
                     R_C + 1 - (REL_OUT - NC), DROP + NC + 1, "cut", b))
    return c


# ---- expected volumes: columns over (x, y), each an exact list of z intervals ----
def sub(iv, a, b):
    out = []
    for lo, hi in iv:
        if hi <= a or lo >= b:
            out.append((lo, hi))
        else:
            if lo < a:
                out.append((lo, a))
            if hi > b:
                out.append((b, hi))
    return out


def union(iv, a, b):
    iv = sorted(iv + [(a, b)])
    out = []
    for lo, hi in iv:
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def column(x, y, half, z0):
    r = math.hypot(x, y)
    ax, ay = abs(x), abs(y)
    iv = [(z0, ZC)] if r <= R_C else []
    if r < POCKET_D / 2:
        iv = sub(iv, -1, P["BRG_W"])
    if r < P["DIFF_AXLE_HOLE"] / 2:
        iv = sub(iv, -1, ZC + 1)
    if r < CAV_R:
        iv = sub(iv, ZC - CAV_H, ZC + 1)
    if half == "A" and ax <= BW and REL_OUT <= ay <= BOSS_OUT:
        iv = union(iv, ZC - 1, ZC + DROP)
    if REL_IN <= ay <= REL_OUT and ax < REL_R:
        s = math.sqrt(REL_R ** 2 - ax ** 2)
        iv = sub(iv, ZC - s, ZC + s)
    if half == "A" and ax < P["SPIDER_PIN_HOLE"] / 2 and ay <= R_C + 0.5:
        s = math.sqrt((P["SPIDER_PIN_HOLE"] / 2) ** 2 - ax ** 2)
        iv = sub(iv, ZC - s, ZC + s)
    if half == "B" and ax <= BW + NC and ay >= REL_OUT - NC:
        iv = sub(iv, ZC - DROP - NC, ZC + 1)
    return sum(hi - lo for lo, hi in iv)


def volume(half, z0, h=0.025):
    n = int(math.ceil((R_C + 0.5) / h))
    tot = 0.0
    for i in range(n):
        x = (i + 0.5) * h
        for j in range(n):
            tot += column(x, (j + 0.5) * h, half, z0)
    return 4 * tot * h * h


def toe_fill():
    """The case cylinder (from z = 1) also fills the ring's tooth spaces where they dip inside
    CARRIER_R near the toe (r < pinion toe, so harmless). Volume of that fill."""
    pts, _ = G.outline(P["RING_T"], P["DIFF_M"], math.radians(RI["delta"]), P["BEVEL_CLR"])
    k = 360
    circ = [[R_C * math.cos(2 * math.pi * i / k) / math.cos(math.pi / k),
             R_C * math.sin(2 * math.pi * i / k) / math.cos(math.pi / k)] for i in range(k)]
    if G.area_signed(pts) < 0:
        pts = pts[::-1]
    n, tot = 24, 0.0
    dz = (RI["zf"] - 1) / n
    for i in range(n):
        z = 1 + (i + 0.5) * dz
        sc = 1 - z / RI["h"]
        tot += (math.pi * R_C ** 2 - G.area(G.clip([[x * sc, y * sc] for x, y in pts], circ))) * dz
    return tot


def diff_assembly():
    """Steps (no parameters) that build the diff in diff coordinates, and the gears' volume."""
    # assembly in diff coordinates: axle axis Y, A (ring) side at -Y, spider pin along X, pinion
    # on -X with its axis DIFF_PINION_OFFSET toward -Y. Same tooth phasing as diff_mesh.json.
    asm = half_a(0.0) + half_b(0.0)
    asm.append({"command": "solid.move", "params": {"bodies": ["CarrierA"], "matrix": [0, 1, 0, 0, 0, 0, 1, -ZC, 1, 0, 0, 0], "name": "PlaceA"}})
    asm.append({"command": "solid.move", "params": {"bodies": ["CarrierB"], "matrix": [0, -1, 0, 0, 0, 0, -1, ZC, 1, 0, 0, 0], "name": "PlaceB"}})
    vg = 0.0
    for spec, nm, wheel, dy in ((G.PINION, "Pinion", False, -YA), (G.SIDE, "SideA", True, 0.0), (G.SIDE, "SideB", True, 0.0),
                                (G.SPIDER, "Spider1", False, 0.0), (G.SPIDER, "Spider2", False, 0.0)):
        c, v, inf = info(spec, G.mesh_phase(spec[1], wheel), nm)
        asm += c
        vg += v
        mat = G.wheel_mat(inf["h"]) if wheel else G.mate_mat(inf["h"], dy)
        asm.append({"command": "solid.move", "params": {"bodies": [nm], "matrix": mat, "name": f"Place{nm}"}})
    asm.append({"command": "solid.move", "params": {"bodies": ["SideB"], "axis": [0, 0, 1], "origin": [0, 0, 0], "angle": "180 deg", "name": "FlipSideB"}})
    asm.append({"command": "solid.move", "params": {"bodies": ["Spider2"], "axis": [0, 1, 0], "origin": [0, 0, 0], "angle": "180 deg", "name": "FlipSpider2"}})
    return asm, vg


def main():
    xb = 2 * RI["od"] + 6                                        # B beside A on the plate
    scparams.write("diff_carrier", scparams.steps(NAMES) + half_a(0.0) + half_b(xb))
    # ring part (z < face width) = ring solid minus the bearing pocket; the rest by columns
    va = (ring_v + math.pi * (P["DIFF_AXLE_HOLE"] / 2) ** 2 * RI["zf"]
          - math.pi * (POCKET_D / 2) ** 2 * RI["zf"]) + toe_fill() + volume("A", RI["zf"])
    vb = volume("B", 0.0)

    asm, vg = diff_assembly()
    asm = scparams.steps(NAMES) + asm
    scparams.write("diff_assembly", asm)

    print(f"ring R {RI['R']:.3f} OD {2 * RI['od']:.2f}; pinion toe at {PIN_TOE:.2f} from the ring axis, carrier r {R_C}")
    print(f"ZC {ZC:.3f}  pinion offset {YA:.3f}  side cavity r {CAV_R:.3f} to {CAV_H:.3f}  spider relief r {REL_R:.3f} "
          f"{REL_IN}..{REL_OUT:.3f}  boss {REL_OUT:.3f}..{BOSS_OUT}  pin length max {2 * BOSS_OUT:.2f}")
    print(f"expect CarrierA {va:.3f}  CarrierB {vb:.3f}  -> diff_carrier: 2 bodies, volume {va + vb:.3f}")
    print(f"expect diff_assembly: 7 bodies, volume {va + vb + vg:.3f}")


if __name__ == "__main__":
    main()
