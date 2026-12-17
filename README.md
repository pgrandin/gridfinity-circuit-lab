# Gridfinity Circuit Lab

Editable CadQuery enclosure family for 19 beginner circuit modules. Battery-only prototype for adult assembly and supervised use. No mains, USB, wall supply, or bench supply. Not a certified toy or electrical enclosure.

![Raised lettering, terminal labels and schematic symbols on all 19 covers](images/covers.png)

## Connect the boxes

![Three vertical keys joining the battery, resistor and LED tiles on a 2 × 2 grid](images/interlock.jpg)

Leave both lids screwed on. Lift the boxes off the grid and insert the solid end of a split key through the underside of each shared edge. Pinch the tabs with fine needle-nose pliers to pull it out. All 19 lids are unchanged. The v0.5 shells have underside entry slots and need the new keys. See INTERLOCK.md for the fit test, key sizes and assembly sequence.

## Build a first tile

Download the first-fit pack or the complete STEP and STL set at https://github.com/pgrandin/gridfinity-circuit-lab/releases/latest

Start with the **3.2 mm fit gauge**. The Ø6.4 mm holes in the new lids are a trial size for the Dahszhi B0CTKCQX5J socket. Confirm the fit on the gauge, then try the 1 kΩ cover with two sockets before printing more. See DAHSZHI.md for the mounting procedure and how to regenerate the lids at another size.

![Actual STEP model of the 1 kΩ lid and two sockets](images/mount.jpg)

## Print the 1 kΩ cover in two colours

The value is now 5.2 mm tall, up from 1.9 mm. The A and B labels are 3.8 mm tall. The resistor symbol spans 27 mm with 1 mm strokes. All 19 covers keep the same 0.39 mm of relief and the existing mounting geometry.

![Previous and enlarged markings on the same resistor cover](images/resistor-comparison.jpg)

Print the flat 1 kΩ cover face up. The release includes a PrusaSlicer 3MF with a black filament change at Z 3.4 mm. Choose your printer and PLA profile, then use 0.20 mm for both the first layer and subsequent layers. On an i3 MK3 with a 0.4 mm nozzle, four perimeters and 25% infill, the slice has 18 layers. The base ends at layer 16 (3.2 mm). Check that the preview shows one M600 before layer 17, then swap to black at the prompt for the last two layers.

If the layer height or orientation changes, place the swap at the first layer showing only the raised markings. The piezo cover has a ring underneath and needs its own slice.

## Reuse research

- [CHEP Gridfinity Circuits](https://www.youtube.com/watch?v=lODj7za5lYA) is the direct precedent: breadboard-style modules on Gridfinity with jumper wires. [Gridfinity Breadboard Holders](https://www.printables.com/model/248418-gridfinity-breadboard-holders) is another reusable option for a future prototyping tile. No matching standardized 2 mm banana module system was verified.
- [Circuit Nodes](https://github.com/probably-Erwins-Cat/Circuit-Nodes) demonstrates diagram-marked PCB tiles with magnetic contacts. This design instead uses labeled lids and visible banana leads. No third-party CAD imported.

## Interface R1

Mm; +Y is rear; Z=0 at foot bottom; each tile centered on its full body. The [standard 42 mm pitch](https://github.com/gridfinity-unofficial/specification) is maintained, with a stepped foot at each cell and no electrical baseplate. Ordinary tile 1 × 1 (41.5 × 41.5 outside); battery 1 × 2 (41.5 × 83.5). Lid top Z42, no stack lip. Jack heads and controls project above the lid. This is a bench lab, not a shallow drawer insert.

- Front A/B or +/− centers are X=−11/+11, Y=−10 from the front cell center, 22 mm apart; on the power tile absolute Y=−31. The junction adds C at X=0, Y=+11 from the front cell center. All have the same mounting face Z42.
- Black 2 mm panel socket https://www.amazon.com/dp/B0CTKCQX5J with a solder tab and slotted nut. The 19 tiles require 42 sockets and 76 lid screws. The original Ø8.2 mm Electro-PJP holes have been replaced across both packs. Earlier smooth shells still take the lids. Use the slotted shells to connect neighbors.
- Lid fasteners use four M2.5×8 countersunk thread-forming screws for plastic; sample the Ø2.05 pilot first and adjust for the screw/print. Orient shell base-down and lid underside-down; suggested 0.2 mm layers, four perimeters. The piezo lid has a projecting underside ring and needs support under the plate when printed labels up. Use a light base colour for contrast with black lettering. Hold the tile when unplugging until a physical check shows that it won't lift. Don't put loose magnets inside.
- Toggle and power switch: 1/4-inch-class threaded toggle, SPST or COM/NO of SPDT, ≥12 VDC / 100 mA, body ≤16×12 and ≤12 mm below panel. Button: 12 mm threaded non-latching NO switch, ≥12 VDC / 100 mA, body ≤15 mm diameter and ≤22 mm below panel. Confirm your exact actuators and anti-rotation needs; these are prototype holes. Red LED opening 5.2 mm: retain a nominal 5 mm LED with a compatible clip/bracket behind lid; test the clip rather than relying on a tight hole.
- Battery fits flat with snap end to rear, model-gauged at 48.5×26.5×17.5 mm per [Energizer 522](https://energizer.com/lat/puerto-rico/wp-content/uploads/sites/15/2024/05/522_9V.pdf). The rear slot backing leaves 9.1 mm at the centerline beyond the battery gauge, before snap wiring. Check the corner screw bosses as well. The low rails are guides, not retention. Use a nonconductive strap/foam and confirm the covered snap and bend. Adult replacement via lid. Keep insulated joints, limiting resistors and battery separated and mechanically secured. The kit is not evaluated for unattended use or fault testing by children.

## Electrical assembly

The first nine tiles use 19 jacks. The ten tiles in EXPANSION.md use another 23. Follow the printed polarity marks, including when all the sockets are black. Insulate the solder tabs with heat-shrink and secure the wiring. Use one battery only; never connect to another source. Disconnect power while repatching.

| Tile | Internal circuit |
|---|---|
| 9V BATTERY | Covered PP3 snap positive → on/off switch → 330 Ω 1 W → 330 Ω 1 W → + socket, snap negative → − socket. Flameproof resistors, secured clear of the battery and print. No bypass. Label 9 V no load / limited output. |
| SWITCH | A–B via a maintained SPST. |
| BUTTON | A–B via a normally open momentary SPST. |
| 1kΩ | 1 kΩ, ¼ W between A and B. |
| 4.7kΩ | 4.7 kΩ, ¼ W between A and B. |
| RED LED | + → 330 Ω ¼ W → LED anode; cathode → −. Add 1N4148 antiparallel across LED only: band to LED anode, diode anode to LED cathode. LED stays dark in reverse. |
| DIODE | 1N4148 between A/anode and K/cathode/band. |
| 100µF | Nonpolar 100 µF ≥16 V and 100 kΩ ¼ W bleed, both across A/B. Use an insulated assembly fitting in a 16×25×20 mm central/rear volume. No polarized electrolytic substitution. |
| JUNCTION | Tie A, B and C together as one node; not a power bus. |

660 Ω limits an output short to about 13.6 mA at 9 V nominal, or under 16.0 mA at 10 V with both resistors 5% low. Worst calculated per-resistor dissipation with both present is ~0.08 W. This is resistively limited, not a regulated 9 V rail; avoid motors and high-current buzzers. The expansion specifies a low-current active piezo. Don't short a bare battery or leave a fault powered. Adult first checks polarity, off-state and current through a known 1 kΩ test load (about 5.4 mA at 9 V nominal). No physical, thermal or electrical test was run.

## Starter circuits

1. **Close the loop:** Power + → Switch A; Switch B → 1k A; 1k B → LED +; LED − → Power −. Predict open vs closed, then swap polarity at the LED while off. Nominal LED current about 3.6 mA at 9 V with 1.9 V forward drop.
2. **Change one thing:** Replace 1k with 4.7k, predict how brightness changes (~1.25 mA nominal). Try the DIODE in series each way and then swap the switch for the momentary button.
3. **Store a little charge:** Power + → Button A; Button B → 4.7k A; 4.7k B → Junction A; Junction B → Capacitor A; Capacitor B → Power −. Measure DC voltage from Junction C to Power −, not current. Hold then release the button. Approximate charge time constant 0.51 s and discharge 10 s; meter loading and parts affect the result.

## Rebuild

Use Python 3.12 with CadQuery 2.8. The font and the Partarium socket STEP are included. Run from the repository root in a virtual environment.

```sh
python -m pip install -r requirements.txt
python lab.py --out exports
python verify.py exports
```

Use `--only resistor_1k` for one tile, `--wave 1` for the original nine or `--wave 2` for the expansion. Use a separate output directory for each selection. Each module has a shell and a lid in STEP and STL, plus an assembly STEP showing the fitted jacks. For each tile print the shell and lid STLs. For a joined layout also print one full key per shared cell edge. The assembly excludes wiring, screws, battery and control hardware. See PREVIEW.md for the optional Blender layout.
