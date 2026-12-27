# Winter landscape and road pieces

164 models by script in `tools/landscape/` (six thin trees also have a light far version), and ten conifers in `pines.py`. The last 49 are for the endings in the forest, the city and by train. **State, December 26 2026:** made and looked at in Blender only. The import script has never run in Unreal, nothing uses the pieces yet, and frame time is unknown.

## Import (on the PC, Unreal project closed for playing)
1. Unzip `landscape-import.zip` (project files, folder `landscape/`) to `_blender\import\landscape\`. Or build it: Blender 5 as `bpy`, with numpy, scipy, scikit-image, pillow, fast-simplification; then `surfaces.py`, `make.py`, `make.py export` in `tools/landscape`, and copy `~/landscape-work/out/landscape`. The conifers: `tools/vehicles/needles.py`, then `pines.py deep` and `pines.py spring`.
2. Run `tools\landscape\import_landscape.py` inside Unreal the way `tools\vehicles\import_vehicle.py` is run (needs PythonScriptPlugin). Try `import_landscape.py Rail_A Rock_M1 Bare_Birch1` first, then without words for everything that is ready (154 pieces). The folders `pines_deep` and `pines_spring` are trees in three weights: `import_vehicle.py pines_deep`, after putting them in `_blender\import\` too. It ends with "LAND done: n pieces". They land in `/Game/Landscape`, which stays out of the repository.
3. Look at one piece of each kind: snow must be on the side the wind comes from, and the light in cracks and prints darker, not brighter. Then delete `_blender\import\landscape`.

About 3.2 million triangles and 170 MB of files in all with the conifers. All pieces share 25 drawn surfaces and one material, `M_Land`. Nothing was downloaded, so there is no licence to name.

## How they fit
- Metres in Blender, X along the road or the shore, Z up, exported in centimetres. **Unreal turns Y round**, so what is on +Y here is on -Y there. Snow is on -X, like the other snow pieces (`docs/snow.md`).
- Vertex colour: red = snow, green = light in corners, blue = rust on metal, moss on `forest`, `mossrock` and `mossbark`, ice on everything else (`land.json` lists it).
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

## The places where a run can end
Sizes were agreed with the buildings (`wip/end-buildings`). Numbers below are Unreal axes in cm unless they say m.

**Forest.** Everything has the same zero: the middle of the cabin's front wall on the inside, 34 below its floor. Door towards -x.
- Winter: `Clearing_Winter`, `_WinterCreek`, `_WinterStones`, `_WinterAround` (the ground behind, 30 to 80 m out). Spring: `Clearing_Spring`, `_SpringCreek`, `_SpringStones`, `_SpringPlants`, `_SpringAround`.
- `tools/landscape/clearing.json` says where the 150 trees stand (winter name, spring name, place, yaw, size) and 420 more far ones outside (`[number, x, y, z, yaw, size]`; the number modulo 4 picks a tree). Winter hollows in the snow are made for exactly these places.
- Woodshed at (300, 1000), outhouse at (1150, -950), creek along y at about x -1100, the hole for water at (-1060, -70).
- Loose: `Moss_Rock1-2`, `Moss_Log`, `Moss_Stump`, `Fern`, `Tuft`, `Flowers`, `Spring_Birch1-2`.

**City.** Street along x, 12 m wide, pavement 3.5 m, house fronts at y = ±950, pieces 10 m long that join in any order, also turned by 180. `City_Street`, `_Drift`, `_Ruts`, `_RutsEnd` (the car stands at x = 0), `_RutsDoor` beside `City_WalkDoor` (dug way to a door in the middle); `City_Walk`, `_WalkDrift`; `City_Cross`, `_CrossRuts` 19 x 19 m; `City_Ledge`, `City_Signal`, `City_Car`, `_Car_Van`, `_Car_Pickup`. Across the end of the street: `PlowWall_A` and `_B` turned by 90.

**Train.** Track along x at y = 0, field z = 0, top of the rails z = 55.
- Yard: `Yard_Ground` 100 x 60 m and `Yard_Rails`. Main track y 0, siding y 500 (ends at x 3800 with `Buffer_Snow`), shed track y -1100 to the shed's front at (2000, -1100). Water tower (0, -550), station front (-1500, 1300) turned to the track, side door of the shed about (2470, -1540). `Switch_Stand` beside the points, about (-4200, 220) and (-4600, -240).
- Pass: `Pass_A`, `Pass_B` every 20 m with `Track_Buried` on top; `Cliff_A`, `Cliff_B` at y 460 facing the track; `Pass_Tunnel` with its zero at the tunnel's; `Pass_Drift` anywhere on the track. Rock on +y, the drop on -y.
- End of the line: `End_Ground`, `End_Plants`, `Track_Spring` at x -2500, -1500, -500 and 500, `Buffer` at x 1000.
- Behind both: `Far_Hills`, `Far_Hills2` and `Far_HillsSpring`, `Far_HillsSpring2`, 200 m wide, 150 to 250 m away.

`VIEW=creek|door|side scenes.py forest_winter|forest_spring|city|yard|mountain|line_end out.jpg` shows how they go together, with plain boxes for the buildings.

## Looking at them
`look.py out.jpg day SM_Rail_Torn@0,0`, `scenes.py road|ice|bridge|coast out.jpg`, `catalogue.py`. `make.py Rail` rebuilds only the pieces with that word in their name.

## What the reviews said
Independent reviewers judged pictures only, in six rounds. The first version of the whole set got 5 out of 10, the second 6.5. The six faults of that second round were then reviewed again on their own:
- **Accepted:** the river landing, as long as nobody sees its back.
- **Nearly:** the fallen tree (the rim of its pit) and the railway crossing (its lower edge, and rails that need a next piece).
- **Usable far away only:** `Snow_Dug`.
- **Not ready:** `Steps_*`, `Trampled*` and `Tracks_*`, 10 pieces, last score 4 out of 10. Close up the prints look like lumps instead of hollows, and the border of each strip shows. A mesh laid on top of the ground is the wrong way to do this. Better: decals with depth, or prints pressed into the snow ground itself, made in Unreal. `import_landscape.py` leaves these out unless they are named.

Everything else has only had the first two rounds.

**The new places** had three rounds, each by a fresh reviewer, on pictures only: 4 to 6, then 5 to 6.5, then forest in winter 6, forest in spring 7, city 6, pass 5.5, end of the line 7 out of 10. The yard was last scored in the second round (5.5).
- **Any distance:** the mountains as a backdrop, the traffic signal.
- **From about 5 m:** ruts and dug way, spring creek, moss and snow patches, cliffs, trunks, buffer stop, spring gravel, the drift in the pass.
- **From about 15 m only:** the three buried cars. Nearer they are lumps without glass or lights.
- **Not good yet:** the rails where they run into the drift in the pass; they end in points. Hide the spot with blown snow or stand the train there.
- **Changed after the last round and not reviewed again:** the ice hole, the bare spots on the winter paths, the foot of the switch stand.
