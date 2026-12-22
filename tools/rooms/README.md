# Our own rooms, made in Blender

Rooms and buildings we model ourselves. Everything is written in code in game centimetres (x right, y away from the camera, z up), so a room can be changed by changing a number. Nothing here comes from a pack.

| File | What it does |
|---|---|
| `textures.py <folder>` | paints the surfaces (colour, normal, ORM; 1024) |
| `signs.py <folder>` | paints everything that is printed: menus, clock, order slips, calendar |
| `kit.py` | the modelling tools and the camera |
| `diner.py look <shots> [full]` | The Lamplight Diner, as pictures: `open choice end table counter hatch door near ceil` |
| `export.py diner` | FBX, surfaces and `room.json`, and writes the scene `diner` into both copies of `data/scenes.json` |
| `import_room.py diner` | runs inside Unreal: brings all of it to `/Game/Own/Diner` and `/Game/Own/Shared` |

## Making it again
Needs Python with `bpy` (Blender as a package), `numpy` and `pillow`. `ROOM_WORK` is the work folder, outside the repository.

    export ROOM_WORK=<folder>
    python textures.py $ROOM_WORK/tex && python signs.py $ROOM_WORK/tex
    python diner.py look choice
    python export.py diner

Copy `<work>/export/diner` to `_blender/import/diner` next to the Unreal project, then run

    UnrealEditor-Cmd WhiteoutRoad.uproject -run=pythonscript -script="<repo>/tools/rooms/import_room.py diner"

Its last line must read `0 faults`. It checks the size and side of every model against Blender's.

## In the game
A prop with `"shape": "model"` and a `"mesh"` is one of ours. If a mesh is missing the whole stage is left out and the plain set is used, so the game runs without the import.

`ScenePart("diner", id)` finds a part by name. `SetScenePower("diner", false)` puts out every lamp and everything that glows at once.
Names in the diner: `front_door kitchen_door open_sign hatch_bell receiver coffee_pot order_pad check gas_can`, `lamp1..5 globe1..5 coat1..6 plate1..6 pie1..5 fork1..5 mug1..8 box1..8`.
