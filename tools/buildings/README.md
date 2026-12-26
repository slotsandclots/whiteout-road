# Outsides of buildings, made in Blender

What one sees from the road and at the stops. Everything is written in code and painted by code; nothing comes from a pack. **Nothing here is in the game yet**: it has to be imported in Unreal first, and no scene uses it.

Axes as in `tools/rooms`: centimetres, x = 0 is the inside of the front wall, the building goes to +x, y right, z up, the floor is z = 0 and the walls are 14 thick. One looks at the front from -x. Doors and windows of the front match the rooms on `wip/stop-rooms`.

| File | Building | Room behind it, stop |
|---|---|---|
| `house.py` | wooden house, also a cabin | `back_room` |
| `house_moved.py` | the same house on a trailer, without the trailer | `s_house` |
| `gas_station.py` | shop, repair bay, canopy, four pumps | `gas_shop` |
| `pharmacy_front.py` | brick shop with an awning | `pharmacy` |
| `motel.py`, `garage.py`, `depot.py`, `library.py`, `hardware.py`, `clinic.py`, `farmhouse.py`, `chapel.py`, `sawmill.py`, `lodge.py`, `cottage.py`, `boatshed.py` | as named | the rooms of the same name |
| `school_gym.py` | the gym and a wing of classrooms | `school_gym` |
| `rink.py` | lobby with barred doors before a round roof | `s_rink` |
| `winch_hut.py` | hut, winch and cable at the river | `s_ferry` |
| `laundromat.py`, `pawn.py`, `bank.py`, `market.py`, `vet.py`, `sheriff.py` | shops on Main Street, all from `shops.py` | `s_dryers`, `s_pawn`, `s_vault`, `s_market`, `s_vet`, `s_cells` |
| `storage.py` | two rows of units and a fence; number twelve is open, with the boots in it | `s_storage` |
| `radio_hut.py` | hut and a mast of 30 metres with red lamps | `s_tower` |
| `greenhouse.py` | iron and glass, plants and lamps inside | `s_greenhouse` |
| `nursing_home.py` | long low house, a sitter in each window of the day room | `s_nursing` |
| `barn.py` | one can look in: posts, hay, a bad loft, hams | `s_loft` |
| `ranger_cabin.py` | log cabin with a porch; `Woodshed` and `Outhouse` stand free (zero on the ground) | end in the forest |
| `apartments.py` | ten storeys, lit lobby; `Apartments_Rooms` (id `lit_rooms`) are the warm windows upstairs, leave it out until people live there | end in the city |
| `downtown.py` | `Block_A` to `Block_E`, five dark blocks for both sides of a street, zero in the middle of the front on the pavement | end in the city |
| `far_tower.py` | 32 floors for the skyline; `FarTower_Window` (id `lit_window`) is its one lit window | end in the city |
| `engine_shed.py` | one track, finished inside, doors `front_door` and `front_door_2` turn by 168 and -168; field z 0, floor and rails 55 | end by train |
| `water_tower.py` | `WaterTower_Spout` hinges at its zero, drawn up as placed; down by 55 degrees it hangs over a track 550 away in +y, 450 over the ground, and nothing may drive under it. Hide `WaterTower_Chains` then | end by train |
| `tunnel.py` | stone mouth and 15 m of tube, open at both ends; repeat `Tunnel_Tube` every 1430 | end by train |
| `station.py` | small station with a platform; z 0 is the platform, the field 40 lower | end by train |
| `city.py` | cheap storeys, windows, shop fronts, fire escapes for the city | |
| `bkit.py` | walls, windows, doors, roofs, snow, icicles, pictures | |
| `textures.py` | the surfaces the rooms don't have | |
| `buildings.py` | the export of all of them, and `buildings.json` | |

All of them: `pictures/all-1.jpg`, `all-2.jpg`, `all-3.jpg`, `all-4.jpg`.

## Making it again
Needs Python with `bpy`, `numpy` and `pillow`. `ROOM_WORK` is a work folder outside the repository.

    export ROOM_WORK=<folder>
    python ../rooms/textures.py $ROOM_WORK/tex && python textures.py $ROOM_WORK/tex
    python motel.py look front,near lit        # pictures in <folder>/out; full = larger
    python buildings.py                        # <folder>/export/buildings, all models; with names after it only those, but it empties the folder first

The trees in the pictures come from the branch `vehicle-files` and are not part of the export.

## Bringing it into Unreal
Copy the exported folder to `_blender/import/buildings` next to the Unreal project (a ready copy is in the project files, `buildings/import/buildings.zip`), then

    UnrealEditor-Cmd WhiteoutRoad.uproject -EnablePlugins=PythonScriptPlugin -run=pythonscript -script="<repo>/tools/rooms/import_room.py buildings"

It makes `/Game/Own/Buildings/SM_...` and adds the surfaces to `/Game/Own/Shared`. The script must end with `0 faults`. It deletes the import folder afterwards.

## Putting one into a scene
`buildings.json` lists for each building its models with `at` and `yaw`, its lamps (`at`; `w`, `color` and `size` are what the pictures use, not Unreal's units), and how high the snow stands (`ground`; the floor is 0, so the ground is usually below it).

- `when: dark` and `when: lit`: two versions of what is behind the windows. Show one of them. **Show neither when the room itself stands behind the front.**
- The import makes **no collision**. Where one can walk, put blocking volumes along the walls.
- Doors are models of their own with the hinge at their zero, so they can open: `front_door`, `front_door_2`, `side_door`. A room brings its own door: leave ours out then.
- The barn's doors slide along y instead: shut at y = -182 and 0. `red_lamp` 1 to 3 of the radio mast can blink together.
- `drum` turns round its y axis, `porch_swing` and `bell` can swing, `bar1` and `bar2` lie across the rink's doors.
- Empty boards, boxes and cases are for the lettering of the signs.
- The snow is a model of its own (`..._Snow`) and can be left out. It ends just under the ground, so the scene's snow should reach the walls.
- The greenhouse's plants and lamps are in `Greenhouse_Lit`, as long as no room stands in it; dark, it is empty.
- A tint can't go over 1 in Unreal, so `Cast` and `Bricks` are painted pale and `bkit.py` darkens them (`PALE`).
- `house_moved`: zero is the middle of the walls at the underside, 105 above the road. `winch_hut`: the cable leaves over the guide wheel, 61 above the hut's floor.

## What the city and the train yard are modelled after
Written sources only; no picture or file from them is in here.
- Shop fronts (low panels, big panes, a board and a ledge over them): [Preservation Brief 11](https://www.nps.gov/orgs/1739/upload/preservation-brief-11-storefronts.pdf), US National Park Service.
- Stains on brick (damp under sills, white salts, soot): [InspectAPedia](https://inspectapedia.com/exterior/Stains_on_Brick.php).
- Ice at the eaves: [Canadian Building Digest 89](https://web.mit.edu/parmstr/Public/NRCan/CanBldgDigests/cbd089_e.html).
- Water tank (boxed pipe, counterweights that lift the spout clear of trains) and engine house (smoke hoods, floor level with the rails): an old handbook of railroad buildings, [tanks](https://www.e-rara.ch/zut/content/pagetext/31998710), [engine houses](https://www.e-rara.ch/zut/content/pagetext/31998768).
