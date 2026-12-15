# Fitting the Dahszhi sockets

![Outside and inside of the resistor cover with both sockets fitted](images/mount.jpg)

The standard lid takes two sockets on 22 mm centres. Junction, NPN, selector and potentiometer each take a third. All 42 mounts have the same 3.2 mm panel thickness. Reuse the shells and the four M2.5 × 8 countersunk thread-forming screws per tile.

## Print one fit test

1. Print the flat gauge from the first-fit pack, labels up, using the intended lid material and settings. The 18 numbers are CAD diameters in mm. Start at **6.4**.
2. With the battery removed, take off the slotted nut and washer. Insert the socket from the labelled side. Try adjacent holes until you find the smallest one that admits the barrel freely. Check that the bezel sits flat. Fit the washer and nut from the back. Both bearing surfaces must overlap the hole all around and the nut must engage fully without bottoming out.
3. Test two sockets in the 1 kΩ lid at that size. Fit the nuts with the lid off, before wiring. Check that both straight 2 mm plugs seat fully and that insertion and removal do not spin or rock either socket. Check the actual tool clearance and the space for insulated solder tabs and dressed wires with the lid closed. Check isolation between unwired sockets and continuity through each plug.
4. If the mount slips or the thread is too short, stop and measure the hardware. A larger hole will not solve inadequate clamping length. If a different gauge mark fits, regenerate the lids at that mark before printing the batch. Keep the battery disconnected during fitting.

## Rebuild

Use the Python environment described in README.md. The first two commands make and check the gauge, one standard lid and its shell. The next pair illustrates regenerating all 19 lids if the 6.6 mm gauge position fits better. Use a fresh output directory per size.

```sh
python dahszhi.py --only resistor_1k --out fit-1k
python verify_dahszhi.py fit-1k
python dahszhi.py --bore 6.6 --out fit-6p6
python verify_dahszhi.py fit-6p6
```

The optional `--pilot` flag makes a 3 mm locating hole for drilling to fit on a backer. For a complete assembly rebuild at another diameter, set `jack_mount_d` in modules.json. The assembly checks use the nominal socket, so a measured barrel that differs substantially also requires an updated hardware model.

## What the CAD establishes

The listing at https://www.amazon.com/dp/B0CTKCQX5J gives a 2 mm plug size, 23 × 8.6 mm overall dimensions and an approximately 2.6 × 0.6 mm terminal. It does not specify the panel cutout. A comparable 23 mm jack at https://protosupplies.com/product/banana-jack-2mm-low-profile-panel-mount/ uses an M6 nut and a 6.5 mm hole.

The Partarium model uses an estimated Ø6 mm barrel and a **trial Ø6.4 mm hole**, giving 0.2 mm radial clearance, 1.1 mm of radial bezel overlap and 0.9 mm of washer overlap. The assumed 7.5 mm barrel leaves 1.9 mm beyond the 3.2 mm panel, 0.4 mm washer and 2 mm nut. The socket reaches 20 mm below the top face. The wiring allowance extends to 30.5 mm below the face, leaving 4.5 mm above the floor. These are model dimensions. Physical fit, plug insertion, thread engagement and electrical performance still require a sample.

The verification scripts check the mounting lands, the seats on the exported STEP assemblies, Ø12 × 7 mm of tool access behind each detached cover, Ø10 mm of room for the installed nut and wiring, and clearance to the screw bosses, specified control envelopes and battery. They also compare each cover with the original Ø8.2 mm design after restoring the original bore.
