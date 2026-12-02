"""Tag-axle housing (rear axle 2, unpowered) -> cad/solidcraft/tag_housing.json
(run: python -I scripts/gen_tag_housing.py)

Axle 2 free-wheels (decided 2026-12-02): no gearbox, no diff. Each wheel turns on its own
OFFICIAL Truck half-shaft (01-0009 left, 01-B0002 right), held axially by its journal in the
split Ø5.3 bearing, same as on the drive axle, so both rear axles share half-shafts, rims, track
and the dual-tire option. The half-shafts' inner hex ends (reaching 5.5 / 9.3 from the axle
center) spin free in a TAG_SHAFT_CLR_D channel. A dummy diff "pumpkin" keeps the 6x4 look.

Modeled at AXLE 2 in vehicle coordinates (X forward, Y left, Z up; axle 2 at x = X_R2).
v = x - X_R2. Symmetric left/right and fore/aft.

Two printed parts (same split as the drive housing):
  Cage  - rail doubler plates inside both rails (2 rail bolts per side), upper bearing blocks,
          bridge between them (a crossmember). Prints upside down on the frame-top face.
  Lower - bearing caps, axle-beam stubs and the dummy pumpkin (flat-bottomed at the cap
          underside). 4 x M2.5x12 up into the Cage. Prints flat as modeled.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

NAMES = ["TIRE_OD", "WHEELBASE", "TANDEM_SPACING", "FRAME_RAIL_GAP", "FRAME_RAIL_H",
         "RIDE_HEIGHT", "SCREW_CLEAR", "SCREW_PILOT", "BEARING_BORE", "DRV_DIFF_D",
         "HSG_BRG_IN", "HSG_BRG_OUT", "HSG_BRG_V", "HSG_PLATE_T", "HSG_BRIDGE_Z0",
         "HSG_CAP_SCREW_V", "HSG_BELOW_AXLE",
         "TAG_PLATE_V", "TAG_PUMPKIN_W", "TAG_SHAFT_CLR_D", "TAG_BEAM_V"]
LOCAL = {
    "A": "-(WHEELBASE + TANDEM_SPACING/2)",          # axle 2 x
    "AZ": "TIRE_OD/2",
    "Y_RAIL": "FRAME_RAIL_GAP/2",
    "Y_PIN": "FRAME_RAIL_GAP/2 - HSG_PLATE_T",
    "Z_RB": "RIDE_HEIGHT",
    "Z_TOP": "RIDE_HEIGHT + FRAME_RAIL_H",
    "Z_RAILMID": "RIDE_HEIGHT + FRAME_RAIL_H/2",
    "Z_LOW": "AZ - HSG_BELOW_AXLE",
    "Y_PK": "TAG_PUMPKIN_W/2",
    "Y_BRG_MID": "(HSG_BRG_IN + HSG_BRG_OUT)/2",
    "PILOT_D": "6 mm",
}
cmds = scparams.steps(NAMES, LOCAL)

P = {k: p["value"] for k, p in scparams.load().items()}
env = {k: v for k, v in P.items() if not isinstance(v, list)}


def ev(e):
    return eval(e.replace(" mm", "").replace("^", "**"), {"sqrt": math.sqrt}, env)


for k, e in LOCAL.items():
    env[k] = ev(e)

boxes = {"Cage": [], "Lower": []}


def box(body, name, v0, v1, y0, y1, z0, z1):
    first = not boxes[body]
    p = {"corner": [f"A + ({v0})", y0, z0], "length": f"({v1}) - ({v0})",
         "width": f"({y1}) - ({y0})", "height": f"({z1}) - ({z0})",
         "operation": "new" if first else "join", "name": name}
    if first:
        p["body_name"] = body
    else:
        p["targets"] = [body]
    cmds.append({"command": "solid.box", "params": p})
    dims = [ev(f"({b}) - ({a})") for a, b in ((v0, v1), (y0, y1), (z0, z1))]
    assert min(dims) > 0, (name, dims)
    boxes[body].append((name, [ev(v0), ev(v1)], [ev(y0), ev(y1)], [ev(z0), ev(z1)]))


cuts = []


def cyl(name, base, d, h, axis, targets, removed, op="cut"):
    p = {"diameter": d, "height": h, "base": base, "axis": axis, "operation": op, "name": name,
         "targets": targets}
    cmds.append({"command": "solid.cylinder", "params": p})
    cuts.append(removed)


Y, Z, NY = [0, 1, 0], [0, 0, 1], [0, -1, 0]
# ---- Cage ----
box("Cage", "PlateL", "-TAG_PLATE_V", "TAG_PLATE_V", "Y_PIN", "Y_RAIL", "Z_RB", "Z_TOP")
box("Cage", "PlateR", "-TAG_PLATE_V", "TAG_PLATE_V", "-Y_RAIL", "-Y_PIN", "Z_RB", "Z_TOP")
box("Cage", "BlockL", "-HSG_BRG_V", "HSG_BRG_V", "HSG_BRG_IN", "HSG_BRG_OUT", "AZ", "Z_RB")
box("Cage", "BlockR", "-HSG_BRG_V", "HSG_BRG_V", "-HSG_BRG_OUT", "-HSG_BRG_IN", "AZ", "Z_RB")
box("Cage", "BridgeLow", "-HSG_BRG_V", "HSG_BRG_V", "-HSG_BRG_IN", "HSG_BRG_IN", "HSG_BRIDGE_Z0", "Z_RB")
box("Cage", "BridgeTop", "-HSG_BRG_V", "HSG_BRG_V", "-Y_PIN", "Y_PIN", "Z_RB", "Z_TOP")
# ---- Lower ----
box("Lower", "CapL", "-HSG_BRG_V", "HSG_BRG_V", "HSG_BRG_IN", "HSG_BRG_OUT", "Z_LOW", "AZ")
box("Lower", "CapR", "-HSG_BRG_V", "HSG_BRG_V", "-HSG_BRG_OUT", "-HSG_BRG_IN", "Z_LOW", "AZ")
box("Lower", "BeamL", "-TAG_BEAM_V", "TAG_BEAM_V", "Y_PK", "HSG_BRG_IN", "Z_LOW", "AZ")
box("Lower", "BeamR", "-TAG_BEAM_V", "TAG_BEAM_V", "-HSG_BRG_IN", "-Y_PK", "Z_LOW", "AZ")
# dummy pumpkin: Ø DRV_DIFF_D across the axle, flat-bottomed at Z_LOW
r_pk = P["DRV_DIFF_D"] / 2
dz = env["AZ"] - env["Z_LOW"]
seg_below = r_pk ** 2 * math.acos(dz / r_pk) - dz * math.sqrt(r_pk ** 2 - dz ** 2)
pk_vol = (math.pi * r_pk ** 2 - seg_below) * P["TAG_PUMPKIN_W"]
cmds.append({"command": "solid.cylinder", "params": {
    "diameter": "DRV_DIFF_D", "height": "TAG_PUMPKIN_W", "base": ["A", "-Y_PK", "AZ"], "axis": Y,
    "operation": "join", "name": "Pumpkin", "targets": ["Lower"]}})
cmds.append({"command": "solid.box", "params": {
    "corner": ["A - DRV_DIFF_D/2", "-Y_PK", "AZ - DRV_DIFF_D/2 - 1 mm"], "length": "DRV_DIFF_D",
    "width": "TAG_PUMPKIN_W", "height": "Z_LOW - (AZ - DRV_DIFF_D/2 - 1 mm)",
    "operation": "cut", "name": "PumpkinFlat", "targets": ["Lower"]}})

# ---- cuts ----
rb = P["BEARING_BORE"] / 2
blk = P["HSG_BRG_OUT"] - P["HSG_BRG_IN"]
for s, y0 in (("L", "HSG_BRG_IN"), ("R", "-HSG_BRG_OUT")):
    cyl(f"BearingBore{s}", ["A", y0, "AZ"], "BEARING_BORE", "HSG_BRG_OUT - HSG_BRG_IN", Y,
        ["Cage", "Lower"], math.pi * rb * rb * blk)
rc = P["TAG_SHAFT_CLR_D"] / 2
beam_w = P["HSG_BRG_IN"] - P["TAG_PUMPKIN_W"] / 2
cyl("ShaftChannel", ["A", "-HSG_BRG_IN", "AZ"], "TAG_SHAFT_CLR_D", "2*HSG_BRG_IN", Y, ["Lower"],
    math.pi * rc * rc * P["TAG_PUMPKIN_W"] + 2 * math.pi * rc * rc / 2 * beam_w)
ap, ac = math.pi * (P["SCREW_PILOT"] / 2) ** 2, math.pi * (P["SCREW_CLEAR"] / 2) ** 2
k = 0
for sv in ("-", ""):
    for sy in ("-", ""):
        cyl(f"CapPilot{k}", [f"A + {sv}HSG_CAP_SCREW_V", f"{sy}Y_BRG_MID", "AZ"], "SCREW_PILOT",
            "PILOT_D", Z, ["Cage"], ap * 6)
        cyl(f"CapHole{k}", [f"A + {sv}HSG_CAP_SCREW_V", f"{sy}Y_BRG_MID", "Z_LOW"], "SCREW_CLEAR",
            "HSG_BELOW_AXLE", Z, ["Lower"], ac * P["HSG_BELOW_AXLE"])
        k += 1
BOLT_V = P["TAG_RAIL_BOLT_V"]
for k, v in enumerate(BOLT_V):
    cyl(f"RailPilotL{k}", [f"A + {v} mm", "Y_RAIL", "Z_RAILMID"], "SCREW_PILOT", "HSG_PLATE_T", NY,
        ["Cage"], ap * P["HSG_PLATE_T"])
    cyl(f"RailPilotR{k}", [f"A + {v} mm", "-Y_RAIL", "Z_RAILMID"], "SCREW_PILOT", "HSG_PLATE_T", Y,
        ["Cage"], ap * P["HSG_PLATE_T"])

scparams.write("tag_housing", cmds)


# ---- expected numbers + checks ----
def vol(b):
    return (b[1][1] - b[1][0]) * (b[2][1] - b[2][0]) * (b[3][1] - b[3][0])


allb = boxes["Cage"] + boxes["Lower"]
for i, a in enumerate(allb):
    for b in allb[i + 1:]:
        ov = [min(a[j][1], b[j][1]) - max(a[j][0], b[j][0]) for j in (1, 2, 3)]
        assert min(ov) <= 1e-9, f"boxes overlap: {a[0]} / {b[0]} {ov}"
for v in BOLT_V:
    assert abs(v) <= P["TAG_PLATE_V"] - 2.5, v   # bolt clear of the plate end
assert env["AZ"] + r_pk < P["HSG_BRIDGE_Z0"], "pumpkin hits the bridge"
assert P["TAG_SHAFT_CLR_D"] / 2 < dz, "channel breaks through the cap underside"
cage = sum(vol(b) for b in boxes["Cage"])
lower = sum(vol(b) for b in boxes["Lower"]) + pk_vol
total = cage + lower - sum(cuts)
xs = [env["A"] + x for b in allb for x in b[1]] + [env["A"] - r_pk, env["A"] + r_pk]
ys = [y for b in allb for y in b[2]]
zs = [z for b in allb for z in b[3]]
print(f"expect: 2 bodies, volume {total:.3f}, bbox "
      f"[{min(xs):.3f}, {min(ys):.3f}, {min(zs):.3f}] - [{max(xs):.3f}, {max(ys):.3f}, {max(zs):.3f}]")
