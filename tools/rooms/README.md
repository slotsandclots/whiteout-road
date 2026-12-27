# Our own rooms, made in Blender

Rooms and buildings we model ourselves. Everything is written in code in game centimetres (x right, y away from the camera, z up), so a room can be changed by changing a number. Nothing here comes from a pack.

| File | What it does |
|---|---|
| `textures.py <folder>` | paints the surfaces (colour, normal, ORM; 1024) |
| `signs.py <folder>` | paints everything that is printed: menus, clock, order slips, calendar |
| `kit.py` | the modelling tools and the camera |
| `diner.py look <shots> [full]` | The Lamplight Diner, as pictures: `open choice end table counter hatch door near ceil` |
| `church_hall.py look <shots> [full]` | The church hall of the town meeting: `out greet clerk dark dark2 lamp behind lapels near1-4`; its writing is `hall_signs.py <folder>`. The coats stand on laths tied to the chairs (`Coat`), hats are placed on the lath's end |
| `intro_props.py look` | single things for the Hospital and Funeral intros: draped blanket, drip bag, tray, steel case, broken rafters and planks. `export.py intro_props` writes no scene; the intros name the models themselves |
| `intro_snow.py look` | the trodden snow in the corridor of the Hospital intro, the heap under the window and the wet bare footprints. `export.py intro_snow`, as above |
| `hospital_intro.py` | what only the acted Hospital intro needs (the ward, the long corridor), and the list of props that stands in for `props` in `data/intro_hospital.json` |
| `intros.py write <room>`, `look <room> <seconds>` | writes that list into the intro as `own`; pictures of an intro at any second, with everything where the game has it (needs the preview program, see the file) |
| `export.py diner` | FBX, surfaces and `room.json`, and writes the scene `diner` into both copies of `data/scenes.json` |
| `import_room.py diner` | runs inside Unreal: brings all of it to `/Game/Own/Diner` and `/Game/Own/Shared` |
| `make_ice.py` | runs inside Unreal, once: the glossy lake ice of the Ice Road intro, `/Game/Own/Shared/M_Ice` (`ice` in `art.json`) |

## Making it again
Needs Python with `bpy` (Blender as a package), `numpy` and `pillow`. `ROOM_WORK` is the work folder, outside the repository.

    export ROOM_WORK=<folder>
    python textures.py $ROOM_WORK/tex && python signs.py $ROOM_WORK/tex
    python diner.py look choice
    python export.py diner

Copy `<work>/export/diner` to `_blender/import/diner` next to the Unreal project, then run

    UnrealEditor-Cmd WhiteoutRoad.uproject -EnablePlugins=PythonScriptPlugin -run=pythonscript -script="<repo>/tools/rooms/import_room.py diner"

Its last line must read `0 faults`. It checks the size and side of every model against Blender's. Only then does it write the
asset `Ready`, without which the game keeps the plain set, and removes the import folder.

## In the game
In `data/scenes.json` a place can have two sets: `set`, made of boxes, and `own`, made of our models. `own` is used when every
one of its models and `Ready` have been imported, otherwise `set`. `export.py` writes only `own`; cameras, spots and the rest of the scene
belong to the event.

A prop with `"shape": "model"` and a `"mesh"` is one of ours. `ScenePart("diner", id)` finds a part by name.
`DouseLamps("diner", true)` puts out every lamp and everything that glows at once.
What the acted scene brings itself is in `ACTED` in `diner.py`: the front door, the laid places and the coffee pot. It uses our
models for them too (`DinerModel` in WRMoments.cpp).
Names in the diner: `kitchen_door open_sign hatch_bell receiver order_pad gas_can`, `lamp1..5 globe1..5 coat1..5 mug6..8 plate6 box1..8`.
`STAGE` in `diner.py` holds what the place needs beside the room: where it stays dry, the snow outside, the air.

`hospital.py` is the corridor of the Hospital opening, `funeral.py` the church, `church_hall.py` the town meeting. `ward_signs.py` and
`hall_signs.py` paint what is written there. `tools/scenes/make_rooms.py` writes the plain rooms of the openings anew and leaves `own` alone.

## Rooms of the stops
`stopkit.py` holds what they share, `textures_stops.py <folder>` paints more surfaces, every room has a `<room>_signs.py <folder>` for its writing. Rooms: `back_room motel farmhouse garage pharmacy gas_shop hardware cottage depot library clinic chapel wedding sawmill boatshed lodge school_gym day_room greenhouse market`, and `chairs` (twelve chairs for the street in `s_chairs`, their places are written by hand in `data/stop_sets.json`; `python export.py chairs`).
Rooms of the endings, not tied to an event yet (`EVENTS` is empty, so `export_stop.py` writes no entry): `ranger_cabin` (forest), `lobby shared_kitchen roof` (city), `engine_cab train_car train_platform` (train). `OTHERS` in a room names models of other workshops that stand in it. The floors of the train lie at z 205 and 129, so `player` has a third number there. `lodge.py` needs scikit-image the first time (the skin of the deer), later it reads what it kept in `<work>/cloth`.

    python textures_stops.py $ROOM_WORK/tex; python motel_signs.py $ROOM_WORK/tex
    python motel.py look cam0,cam2          the game's own cameras, with plain figures for size
    python export_stop.py motel             models, surfaces, and the entry in data/stop_sets.json (docs/stop-sets.md)

Bring them in with `import_room.py <room>`, like the others. The inside of the front wall is x 0, the room goes towards +x.
