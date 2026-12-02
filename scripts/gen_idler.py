"""Tandem idler gear -> cad/solidcraft/idler.json  (run: python -I scripts/gen_idler.py)

IDLER_T-tooth involute spur gear, module GEAR_M (the official Truck's gear module), meshing with
the OFFICIAL 16T diff ring gears on both rear axles. It turns on a 3 mm steel pin pressed into
the cheeks of the fifth-wheel crossmember (gen_crossmembers.py) at the tandem center, 4.26 above
the axle line, so axle 2's ring gear turns the same way as axle 1's.

Modeled in PRINT orientation: flat on the bed, axis = Z, centered on the origin.
The teeth come from SolidCraft's shaft_spline (involute) command with a standard addendum
(1 m) and dedendum (1.25 m). Print in PETG, 0.12 mm layers for clean flanks.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams

NAMES = ["GEAR_M", "IDLER_T", "IDLER_W", "IDLER_PA_DEG", "IDLER_TOOTH_CLR", "IDLER_BORE"]
cmds = scparams.steps(NAMES)
cmds += [
    {"command": "shaft_spline.insert", "params": {
        "type": "involute", "teeth": "IDLER_T", "module": "GEAR_M", "pressure_angle": "IDLER_PA_DEG",
        "addendum": 1, "dedendum": 1.25, "length": "IDLER_W", "side_clearance": "IDLER_TOOTH_CLR",
        "tip_clearance": "0.25 mm", "make": "shaft", "name": "IdlerTeeth", "body_name": "Idler"}},
    {"command": "solid.cylinder", "params": {
        "diameter": "IDLER_BORE", "height": "IDLER_W", "base": [0, 0, 0], "axis": [0, 0, 1],
        "operation": "cut", "name": "IdlerBore", "targets": ["Idler"]}},
]
scparams.write("idler", cmds)

P = {k: p["value"] for k, p in scparams.load().items()}
tip = P["GEAR_M"] * (P["IDLER_T"] + 2)
# tooth volume isn't hand-computable; 2417.157 is the measured 20T / m1.25 / 5 wide / 0.1 clearance
# body (2026-12-02 scratch build). Only valid for those values.
bore = math.pi * (P["IDLER_BORE"] / 2) ** 2 * P["IDLER_W"]
print(f"expect: 1 body, volume {2417.157 - bore:.3f} (for 20T m1.25 w5 clr0.1), "
      f"bbox [{-tip / 2}, {-tip / 2}, 0] - [{tip / 2}, {tip / 2}, {P['IDLER_W']}]")
