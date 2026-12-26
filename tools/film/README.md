# Films of acted scenes, without Unreal

The scene's own C++ says where everybody is in every frame, how they move, what the camera sees and which lines are spoken. `film.py` plays that in Blender with our people. It is a preview: the final light, snow, faces and voices are the game's.

Needs Blender's Python (`pip install bpy numpy scipy scikit-image pillow`), ffmpeg, and the packed people. **The people hold parts of Epic's MetaHumans: never put them, or pictures of them, into git or on a public page.**

1. `sh tools/moment-preview/setup.sh /tmp/mp`, then in `/tmp/mp`: `PARTY=mara,walt,dale ./moprev h_walk - 0 0.001,0.043,... real minivan > scene.jsonl` (one time for every frame; 24 a second).
2. `CHARACTER=mara CHARACTER_WORK=... python3 pack.py people` for everybody in it (`bare` for bare feet).
3. `FILM_PEOPLE=people python3 film.py scene.jsonl f1 size=854x358 spp=10`. `step=24` gives one picture a second, `shots=2` one shot. About 8 frames a minute on four cores: the still parts of each shot are taken once.
4. `python3 grade.py cut.json film.mp4` puts parts together, with colour, grain, subtitles and sound. The top of the file explains `cut.json`.

`cloth.py` hangs the skirts of long coats as cloth (`LOOSE` in `film.py` says whose). It needs the pictures before, so it plays up to a second of them first.

`pose.py` is the game's `PoseMove`, `PoseFeet` and `ClearArms` in Python. If that changes, change it here too.
