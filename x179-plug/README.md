# X179 printable pigtail plug (Tesla Model 3)

Connects the [garage door controller](../README.md) to the car. Mates with the car's 20-way X179 (KSE K30M31014, male pins). **Untested in a car: print the fit gauge first.**

> **Prototype.** Contact is simulated, not proven: test continuity before it goes near the car, and do not leave it
> installed long term. Printed springs lose force over time, faster in a hot car.

![Assembled and exploded view](preview.png)

## Pins (Tesla reference, prog-333)
| Cavity | Signal | Car wire |
|---|---|---|
| 2 / 3 | Party CAN + / - | YE-LTBU / YE |
| 9 / 10 | Vehicle (body) CAN + / - | BN-WH / BN |
| 13 / 14 | Chassis CAN + / - | DKGN-WH / GN |
| 20 | Ground | BK |

The garage door controller only needs 9, 10 and 20 ([wiring](../docs/wiring.svg)). The contact simulation assumes all seven are wired.

There is no 12 V on this version. Pin use differs between builds, so check with a multimeter.
Looking at the plug's mating face with row 1-11 on top, cavity 1 is top LEFT.

## Print
0.4 mm nozzle, 0.15 mm layers, no supports, parts already oriented. ASA/ABS or PETG, not PLA (hot car, creep).
Core: 3 walls, brim, slow; it stands on its mating face. Clamp bar: print two.

### Fit gauge on a Bambu Lab P1S
1. Open `print/fit_gauge.stl` and keep its orientation (pin holes on the bed).
2. **Set elephant foot compensation to 0.** The walls between the pin holes are only 0.5 mm wide on the bed, and the
   compensation makes them thinner still.
3. Set the wall generator to Arachne.
4. Use the 0.4 mm nozzle and layers around 0.16 mm.
5. Leave supports off.
6. Add an outer brim. After printing, trim it cleanly, including from the two rib slots.
7. Before printing, check in the first-layer preview that the walls between the holes are there.

## Hardware
2x M3x12 socket-head screws, 2x M3 nuts, one cable tie up to 3.6 mm wide.
Wire: 0.35 mm2 / 22 AWG stranded, insulation 1.3-1.5 mm. Strip 24 AWG twice as long and fold it double; single it is too thin.
Do not tin the ends.

## Fit gauge
Unplug nothing else; push it into X179 with the two bottom slots over the socket's ribs.
- It must slide in by hand. If it does not, measure and adjust before printing the rest.
- Pin tips must reach the back of the 6.5 mm block. If they do not, the contacts will not reach.

## Assemble
The wires go into the **lids**, not the core. Work with a lid lying on its flat outer face, grooves up.
1. Check that every spring arm moves freely; clear the slots around it with a blade if needed.
2. Strip 13 mm (top lid) or 14.5 mm (bottom lid) and twist the strands.
3. Lay the wire in its groove, press the insulation between the two small pads, and hook the last 1.5 mm of strands
   down through the slot in front of the arm. Trim them flush with the lid's outer face. No strand may leave its groove.
4. Tip the core's front lip over the lid's bevelled edge and close it. Turn over and do the other lid the same way.
   "1/11" is the top lid, "12" the bottom lid.
5. Add both clamp bars, screws and nuts; tighten until the lids sit flat. Cable-tie all wires to the tail.
6. Slide a spare 0.64 mm square pin into each wired hole. It must enter without pushing the strands back.
   Check continuity on every wire and no connection between any two wires, while wiggling them.

## Change it
`x179_plug.py` (build123d): `LIVE` picks the wired cavities; `FIT` and `PAD_GAP` tune the fit.
A smaller `PAD_GAP` presses harder. If you change the arms, the stiffness values in `simulate_contact.py` no longer apply.
Then run `python x179_plug.py`, `python check_fit.py` and `python simulate_contact.py`.
Needs `pip install build123d numpy scipy`.

## Safety
Experimental hobby project, provided as is. A bad contact or short on a CAN bus can cause faults in the car.
Never use it while driving, and do not send messages on a bus you do not understand.

## Sources
Dimensions and pin assignments were worked out from Tesla's public
[X179 connector reference](https://service.tesla.com/docs/Model3/ElectricalReference/prog-333/connector/x179/) and the
[Sumitomo connector catalogue](https://www.tti.com/content/dam/ttiinc/manufacturers/sumitomo/Resources/sumitomo-connectors-catalog-11-2018.pdf).
Their drawings are not included here.

Not affiliated with or endorsed by Tesla, KSE or Sumitomo. Names and part numbers only describe compatibility.

## License
[Mozilla Public License 2.0](../LICENSE). It covers every file in this folder, including the STL and STEP models:
This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. If a copy of the MPL was not
distributed with this file, You can obtain one at https://mozilla.org/MPL/2.0/.
