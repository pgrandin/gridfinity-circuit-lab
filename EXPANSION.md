# Expansion 02 · Ten more Gridfinity Circuit Lab modules

The original nine tile designs and the connector standard are unchanged. This pack's exports are just the ten new tiles; the unified source can rebuild all 19. Same stepped Gridfinity feet, 42 mm pitch, Ø8.2 printed panel mounts for Electro-PJP 228-4 **2 mm** banana jacks, and 22 mm between the front pair. Third contacts use the same centerline position defined by the original junction. The selector and knob are 1×2 to give their controls room behind that third terminal. The other eight are 1×1. Twenty-three jacks total for this pack. Hardware illustrated in the preview is approximate.

## Populate the enclosures

Use the original 9 V tile only; it has 660 Ω series resistance, so its output sags under load. Switch off while rewiring. Adult assembles, insulates, and secures all components inside a screw-closed lid. All parts are low-voltage bench prototypes. No physical fit, electrical, acoustic or optical test has been performed.

| Tile | Wiring and mechanical notes |
|---|---|
| Green LED | High-efficiency green 5 mm LED. + → 330 Ω → anode; cathode → −. 1N4148 in reverse across the LED only, band to anode. Use retained insulated mounting clip behind the 5.2 mm opening. |
| 10 kΩ, 100 kΩ | One ¼ W resistor on each tile, between A and B. |
| 1 µF film | Nonpolar ≥25 V film cap and 1 MΩ ¼ W bleed, both across A–B. Choose a cap ≤18×20×18 mm and keep it insulated and mechanically anchored. |
| 10 kΩ knob | Linear Bourns PDB181-B style, 17 mm round body, M7×0.75 bushing and 6 mm shaft; Ø7.2 prototype panel hole. Set terminal 2 to W; map ends to L/R with a meter so W goes up clockwise with positive on R. Attach knob sized to the actual shaft. The lid uses a round hole; use its washer and nut, and verify anti-rotation mechanically. [Bourns drawing](https://www.bourns.com/docs/product-datasheets/pdb18.pdf#page=2). |
| Selector | Miniature 1/4-inch-class threaded SPDT ON–ON with gold low-level contacts, COM to center jack and L/R to throws; ± direction is measured with continuity, not assumed from lug orientation. Ø6.5 prototype panel hole, allow no more than 18×15×18 mm below panel, including solder lugs and cable bend. |
| Break button | Normally closed momentary SPST, 12 mm bushing, same class of mount as the first pack's normally open button. Opens while pressed. Ø12.2 prototype hole; fit to the exact switch. |
| NPN | [onsemi 2N3904](https://www.onsemi.com/pdf/datasheet/2n3904-d.pdf), verify the actual pinout. C/E posts to collector/emitter; B feeds base through 10 kΩ. Add 100 kΩ from actual base to emitter and a 1N4148 across base/emitter, band to base. The built-in base resistor makes this a switch module, not a bare/transistor-characterization fixture. |
| Light sensor | [Vishay BPW85C](https://www.vishay.com/docs/81531/bpw85a.pdf), open the 3.4 mm window, seat the clear 3 mm lens at the surface with an insulated holder/adhesive that does not coat the lens. C → 1 kΩ → collector; emitter to E; 1N4148 across the device C/E, band to collector, for reverse protection. |
| Piezo beep | [Mallory PK-12N40PQ](https://www.farnell.com/datasheets/1572944.pdf), active DC, 3–15 V, 5 mA max at rated voltage per datasheet, not a generic motor or magnetic buzzer. Fit its top port centered below the grille in the Ø14.5 locating ring; secure the housing without plugging its sound port. + → 1N5819 series diode (band toward sounder) → positive; negative to −. A fresh 9 V battery has calculated headroom at a 5 mA budget, about 5.4 V at the buzzer assuming 0.3 V across the diode, but startup and sound level still need a bench test. Use brief bursts away from ears. |

## First lessons with both packs

1. **One or the other.** Power + → Selector COM. L → first-pack 1 kΩ → red LED +. R → first-pack 4.7 kΩ → green LED +. Tie both LED negatives and Power − with the Junction. Predict which one lights in each position. Put BREAK BUTTON in series before COM: both go dark while held.
2. **A knob makes a voltage divider.** Power + → knob R, L → Power −. Meter in DC volts W-to-L, not current mode. The 10 kΩ track and 660 Ω source resistance put the top unloaded wiper voltage near 8.44 V at nominal 9 V, not exactly 9 V. Compare that reading with a 100 kΩ load connected from W to L, then a 10 kΩ load.
3. **A small control current switches an LED.** Make a supply + node via Junction. Route it through 1 kΩ and red LED +; route LED − to NPN C and E to Power −. Connect Junction's third arm through the first-pack BUTTON to NPN B. The transistor tile already includes the base resistor. Compare with the LED loop from the original kit.
4. **Measure light.** Power + → 10 kΩ A, 10 kΩ B → light-sensor C, E → Power −. Measure DC volts between C and E. Cover and illuminate the lens; more light generally lowers this voltage. The amount depends on spectrum and light level.
5. **Same resistance, different storage.** Repeat the original capacitor lesson with 1 µF film. Compare its roughly 1 s discharge time constant (with its own 1 MΩ bleed) with the original's nominal 10 s. A meter loads both circuits; many handheld meters won't capture the short charge transient.
6. **Hear a contact close.** Battery + → original momentary button → PIEZO +; PIEZO − → Battery −. Don't put a large series resistor in this branch. If silent, check voltage under load and polarity before changing hardware.

## Rebuild and check

Run **python lab.py --wave 2 --out exports** then **python verify.py exports** for the exact expansion. Use **--wave 1** for the original nine, omit **--wave** for all 19. JSON defines shared dimensions and per-tile hardware envelopes. STEP positions are assembled coordinates; STL lids are already placed on the print plane. Optional preview: **blender -b -t 8 --python render.py -- exports preview.png**. Match an actual jack to the first print before buying/printing the set.
