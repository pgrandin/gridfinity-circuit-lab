# Join a circuit block

![Open three-box block with one key partway in, close-up of a seated key and assembled block](images/interlock.jpg)

Each shared 42 mm cell edge takes one upright I-shaped key. Both sides have the same recessed slot. Boxes work on their own, in a row or in a two-dimensional layout, including with a long box turned 90°. There are four slots on a single box and six on a double. The key has no electrical function.

Use the slotted shells with any of the existing matching lids. A smooth-sided shell can still sit beside the block, but it cannot accept a key. The feet, mounting screws and lid positions stay the same.

The shells-only pack uses three shared models. The complete pack also includes the matching shell under each tile name.

| Model | Use for |
|---|---|
| single_cell.stl | All 16 one-cell tiles |
| double_cell.stl | Selector and 10 kΩ knob |
| battery_9v.stl | 9 V power tile with battery guides |

## Try the fit first

1. Print **joint_fit_plate.stl** at 100% in its supplied orientation. The two wall samples are at the back. From left to right at the front, the short test keys are snug, standard and loose. Keep them in order. Use a 0.4 mm nozzle, 0.20 mm layers, four perimeters, no supports and a 4 mm outer brim. Trim the brim flush, especially inside the recesses.
2. Face the openings toward one another on a flat surface. Touch the straight edges of the pads together to set the 0.5 mm gap between walls. Start with the middle test key, chamfer down. It should slide under finger pressure while the pads stay flat. Move one size looser if it binds or one size tighter if it rattles.
3. Print a **full-length** key of the chosen fit, upright with its small hole facing up. Use the same settings. Try it in a pair of empty shells seated on your actual grid before making a batch. The short samples only test the cross-section. Check that both feet sit flat, the walls stay parallel, the key seats below the rim and both lids close without forcing them.

| Full key | Nominal clearance per mating face |
|---|---|
| key_snug.stl | 0.15 mm |
| key_standard.stl | 0.20 mm |
| key_loose.stl | 0.25 mm |

## Build a 2 × 2 example

Put the **9 V battery** box on the left, oriented front to back. Put the **1 kΩ resistor** on the right at the front and the **red LED** behind it. Use three full keys. Two connect the small boxes to the battery box and the third connects the small boxes to each other. The assembled CAD reference is **circuit_block.step**. Print the individual parts.

1. Disconnect the patch leads and remove the battery. Take the lids off both sides of each joint. Support any wired controls so the lids can move without straining the wires.
2. Seat all feet on a flat grid. Align the two slots and slide each key straight down, hole up, until it rests on the floor stops. Keep wires out of the seams. Leave unused slots empty.
3. Secure each lid with its four screws. The shoulders resist separation across the seam. The floor stops and lids limit vertical travel to a nominal 0.4 mm. The key should be hidden and both lids should lie flat.
4. To separate the boxes, disconnect power and open both lids. Start a spare M2.5 thread-forming lid screw a few turns into the key's blind pilot. Pull straight up, then remove the screw. Do not pry against a lid or use its screws to drive a jammed key down.

A wide layout resists tipping in more directions than a single row. The whole block can still lift from the baseplate. Support it while unplugging leads. Check the fit with real plugs before relying on the joint. No pull strength or cycle life has been measured. Adults should handle the loose keys and screws.

## Geometry and checks

The 31.4 mm key fits between the floor at Z 7 and lid underside at Z 38.8. The 3.15 mm deep slots have a 1.25 mm solid back separating them from the electronics. The short samples reproduce the slot cross-section. In the 9 V box, the guides retain the original 27.7 mm inside width.

The verification script checks the insertion path with the largest key outline and the end stops, side lips and lid overlap with the smallest key. A build that includes all three example tiles also checks the three installed standard keys against the shells and lids, then exports the assembly. These are dimensional checks on CAD models.
