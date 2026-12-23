# Generator of the Avalanche and Ice Road intros

`data/intro_avalanche.json` and `data/intro_iceroad.json` are written by these scripts. Edit the scripts, not the JSON, or the next run overwrites the change.

| File | What it makes |
| --- | --- |
| `ava.py`, `ice.py` | the two intros: shots, cameras, lines, people, props, lights |
| `snd.py` | sounds and the simple materials of both |
| `common.py` | helpers and the writer |
| `scn.py <scene> <opening>` | turns a play scene into a fake intro `data/*_zz.json`, so that the preview can draw it. Delete `data/*_zz.json` afterwards, never commit them |
| `check/` | draws the cab with the real snowplow in Blender (`runcab.sh` for the intro, `runcabz.sh` for a play scene made with `scn.py`) |

Run from the root of the repository, in this order:

    python3 tools/anim/make_snow_moves.py
    python3 tools/intros/snow/ava.py
    python3 tools/intros/snow/ice.py
    python3 tools/scenes/make_rooms.py
    python3 tools/anim/check_game_moves.py data/moves_avalanche.json
    python3 tools/anim/check_game_moves.py data/moves_iceroad.json
    node reference/validate.js

Then copy `data/` to `WhiteoutRoad/Content/Data` (`CopyData.bat`). The play scenes `avalanche` and `iceroad_lake` in `data/scenes.json` are taken from the last shots of the intros by `make_rooms.py`.

`check/` needs three things that are not in the repository: the preview tool built in `/tmp/pv` (or set `PV`), a Python with `bpy` (set `BPY`), and `snowplow.blend` in `/tmp/vw` (`tools/vehicles/snowplow.py` builds it). About a minute per frame.
