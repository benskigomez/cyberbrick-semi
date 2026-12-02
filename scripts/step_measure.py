"""Measure a STEP file: overall bounding box + cylindrical features (holes/shafts/bosses).

Usage: python3 -I step_measure.py <file.step> [--min-r 0.4] [--max-r 12]
Prints bbox (mm) and a de-duplicated list of cylinders: radius, axis, center, length, hole/boss.
"""
import sys, math, argparse
from collections import defaultdict
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps


def load(path):
    r = STEPControl_Reader()
    if r.ReadFile(path) != IFSelect_RetDone:
        raise SystemExit(f"cannot read {path}")
    r.TransferRoots()
    return r.OneShape()


def bbox(shape):
    b = Bnd_Box()
    BRepBndLib.Add_s(shape, b, True)
    lo, hi = b.CornerMin(), b.CornerMax()
    return (lo.X(), lo.Y(), lo.Z()), (hi.X(), hi.Y(), hi.Z())


def cylinders(shape, min_r, max_r):
    out = defaultdict(lambda: {"len": 0.0, "n": 0})
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face(ex.Current())
        s = BRepAdaptor_Surface(f)
        if s.GetType() == GeomAbs_Cylinder:
            c = s.Cylinder()
            r = c.Radius()
            if min_r <= r <= max_r:
                ax = c.Axis().Direction()
                d = tuple(round(abs(v), 2) for v in (ax.X(), ax.Y(), ax.Z()))
                fb0, fb1 = bbox(f)
                loc = c.Axis().Location()
                ctr = (round(loc.X(), 2), round(loc.Y(), 2), round(loc.Z(), 2))
                # project out the axis component so coaxial faces merge
                axis = max(range(3), key=lambda i: d[i])
                key_ctr = tuple(ctr[i] if i != axis else 0 for i in range(3))
                span = fb1[axis] - fb0[axis]
                # hole if face normal points toward axis (reversed orientation on outward solid)
                hole = f.Orientation() == TopAbs_REVERSED
                k = (round(r, 3), "XYZ"[axis] if max(d) > 0.99 else str(d), key_ctr, hole)
                out[k]["len"] = max(out[k]["len"], span)
                out[k]["n"] += 1
                out[k]["lo"] = min(out[k].get("lo", 1e9), fb0[axis])
                out[k]["hi"] = max(out[k].get("hi", -1e9), fb1[axis])
        ex.Next()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--min-r", type=float, default=0.4)
    ap.add_argument("--max-r", type=float, default=20)
    ap.add_argument("--no-cyl", action="store_true")
    a = ap.parse_args()
    sh = load(a.path)
    (x0, y0, z0), (x1, y1, z1) = bbox(sh)
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(sh, p)
    print(f"FILE {a.path}")
    print(f"BBOX min=({x0:.2f},{y0:.2f},{z0:.2f}) max=({x1:.2f},{y1:.2f},{z1:.2f})")
    print(f"SIZE X={x1-x0:.2f} Y={y1-y0:.2f} Z={z1-z0:.2f}  volume={p.Mass():.0f} mm3")
    if a.no_cyl:
        return
    cyl = cylinders(sh, a.min_r, a.max_r)
    print("CYLINDERS (dia, axis, center[axis zeroed], axial range, kind):")
    for (r, ax, c, hole), v in sorted(cyl.items(), key=lambda kv: (kv[0][1], kv[0][0], kv[0][2])):
        print(f"  D={2*r:6.2f} axis={ax} at={c} range=[{v['lo']:.2f},{v['hi']:.2f}] {'HOLE' if hole else 'boss/shaft'} x{v['n']}")


if __name__ == "__main__":
    main()
