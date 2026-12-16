# Complete 19-tile layout

The original layout illustration shows a battery, switch, 1 kΩ resistor and red LED loop across the front. It uses 22 cells of a 6 × 4 grid. The illustration predates the new bore and enlarged markings. It uses simplified socket geometry. See images/covers.png for the current layout of each cover. See the mounted STEP files for fit checks.

![Original 19-tile layout](images/tiles.png)

Generate a fresh layout from the current meshes with Blender 4.3.2 after running the full CAD build.

```sh
blender -b --python-exit-code 1 --python preview_full.py -- exports output
```

Append `--draft` for a faster preview. The script uses illustrative controls, leads and socket exteriors. The separate mounting detail in README.md was rendered directly from the resistor assembly STEP.
