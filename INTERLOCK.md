# Connect closed circuit boxes

![A key enters the underside of the battery, resistor and LED block. Arrows point to the two release tabs.](images/interlock.jpg)

**Leave the lids and screws in place.** Lift the boxes off the Gridfinity plate to access the bottom. A split key slides vertically into each pair of matching tracks. The wings resist separation and two barbs catch on ledges in both walls. Pinching the tabs releases the key.

Use the **v0.5 shells and keys together**. The v0.4 slots stop at the floor and their solid keys have no release tabs. Existing lids, jacks and lid screws carry over. Each new foot has a narrow entry cut at the middle of each exposed edge. The 42 mm pitch and outer dimensions are unchanged.

## Try the latch first

1. Print **joint_fit_plate.stl** as supplied. It contains two wall samples with fixed stops in place of the lids, plus one full-size standard key. The wide ends of the samples and the solid end of the key go on the bed. Use 100% scale, a 0.4 mm nozzle, 0.20 mm layers, four perimeters, a 4 mm outer brim and no supports. Remove the brim and clean any strings out of the slots and the split.
2. Stand the samples on their wide bases. Face the vertical slots toward one another. Bring the two narrow top pads into contact. The pads set the same 0.5 mm gap as the grid.
3. Feed the solid end in first. Pinch the tabs together as the barbs enter, slide fully home and release. Check that the tabs spring apart and that the key resists a gentle tug. The grip ends should sit just over 5 mm below the entry.
4. Use fine needle-nose pliers to pinch the two tabs where the arrows point. Pull straight out while pinching. Try several cycles. Stop if the arms whiten, split or fail to return. A sticking key should come out with both tabs squeezed, without levering against the wall.
5. Test two closed boxes on the actual grid before printing a batch. Check both feet sit flat and the joint stays seated when a lead is removed. The whole block can still lift. Hold it down while unplugging.

The fit options change the side clearance of the guide wings. All three have the same latch geometry. Try a looser key for binding guides or a snugger one for excess play. Keep the two arms separate when printing. Adults should handle the pliers and loose keys.

| Key | Nominal guide clearance per face |
|---|---|
| key_standard.stl | 0.20 mm |
| key_loose.stl | 0.25 mm |
| key_snug.stl | 0.15 mm |

## Build a 2 × 2 block

With the labels facing you, put the **9 V battery** on the left, **1 kΩ resistor** at the front right and **red LED** behind it. The 9 V box runs front to back. Two keys join it to the smaller boxes, and one connects the smaller boxes to each other. See **circuit_block.step** for the assembled example.

1. Switch off the power and unplug patch leads. Support the closed boxes on their sides or on a padded cradle, with the undersides accessible. Keep weight off switches, knobs and sockets.
2. Line up adjacent feet on 42 mm centers, leaving 0.5 mm between the flat walls. Insert one key per shared cell edge as in the fit test. The solid end goes toward the lids. The split tabs face the underside. Leave unused slots empty.
3. Check each latch with a gentle tug and lower the group onto the grid together. For a layout change, lift the group clear of the grid and pinch out only the affected keys. No lid screws move.

The shells-only pack uses three shared shapes. The complete pack includes a named shell for each tile.

| Shell | Use for |
|---|---|
| single_cell.stl | All 16 one-cell tiles |
| double_cell.stl | Selector and 10 kΩ knob |
| battery_9v.stl | 9 V power tile with battery guides |

## What was checked

The 33.2 mm key runs from Z 5.4 to 38.6 at its nominal position. The ledge allows 0.3 mm of outward travel and the lid allows 0.2 mm inward. A 1.25 mm wall separates the track from the electronics. The narrowest modeled divider gap is 0.1 mm for a 5 mm divider with the key at its outward stop.

The CAD checks use closed lids, a compressed key outline, and space for two straight plier tips up to 2.4 mm wide and 1.1 mm thick each over the first 8 mm. The clearance estimate assumes each grip moves inward about 1.4 mm. The model checks geometric travel and stop engagement. Material flex, force, resistance to tipping and service life still need physical tests.
