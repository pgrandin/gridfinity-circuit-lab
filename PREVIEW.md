# Complete 19-tile layout preview

The enclosed mesh input snapshot contains the 38 enclosure STLs from the two released Circuit Lab ZIPs (9 original + 10 expansion). All enclosures are placed on a real 42 mm center grid. The layout uses 22 cells of a 6 × 4 arrangement. The original CAD and the Dahszhi fit-option code are in the Git history. The preview does not change any print geometry. The display mesh snapshots are not a substitute for the fit-option lid files.

Reproduce with Blender 4.3.2:

    blender -b --python-exit-code 1 --python preview_full.py -- display-meshes output

Pass `--draft` after the output directory for a fast check. The connector exteriors and cable routing are illustrative: the black jack head uses the listed 8.6 mm outside diameter; detailed heights/geometry, exposed assembly, and cable lengths are not physical fit data. The temporary four leads illustrate a battery → switch → 1 kΩ → red LED → battery loop. The tile bodies are the released geometry; the unchanged visible top surface does not document the new mounting hole. For the hardware fit procedure see DAHSZHI.md in the source bundle.
