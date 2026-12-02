"""Phase 0 fit coupon -> cad/solidcraft/fit_coupon.json  (run: python -I scripts/gen_fit_coupon.py)

Main plate 100 x 52 x 6, every row smallest -> largest from the notched corner (x = 0):
  row y=44: M2.5 pilot holes PILOT_MIN + k*STEP (through) | magnet pockets MAG_MIN + k*STEP
  row y=27: gearbox double-D bores, clearance k*GB_STEP per side
  row y=10: square sockets for the 6 mm peg at FIT_PRESS / FIT_SLIDE / FIT_LOOSE
Peg 6 x 6 x 14 (separate body). Servo slice 40 x 20 x 3: case pocket at FIT_SLIDE + tab pilots.
Expected: 3 bodies, 31741.58 mm3, bbox (0,0,0)-(110,80,14).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

cmds = scparams.steps(
    ["GB_SHAFT_D", "GB_SHAFT_FLATS", "FIT_PRESS", "FIT_SLIDE", "FIT_LOOSE", "MAGNET_DEPTH"],
    {"CT": "6 mm", "PILOT_MIN": "2.0 mm", "MAG_MIN": "4.0 mm", "STEP": "0.1 mm",
     "GB_STEP": "0.05 mm", "PEG": "6 mm", "SERVO_W": "23.0 mm", "SERVO_D": "12.0 mm",
     "SERVO_HOLES": "27.8 mm", "SERVO_PILOT": "1.6 mm", "ST": "3 mm"})


def box(name, corner, l, w, h, op, body=None):
    p = {"length": l, "width": w, "height": h, "corner": corner, "operation": op, "name": name}
    if body:
        p["body_name"] = body
    cmds.append({"command": "solid.box", "params": p})


def cyl(name, base, d, h, op="cut"):
    cmds.append({"command": "solid.cylinder",
                 "params": {"diameter": d, "height": h, "base": base, "operation": op, "name": name}})


box("Plate", [0, 0, 0], 100, 52, "CT", "new", "Coupon")
box("StartNotch", [0, 0, 0], 3, 3, "CT", "cut")
for k, x in enumerate([10, 20, 30, 40]):
    cyl(f"Pilot{k}", [x, 44, 0], f"PILOT_MIN + {k}*STEP", "CT")
for k, x in enumerate([60, 70, 80, 90]):
    cyl(f"Magnet{k}", [x, 44, "CT - MAGNET_DEPTH"], f"MAG_MIN + {k}*STEP", "MAGNET_DEPTH")
for k, x in enumerate([15, 38, 61, 84]):
    c = f"{k}*GB_STEP"
    R = f"(GB_SHAFT_D/2 + {c})"
    h = f"(GB_SHAFT_FLATS/2 + {c})"
    cyl(f"GbBore{k}", [x, 27, 0], f"2*{R}", "CT")
    w = f"2*{R} + 1"
    y0 = f"27 - {R} - 0.5"
    l = "GB_SHAFT_D/2 - GB_SHAFT_FLATS/2 + 0.5"
    box(f"GbFlatL{k}", [f"{x} - {R} - 0.5", y0, 0], l, w, "CT", "join")
    box(f"GbFlatR{k}", [f"{x} + {h}", y0, 0], l, w, "CT", "join")
for k, (x, f) in enumerate([(15, "FIT_PRESS"), (35, "FIT_SLIDE"), (55, "FIT_LOOSE")]):
    s = f"(PEG + 2*{f})"
    box(f"Socket{k}", [f"{x} - {s}/2", f"10 - {s}/2", 0], s, s, "CT", "cut")
box("Peg", [104, 4, 0], "PEG", "PEG", 14, "new", "Peg")
box("ServoPlate", [0, 60, 0], 40, 20, "ST", "new", "ServoSlice")
sw = "(SERVO_W + 2*FIT_SLIDE)"
sd = "(SERVO_D + 2*FIT_SLIDE)"
box("ServoPocket", [f"20 - {sw}/2", f"70 - {sd}/2", 0], sw, sd, "ST", "cut")
cyl("ServoPilotL", ["20 - SERVO_HOLES/2", 70, 0], "SERVO_PILOT", "ST")
cyl("ServoPilotR", ["20 + SERVO_HOLES/2", 70, 0], "SERVO_PILOT", "ST")

scparams.write("fit_coupon", cmds)
