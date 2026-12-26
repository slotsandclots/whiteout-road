# Winter landscape and road pieces

115 models by script in `tools/landscape/` (six thin trees also have a light far version). **State, December 23 2026:** made and looked at in Blender only. The import script has never run in Unreal, nothing uses the pieces yet, and frame time is unknown.

## Import (on the PC, Unreal project closed for playing)
1. Unzip `landscape-import.zip` (project files, folder `landscape/`) to `_blender\import\landscape\`. Or build it: Blender 5 as `bpy`, with numpy, scipy, scikit-image, pillow, fast-simplification; then `surfaces.py`, `make.py`, `make.py export` in `tools/landscape`, and copy `~/landscape-work/out/landscape`.
2. Run `tools\landscape\import_landscape.py` inside Unreal the way `tools\vehicles\import_vehicle.py` is run (needs PythonScriptPlugin). Try `import_landscape.py Rail_A Rock_M1 Bare_Birch1` first, then without words for everything that is ready (105 pieces). It ends with "LAND done: n pieces". They land in `/Game/Landscape`, which stays out of the repository.
3. Look at one piece of each kind: snow must be on the side the wind comes from, and the light in cracks and prints darker, not brighter. Then delete `_blender\import\landscape`.

About 1.6 million triangles and 80 MB of files in all, 30 MB of it pictures. All pieces share 18 drawn surfaces and one material, `M_Land`. Nothing was downloaded, so there is no licence to name.

## How they fit
- Metres in Blender, X along the road or the shore, Z up, exported in centimetres. **Unreal turns Y round**, so what is on +Y here is on -Y there. Snow is on -X, like the other snow pieces (`docs/snow.md`).
- Vertex colour: red = snow, green = light in corners, blue = rust on metal, ice on everything else.
- Thin trees change to their `_Far` version by distance; everything else uses Nanite. No piece has collision yet.
- `SM_Lamp_*`: scalar `Glow` of `M_Land_Lamp` turns the lamp off (0) or up.

| Pieces (`SM_`) | Fit |
|---|---|
| `Rock_S1-2, M1-3, L1-3, Slab, Cluster1-2` | snow drifted round the foot |
| `RoadCut_A-C`, `Cliff_A-B`, `SeaCliff` | join along X every 8 m, cliffs every 16 m |
| `Bare_Maple1-2, Birch1-3, Aspen, Sapling`, `Brush1-2`, `Hedge`, `Snag`, `Snapped`, `Tree_Fallen`, `Log`, `Stump_*`, `Branch1-2` | the conifers stay in `tools/vehicles/snow_trees.py` |
| `Rail_A, B, Long, End, Bent, Torn, Hanging, Buried`, `CablePosts`, `Jersey*`, `Stake*`, `Reflector`, `Delineator` | road on -Y; `Rail_A` 3.81 m, `Rail_Long` 7.62 m |
| `Pole_A-C, Snapped`, `Wires_30, 40, Iced, Down`, `Lamp_Road, Town, Fallen` | wires hang between poles 30 or 40 m apart, origin in the middle of the span |
| `Road_Tracks, Packed, Clear` | 10 m long, 7 m wide, surface z = 0 |
| `Bridge_Deck, Rail, RailBroken, Truss, Pier, Abutment, Edge, Drop, Rubble1-2` | 10 m long, 9 m wide, road z = 0, top of a pier z = -1.35 m |
| `Track, Track_Buried, Track_Crossing` | 10 m, gauge 1.435 m, top of the rails z = 0.55 m; the crossing has a 5.6 m ramp on each side |
| `IceField` (20 x 20 m, repeats), `IceEdge, IceCrack, IceHole, IceRidge_A, B, Big, IceSlab1-3, Floe1-4` | flat ice z = 0, water z = -0.25 m; put `IceEdge` 1.25 m before the edge of the field |
| `ShoreRock1-3, IceFoot, IceFall, Icicles` | glazed by the surf |
| `RiverBank, RiverBank_Landing` | land z = 1.3 m on +Y, water z = -0.25 m; ramp 5 m wide down to z = 0.50, cable rings at x = ±2.9, z = 1.35 |
| `Steps_Boots, Bare, Two, Stop, Drag, Dog`, `Trampled, Trampled_Ring`, `Tracks_Car, Skid` | **not ready**, see below; strips that lie on the ground, towards +X |
| `PlowWall_A, B, Gap`, `Snow_Dug, Snow_Body`, `Cornice` | |

## Looking at them
`look.py out.jpg day SM_Rail_Torn@0,0`, `scenes.py road|ice|bridge|coast out.jpg`, `catalogue.py`. `make.py Rail` rebuilds only the pieces with that word in their name.

## What the reviews said
Independent reviewers judged pictures only, in six rounds. The first version of the whole set got 5 out of 10, the second 6.5. The six faults of that second round were then reviewed again on their own:
- **Accepted:** the river landing, as long as nobody sees its back.
- **Nearly:** the fallen tree (the rim of its pit) and the railway crossing (its lower edge, and rails that need a next piece).
- **Usable far away only:** `Snow_Dug`.
- **Not ready:** `Steps_*`, `Trampled*` and `Tracks_*`, 10 pieces, last score 4 out of 10. Close up the prints look like lumps instead of hollows, and the border of each strip shows. A mesh laid on top of the ground is the wrong way to do this. Better: decals with depth, or prints pressed into the snow ground itself, made in Unreal. `import_landscape.py` leaves these out unless they are named.

Everything else has only had the first two rounds.
