# Handover: vehicles, props, trees and snow

State: December 23 2026. Everything is pushed. Nothing is in `main`.
Words: **implemented** = on a branch; **compiled** = built by Unreal; **imported** = the meshes are in the project on Noble's PC; **seen** = somebody looked at it, and where; **approved** = Noble said so.

## In one minute

- Older models are merged into `wip/second-build` and imported on the PC. Hardly any of them has been looked at in the game.
- The snow set is the newest: PR 94 (`wip/snow-props` 0d348fd), merged into `wip/second-build` as 80c998e on December 23, **not compiled when this was written, not imported**. While its meshes are missing the game should look and behave as before.
- Start here: compile, then take pictures of the ambulance, hearse, snowcat, tent and radio in the game. Then import the snow set and compare the same scenes before and after.

## State of each part

| Part | Implemented | Compiled | Imported | Seen | Approved by Noble |
|---|---|---|---|---|---|
| Snowplow | PR 34, merged | yes | yes | Blender; in the game by Claude, no written judgement | "Snowplow looks pretty good", on the Blender pictures (voice call, speaker not verified). Not from the game |
| Ambulance, hearse, snowcat | PR 46, merged | yes | yes | Blender only | no opinion given |
| Tent | PR 46, merged | yes | yes | Blender only; not placed in any scene by us | no opinion given |
| Two-way radio, hanging microphone | PR 64, merged | yes | yes | Blender; no judged game picture known to us | no |
| Snow lumps, torn bus trim | PR 64, merged | yes | yes | same | no |
| Army truck, helmet, hut, barrier, mast, car-roof snow, mound | made by the Checkpoint thread with our kit | yes | yes | see `checkpoint.md` | see there |
| Five conifers, drifts, banks, caps, buried fence, sign, marker | PR 94, merged | **no** | **no** | Blender only | no |
| `WRSnow.cpp` and its hooks in five files | PR 94, merged | **no** | n/a | n/a | no |

"Imported" was read from the folder list of `Content\Vehicles` on the PC on December 23; it says the files exist, not that they look right.

Tested, in the cloud only: `names.py`, both validators, rules equal to JavaScript in all six openings. None of these covers how anything looks, or the scene code.
Independent looks: one at the four vehicles and one at the radio and wreck props (Blender pictures), one reading of the snow code. Nobody has reviewed the trees and snow shapes independently as pictures.

## How a model is made

Everything is a Python script in `tools/vehicles/`; `README.md` there has the commands. Blender runs as the package `bpy` (5.3.1 used), plus `shapely` and `scipy`. Nothing is installed on Noble's PC and nothing is downloaded. A rerun rebuilds every model.

1. `<model>.py` builds the shapes. `kit.py`: bent panels, tubes, turned parts, lying snow. `car.py`: wheels, arches, lamps, seats. `weather.py`: rust, salt, chips.
2. `look.py <model> day|night <views>` takes pictures.
3. `bake.py <model> <Set>` bakes colour, normal and ORM. The red of ORM is the paint mask, so `art.json` can recolour a vehicle.
4. `bake.py <model> export` writes FBX, PNG and `vehicle.json` to `~/vehicle-work/out/<model>/`.
5. Copy that folder to `F:\Whiteout Road\_blender\import\<model>\`. Inside Unreal run `tools\vehicles\import_vehicle.py <names>`. **Always give names:** without them it imports every folder there, the snow set too.
6. Assets land in `/Game/Vehicles/<Folder>`, which is not in git.

Trees are different: `needles.py` draws the texture sheet from modelled twigs, `snow_trees.py` builds, photographs the far version (`far`) and exports. No `bake.py`.

Rules worth knowing
- Metres, X forward, Y left, Z up. Unreal mirrors Y: Blender y +1.17 m is y -117 in the game.
- `else` in an `art.json` vehicle names the stand-in while ours is missing. Any other missing path under `"wreck"` turns the whole game low-poly. Slots under `environment` are safe to leave missing.
- Nanite is switched on at import, except for see-through parts, trees, and the snow shapes (the scanned ground snow was not made for it).
- A material slot named `lamp` has a scalar `Glow`.
- `data/art.json` starts with a byte order mark; keep it. After a data change copy to `WhiteoutRoad/Content/Data`.

## The snow set

`docs/snow.md` on the branch explains slots, wind direction and how to place pieces. In short: snow sits on -X, +X is turned down the wind; trees sway through one material number set by the storm; `"snowy"` lists in `scenes.json` place pieces in roadside, campfire, church_steps, gas_stop and narrows; parked cars with `"snow"` get a cap and a drift behind them; the drive and the crash film get banks.

Triangles: trees 2,300 to 5,600 near, 800 to 1,800 further off, 8 far away. Banks about 20,000, reduced by the import from afar. Frame rate never measured.

After its import, check:
- the log for `TREE ... weights 3` and for material errors (the sway is a small custom shader, never compiled)
- tree size: our sizes assume the old conifer is about 12 m high at scale 1. That was a guess (factor 1.3 in `AddOwnTree`)
- placed pieces against people, cars and cameras: positions were read from the scene data, never seen
- the crash film: our banks are higher than the old ones (about 58 cm against 46) and longer trees stand near the bus
- shimmer or a visible jump where a tree changes to its far version

If the trees disappoint, empty the five `snow_pine_*` slots in `data/art.json`: the old conifer is back, no build needed.

## Known problems

- `snow_front` (snow packed into a car's front) looks like a flat slab. Not used anywhere. `snow_hood_*`, `snow_arch`, `snow_plow_edge` and `snow_tail_small` are finished shapes that no code or scene uses yet. Hood caps need the height and place of each car's hood.
- Hood caps and roof caps are stretched to fit. On the hearse the roof cap has rather straight sides.
- Seats, and hands on the wheel, were never checked in the ambulance, hearse and snowcat with real people.
- The back of the hearse is empty on purpose: who lies there depends on the story.
- The radio's channel window stays dark because the build thread asked for that.
- `truck` in `art.json` is City Sample `vehicle11`, really a bin lorry.

## Tried and dropped

- Hearse headlight frames cut from panels: jagged. Now built from bars.
- Rust on the worn edges of small props: looked wrong. `CHIP` gives the colour under the paint instead.
- Smooth snow lumps looked like rocks. Flat breaks, layers, grit and drifted snow round them fixed it.
- Conifers with evenly set branches looked like feather dusters. Random length, height and width fixed it. Far trees with only a few big branches looked bare; two crossed pictures of the tree replaced them.
- Random yaw for trees: their snow would lie on any side. Now 15 degrees either way, five shapes, half of them mirrored.

## Where things are

| What | Where |
|---|---|
| Scripts | `tools/vehicles/` in the repo |
| Import files of the snow set, all Blender files, pictures | branch `vehicle-files` (never merge it; no shared history) |
| Import files of all models | PC `_blender\import\<name>\`; copies in project files `vehicles/<name>/import/` |
| Import files of army truck and checkpoint props | also branch `checkpoint-files` |
| Imported assets | PC only: `WhiteoutRoad\Content\Vehicles\` |
| Pictures | project files `vehicles/*.jpg`, `vehicles/wreck-props/`, `vehicles/snow-pictures/` |

Licences: these models contain no bought or downloaded parts. The ground snow they borrow at import is a Megascans surface and stays on the PC.

## What comes next

1. Compile `wip/second-build`, which now holds PR 94. If the snow code causes trouble, revert that merge: nothing else needs it.
2. Pictures of the older vehicles in the game (church steps with the hearse, driving in the ambulance and the snowcat, the farm, the snowplow, radio close-up).
3. Import the snow set, pictures before and after, measure the frame rate, then show Noble. The request behind it: "We need better storm and fog effects" (December 22).
4. Rocks and ground were never started. The plan was to make them only where ours would beat the scans.
