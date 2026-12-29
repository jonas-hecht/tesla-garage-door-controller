# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Plugs the assembly into a model of the car's socket (traced from Tesla's K30M31014 face drawing)."""
import sys
from x179_plug import *

DEPTH = 18.0                                # assumed; the whole mating plug is only 21 long
S = 53.43                                   # drawing pixels per mm at 1800 px width
px = lambda x: (x - 914.6) / S
py = lambda y: 1.5 + (566 - y) / S
ok = True


def say(name, good, info):
    global ok
    ok &= bool(good)
    print(("PASS " if good else "FAIL ") + name + ": " + info)


vol = lambda a, b: sum((s.volume for s in (a & b).solids()), 0.0) if (a & b) else 0.0

# innermost (tightest) linework of the socket; ribs and side lugs at their widest
cavity = box(px(124), px(1705), py(465), py(869), -1, DEPTH) + box(px(696), px(1133), py(369), py(466), -1, DEPTH)
ribs = [box(px(a), px(b), py(709), py(910), 0, DEPTH) for a, b in ((629, 730), (1099, 1200))]
lugs = [box(px(106), px(151), py(472), py(727), 0, DEPTH), box(px(1678), px(1724), py(472), py(727), 0, DEPTH)]
shell = box(px(31), px(1799), py(223), py(962), 0, DEPTH) - cavity + ribs + lugs

def pins(length):
    # straight from the drawing's own hole centres, not from the plug model
    A = [1384.7, 1267.2, 1149.6, 1032.1, 914.6, 797.1, 679.6, 562.0, 444.5]
    P = {n + 2: (x, 566) for n, x in enumerate(A)}
    P |= {13: (1384.7, 726), 14: (1267.2, 726), 15: (1032.1, 726), 16: (914.6, 726), 17: (797.1, 726), 18: (562, 726), 19: (444.5, 726)}
    P |= {1: (1545, 556), 11: (284.4, 556), 12: (1545, 727.3), 20: (284.4, 727.3)}
    return {n: box(px(x) - pin_w(n) / 2, px(x) + pin_w(n) / 2, py(y) - .32, py(y) + .32, -1, length) for n, (x, y) in P.items()}

ps = parts()
for k, p in ps.items():
    v = vol(p, shell)
    say(f"socket vs {k}", v < 1e-6, f"overlap {v:.4f} mm3, gap {p.distance_to(shell):.2f} mm")
names = list(ps)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        v = vol(ps[a], ps[b])
        say(f"{a} vs {b}", v < 1e-6, f"overlap {v:.4f} mm3")
pp = pins(8.0)
for n, p in pp.items():
    v = vol(p, ps["core"])
    lidpart = ps["lid_top" if side(n) > 0 else "lid_bottom"]
    w = lidpart & p
    gap = p.distance_to(lidpart)
    say(f"pin {n} ({'live' if n in LIVE else 'dummy'})", v < 1e-6 and not w, f"overlap {v:.4f}, gap to lid {gap:.2f} mm")
for n in LIVE:
    (x, y), s, g = CAV[n], side(n), GROOVE / 2
    l, z1 = ps["lid_top" if s > 0 else "lid_bottom"], root_z(n)
    a, b = insul_span(n)
    hook = vol(box(x - g, x + g, s, s * 5, SLOT_Z + 0.05, TIP_Z - 0.05), l)
    lay = vol(box(x - g, x + g, s, s * (pin_out(n) + 0.2), SLOT_Z, z1 + 0.5), l) + vol(box(a + .21, b - .21, s, s * 1.7, z1 + 0.5, 36), l)
    say(f"wire {n} can be laid in from the open side and hooked", hook + lay < 1e-6, f"blocked {hook + lay:.4f} mm3")
    wire = box(x - g, x + g, s * (pin_out(n) - 0.1), s * (pin_out(n) + 0.45), TIP_Z, z1)
    for k in LIVE:
        if k > n and side(k) == s and abs(CAV[k][0] - x) < 2.3:
            cut = box(x, CAV[k][0], s * (pin_out(n) - 0.05), s * (pin_out(n) + 0.45), TIP_Z + 1, z1) & l
            say(f"walls between wires {n} and {k}", len(cut.solids()) >= 2, f"{len(cut.solids())} separate walls")
flip = Rot(0, 0, 180)
say("cannot be plugged in upside down", vol(flip * ps["core"], shell) > 1, f"blocked by {vol(flip*ps['core'], shell):.0f} mm3 overlap")
g = gauge()
say("gauge in socket", vol(g, shell) < 1e-6 and all(vol(p, g) < 1e-6 for p in pp.values()), f"gap {g.distance_to(shell):.2f} mm")
sys.exit(not ok)
