# Our own small things

Finds, items, supplies and what events talk about, modelled in Blender by script. No bought or downloaded parts; nothing from Epic's packs.
**None of them is in the game until it has been imported in Unreal** (below). Until then the game shows its stand-ins, so the order of import and build does not matter.

- `tools/props/finds.py`, `finds2.py`: the strange finds. `supplies.py`: tins, bottles, cans, first aid, parts, crate, blankets. `items.py`, `items2.py`, `items3.py`: things the events talk about. `places.py`: for the places a run can end at (barrels, the painted sheet, sled of firewood, tools, snowshoes, fuel drums, hand pump, coupling pin, conductor's lantern).
- `data/props.json` says which slot shows which model. `item_<id>` is the find or item with that id, picked up while scavenging. `prop_<name>` is for scenes, by slot name. An entry in `art.json` wins over it.
- Every model is in centimetres at real size, stands on z 0 with its origin in the middle, and looks to -X. Two hang instead: the string of cans (ends at z 0, 160 cm along y) and the wall clocks and photos (back at x 0).
- Every model has one texture set (colour, normal, and AO/roughness/metal in one picture). Glass, water, flames and small lamps are slots of their own with shared materials; the scalar `Glow` dims them.

## Making them

Needs `pip install bpy shapely scipy pillow`. Work folder: `PROP_WORK` (default `~/prop-work`).

1. `python3 look.py Bell` takes a quick picture. `--az`, `--el`, `--near` move the camera.
2. `python3 bake.py Bell` (or `all`) writes `out/SM_Bell/`: FBX, three PNG files and `prop.json`. Half a minute to four minutes each. Anything above 20,000 triangles is thinned out to that.
3. `python3 look.py Bell --baked` shows it with the textures the game gets.

Handwriting and posters are drawn with open fonts (Caveat, Cedarville Cursive, Homemade Apple, Special Elite, Rye, Oswald; OFL or Apache) from `~/fonts/`. They only draw the pictures and are not shipped.
Without them a plain font is used.

## Bringing them into the game (on the PC)

1. Copy the wanted folders to `_blender/import/props/` (ready-made ones: project files, `props/import/items-import.zip`, 378 MB, and `places-props-import.zip`, 93 MB; vehicles: `vehicles/import/`).
2. Run `tools/props/import_props.py` inside Unreal, a few names at a time: `import_props.py SM_Bell SM_Crate`. Without names it takes everything there. They go to `/Game/Props`.
3. `CopyData.bat`, then look at a stop with a find in it and at the car with F8, Pace, "Supplies on the car".

The import script warns when a model comes in at the wrong size or a slot has no material. **It has never been run**; the way it builds materials is that of `tools/vehicles/import_vehicle.py`, which has.
The C++ (`IsOwnProp` in `WRArt.cpp`, the pick-ups in `WRWalk.cpp`, `WRSupplies.cpp`) has not been compiled in Unreal either.
