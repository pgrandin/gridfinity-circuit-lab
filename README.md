# Gridfinity Circuit Lab · rev A

Editable CadQuery enclosure family for nine beginner circuits. Battery-only prototype for adult assembly and supervised use. No mains, USB, wall supply, or bench supply. Not a certified toy or electrical enclosure.

## Reuse research

- [CHEP Gridfinity Circuits](https://www.youtube.com/watch?v=lODj7za5lYA) is the direct precedent: breadboard-style modules on Gridfinity with jumper wires. [Gridfinity Breadboard Holders](https://www.printables.com/model/248418-gridfinity-breadboard-holders) is another reusable option for a future prototyping tile. No matching standardized 2 mm banana module system was verified.
- [Circuit Nodes](https://github.com/probably-Erwins-Cat/Circuit-Nodes) demonstrates diagram-marked PCB tiles with magnetic contacts. This design instead uses labeled lids and visible banana leads. No third-party CAD imported.

## Interface R1

Mm; +Y is rear; Z=0 at foot bottom; each tile centered on its full body. The [standard 42 mm pitch](https://github.com/gridfinity-unofficial/specification) is maintained, with a stepped foot at each cell and no electrical baseplate. Ordinary tile 1 × 1 (41.5 × 41.5 outside); battery 1 × 2 (41.5 × 83.5). Lid top Z42, no stack lip. Jack heads and controls project above the lid. This is a bench lab, not a shallow drawer insert.

- Front A/B or +/− centers are X=−11/+11, Y=−10 from the front cell center, 22 mm apart; on the power tile absolute Y=−31. The junction adds C at X=0, Y=+11 from the front cell center. All have the same mounting face Z42.
- Reference jack [Electro-PJP 228-4](https://www.electro-pjp.com/en/Product/o2mm-safety-banana-socket-with-o10mm-round-nut-m3-threaded-stud-and-hex-nuts-terminal/): 2 mm mating interface, M8×0.75 body, Ø10 nut, M3 rear stud per [panel drawing](https://tokiwa-image.sakura.ne.jp/html/upload/pdf/catalog/34/66455e810f6a86.12110285.pdf#page=67). Ø8.2 printed mount in 3.2 mm panel. Conservative 30.5 mm metal/jack depth budget from the top plane, leaving 4.5 mm to solid floor. Test one physical jack and lead together: shrouded and unshrouded families are not automatically interchangeable. If substituting hardware, preserve the port axes and change panel bore and depth budget in JSON.
- Pilot lids: four M2.5×8 countersunk thread-forming screws for plastic; sample the Ø2.05 pilot first and adjust for the screw/print. Orient shell base-down and lid underside-down; suggested 0.2 mm layers, four perimeters. Gray PLA or PETG; no slicer validation. Hold the tile when unplugging until a physical check shows that it won't lift. Don't put loose magnets inside.
- Toggle and power switch: 1/4-inch-class threaded toggle, SPST or COM/NO of SPDT, ≥12 VDC / 100 mA, body ≤16×12 and ≤12 mm below panel. Button: 12 mm threaded non-latching NO switch, ≥12 VDC / 100 mA, body ≤15 mm diameter and ≤22 mm below panel. Confirm your exact actuators and anti-rotation needs; these are prototype holes. Red LED opening 5.2 mm: retain a nominal 5 mm LED with a compatible clip/bracket behind lid; test the clip rather than relying on a tight hole.
- Battery fits flat with snap end to rear, model-gauged at 48.5×26.5×17.5 mm per [Energizer 522](https://energizer.com/lat/puerto-rico/wp-content/uploads/sites/15/2024/05/522_9V.pdf). 11 mm nominal to rear inner wall from gauge at centerline, before snap wiring. The low rails are guides, not retention. Use a nonconductive strap/foam and confirm the covered snap and bend. Adult replacement via lid. Keep insulated joints, limiting resistors and battery separated and mechanically secured. The kit is not evaluated for unattended use or fault testing by children.

## Electrical assembly

19 jacks total: 17 standard plus one red and one black for the battery. Use insulated ring terminals or heat-shrink at M3 posts and secure the wiring. Use one battery only; never connect to another source. Disconnect power while repatching.

| Tile | Internal circuit |
|---|---|
| 9V BATTERY | Covered PP3 snap positive → on/off switch → 330 Ω 1 W → 330 Ω 1 W → red jack; snap negative → black. Flameproof resistors, secured clear of the battery and print. No bypass. Label 9 V no load / limited output. |
| SWITCH | A–B via a maintained SPST. |
| BUTTON | A–B via a normally open momentary SPST. |
| 1kΩ | 1 kΩ, ¼ W between A and B. |
| 4.7kΩ | 4.7 kΩ, ¼ W between A and B. |
| RED LED | + → 330 Ω ¼ W → LED anode; cathode → −. Add 1N4148 antiparallel across LED only: band to LED anode, diode anode to LED cathode. LED stays dark in reverse. |
| DIODE | 1N4148 between A/anode and K/cathode/band. |
| 100µF | Nonpolar 100 µF ≥16 V and 100 kΩ ¼ W bleed, both across A/B. Use an insulated assembly fitting in a 16×25×20 mm central/rear volume. No polarized electrolytic substitution. |
| JUNCTION | Tie A, B and C together as one node; not a power bus. |

660 Ω limits an output short to about 13.6 mA at 9 V nominal, or under 16.0 mA at 10 V with both resistors 5% low. Worst calculated per-resistor dissipation with both present is ~0.08 W. This is resistively limited, not a regulated 9 V rail; don't use motors or buzzers with this design. Don't short a bare battery or leave a fault powered. Adult first checks polarity, off-state and current through a known 1 kΩ test load (about 5.4 mA at 9 V nominal). No physical, thermal or electrical test was run.

## Starter circuits

1. **Close the loop:** Power + → Switch A; Switch B → 1k A; 1k B → LED +; LED − → Power −. Predict open vs closed, then swap polarity at the LED while off. Nominal LED current about 3.6 mA at 9 V with 1.9 V forward drop.
2. **Change one thing:** Replace 1k with 4.7k, predict how brightness changes (~1.25 mA nominal). Try the DIODE in series each way and then swap the switch for the momentary button.
3. **Store a little charge:** Power + → Button A; Button B → 4.7k A; 4.7k B → Junction A; Junction B → Capacitor A; Capacitor B → Power −. Measure DC voltage from Junction C to Power −, not current. Hold then release the button. Approximate charge time constant 0.51 s and discharge 10 s; meter loading and parts affect the result.

## Rebuild

Python 3.11+, CadQuery 2.7, DejaVu Sans. Run **python lab.py --out exports** and **python verify.py exports**. Run **python lab.py --only resistor_1k --out test_tile** for one fit print. Edit modules.json for interface and registry changes. Optional render: **blender -b -t 8 --python render.py -- exports preview.png** (Blender 4.3).

## Expansion

[Expansion 02](EXPANSION.md) adds ten tiles using the same interface. Add **--wave 1** to the rebuild command for just this original pack, or **--wave 2** for the expansion.
