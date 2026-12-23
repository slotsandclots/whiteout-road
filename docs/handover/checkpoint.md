# Handover: the Checkpoint opening

State of Dec 23 2026, 00:20 UTC. Covers the acted intro, the first playable screens, and the army truck and checkpoint models. Nothing here is under way. Everything is in `wip/second-build` (checked at cda0dd5); nothing is in `main`.

## Status, kept apart

| Part | Implemented | Compiled in Unreal | Tested | Seen in Unreal | Reviewed | Approved by Noble |
| --- | --- | --- | --- | --- | --- | --- |
| Intro, about 71 s, five shots, as of PR 60 | yes | yes | played to the first screens on the PC, 30 pictures from intro and play screens | yes, `intros/round-3/checkpoint_2` | 5.5/10 (an earlier version: 6.5/10) | no |
| Play screen from the front, Holt's own close-up while trapped (PR 78) | yes | yes, in 5690683, `Check.bat` PASS and MATCH | blocky preview only | **no** | no | no |
| Helper kneels by Holt, Holt's face, curtain, new line, snow (PR 85) | yes | **no** (two lines in `WRArt.cpp`; the rest is data) | blocky preview and data checks | **no** | no | no |
| Army truck, helmet, hut, barrier, snow cap, mound, lamp mast | yes | imported on the PC | yes, in the pictures above | yes | as part of the scene | no |

Noble has been shown the round 3 pictures and has not commented on them. The compile and `Check.bat` results come from the build thread, not from my own run. "Blocky preview" is a stand-in renderer with ball-and-stick people: it shows framing, timing and pop-ins, not light, faces, clothes or materials.

## What happens in it

`line` (0 to 9.3 s) a loudspeaker over the queue. `window` (to 21.1) Dale asks a soldier how long. `dark` (to 33.3) the floodlights go out one by one and people get out. `trucks` (to 46.6) the army drives off without lights while Corporal Holt lies under a fallen lamp mast and calls; a figure in the last truck draws the curtain. `ring` (to 71.3) people stand round Holt, a man tries to lift the mast, the radio speaks. Then the first play screen, "Look around". No narrator: only people, a loudspeaker and a radio speak. Times depend on the voice files, so they move when the voices change.

## How it works

- `data/intro_checkpoint.json` is the intro: shots, cameras, cars, props, lights, cast, sounds. Format: `docs/intro-format.md`. `WRIntro.cpp` plays it. Edit this file by hand (unlike the four other intros, it is not generated).
- `data/moves_checkpoint.json` holds the 14 body movements. It is generated: edit `tools/anim/make_intro_moves.py`, run it, then `python3 tools/anim/check_game_moves.py data/moves_checkpoint.json` (hands and feet within reach).
- `data/scenes.json`, scene `checkpoint`, is the playable place (`docs/scenes.md`). It has to match the last shot of the intro by hand: people, mast, snow, cars.
- `data/opening_checkpoint.json` is the text and the rules. `data/crew_people.json` has the helper (`queue_man`).
- After any data change: copy to `WhiteoutRoad/Content/Data` (`CopyData.bat`) and restart; no build. After text changes also `node tools/voice_lines.js`.
- Code used: `WRIntro.cpp`, `WRScenes.cpp`, `WRStaging.cpp` (the trapped person's pose), `WRCine.cpp` (close-ups).

Things that are easy to get wrong:
- **Every scene screen uses the third camera of `shots`**, and the game tilts it down by 0.12 x `fov` for the text. Aim higher by that much or heads are cut off.
- `voices` with `"pinned": true` is the speaker's own picture only while they are trapped.
- Centimetres, x towards the barrier (at 0), y right, z up. Blender's y is mirrored in Unreal. A positive head turn in a movement is to the right.
- Times such as `trucks.see+1.3` hang on spoken lines. Moving a cut means moving the light, the movement and the prop keys with it.
- Outdoors, light on people needs far less candela than the preview suggests.
- `crowd` people with `"before": true` leave once the opening's choice is made.

## Models

Built by script, no downloaded parts: `tools/vehicles/army_truck.py`, `tools/vehicles/checkpoint_props.py`, method in `tools/vehicles/README.md`. Build, `bake.py <module> <Set>`, `bake.py <module> export`, then `import_vehicle.py army_truck checkpoint_props` inside Unreal, which makes `/Game/Vehicles/ArmyTruck` and `/Game/Vehicles/Checkpoint` (git-ignored, only on the PC).

- Import files: git branch `checkpoint-files` (1388838), copies in project files `vehicles/army_truck/import` and `vehicles/checkpoint_props/import`. No new import is needed for the current state.
- Blender files, plain and baked: project files `vehicles/army_truck/source`, `vehicles/checkpoint_props/source`.
- `truck` in `art.json` is the old City Sample lorry, really a garbage truck; ours is `armytruck`.
- Cars, trees and most people here come from the Epic and Fab packs listed in `THIRD_PARTY.md`; those files stay on the PC. Dale, Mara, Toby and Vivian are the project's own characters where imported. Holt, Lucille, the helper and the soldier are pack people.

## Tools

- Preview without Unreal: project files `intro-preview/`. Copy it to a scratch folder, fix the repository path at the top of the scripts (`/home/claude/whiteout-road`), make `/tmp/pv`, run `sh build.sh` and `g++ -O2 rt.cpp -o rt`, then `python3 shot.py checkpoint 42.5,48.9 out.png 640 2`. It compiles the current `WRIntro.cpp`; when that uses a new Unreal type, extend `Stub.h`.
- `check24.py checkpoint 73` looks for pop-ins on every frame. Three reports are false alarms: "props switched cam 2" (floodlights going out) and twice "patient jumps" (the figure rides in a truck).
- `play_screen.py` puts the play cameras, with the tilt, into the intro file so they can be previewed. **It overwrites `data/intro_checkpoint.json`**: copy the real file to `/tmp/ic.real` first and put it back afterwards.
- In Unreal: `Play.bat -WROpening=checkpoint`, with `-WRSeqFrom=36` to start later. For pictures `-WRScript=` (`docs/debug-menu.md`), always with `-WRSave=<temp file>` so that Noble's save is not touched.
- Checks before a build: `node reference/validate.js`, `python3 tools/check/names.py`. Both pass at cda0dd5.

## Pictures and reviews (project files)

`intros/round-1`, `intros/round-2/chk.jpg`, `intros/round-3/checkpoint_2.jpg` with single pictures and the log. The numbers in round 3 are script seconds, about 3 s later than intro time. Blocky frames: `checkpoint-intro/`. Models: `vehicles/army_truck/army_set.jpg`. Reviews: `reviews/round-1/checkpoint.md`, `round-2/checkpoint.md`, `round-4/intros-real-1.md`, `intros-real-2.md`. The review of round 3 came as a message; its points are the list in PR 85 and the problems below.

## Known problems

- PR 78 and PR 85 have never been seen in Unreal. What to look at is in `docs/pc-queue.md`, point 3, "Checkpoint".
- Holt's new line, "That was my own truck, at the back. He looked right at me. He owes me twenty dollars.", has no voice recording. Voices as a whole are not final.
- Many people are dressed too lightly for a blizzard: Holt in a sweater, the helper in a suit jacket, Lucille in a sweater.
- After the lights go out the sky was clear navy with a hard horizon. The newer storm code should change that; not seen here.
- Seen from behind, Holt looked cut off at the waist by snow. I moved the snow bank; not seen since.
- Brown patches that look like bark show in the snow by his shoes. Cause not found.
- The log warned that the snow material lacks its Nanite flag. PR 85 switches Nanite off for meshes with scanned surfaces; whether that fixes anything visible is unknown.
- Both front cars have the same number plate (pack vehicle).
- Faces barely move and there is no real contact between hands and mast: the hands are placed by numbers, fingers do not grip.

## Tried and dropped

- A narrator: Noble wanted pure dialogue between characters.
- Basic shapes for the mast, hut and barrier: the mast read as a kerb, so all of it was modelled.
- The City Sample lorry as an army truck: reads as a garbage truck.
- The camera beside the mast for the play screen: a kneeling man filled the picture with his head cut off.
- Pulling the play camera 1 m back, as a reviewer asked: the barrier beam then crosses the faces.
- Hands on top of the mast (PR 78): looked like leaning on it; now under it (PR 85).
- The truck passing in side view while Holt shouts: the curtain was closed before it came into view.

## Noble's wishes that apply here

A reference picture for mood and framing only, never its characters or place: a loose ring of people at different depths, one low warm light from the side, cold surroundings, big flakes, tense poses. Nobody may appear out of nowhere, no frozen figures, realistic and low-poly never mixed, no narrator.

## What comes next

1. Build `wip/second-build` and take the pictures listed in `docs/pc-queue.md`; judge PR 78 and PR 85 on them.
2. Winter clothes for Holt, Lucille and the helper.
3. Storm and horizon from the blackout on.
4. Faces and hands: grip on the mast, expressions in the close-ups.
5. Show Noble the result; nothing in this opening has been approved yet.

## Branches

Safe to ignore, fully contained in `wip/second-build`: `wip/checkpoint-intro`, `wip/checkpoint-dialogue` (PR 13 still open), `wip/checkpoint-pictures` (PR 49 still open), `wip/checkpoint-pictures-2`, `wip/checkpoint-play-screen`, `wip/checkpoint-play-screen-2`. Keep `checkpoint-files`: it holds the import files and is not meant to be merged.
