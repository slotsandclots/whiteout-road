# Snow-covered trees, banks, drifts and caps

Models: `tools/vehicles/snow_trees.py` (after `needles.py`) and `snow_shapes.py`. Code: `WRSnow.cpp`. Slots: `snow_*` under `environment` in `data/art.json`. A slot whose mesh is not on the machine is left out, or its old stand-in is used; nothing turns low-poly because of it.

- **Wind side.** Every model has its snow on -X. Left alone, a piece is turned so that +X points down `StormWind()`. Trees may differ by 15 degrees either way; variety comes from five shapes, their size, and half of them mirrored.
- **Trees.** `AddRealTree` uses ours when they are there. They come in three weights: about 5,000, 1,500 and 8 triangles, the last being two crossed pictures. They sway through the scalar `Sway` of their material, set by the storm; slider "Trees sway" on the Weather page.
- **Placing pieces** in a scene of `data/scenes.json`: `"snowy": [{ "slot": "snow_drift_a", "at": [x, y, z], "yaw": 172, "size": 1.1 }]`. Leave `yaw` out for the wind. `"to": [x, y]` makes a row of road bank; the bank stands to the right of somebody who walks from `at` to `to`, its steep side towards them.
- **Vehicles** with `"snow": [middle, half length, half width]` get a cap on the roof (a fourth number, 1 to 3, says how thick) and the wedge of blown snow behind them.
- **For hand placing**: `snow_hood_1..3` (origin at the foot of the windscreen, 1.3 m long, 1.5 wide), `snow_arch` (origin at the hub, outside on -Y), `snow_tail_small` for posts and bags.
- **Not usable yet:** `snow_front`, meant to be packed into a car's front. On the hearse it looks like a flat slab standing before the car. Nothing uses it.
- **Trees and cameras:** our trees carry the component tag `Pine`. The crash film (trees the bus knocks down) and the close-up cameras look for it.
- **State (December 23 2026):** looked at in Blender only. Never compiled or imported. If they disappoint in the game, empty the `snow_pine_*` slots in `data/art.json` and the old conifer is back.
