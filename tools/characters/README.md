# Our own characters

Characters are made in Blender from the City Sample (MetaHuman) base people. Everything is scripted, so a change is a rerun.

Work folder: `CHARACTER_WORK` (default `~/character-work`). `src/` in it holds the FBX files exported from Unreal. Needs `pip install bpy scipy scikit-image pillow`.

Order: `body.py`, `jacket_sim.py`, `jacket_build.py`, `hat.py`, `boots.py`, `pants_sim.py`, `pants_build.py`, `belt.py` (after every rerun of the jacket or trousers), `face_build.py`, then `walt.py full,front,q,back` and `poses.py walk,sit,crouch,reach` to look at him, and `export.py outfit hat face`.

`CHARACTER` picks the person (default `walt`). Everyone but Walt has a folder of their own in the work folder, with `src/` in it.

Toby (`CHARACTER=toby`): `body.py`, `toby_face.py`, `toby_jacket.py`, `toby_pack.py` (after every rerun of the jacket: it presses the straps into it), `boots.py`, `pants_sim.py`, `pants_build.py`, then `toby.py full,q,rear` and `toby.py poses walk,sit,crouch,reach`, and `export.py outfit pack face`. His jacket needs no simulation, since down holds its own shape.

The player (`CHARACTER=player`): `body.py`, `coat_sim.py`, `player_jacket.py`, `boots.py`, `pants_sim.py`, `pants_build.py`. Then `export.py outfit` (the player keeps the pack's face and hair) and `import_player.py` in Unreal. `standin_face.py` puts the pack's untouched head on for looking. Nothing the player wears may say who they are.

- `night.py` shows a person 8 m away on snow in the dark, to judge a clothing colour. `bend.py` shows how far the sleeves bend when seated: 90 degrees at the elbow is fine for everyone.
- Clothes are draped with cloth simulation over the dressed body with the arms down, then turned back to the A-pose. That is what keeps them from looking moulded.
- `face_sculpt.py` moves the pack's face by position only. The points, UVs and bone weights stay, so the face still talks and uses the pack's skin.
- Moustache, brows and hair are thin strips in the face mesh (`M_Walt_Hair`).
- `talk.py` plays the pack's own face rig (`dna.py` reads it) on a head in Blender, with moods and speech as in the game. Look at every new face that way: a shape that is fine at rest can be a grimace when it talks.
- `bonecheck.py` compares the bones of the export with the original. They must be equal.
- In Unreal: put the FBX and PNG files in `_blender/import/` and run `import_walt.py`, then `import_toby.py` (it borrows Walt's cloth material).

The FBX files, and the meshes made from them, are Epic content for Unreal projects only: never commit or publish them.

## Stand-ins

Every companion except Walt (whose model was in the game first) has in `wreck_people.json` an `"else"`: the name of their earlier look (`mara_plain`), which is used while any of their own files is missing on the machine. Extras that are "like" a companion copy the plain one, or they would walk around in that companion's own clothes.

## Proportions

`"size"` in the recipe scales a whole person; `"head"` scales only the head (the face's own rig does it, `FWRFaceProxy`). Toby is `.88` with a head of `1.13`: a grown person's head on a smaller body is what makes someone read as a child.

`"feel"` says how much of a mood and of speech reaches the face (Toby `.6`): the clips were acted by grown-ups.

## Unfinished: coats that sit

Bone weights alone cannot make a long coat sit: the front hem rides up and the back hem scoops. `seat.py` drops the skirt over a seated body with cloth simulation and keeps the difference as a second shape (`sit` in the part file, one half for each thigh; `bends()` in `pieces.py` blends it in from 12 to 78 degrees of thigh bend). It is **off** unless `SEAT=1` is set, so a normal rerun gives the coats that are in the game.

State: the back hem lies properly on the seat. The front of the skirt still sinks into the thighs. Not done: a front that lies on the thighs, the export as morph targets (`Sit_L`, `Sit_R`), the game code that drives them by the thigh angle, the other long coats (Irene, Vivian, Mara). Delete `work/seat.npz` when a parameter changes, or the old result is used again.

## Looking

- `near2.py pose:x,y,z,distance,side,height ...` takes close pictures of a dressed person in a pose (poses are in `poses.py`).
- `tt3.py own` shows the talking face from four sides. `talk.py` needs `FACE_DNA` (the pack's head `.uasset` on the PC) and, for a mood of the pack, `FACE_CLIP` (made from the pack's clip, so it stays out of git).
- `lineup.py` shows one person standing from a fixed camera, so that heights compare.

## In the game

Unreal decides whether a head is in view by where it is on a person standing upright. `WRPersonBounds` in `WRDirector.h` widens that. Without it a kneeling person loses their head in a close-up.
