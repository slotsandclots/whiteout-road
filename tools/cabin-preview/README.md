# Preview of the people in the car, without Unreal

Runs the real `WRCabin.cpp` and the seated part of `WRPoseAnim.cpp` against small stand-in types and draws the result with a software renderer. Linux, `g++`, `ffmpeg`, Python with `bpy` (the Blender module, about 430 MB), `numpy` and `Pillow`.

1. Copy this folder to `/tmp/cab` (the paths are fixed). Set `REPO` if the clone is not `/home/claude/whiteout-road`.
2. `skel.py`, then `mesh.py`, read the character FBX files from `R` at the top of each (`<name>/import/SK_<Name>_Outfit.fbx`, `_Face.fbx`, textures). They write `<name>.skel`, `.mesh` and `.pts`. **These come from licensed packs: keep them, and pictures made from them, out of git.**
3. `bash mk.sh` builds `prev`.
4. `bash sh.sh b.txt 0.5 21.5 12 6 a.jpg` draws a contact sheet, every 12th frame, six wide. With `1` for every frame, `q/all/*.ppm` are the frames of a film: `ffmpeg -framerate 24 -i q/all/%05d.ppm -pix_fmt yuv420p film.mp4`.
5. `stat.py` and `still.py` measure: glances of the driver, neck, hands over a neighbour's seat, how long a look is held. `./prev b.txt o 24 0 60 0 50` prints elbows, wrists and hand speeds without drawing; `ACT=1` prints every value.

`b.txt` is the script: seats, who sits there with the numbers of `data/cabin.json`, lines, shots. `tense.txt` is the same in a frightening moment, before the hand habits were added.

Stand-ins, not to be judged: car, wheel, light, finger shapes, mouth. The director (`WRCabinStage.cpp`) does not run here. `stagefix.sh` only checks its syntax against `stage.cpp`; what it still reports are gaps in the stand-in types.
