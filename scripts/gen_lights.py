"""Lights: cab roof marker bar, rear light bar, 2 LED hub clips
-> cad/solidcraft/lights.json (print plate: marker bar, tail bar, 2 hub clips)
   lights_assembly.json (vehicle-frame fit check: the whole truck, steering at 20 deg, plus the lights)
(run: python -I scripts/gen_lights.py)

Vehicle frame: X forward, Y left, Z up, origin on the ground at the front axle.

Port map (CLAUDE.md section 4): LED 1 -> front hub -> 2 headlights (beads inside the hood) + 2 cab marker
beads; LED 2 -> rear hub -> 2 tail / brake beads. The bead leads are short (lead length VERIFY), so each
hub sits near its light group.

Cab marker bar: classic 5 amber lamps across the roof front, on the flat roof just behind the rounded roof
line, held by 2 x M2.5 x 8 from inside the cab up through the roof into its solid ends (no glue). Inside, a light cavity behind the 5 lens windows; 2 beads stand in pockets under lamps 2 and
4, LED forward, their leads down through 2 holes in the roof (gen_body_cab marker_holes) into the cab.
Fill the windows with amber (translucent print, or clear UV resin tinted amber).

Rear light bar: across the frame end behind the rear crossmember: 2 round red lenses each side with
raised bezels and one bead behind each pair (slid into a pocket from the bar's front face, outboard of the
rails), a blank plate panel in the middle (no text). Mounting like the bumper: brackets on the rails' outer
faces take the rear crossmember's 2 rail screws per side, lengthened to M2.5 x 12; rivet pockets.

LED hub clips: a saddle that pushes down over the rail's top edge (rail 4 + 0.3) with a plate hanging inside
the rail; the hub (6 x 28, its Ø2.7 hole 3 from one end) stands on the plate's inner face, screwed with an
M2.5 x 6 into a blind pilot. Front clip on the right rail under the hood just ahead of the cab (headlight
leads from the front, marker leads down the cab front); rear clip on the left rail ahead of the rear
crossmember's flange.

Prints: marker bar and tail bar on their bottom faces, clips upside down on their bridge. PETG for the clips and
the tail bar, PLA for the marker bar.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scparams
import gen_front_axle as FA
import gen_body_cab as GB
import gen_frame as F

P = FA.P
H = FA.H
E = H.E
NAMES = list(dict.fromkeys(GB.NAMES + [
    "MARKER_BAR_L", "MARKER_BAR_W", "MARKER_BAR_H", "MARKER_BEAD_Y", "TAIL_BAR_W", "TAIL_LAMP_Y", "HUB_CLIP_FRONT_X",
    "HUB_CLIP_REAR_X", "LED_POCKET", "LED_POCKET_DEPTH", "SCREW_PILOT", "SCREW_CLEAR", "RIVET_D", "RIVET_H",
    "RAIL_HOLE_Z", "FIT_LOOSE", "FIT_SLIDE", "BUMPER_BRK_T"]))
cyl, box, X, Y, Z = H.cyl, H.box, H.X, H.Y, H.Z

BEAD = P["LED_POCKET"]                               # 6.4 square
BEAD_T = P["LED_POCKET_DEPTH"]                       # 3.2
ZR = GB.ZR

# ---- cab marker bar ----
MX0, MX1 = GB.marker_x()
MW, MH = P["MARKER_BAR_W"], P["MARKER_BAR_H"]
MZ0, MZ1 = ZR, ZR + MH
MBY = P["MARKER_BEAD_Y"]
LAMP_Y = [-28.0, -14.0, 0.0, 14.0, 28.0]
LAMP_W, LAMP_H = 5.0, 3.5
M_WALL = 1.2
M_POCKET_X = (MX0 + 3.0, MX0 + 3.0 + BEAD_T)
M_CAV = (M_POCKET_X[1], MX1 - M_WALL, -32.0, 32.0, MZ0 + 1.5, MZ1 - 1.5)
M_SCR_Y = (32.0 + MW / 2) / 2                        # roof screws up into the solid bar ends
M_SCR_X = (MX0 + MX1) / 2
M_SCR_DEPTH = 7.0                                    # blind pilot from the bar bottom (M2.5 x 8: 2 roof + 6)
LAMP_Z = (MZ0 + 1.5 + MZ1 - 1.5) / 2

# ---- rear light bar ----
TX1 = F.X_REAR - 0.5                                 # bar front face, 0.5 behind the rail ends
TX0 = TX1 - 8.0
TW = P["TAIL_BAR_W"]
TZ0, TZ1 = F.Z0 - 2, F.Z1 - 2
TLY = P["TAIL_LAMP_Y"]
TLZ = (TZ0 + TZ1) / 2
LENS_D, BEZEL_D, BEZEL_P = 7.0, 10.0, 1.0
LENS_DY = 6.0                                        # lens centres at TLY +- 6
T_CAV = (TX0 + 1.5, TX1 - BEAD_T, TLY - 9.5, TLY + 9.5, TLZ - 5.5, TLZ + 5.5)
PLATE_W, PLATE_H, PLATE_D = 32.0, 14.0, 0.8
BT = P["BUMPER_BRK_T"]
ROUT = F.ROUT
T_BRK_X = sorted(F.END_X["CMRear"])                  # rear crossmember rail screws (x)
TB_X1 = T_BRK_X[1] + 4                               # bracket plate front end
ZH = P["RAIL_HOLE_Z"]
T_RIV = [(x, z) for x, z in F.RIVETS if TX1 - 2 < x < TB_X1 + 2]

# ---- hub clips ----
HUB_W, HUB_L, HUB_HOLE = 6.0, 28.0, 3.0
CLIP_L = 12.0                                        # along x
GAP = P["FIT_SLIDE"] / 2 + 0.05                      # each side of the rail
LEG_T, PLATE_T, BRIDGE_T = 1.6, 4.5, 2.0
CLIP_Z0 = F.Z1 - HUB_L - 2                           # plate bottom
OUT_LEG_Z0 = F.Z1 - 8
PILOT_D = 4.0


def marker_bar():
    nm = "MarkerBar"
    c = [box(f"{nm}Body", MX0, MX1, -MW / 2, MW / 2, MZ0, MZ1, op="new", body=nm)]
    cx0, cx1, cy0, cy1, cz0, cz1 = M_CAV
    c.append(box(f"{nm}Cavity", cx0, cx1, cy0, cy1, cz0, cz1, op="cut", target=nm))
    for s in (1, -1):
        y = s * MBY
        c.append(box(f"{nm}Pocket{'L' if s > 0 else 'R'}", M_POCKET_X[0], M_POCKET_X[1] + 0.5, y - BEAD / 2, y + BEAD / 2,
                     MZ0 - 1, MZ0 + BEAD, op="cut", target=nm))
    for s, sg in (("L", 1), ("R", -1)):
        c.append(cyl(f"{nm}Pilot{s}", [M_SCR_X, sg * M_SCR_Y, MZ0 - 1], Z, P["SCREW_PILOT"], M_SCR_DEPTH + 1,
                     op="cut", target=nm))
    for i, y in enumerate(LAMP_Y):
        c.append(box(f"{nm}Lamp{i}", cx1 - 0.5, MX1 + 1, y - LAMP_W / 2, y + LAMP_W / 2, LAMP_Z - LAMP_H / 2,
                     LAMP_Z + LAMP_H / 2, op="cut", target=nm))
    return nm, c


def tail_bar():
    nm = "TailBar"
    c = [box(f"{nm}Body", TX0, TX1, -TW / 2, TW / 2, TZ0, TZ1, op="new", body=nm)]
    # brackets on the rail outer faces, screws, rivet pockets
    for s, sg in (("L", 1), ("R", -1)):
        y0, y1 = sorted((sg * ROUT, sg * (ROUT + BT)))
        c.append(box(f"{nm}Brk{s}", TX1 - 1, TB_X1, y0, y1, TZ0, F.Z1 - 0.4, target=nm))
        yb = ROUT - 1 if sg > 0 else -ROUT - BT - 1
        for k, x in enumerate(T_BRK_X):
            c.append(cyl(f"{nm}Scr{s}{k}", [x, yb, ZH], Y, P["SCREW_CLEAR"], BT + 2, op="cut", target=nm))
        for k, (x, z) in enumerate(T_RIV):
            d, h = P["RIVET_D"] + 0.8, P["RIVET_H"] + 0.4
            base = [x, ROUT - 1, z] if sg > 0 else [x, -ROUT - h, z]
            c.append(cyl(f"{nm}Riv{s}{k}", base, Y, d, h + 1, op="cut", target=nm))
    # lamps: bezels, light cavity, lens holes, bead pocket from the front face
    for s, sg in (("L", 1), ("R", -1)):
        for k, dy in enumerate((-LENS_DY, LENS_DY)):
            y = sg * (TLY + dy)
            c.append(cyl(f"{nm}Bezel{s}{k}", [TX0 + 0.5, y, TLZ], Xn, BEZEL_D, BEZEL_P + 0.5, target=nm))
        cx0, cx1, cy0, cy1, cz0, cz1 = T_CAV
        ya, yb = sorted((sg * cy0, sg * cy1))
        c.append(box(f"{nm}Cavity{s}", cx0, cx1, ya, yb, cz0, cz1, op="cut", target=nm))
        for k, dy in enumerate((-LENS_DY, LENS_DY)):
            y = sg * (TLY + dy)
            c.append(cyl(f"{nm}Lens{s}{k}", [cx0 + 0.5, y, TLZ], Xn, LENS_D, cx0 - TX0 + BEZEL_P + 2, op="cut", target=nm))
        y = sg * TLY
        c.append(box(f"{nm}Pocket{s}", TX1 - BEAD_T - 0.5, TX1 + 1, y - BEAD / 2, y + BEAD / 2, TLZ - BEAD / 2,
                     TLZ + BEAD / 2, op="cut", target=nm))
    # blank plate panel (no text)
    c.append(box(f"{nm}Plate", TX0 - 1, TX0 + PLATE_D, -PLATE_W / 2, PLATE_W / 2, TLZ - PLATE_H / 2, TLZ + PLATE_H / 2,
                 op="cut", target=nm))
    return nm, c


Xn = [-1, 0, 0]


def hub_clip(nm, xc, sg):
    """Saddle over the rail top (rail y RIN..ROUT on side sg), hub plate hanging inside the rail."""
    x0, x1 = xc - CLIP_L / 2, xc + CLIP_L / 2
    rin, rout = F.RIN, F.ROUT
    yi0, yi1 = rin - GAP - PLATE_T, rin - GAP                # inner plate (|y|)
    yo0, yo1 = rout + GAP, rout + GAP + LEG_T                 # outer leg
    z_top = F.Z1 + BRIDGE_T

    def yb(a, b):
        return sorted((sg * a, sg * b))

    c = [box(f"{nm}Bridge", x0, x1, *yb(yi0, yo1), F.Z1, z_top, op="new", body=nm),
         box(f"{nm}Plate", x0, x1, *yb(yi0, yi1), CLIP_Z0, F.Z1, target=nm),
         box(f"{nm}Leg", x0, x1, *yb(yo0, yo1), OUT_LEG_Z0, F.Z1, target=nm)]
    # hub pilot: blind, from the plate's inner face, at the hub hole (3 from the hub's top end)
    zp = F.Z1 - 1 - HUB_HOLE
    ys = sg * yi0 - (sg * 1.0)                              # start just inside the inner face
    base_y = min(ys, ys + sg * (PILOT_D + 1))
    c.append(cyl(f"{nm}Pilot", [xc, base_y, zp], Y, P["SCREW_PILOT"], PILOT_D + 1, op="cut", target=nm))
    return c


def parts():
    _, mc = marker_bar()
    _, tc = tail_bar()
    fc = hub_clip("HubClipF", P["HUB_CLIP_FRONT_X"], -1)
    rc = hub_clip("HubClipR", P["HUB_CLIP_REAR_X"], 1)
    return mc + tc + fc + rc


def cab_screws():
    """Marker bar screws up through the cab roof (gen_body_cab cuts the clearance holes)."""
    return [(f"Mkr{s}", [M_SCR_X, sg * M_SCR_Y, ZR - GB.T], [0, 0, 1]) for s, sg in (("L", 1), ("R", -1))]


def checks():
    # marker bar on the flat roof, lamps inside the cavity, beads over the roof holes
    assert MX1 < GB.A0[0] and MW / 2 < GB.HW - GB.R - 2
    for y in LAMP_Y:
        assert M_CAV[2] <= y - LAMP_W / 2 and y + LAMP_W / 2 <= M_CAV[3]
    assert M_SCR_Y - P["SCREW_PILOT"] / 2 > M_CAV[3] + 1 and M_SCR_Y + P["SCREW_PILOT"] / 2 < MW / 2 - 1
    assert M_SCR_DEPTH < MH - 1 and abs(M_SCR_Y) - 2.4 > 25 + 0.5      # head clear of the cab's magnet columns
    assert M_CAV[4] <= LAMP_Z - LAMP_H / 2 and LAMP_Z + LAMP_H / 2 <= M_CAV[5] and MZ0 + BEAD < MZ1 - 0.8
    for x0, x1, y0, y1 in GB.marker_holes():
        assert x0 >= M_POCKET_X[0] - 1 and x1 <= M_CAV[1] and min(abs(y0), abs(y1)) < MBY < max(abs(y0), abs(y1))
    # tail bar: lamps outboard of the brackets, inside the bar; plate panel clear of the lamps; pockets reachable
    assert TLY - 9.5 > ROUT + BT + 1 and TLY + LENS_DY + BEZEL_D / 2 < TW / 2 - 1
    assert PLATE_W / 2 < TLY - LENS_DY - BEZEL_D / 2 - 1 and TLZ + 5.5 < TZ1 - 1 and TLZ - 5.5 > TZ0 + 1
    assert TB_X1 < -(P["WHEELBASE"] + P["TANDEM_SPACING"] / 2) - P["TIRE_OD"] / 2 - 3
    # hub clips: hub on the plate (28 long down from the rail top)
    assert F.Z1 - CLIP_Z0 >= HUB_L + 1
    assert 2 * TW <= 4 * P["PRINT_BED"]


def plate():
    checks()
    c = parts()
    mv = lambda b, m: {"command": "solid.move", "params": {"bodies": [b], "matrix": m, "name": f"{b}ToBed"}}
    # marker bar on its bottom face: x' = -y + 50, y' = x - MX0 + 10, z' = z - MZ0  (det +1: [[0,-1,0],[1,0,0],[0,0,1]])
    c.append(mv("MarkerBar", [0, -1, 0, 10 + MW / 2, 1, 0, 0, 10 - MX0, 0, 0, 1, -MZ0]))
    # tail bar on its bottom face, below the marker bar: x' = -y + ..., y' = x - TX0 + 30
    c.append(mv("TailBar", [0, -1, 0, 10 + TW / 2, 1, 0, 0, 35 - TX0, 0, 0, 1, -TZ0]))
    # clips upside down on the bridge top (legs and plate rise straight up): (x, y, z) -> (x + tx, -y + ty, -z + Z1 + 2)
    xr, xf = P["HUB_CLIP_REAR_X"], P["HUB_CLIP_FRONT_X"]
    zt = F.Z1 + BRIDGE_T
    c.append(mv("HubClipR", [1, 0, 0, 160 - xr, 0, -1, 0, 120, 0, 0, -1, zt]))      # left rail: y 26..37 -> 83..94
    c.append(mv("HubClipF", [1, 0, 0, 180 - xf, 0, -1, 0, 60, 0, 0, -1, zt]))       # right rail: y -37..-26 -> 86..97
    return c


def assembly():
    import json
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad" / "solidcraft" / "derived"))
    import gen_electronics_bay as EB, gen_hood as GH, gen_bumper as BU, gen_fuel_tank as TK, gen_step_box as SB
    import gen_air_cleaner as AC, gen_exhaust as EX, gen_mirrors as MI
    fa = FA.assembly(20.0)
    return (EB.assembly() + fa + GB.body()[1] + GH.parts()[0] + GH.pads()[0] + BU.bumper()[1] + TK.tanks()[0]
            + SB.parts() + AC.parts()[0] + EX.parts() + MI.parts() + parts())


def all_names():
    import gen_bumper as BU, gen_fuel_tank as TK, gen_air_cleaner as AC, gen_exhaust as EX, gen_mirrors as MI
    return list(dict.fromkeys(NAMES + BU.NAMES + TK.NAMES + AC.NAMES + EX.NAMES + MI.NAMES))


def main():
    c = plate()
    scparams.write("lights", scparams.steps(NAMES) + c)
    scparams.write("lights_assembly", scparams.steps(all_names()) + assembly())
    print(f"marker bar x {MX0:.2f}..{MX1:.2f}, y +-{MW / 2}, z {MZ0}..{MZ1}; tail bar x {TX0}..{TX1}, y +-{TW / 2}, "
          f"z {TZ0}..{TZ1}, screws x {T_BRK_X}, rivets {T_RIV}; hub clips x {P['HUB_CLIP_FRONT_X']} (right rail), "
          f"{P['HUB_CLIP_REAR_X']} (left rail), plate z {CLIP_Z0}..{F.Z1}")


if __name__ == "__main__":
    main()
