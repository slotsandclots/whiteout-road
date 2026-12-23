# Handover: characters

State: Dec 23 2026, 00:25 UTC. Written by the thread that made them. Words: **implemented** = in the branch, **compiled** = built by Unreal, **imported** = in the Content folder on the PC, **tested** = ran in the game, **reviewed** = an independent reviewer (another Claude) looked, **approved** = Noble said so.

"Project files" are not on the PC and not in git. What Codex needs from there has been copied to the PC, see "Where things are".

## State of each person

| Person | Imported, seen in the game | Review score | Approved by Noble |
|---|---|---|---|
| Walt | yes (build 5690683, `in-game-4`) | 7, studio light | No. Noble said "Walt look okay", then asked for the belt to be fixed. The belt fix is imported; Noble has not commented on it |
| Dale | yes | 7 | no |
| Mara | yes | 6.5 | no |
| Vivian | yes | 6 | no |
| Irene | yes | 5 | no |
| Toby | yes | **4 in the wreck film** | no. **Don't show Noble yet**, see below |
| The player (parka, trousers, boots) | yes, standing at camp by night | 6, from Blender only | no |

Scores of the five adults come from the build of Dec 22 before the last repairs (`in-game-3`). The repaired versions are in the game but have had no score of their own. Nobody has ever seen seated people in the car from close by in the game: the six "car" pictures show the van from outside.

## The code

| Piece | Implemented | Compiled | Tested, seen |
|---|---|---|---|
| Heads driven by the pack's face rig, with own head size and softer moods (`UWRFaceAnim`, `Feel`, `head`, `size`) | yes | yes, 5690683 | yes, wreck film 4 and `in-game-4` |
| Recipes `player` and `player_plain`, with the plain look as fallback | yes | yes | yes, the new coat shows |
| `WRPersonBounds`: heads no longer vanish in close-ups (fdbabaa) | yes, PR 92 | **no** | **no** |
| Second coat shape for sitting (`seat.py`) | half, off by default | no game code exists | Blender only |

## Known problems, most important first

1. **Walt has no head in his camp close-ups** (`previews:in-game-4/night_6.jpg`, `night_8.jpg`). Most likely cause: Unreal culled it. The head mesh has no physics asset, so its bounds sit where a *standing* person's head is; Walt kneels, and in a close-up that place is out of the picture. In the wide shot the head is there, and acted scenes already widened the bounds and then set them back to 1. PR 92 widens them for everybody, always. Look at a kneeling close-up of Walt and of Dale after the next build. If the head is still missing, check the detail levels of `SK_Walt_Face`.
2. **Toby's face.** Blind guess in the film: a boy of 10 (8 to 13); he is written as a teenager and his voice is that of a 15-year-old. Earlier versions were guessed 13 and 15, but looked worse as a face (3 of 10). To do: less hair volume, clumps, a parting, a soft hairline; irises and pupils that read, thinner lids, lashes; a narrower mouth with a lip edge and a weaker frown; pores and cold redness; a longer lower face, stronger nose and jaw. Then ask someone who doesn't know him for age and gender from an in-game picture, and show Noble only if the answer is a boy of 13 to 16. Noble on the first version: "does not look like a kid. He looks like a middle-aged woman", and suggested a shorter hairstyle.
3. **Bare skin through clothes** of about five passengers bending forward (wreck film 4, 26.00 s). Cure: hide the body under the clothes. These are extras in pack clothes, not our seven.
4. **Red scraps of Walt's shirt come through the front of his jacket** when he kneels with crossed arms (same two pictures).
5. **Long coats don't sit.** The front hem rides up and the back hem scoops when seated, kneeling or climbing. Judged for the player in Blender; Irene, Vivian and Mara have not been checked.
6. **Raised arms** pull a web of cloth between arm and body. Elbows hold to 90 degrees; about 115 is fine for a short gesture; at 130 the sleeve collapses. Keep Walt's upper arm near the body in close-ups. Dale's sleeve creases.
7. **Hair** still reads as a helmet with a hard front edge, worst on Irene and Toby. Irene's mouth rests in a smile, which makes her look like the one who isn't human: it needs a neutral rest.
8. The player: hood like a cushion with sausage ends, pockets that fold while walking, shoes that look low (laced boots with a 15 to 20 cm shaft wanted), stiff straight folds on the back.
9. Snow on coats and hats has hard white edges up close. It comes from the storm system, not from the clothes.
10. Small: a mark at the back of Toby's neck, Mara's thin crown, coarse checks on her turtleneck, white glints on Vivian's lip and ears, a step across Vivian's sweater.

## How a person is made

Everything is scripted. `CHARACTER=<name>` picks the person, `CHARACTER_WORK` the work folder. It runs with `pip install bpy scipy scikit-image pillow` (used here: bpy 5.3.1) without the Blender program. The order of the scripts for each person is in `tools/characters/README.md`. Until now everything ran in the cloud: one person took minutes on four cores.

- **Body.** Epic's City Sample Crowds people, the tall male and female bodies. The body itself stays the pack's.
- **Face.** `face_sculpt.py` plus `<name>_face.py` move the points of a pack head and nothing else. Order of points, UVs, bones and weights stay, which is why the face can still talk.
- **Expressions and speech.** The pack's rig data ("DNA") is borrowed from the head the face was made from (`dna` in the recipe; without it the mouth stays shut). `UWRFaceAnim` plays the pack's mood clips and lip shapes. `feel` weakens moods for faces the clips don't suit (Toby .6). `talk.py` with `dna.py` plays the same rig in Blender. Always look at a new face that way: a face that is fine at rest can grimace when it talks.
- **Hair, brows, beards.** `hair.py` grows locks and braids as thin strips inside the face mesh, with one more material slot.
- **Clothes.** A shell is drawn around the dressed body, draped with cloth simulation with the arms down, given bone weights and turned back to the pack's A-pose. That is what keeps them from looking moulded. `trim.py` and `wool.py` add collars, lapels, pockets, seams and fur. Quilted jackets (Toby) need no simulation. Textures are baked to D, N and ORM.
- **Things worn** on one bone, such as Walt's hat, are listed under `wear`.
- **Movement.** Our people have no animations of their own. Bones are the pack's, so the pack's clips and the movements in `data/moves*.json` work on them. Clothes follow the body's bones (leader pose). There is no cloth simulation in the game.
- **Recipe.** `data/wreck_people.json`, with a copy in `WhiteoutRoad/Content/Data/`. Both must be equal. `else` names the look used while a person's files are missing (`mara_plain`), and extras copy the plain look.

## Import

1. Copy the FBX and PNG files to `_blender\import\`.
2. In Unreal run `tools\characters\import_walt.py` first (it makes the cloth material the others borrow), then `import_<name>.py`. Shared code: `import_person.py`.
3. Check: bones equal the original (`bonecheck.py`), no "Art: our own '...' is not on this machine" in the log, the face moves, no seam at the neck.

In the FBX files exported from Unreal the bones are in centimetres already; only the mesh needs times 100.

## Where things are

| What | Where | In git |
|---|---|---|
| Scripts, README | `tools/characters/` | yes |
| Finished import files, all seven | PC: `_blender\import\`; also project files `characters/<name>/import/` | no |
| Files exported from Unreal, the starting point | PC: `_blender\export\<name>\` | no |
| **Blender sources**: heads as `.blend`, clothes parts, simulations, baked textures, raw helper scripts | PC: `_blender\work\characters\`, 21 zips, about 300 MB, `README.txt` there; also project files `handover/characters-sources/` | no |
| Meshes in the game | PC: `WhiteoutRoad\Content\Characters\<Name>\` | no |
| Pictures from the game | branch `previews`: `characters_own`, `characters_own_2`, `in-game-4`; project files `characters/in-game-1` to `-4` | pictures only |
| Player's coat, sleeve tests | project files `characters/player/`, `characters/sleeves/` | no |
| Reviews | project files `reviews/round-4/characters-2.md` to `-5.md`, `reviews/round-5/wreck-film-4.md` | no |

`_blender\` is ignored by git. It exists on the PC and, in part, in the project files, so don't delete it.

## Licences

- City Sample Crowds (Fab page, read on Dec 22): "Allows usage with AI: Yes", and only for Unreal-based products. Its files and everything made from them (our heads, bodies, exports, sources, curves such as `concerned.json`) never go into git, onto a web page or into an AI generator. Rendered pictures and films are fine.
- Not to be used: the polycornStudio jacket and the Paradoox chullo hat from Fab. They are marked "Allows usage with AI: No".
- Our clothes are drawn by our scripts, but they carry the pack's bones and were fitted to its bodies. Treat them like the pack.

## Tried and dropped

- The fitted Fab jacket on Walt. Noble: "His jacket looks like it's molded into his body".
- Tight trouser shells: the simulation exploded. About 18 mm of room is needed under a coat.
- Telling sleeve from skirt by position: wide skirts reach as far out as the elbow. The way along the cloth works.
- Lifting single points of a collar out of the cloth under it: it tears. Whole rings must move together (`rigid()`).
- A slate blue coat for the player: it sank into the night. Now a warm grey-green.
- Long fringes and full lips on Toby: he read as female.
- One set of bone weights for sitting coats: see problem 5.

## Noble's wishes about people

- Own models made in Blender with MetaHumans as the base (Dec 22). Realistic and low-poly people are never mixed in one scene.
- Clothes are separate, heavy garments that fit a blizzard evacuation, with thickness, folds and a gap to the body.
- Nobody pops in or out of a scene, no frozen figures. People in the car turn, gesture and react.
- Toby is a boy. The player's clothes say nothing about who the player is.

## What comes next

1. Build PR 92 and take a close-up of Walt kneeling at camp.
2. Hide the body under clothes (problem 3).
3. Toby's face (problem 2).
4. Seated coats. `seat.py` (`SEAT=1`): the back hem already lies on the seat, the front of the skirt still sinks into the thighs. Then export the two halves as morph targets `Sit_L` and `Sit_R`, and drive them in C++ by the bend of each thigh, 0 at 12 degrees and 1 at 78. Parts that follow a leader pose take over its morph values.
5. Hair and Irene's resting mouth, then boots for the player.
