# Places that belong to one event

`data/stop_sets.json` says what is seen while one event is on screen: the train of `s_train`, the ferry of `s_ferry`, the motel of `s_beds`. The code is `WRStopSets.cpp`.

- The place is built when the event is drawn, shown from its first page to its outcome, and hidden again.
- **If a model is not on this machine, the event stays on the stage it always had.** The log names what is missing ("Stop sets: ..."). So lines can go in before the import.
- F8, Light, "Own places for events" turns all of them off. F8, Events starts any event, and the start option `-WRAutoEvent=s_train` does too.
- An opening is never changed. An event at night can have a place too, but its strangers come the plain way: `MoWayIn` and `WRNights*.inl` know "cabin" and "town_street" by name, and a place made from those is called `set_...`.

**State: written and run in the cloud (`check.sh`), not compiled in Unreal, not seen in the game.**

## An entry

    "ferry": {
      "events": ["s_ferry"],              ids; "p_motel_*" is every stop the game builds in that place
      "like": "roadside",                 a place of data/scenes.json to start from
      "without": ["rocks", "vehicles"],   what of it to leave out
      "shots": [ ... four ... ],          any key of scenes.json: takes the place of the one in "like"
      "plus": {"set": {"props": [...]}},  goes into what is there: lists get longer, objects are filled up, single values are replaced
      "own": [{"of": "motel", "at": [1500, 820], "yaw": 90, "lit": true}],
      "maybe": [{"set": {...}}, {"own": [...]}],
      "moves": [{"id": "train", "by": [85, 0, 0], "first": 12940, "every": 1920}]
    }

The more exactly an entry names the event, the sooner it is taken: `p_motel_dog_x` before `p_motel_*`. When two name it alike, the first in the file whose models are all there is used.

**Measures.** Centimetres in Unreal's axes: x forward, y right, z up; angles are `[pitch, yaw, roll]`. In `roadside` the road runs along x at y -300, the party stands round (150, 50), the car at (-345, -35), and the cameras mostly look from the road to +y. A model made in Blender arrives with y turned round: what was at y 2.9 m is at -290.

**Things.** `set` is written as for the openings (`docs/intro-format.md`):
- a model of ours: `{"shape": "model", "mesh": "/Game/Landscape/SM_Track", "at": [x, y, z], "rot": [0, 0, 0], "repeat": [20, [1000, 0, 0]]}`
- several that belong together: `{"shape": "group", "id": "bus", "at": [...]}` first, then `"in": "bus"` on each of them and on its lamps
- `kits`: a named list of props, used with `"kit": "name"`
- `roads` are laid in whole pieces of 15.4 m, each with its middle on the line: the last one lies at the last full step before `to`
- lamps in `set.lights`: `cd`, `radius`, `color`, with `to` and `cone` a beam; `flicker` and `stutter` make it unsteady, `blink` puts it on and off once in so many seconds (also for a glowing shape), and `ends` names the answers after which it stays dark

**`own`** puts up a building of `data/own_buildings.json`, which is a copy of `tools/buildings/buildings.json`: copy it again when that changes. `at` with two numbers stands it on the ground by itself. The front looks to -x; `yaw` 90 turns it to -y, towards the road. `lit`: the version with light behind the windows. `room`: neither version, because a room stands behind the front. `leave`: parts or models to leave out. `open`: degrees a door is turned. `lamps`: candela of each lamp, 0 for none; each keeps the colour it has in the list. `in`: stands on something that moves.

**`maybe`** is what the place can do without. Each piece is taken as soon as its own models are there. Everything else must be there.

**`moves`** moves something with an `id` by so many centimetres a second. `first` and `every`: after `first` centimetres it goes on in steps of `every`, unseen, so that a train of cars that are all alike never ends. `stop`: it comes to rest after about that far.

**`map`** is kept free. When a stop gets a real Unreal map (`docs/map-trial.md`), its name goes there and the code decides which of the two is shown. Nothing reads it yet.

Events whose stop is acted (`WRStops*.inl`) must not get an entry: their people stand where the old stage has its things. `check.js` says so.

The sound goes by the event, and otherwise by the place in `like`. In the code `PlainStage(CurStage)` gives that name.

## Checking

    node tools/stopsets/check.js         events, names, order of "in", four shots
    bash tools/stopsets/check.sh         runs the real C++ over the file (g++); with a list of model paths it shows what falls back
    python3 tools/stopsets/look.py s_ferry 0 3 --w 640      pictures from the game's cameras, with people for size (needs bpy)

`look.py` finds FBX files in the folders of `STOPSETS_FBX` (separated by `:`), and the work files of `tools/vehicles` and `tools/landscape` (`LANDSCAPE` = the folder of its scripts). What it does not find is a red box of one metre.

After a change, copy both files to `WhiteoutRoad/Content/Data`.

## Rooms
Entries called `room_<name>` are written by `tools/rooms/export_stop.py <name>` from the room's own file (`tools/rooms/<name>.py`): change it there, not here. `back_room` is the exception: its models stand beside the boxes in `data/scenes.json` as `own`, so that everything that plays there gets them. `gas_shop` is modelled, but no event plays in it yet: s_cashier and s_machines are acted with a shop of their own.
