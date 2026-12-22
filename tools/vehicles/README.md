# Our own vehicles

Vehicles modelled in Blender by script, with no bought or downloaded parts. Everything is rebuilt by a rerun.

Needs `pip install bpy shapely scipy`. Work folder: `VEHICLE_WORK` (default `~/vehicle-work`).

1. `python3 snowplow.py` builds the shapes (5 seconds). `kit.py` holds the helpers: bent panels with rounded edges, tubes, turned parts, lying snow.
2. `python3 look.py snowplow night q back` takes pictures. `--clay` without colours, `--baked` with the game's textures, `--paint r,g,b` in another colour.
3. `python3 bake.py snowplow PlowCab` (then `PlowBody`, `PlowBlade`, `PlowWheel`) bakes the wear in `weather.py` to textures, about 2 minutes each.
4. `python3 bake.py snowplow export` writes the FBX and PNG files to `out/snowplow/`.
5. On the PC: put them in `_blender/import/snowplow/`, run `import_vehicle.py` inside Unreal, then `CopyData.bat`.

- The red of `ORM` is the paint mask. `paint` in `art.json` colours only that, so rust, salt and lettering stay.
- Blade and snow are meshes of their own, so the blade can be lifted and the snow left off indoors (`parts` in `art.json`).
- `front` in `art.json`: how far a vehicle reaches ahead of its lamps. People and cameras keep clear of it. `bonnet`: where something can lie on it.
- `truck` is the lorry from the City Sample pack that used to stand in for the snowplow. The army trucks, the lorry and the Ice Road's articulated truck still use it.
