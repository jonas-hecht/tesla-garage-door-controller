# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Parametric printable pigtail plug for Tesla connector X179 (vehicle half: KSE K30M31014).

Frame: Z = depth into the plug from its mating face, Y = up (row 1-11 on top),
X = towards cavity 1. Seen from the mating face cavity 1 is therefore on the LEFT.

Why these numbers: hole positions come from Tesla's face drawings, scaled so the plug is
30.0 mm wide as in Sumitomo's catalogue for the equivalent TS 16+4-way pair. The drawings
give no depth, so nothing on the first NOSE mm is wider than the nose: it bottoms out by itself.
The car's pins are far stiffer than printed plastic, so the wire rides on the spring arm and is
pushed against the pin; a groove as wide as the pin keeps the strands from slipping out sideways.
OUT is as thick as the socket allows once the arms are bent outwards.

Run: python x179_plug.py  -> print/*.stl, step/*.step
"""
from pathlib import Path
from build123d import *

LIVE = [2, 3, 9, 10, 13, 14, 20]   # cavities that get a wire contact

PITCH, YA, YB = 2.2, 1.5, -1.5
BLADE_X, YA_BL, YB_BL = 11.8, 1.68, -1.52
PIN, BLADE = 0.64, (1.5, 0.64)

FIT = 0.10                      # part-to-part clearance per side
PAD_GAP = 0.23                  # pin to arm pad at rest: smaller = more contact force
ARM = {1: 7.5, -1: 9.0}         # spring length, top / bottom lid
OUT = {1: 2.75, -1: 3.1}        # outer face of the lids
CORE_Y = 1.05                   # half thickness of the core slab
PAD_Z, TIP_Z, SLOT_Z = 5.2, 3.7, 3.1
GROOVE, RAIL, RAIL_Y = 0.90, 0.42, 1.6
INS_Y, INS_CORE = 2.3, 0.75     # insulation groove, lid side / core side
NOSE, BODY_END, TAIL_END = 20.0, 36.0, 45.0
TOP, BOT = 3.1, -4.0            # nose envelope
W_UP, W_LOW, Y_STEP = 13.9, 14.6, -1.9
PLATE = 1.6                     # front plate thickness
EAR_X, SCREW_X, SCREW_Z = 20.5, 16.5, 29.5
RIB_X, RIB_W, RIB_Y = 4.4, 2.3, -1.0   # slots for the car's two polarising ribs


def cavities():
    c = {1: (BLADE_X, YA_BL), 11: (-BLADE_X, YA_BL), 12: (BLADE_X, YB_BL), 20: (-BLADE_X, YB_BL)}
    c.update({n: ((6 - n) * PITCH, YA) for n in range(2, 11)})
    c.update({n: (x * PITCH, YB) for n, x in {13: 4, 14: 3, 15: 1, 16: 0, 17: -1, 18: -3, 19: -4}.items()})
    return c


CAV = cavities()
is_blade = lambda n: n in (1, 11, 12, 20)
side = lambda n: 1 if n <= 11 else -1
pin_w = lambda n: BLADE[0] if is_blade(n) else PIN
groove_w = lambda n: 1.76 if is_blade(n) else GROOVE
insul_w = lambda n: 1.75
pin_out = lambda n: abs(CAV[n][1]) + PIN / 2      # distance of the pin's outer face from the mid plane
root_z = lambda n: PAD_Z + ARM[side(n)]


def insul_span(n):
    """X range of the insulation groove, kept 0.4 mm clear of the rib slots."""
    x, h = CAV[n][0], insul_w(n) / 2
    a, b = x - h, x + h
    for c in (RIB_X, -RIB_X):
        lo, hi = c - RIB_W / 2 - 0.4, c + RIB_W / 2 + 0.4
        if side(n) < 0 and a < hi and b > lo:
            a, b = (hi, b) if x > c else (a, lo)
    return a, b


def box(x0, x1, y0, y1, z0, z1):
    (x0, x1), (y0, y1), (z0, z1) = sorted((x0, x1)), sorted((y0, y1)), sorted((z0, z1))
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def prism_x(pts, x0, x1):
    """Extrude a (z, y) polygon along X."""
    f = make_face(Polyline(*[(x0, y, z) for z, y in pts], close=True))
    return extrude(f, amount=abs(x1 - x0), dir=(1 if x1 > x0 else -1, 0, 0))


def nose_outline(z0, z1):
    s = box(-W_UP, W_UP, Y_STEP, TOP, z0, z1) + box(-W_LOW, W_LOW, BOT, Y_STEP, z0, z1)
    return s - rib_slots(z0 - 1, z1 + 1)


def rib_slots(z0, z1):
    return Part() + [box(s * RIB_X - RIB_W / 2, s * RIB_X + RIB_W / 2, BOT - 1, RIB_Y, z0, z1) for s in (1, -1)]


def pin_holes(depth, clear=0.36, lead=0.35):
    out = []
    for n, (x, y) in CAV.items():
        w, h = pin_w(n) + clear, PIN + clear
        out.append(box(x - w / 2, x + w / 2, y - h / 2, y + h / 2, -1, depth))
        out.append(loft([Pos(x, y, 0) * Rectangle(w + 2 * lead, h + 2 * lead), Pos(x, y, 2 * lead) * Rectangle(w, h)]))
    return Part() + out


def core():
    plate = nose_outline(0, PLATE)
    plate = chamfer(plate.faces().sort_by(Axis.Z)[0].outer_wire().edges(), 0.5)
    c = plate + box(-W_UP, W_UP, -CORE_Y, CORE_Y, PLATE, NOSE + 1)
    for s in (1, -1):
        c -= prism_x([(PLATE, s * (CORE_Y - 0.2)), (PLATE + 0.8, s * CORE_Y), (PLATE, s * (CORE_Y + 0.1))], -13.2, 13.2)
        c += box(s * 13.5, s * W_UP, BOT, 0, PLATE - 0.1, NOSE) + box(s * 13.5, s * W_LOW, BOT, Y_STEP, PLATE - 0.1, NOSE)
    # 45-degree undercuts that trap the front edge of each lid
    c += prism_x([(PLATE - 0.1, 2.0), (PLATE, 2.0), (PLATE + 1.1, TOP), (PLATE - 0.1, TOP)], -13.0, 13.0)
    c += prism_x([(PLATE - 0.1, -2.0), (PLATE, -2.0), (PLATE + 1.1, -3.1), (PLATE + 1.1, BOT), (PLATE - 0.1, BOT)], -13.6, 13.6)
    ears = Polyline((-W_UP, NOSE), (W_UP, NOSE), (EAR_X, NOSE + EAR_X - W_UP), (EAR_X, BODY_END),
                    (-EAR_X, BODY_END), (-EAR_X, NOSE + EAR_X - W_UP), close=True)
    c += extrude(make_face(Plane.XZ * ears), amount=CORE_Y, both=True)
    c += box(-9, 9, -CORE_Y, CORE_Y, BODY_END, TAIL_END)
    for s in (1, -1):
        c -= box(s * 7, s * 10, -3, 3, BODY_END + 2.5, BODY_END + 6.7)
        c -= Pos(s * SCREW_X, 0, SCREW_Z) * Rot(90, 0, 0) * Cylinder(1.7, 20)
    c -= rib_slots(-1, NOSE)
    c -= pin_holes(PLATE + 0.01)
    for n in LIVE:
        s, (a, b) = side(n), insul_span(n)
        c -= box(a, b, s * INS_CORE, s * 3, root_z(n) + 0.3, BODY_END + 1)
        h = s * INS_CORE
        c += prism_x([(24.6, h - s * 0.1), (24.6, h), (25.4, h + s * 0.55), (26.6, h + s * 0.55), (27.4, h), (27.4, h - s * 0.1)], a, b)
    return c


def lid(s):
    """s=+1 top lid (row 1-11), s=-1 bottom lid (row 12-20). Everything faces the core, so it prints on its outer face."""
    o, z0 = OUT[s], PLATE + 0.12
    half = W_UP if s > 0 else 13.5 - FIT
    prof = [(z0, CORE_Y), (z0, 2.0), (z0 + o - 2.0, o), (NOSE + 2, o), (NOSE + 2, CORE_Y)]
    l = prism_x([(z, s * y) for z, y in prof], -half, half)
    l += box(-EAR_X, EAR_X, s * CORE_Y, s * o, NOSE + 1, BODY_END)
    for q in (1, -1):
        l -= Pos(q * SCREW_X, 0, SCREW_Z) * Rot(90, 0, 0) * Cylinder(1.7, 20)
    if s < 0:
        l -= rib_slots(-1, NOSE)
    for n in (n for n in CAV if side(n) == s):
        x, w = CAV[n][0], pin_w(n) / 2 + 0.2
        l -= box(x - w, x + w, s, s * (pin_out(n) + 0.22), 0, SLOT_Z + 0.1 if n in LIVE else 12)
    for n in (n for n in LIVE if side(n) == s):
        x, m, g, zr = CAV[n][0], pin_out(n), groove_w(n) / 2, root_z(n)
        e = g + RAIL
        for q in (1, -1):
            near = any(k in LIVE and k != n and side(k) == s and 0 < q * (CAV[k][0] - x) < 2.3 for k in CAV)
            l -= box(x + q * e, x + q * (e + (0.5 if near else 0.4)), s, s * 5, SLOT_Z, zr)
        l -= box(x - e - 0.4, x + e + 0.4, s, s * 5, SLOT_Z, TIP_Z)
        l -= box(x - e, x + e, s, s * RAIL_Y, SLOT_Z, zr)
        l -= box(x - g, x + g, s, s * (m + 0.5), SLOT_Z, zr + 0.6)
        pad = lambda y: [(PAD_Z - 1.2, s * (m + 0.55)), (PAD_Z - 1.2, s * (m + 0.5)), (PAD_Z - 0.6, s * y), (PAD_Z + 0.6, s * y),
                         (PAD_Z + 1.2, s * (m + 0.5)), (PAD_Z + 1.2, s * (m + 0.55))]
        l += prism_x(pad(m + PAD_GAP), x - g, x + g)
        if is_blade(n):
            for q in (1, -1):
                l += prism_x(pad(m + 0.03), min(x + q * GROOVE / 2, x + q * g), max(x + q * GROOVE / 2, x + q * g))
        for q in (1, -1):   # flared entrance so an off-centre pin slides in
            f = make_face(Polyline((x + q * (g - 0.05), s * 1.4, TIP_Z - 0.1), (x + q * (g + 0.24), s * 1.4, TIP_Z - 0.1), (x + q * (g - 0.05), s * 1.4, TIP_Z + 1.2), close=True))
            l -= extrude(f, amount=m + 0.08 - 1.4, dir=(0, s, 0))
        a, b = insul_span(n)
        l -= box(a, b, s, s * INS_Y, zr + 0.3, BODY_END + 1)
        if b - a > 1.6:
            for u, v in ((a, a + 0.2), (b - 0.2, b)):
                l += box(u, v, s * 1.3, s * INS_Y, 16, 18)
        for z in (22.6, 29.4):
            l += prism_x([(z - 0.9, s * (INS_Y + 0.05)), (z - 0.4, s * 1.75), (z + 0.4, s * 1.75), (z + 0.9, s * (INS_Y + 0.05))], a, b)
    for x, t in ((12, "1"), (-12, "11")) if s > 0 else ((11.7, "12"),):
        pl = Plane((x, s * o, 16.6), x_dir=(s, 0, 0), z_dir=(0, s, 0))
        l -= extrude(pl * Text(t, font_size=2.8, font_style=FontStyle.BOLD), amount=-0.3)
    return l


def bar(s=1):
    """Clamp bar; both are the same print, s only places it on the top or bottom lid."""
    y = OUT[s]
    b = box(-EAR_X, EAR_X, y, y + 4.6, 21.5, BODY_END)
    b = chamfer(b.faces().sort_by(Axis.Y)[-1].edges(), 1.0)
    for q in (1, -1):
        b -= Pos(q * SCREW_X, 0, SCREW_Z) * Rot(90, 0, 0) * Cylinder(1.7, 40)
        hexa = Plane((q * SCREW_X, y + 1.6, SCREW_Z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * RegularPolygon(5.8 / 2, 6, major_radius=False)
        b -= extrude(hexa, amount=5)
    return b if s > 0 else Rot(0, 0, 180) * b


def gauge():
    """Go/no-go piece: checks scale, polarity, and that the pins reach the contacts (>= 6.5 mm)."""
    g = nose_outline(0, 6.5)
    g = chamfer(g.faces().sort_by(Axis.Z)[0].outer_wire().edges(), 0.5) - pin_holes(7)
    for s in (1, -1):
        g += box(s * 13.1, s * W_UP, Y_STEP, TOP, 6, 24) + box(s * 13.1, s * W_LOW, BOT, Y_STEP, 6, 24)
    return g - box(13.6, 15, 0, 1.2, 8, 24)


def parts():
    return {"core": core(), "lid_top": lid(1), "lid_bottom": lid(-1), "clamp_top": bar(1), "clamp_bottom": bar(-1)}


def on_bed(p, name):
    r = {"lid_top": Rot(-90, 0, 0), "lid_bottom": Rot(90, 0, 0), "clamp_top": Rot(90, 0, 0)}.get(name, Rot(0, 0, 0))
    p = r * p
    bb = p.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * p


if __name__ == "__main__":
    here = Path(__file__).parent
    ps = parts()
    out = {k: v for k, v in ps.items() if k != "clamp_bottom"} | {"fit_gauge": gauge()}
    for k, v in out.items():
        fn = {"clamp_top": "clamp_bar_print_2x"}.get(k, k)
        export_stl(on_bed(v, k), str(here / "print" / f"{fn}.stl"), tolerance=0.01, angular_tolerance=0.2)
        print(k, "solids", len(v.solids()), "valid", v.is_valid, "vol", round(v.volume), "bbox", v.bounding_box().size)
    export_step(Compound(children=[Compound(label=k, children=v.solids()) for k, v in ps.items()]), str(here / "step" / "x179_plug_assembly.step"))
