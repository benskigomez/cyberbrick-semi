"""Shared helper for the scripts/gen_*.py part generators.

Reads the master params/semi_globals.json and turns the values a part needs into SolidCraft
`parameters.add` batch steps, so every generated design carries live, editable parameters.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARAMS_FILE = ROOT / "params" / "semi_globals.json"
UNITLESS = {"SCALE", "REAR_DUALS", "RING_T", "PINION_T", "PD_T", "SIDE_T", "SPIDER_T", "MOTOR_HOLES", "WHEEL_LUGS", "LUG_COUNT"}


def load():
    return json.loads(PARAMS_FILE.read_text(encoding="utf-8"))["params"]


def unit(name):
    if name in UNITLESS:
        return ""
    return " deg" if name.endswith("_DEG") else " mm"


def steps(names, local=None):
    """parameters.add steps for the named globals, then any part-local {name: 'expr'}."""
    p = load()
    out = []
    for n in names:
        prm = {"name": n, "expression": f"{p[n]['value']}{unit(n)}"}
        if n in UNITLESS:
            prm["unit"] = ""   # a bare number would otherwise default to mm
        out.append({"command": "parameters.add", "params": prm})
    for n, e in (local or {}).items():
        out.append({"command": "parameters.add", "params": {"name": n, "expression": e}})
    return out


def write(name, commands):
    path = ROOT / "cad" / "solidcraft" / f"{name}.json"
    path.write_text(json.dumps({"commands": commands}, indent=1), encoding="utf-8")
    print(f"wrote {len(commands)} steps to {path}")
    return path
