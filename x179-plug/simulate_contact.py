# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Does the car's pin really touch the strands, and how hard? Force balance per contact, plug free to float.

ARMS comes from a 3-D finite-element run of the lids (linear, E = 2000 MPa for cold PETG/ASA): stiffness in N/mm
with the neighbour loaded too, and peak plastic strain in % per mm of travel.
ASSUMED, not measured: brass pins (E = 110 GPa), print error 0.07 mm and pin position 0.05 mm (1 sigma each),
and the strand heights in WIRES, estimated from how loosely or tightly the copper packs into the 0.9 mm groove.
"""
import numpy as np

rng = np.random.default_rng(1)
PAD_GAP, FLOAT, PIN_Z, N = 0.23, 0.20, 5.2, 20000     # PAD_GAP and PIN_Z as in x179_plug.py
ARMS = {2: (1.21, 2.33), 3: (1.23, 2.35), 9: (1.23, 2.35), 10: (1.21, 2.33), 13: (1.44, 1.98), 14: (1.20, 1.63), 20: (2.11, 2.1)}
WIRES = {"22 AWG, 7 strands": (.45, .69), "22 AWG, 19 fine strands": (.42, .60), "24 AWG, single": (.28, .47), "24 AWG, folded double": (.50, .75)}
CEILING, TOP_FACE, TIP_RATIO = 3.39, 2.75, 1.26       # socket roof, arm's outer face, tip travel / pad travel


def run(wire, relax=0.0, print_sd=0.07, pin_soft=1.0, spread=None):
    ns = list(ARMS)
    top = np.array([n <= 11 for n in ns])
    k = np.array([ARMS[n][0] for n in ns])
    kp = pin_soft * 3 * 110e3 * np.array([1.5 if n == 20 else .64 for n in ns]) * .64**3 / 12 / PIN_Z**3
    k = 1 / (1 / k + 1 / kp)
    lo, hi = spread or WIRES[wire]
    d0 = rng.uniform(lo, hi, (N, 7)) - PAD_GAP + rng.normal(0, print_sd, (N, 7)) + rng.normal(0, .05, (N, 7))
    travel = lambda Y: np.clip(d0 + np.where(top, -Y[:, None], Y[:, None]), 0, None)
    a, b = np.full(N, -FLOAT), np.full(N, FLOAT)       # plug drifts until top and bottom rows push equally
    for _ in range(30):
        m = (a + b) / 2
        up = (travel(m) * k * np.where(top, 1, -1)).sum(1) > 0
        a, b = np.where(up, m, a), np.where(up, b, m)
    d = travel((a + b) / 2)
    return d, d * k * (1 - relax), top


def report(label, wire, **kw):
    d, F, top = run(wire, **kw)
    t = d > .02
    strain = d * np.array([ARMS[n][1] for n in ARMS])
    roof = CEILING - TOP_FACE - TIP_RATIO * d[:, [0, 3]]
    print(f"{label:44s}| touches {t.mean()*100:5.1f}% | all 7 {t.all(1).mean()*100:5.1f}% | force median {np.median(F):.2f} N, weakest 5% {np.percentile(F,5):.2f} N"
          f" | strain median {np.median(strain):.1f}%, 99th {np.percentile(strain,99):.1f}% | arm reaches socket roof {(roof < 0).mean()*100:.0f}%")


if __name__ == "__main__":
    for w in WIRES:
        report(w + ", new", w)
        report(w + ", plastic relaxed by half", w, relax=.5)
    w = "22 AWG, 7 strands"
    report("sensitivity: print error doubled", w, print_sd=.14)
    report("sensitivity: strands 0.1 mm flatter", w, spread=(.35, .59))
    report("sensitivity: pins 10x softer", w, pin_soft=.1)
