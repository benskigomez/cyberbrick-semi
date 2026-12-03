"""Fit coupon (1:14 build) -> cad/solidcraft/fit_coupon.json  (run: python -I scripts/gen_fit_coupon.py)

Tests every fit the truck uses that can be checked with the bought hardware alone. Each row runs
smallest -> largest from left to right (the notched corner is front-left), centred on the current
parameter value, so a re-run after tuning tests around the new value.

Main plate 140 x 86 x 6:
  row y=74: M2.5 pilots SCREW_PILOT | 4x2 magnet pockets MAGNET_D (push-out hole under each)
            | WS2812 bead pockets LED_POCKET (square, LED_POCKET_DEPTH deep, push-out hole)
  row y=58: M2 pilots M2_PILOT | M3 set screw pilots M3_PILOT | M3 kingpin bores KP_HOLE
            | 3 mm pin press holes SPIDER_PIN_HOLE
  row y=38: 5 mm D-shaft bores SHAFT_BORE (one flat, SHAFT_FLAT across) | 6700ZZ pockets
            BRG_OD + 2 x (0 / 0.05 / 0.10 / 0.15) with a BRG_LIP_HOLE lip under each
  row y=14: square sockets for the 6 mm peg at FIT_PRESS / FIT_SLIDE / FIT_LOOSE
            | bearing seat stubs BRG_ID - (0.15 / 0.10 / 0.05 / 0) standing up
Peg 6 x 6 x 14 (separate body). Servo slice 40 x 20 x 3: 9 g case pocket at FIT_SLIDE + tab pilots.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

GLOBALS = ["SCREW_PILOT", "MAGNET_D", "MAGNET_DEPTH", "LED_POCKET", "LED_POCKET_DEPTH", "M2_PILOT", "M3_PILOT",
           "KP_HOLE", "SPIDER_PIN_HOLE", "SHAFT_D", "SHAFT_FLAT", "SHAFT_BORE", "BRG_OD", "BRG_ID", "BRG_W",
           "BRG_LIP_HOLE", "BRG_SEAT_CLR", "FIT_PRESS", "FIT_SLIDE", "FIT_LOOSE", "SERVO_L", "SERVO_W",
           "SERVO_TAB_PITCH", "SERVO_TAB_PILOT"]
LOCAL = {"CT": "6 mm", "PL": "140 mm", "PW": "86 mm", "STEP": "0.1 mm", "FSTEP": "0.05 mm", "PEG": "6 mm",
         "ST": "3 mm", "PUSH": "2 mm", "STUB_H": "BRG_W + 1 mm"}
cmds = scparams.steps(GLOBALS, LOCAL)
P = {k: v["value"] for k, v in scparams.load().items()}
V = {"CT": 6.0, "PL": 140.0, "PW": 86.0, "PEG": 6.0, "ST": 3.0, "PUSH": 2.0, "STUB_H": P["BRG_W"] + 1}
vol = {"Coupon": V["PL"] * V["PW"] * V["CT"] - 9 * V["CT"], "Peg": 6 * 6 * 14.0, "ServoSlice": 40 * 20 * 3.0}
disc = lambda d: math.pi * d * d / 4


def box(name, corner, l, w, h, op, body=None):
    p = {"length": l, "width": w, "height": h, "corner": corner, "operation": op, "name": name}
    if body:
        p["body_name"] = body
    cmds.append({"command": "solid.box", "params": p})


def cyl(name, base, d, h, op="cut"):
    cmds.append({"command": "solid.cylinder",
                 "params": {"diameter": d, "height": h, "base": base, "operation": op, "name": name}})


def row(tag, param, offsets, step, xs, y, depth=None, push=None):
    """Holes of param + k*step at xs; through, or blind `depth` from the top with a `push` hole under each."""
    for k, (o, x) in enumerate(zip(offsets, xs)):
        d = f"{param} + ({o})*{step}"
        dv = P[param] + o * (0.1 if step == "STEP" else 0.05)
        if depth is None:
            cyl(f"{tag}{k}", [x, y, 0], d, "CT")
            vol["Coupon"] -= disc(dv) * V["CT"]
        else:
            cyl(f"{tag}{k}", [x, y, f"CT - {depth}"], d, depth)
            cyl(f"{tag}Push{k}", [x, y, 0], push, f"CT - {depth}")
            dp = P[depth] if depth in P else V[depth]
            pv = P[push] if push in P else V[push]
            vol["Coupon"] -= disc(dv) * dp + disc(pv) * (V["CT"] - dp)


box("Plate", [0, 0, 0], "PL", "PW", "CT", "new", "Coupon")
box("StartNotch", [0, 0, 0], 3, 3, "CT", "cut")

# row y=74
row("Pilot", "SCREW_PILOT", [-1.5, -0.5, 0.5, 1.5], "STEP", [8, 18, 28, 38], 74)
row("Magnet", "MAGNET_D", [-2, -1, 0, 1], "STEP", [52, 62, 72, 82], 74, "MAGNET_DEPTH", "PUSH")
for k, (o, x) in enumerate(zip([-2, -1, 0, 1], [98, 108, 118, 128])):
    s = f"(LED_POCKET + ({o})*STEP)"
    box(f"Led{k}", [f"{x} - {s}/2", f"74 - {s}/2", "CT - LED_POCKET_DEPTH"], s, s, "LED_POCKET_DEPTH", "cut")
    cyl(f"LedPush{k}", [x, 74, 0], 3, "CT - LED_POCKET_DEPTH")
    sv = P["LED_POCKET"] + o * 0.1
    vol["Coupon"] -= sv * sv * P["LED_POCKET_DEPTH"] + disc(3) * (V["CT"] - P["LED_POCKET_DEPTH"])

# row y=58
for tag, prm, xs in (("M2Pilot", "M2_PILOT", [8, 16, 24]), ("M3Pilot", "M3_PILOT", [38, 46, 54]),
                     ("KpHole", "KP_HOLE", [68, 76, 84]), ("PinHole", "SPIDER_PIN_HOLE", [98, 106, 114])):
    row(tag, prm, [-1, 0, 1], "STEP", xs, 58)

# row y=38: D-bores (cut the circle, then fill back the segment beyond the flat)
for k, (o, x) in enumerate(zip([-2, -1, 0, 1, 2], [10, 22, 34, 46, 58])):
    B = f"(SHAFT_BORE + ({o})*FSTEP)"
    f = f"(SHAFT_FLAT - SHAFT_D/2 + ({B} - SHAFT_D)/2)"
    cyl(f"DBore{k}", [x, 38, 0], B, "CT")
    box(f"DFlat{k}", [f"{x} + {f}", f"38 - {B}/2 - 0.5", 0], f"{B}/2 - {f} + 0.5", f"{B} + 1", "CT", "join")
    Bv = P["SHAFT_BORE"] + o * 0.05
    R = Bv / 2
    fv = P["SHAFT_FLAT"] - P["SHAFT_D"] / 2 + (Bv - P["SHAFT_D"]) / 2
    seg = R * R * math.acos(fv / R) - fv * math.sqrt(R * R - fv * fv)
    vol["Coupon"] -= (disc(Bv) - seg) * V["CT"]
for k, (c, x) in enumerate(zip([0, 0.05, 0.10, 0.15], [74, 92, 110, 128])):
    cyl(f"BrgPocket{k}", [x, 38, "CT - BRG_W"], f"BRG_OD + 2*{c}", "BRG_W")
    cyl(f"BrgLip{k}", [x, 38, 0], "BRG_LIP_HOLE", "CT - BRG_W")
    vol["Coupon"] -= disc(P["BRG_OD"] + 2 * c) * P["BRG_W"] + disc(P["BRG_LIP_HOLE"]) * (V["CT"] - P["BRG_W"])

# row y=14
for k, (x, fp) in enumerate([(12, "FIT_PRESS"), (30, "FIT_SLIDE"), (48, "FIT_LOOSE")]):
    s = f"(PEG + 2*{fp})"
    box(f"Socket{k}", [f"{x} - {s}/2", f"14 - {s}/2", 0], s, s, "CT", "cut")
    vol["Coupon"] -= (6 + 2 * P[fp]) ** 2 * V["CT"]
for k, (c, x) in enumerate(zip([0.15, 0.10, 0.05, 0], [76, 92, 108, 124])):
    cyl(f"BrgStub{k}", [x, 14, "CT"], f"BRG_ID - {c}", "STUB_H", op="join")
    vol["Coupon"] += disc(P["BRG_ID"] - c) * V["STUB_H"]

box("Peg", [144, 4, 0], "PEG", "PEG", 14, "new", "Peg")
box("ServoPlate", [0, 92, 0], 40, 20, "ST", "new", "ServoSlice")
sw, sd = "(SERVO_L + 2*FIT_SLIDE)", "(SERVO_W + 2*FIT_SLIDE)"
box("ServoPocket", [f"20 - {sw}/2", f"102 - {sd}/2", 0], sw, sd, "ST", "cut")
cyl("ServoPilotL", ["20 - SERVO_TAB_PITCH/2", 102, 0], "SERVO_TAB_PILOT", "ST")
cyl("ServoPilotR", ["20 + SERVO_TAB_PITCH/2", 102, 0], "SERVO_TAB_PILOT", "ST")
vol["ServoSlice"] -= (P["SERVO_L"] + 2 * P["FIT_SLIDE"]) * (P["SERVO_W"] + 2 * P["FIT_SLIDE"]) * 3 \
    + 2 * disc(P["SERVO_TAB_PILOT"]) * 3

if __name__ == "__main__":
    assert 20 + P["SERVO_TAB_PITCH"] / 2 + P["SERVO_TAB_PILOT"] / 2 < 40
    scparams.write("fit_coupon", cmds)
    print("expect 3 bodies:", {k: round(v, 1) for k, v in vol.items()}, "total", round(sum(vol.values()), 1),
          f"bbox (0,0,0)-(150,112,{max(14, 6 + V['STUB_H'])})")
