# Our own vehicles

Vehicles modelled in Blender by script, with no bought or downloaded parts. Everything is rebuilt by a rerun.

Needs `pip install bpy shapely scipy`. Work folder: `VEHICLE_WORK` (default `~/vehicle-work`).

Made so far: `snowplow`, `ambulance`, `hearse`, `snowcat`, `tent`, `army_truck` (its curtain, `SM_Army_Flap`, is a mesh of its own: narrowed along y it is drawn open) and `checkpoint_props` (helmet, guard hut, barrier, a fallen lamp mast, a snow cap for car roofs, a mound of trodden snow). Each is one file. `kit.py` holds the helpers (bent panels with rounded edges, tubes, turned parts, lying snow), `car.py` the parts vehicles share (wheels, arches, headlights, panes, seats, wipers, icicles), `weather.py` the wear.

1. `python3 hearse.py` builds the shapes (seconds). Its `SETS` name the texture sets, `PARTS` which sets end up in which mesh, `PAINT` its colour, `WEAR`, `DIRT`, `LOW`, `SPRAY` and `SEAMS` how worn it is.
2. `python3 look.py hearse night q back` takes pictures. `--clay` without colours, `--baked` with the game's textures, `--paint r,g,b` in another colour.
3. `python3 bake.py hearse HearseBody` (then its other sets) bakes colour and wear to textures, one to three minutes each.
4. `python3 bake.py hearse export` writes the FBX and PNG files and `vehicle.json` to `out/hearse/`.
5. On the PC: put that folder in `_blender/import/hearse/` and run `import_vehicle.py hearse` inside Unreal, then `CopyData.bat`. Without a name it imports every folder that has a `vehicle.json`.

Small props work the same way (`cb_radio.py`, `wreck_bits.py`, `checkpoint_props.py`). They are modelled too big, because the wear is made for things the size of a truck, and `SCALE` brings them back; `MOVE` puts each mesh on its own origin. `CHIP` is the colour under worn paint, `SCRATCH` how scratched it is. A material named `lamp` keeps that slot name; its scalar `Glow` switches it on.

- The red of `ORM` is the paint mask. `paint` in `art.json` colours only that, so rust, salt and lettering stay.
- Blade and snow are meshes of their own, so the blade can be lifted and the snow left off indoors (`parts` in `art.json`).
- `front` in `art.json`: how far a vehicle reaches ahead of its lamps. People and cameras keep clear of it. `bonnet`: where something can lie on it.
- `else` in `art.json`: the ready-made vehicle that takes over, in the same colour, while ours is not on the machine. So the order of import and build does not matter.
- `tent` is loaded like a vehicle: `{ "v": "tent", "at": [x, y], "yaw": 0 }` in a scene. Its door is on +X, the floor is 520 x 440 cm, the ridge 272 cm high. If it is not on the machine nothing is placed.
- `truck` is the lorry from the City Sample pack that used to stand in for the snowplow. The lorry and the Ice Road's articulated truck still use it.

## For the new stops

- `school_bus` (`s_schoolbus`): door folded open, lamps on inside, 9 rows of benches. Driver's hips at x 2.55, y .62, z 1.62.
- `train` (`s_train`): locomotive, coal, tank, mail and passenger car and a bogie. Glass, lamps, snow and ice of each car are a second mesh, `..._Lit`, at the same place, so the cars themselves can use Nanite. z 0 is the top of the rail. `BOGIES` in the file says where the bogie goes under each car, `X` in `train_look.py` how the cars stand behind each other; `python3 train_look.py come pass` takes pictures of the whole train.
- `boat` (`r_trailer`): the boat and its trailer are two meshes. On the trailer the boat stands at x 35, z 62 cm.
- `house_mover` (`s_house`): lorry and trailer. The trailer goes at x -760 cm behind the lorry; the house (`tools/buildings/house_moved.py`) stands on it at z 105 cm.
- `ferry` (`s_ferry`): z 0 is the water, the deck at 90 cm. The cable is a mesh of its own, 30 m, laid at y 290, z 160 cm. The hut with the drum is `tools/buildings/winch_hut.py`.

Not in the game yet: they have to be imported, and the stops still use their old stand-ins.

## Trees and snow

- `python3 needles.py` draws the texture sheet of the conifers from modelled twigs (half a minute). `python3 snow_trees.py far` then takes the pictures for the farthest weight, `snow_trees.py day row near wood` looks at them, `snow_trees.py export` writes `out/snow_trees/` with a `tree.json`. They need no `bake.py`.
- `snow_shapes.py` (drifts, banks, caps, buried fence, sign and marker) works like a vehicle: build, look, bake `BuriedFence`, `BuriedSign`, `BuriedPost`, export. Its snow takes the game's own ground snow at import.
- `import_vehicle.py snow_trees snow_shapes` imports both. How the game uses them: `docs/snow.md`.
