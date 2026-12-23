# Handover: camera and framing

Words: **implemented** = in the branch; **compiled** = built by Unreal on Noble's PC; **ran** = that build was started and played by script; **seen** = pictures from the game were looked at; **approved** = Noble said so.
In short: the camera system runs in the game. Its calm pictures at camp work. The frightening choices have never been seen in the game, and Noble has approved none of it.

## Where everything is

| What | Where |
| --- | --- |
| Rules for makers, and how the code is used | `docs/camera.md` |
| The filming guide: seven rules, films and links, how an event is filmed, the diner's shot list | `docs/camera-guide.md` (copy of the Claude document https://claude.ai/artifact/Div3PGFmfyZB5Qb4xtW61t) |
| Cameras of every place | `data/scenes.json`: `shots`, `watched`, `voices`, `long` (for the long vehicles). Fields: `docs/scenes.md` |
| Cameras of the rooms after an intro (avalanche, hospital, funeral, iceroad_lake) | written by `tools/scenes/make_rooms.py`. Change them there and run it; edits in scenes.json are lost |
| Behind the text and in close-ups | `WRDirector.cpp`: `OnScreenChanged` (which camera), `GetShotView`, `UpdateCamera`. `WRCine.cpp`: `GetFocusView`, `PickFocus`, `KeepsFacing`, `BesideCamera`, `FacingSide`, `AimFaceKey`, `IsTenseChoice`, `RestShot` |
| Cameras of acted moments | `WRMoments.cpp`: `MoCut`, `MoStill`, `MoZoom`. Notes: `docs/moments.md` |
| Cameras of the intros | `data/intro_*.json`, format in `docs/intro-format.md`. The Wreck: `WRWreck.cpp` |
| Sliders for Noble | `data/debug.json`, page Camera (F8); saved in `Saved/SaveGames/WhiteoutRoadTuning.json`, which is Noble's |
| See any camera without Unreal | `tools/scenes/preview/` (README there; also project files `camera/scene-preview/`) |
| Real pictures | project files `intros/round-1` to `round-3`, `characters/in-game-4`, `last-bridge/in-game-1`; branch `previews` |
| Reviews | project files `reviews/round-4/camera.md`, `camera-recheck.md`, `camera-focus.md`, `intros-real-2.md` |

After changing `data/`: copy the json files to `WhiteoutRoad/Content/Data/` (`CopyData.bat` on the PC).

## How it works

**Which camera.** Every place has numbered shots; the numbers in the code start at 0. Usually 0 and 3 take turns. A screen marked `scene` uses 2, `vignette` 1, a death 0. In the room after an intro 0 comes first, then 2. A frightening choice (list in `IsTenseChoice`; add new events there) uses `watched`: from 13 to 17 m out, where the threat comes from. `watched` exists only for campfire, roadside, cabin, town_street and night_car; elsewhere the normal camera stays. An acted moment can hold its own picture for the choice (`Hold.Shot`), which wins. Changes in the same place are cuts, not glides.

**The tilt. This one costs heads.** `GetShotView` turns every shot down by 0.12 of its fov, so that the people stand above the text box. A bar with the values covers about the top 13% of the picture. A camera aimed at a face as it should look will cut off that face. Aim higher and check with the preview tool. Held pictures of moments go through the same tilt. Endings do not: they turn sideways to make room for the text.

**Movement.** Still for `cam.wait` (5 s). Then a slow push over 40 s in calm scenes; in front of a frightening choice the camera stays put and the lens closes in to 80% over 45 s (`cam.creep`). Drift and sway are off by default. In the acted moments and intros, movement is set shot by shot.

**Close-ups.** When somebody speaks, `PickFocus` picks a side once and keeps it until they stop. People who stand freely turn to the camera. People in a held pose, sitting, lying or acting do not, so the camera goes round to where the face looks: body, plus the pose's own head turn (`FStaged::HeadYaw`), plus the glance they can manage. It tries 14 directions at 320, 240 and 170 cm and marks down turned faces, people and objects in the way, and crossing the line to the last speaker. If every side is blocked or shows the back of the head, the wide picture stays. Calm: long lens, f/1.8, room in front of the face. Frightening: wider, f/5.6, room behind the head.

**Light in close-ups.** `AimFaceKey` adds one weak light on people only, no shadow, from the far side of the face (`look.face`, 0 = off).

**People who are only heard.** `voices` in a scene gives a camera for them (Gus under the floor, the shore seen from the lake, Holt while trapped).

## State

`wip/second-build` cda0dd5 holds all game work of this area. Last compiled version: 5690683 (Check.bat PASS, rules MATCH in all six openings).

| Work | Implemented | Compiled and ran | Seen in the game | Approved |
| --- | --- | --- | --- | --- |
| Still camera, slow push, sharp background (PR 24) | yes | yes | yes: camp at night and intros, works | no |
| Close-ups and `PickFocus` (PR 24) | yes | yes | yes: about a dozen people, most of them good; two faults below | no |
| Frightening choices: `watched`, closing lens, empty side behind the head | yes | yes | **never** | no |
| Close-up light (PR 73) | yes | yes | Irene at camp reads well, Mara at the bridge too. **Not seen:** June and Dale, for whom it was made; never compared with it off | no |
| Third cameras and others re-aimed in all scenes (PR 81; the Checkpoint in PR 78) | yes | yes | block pictures only for nearly all of them. In the game I can vouch for the first camera at camp alone | no |
| Changes since by others: hospital first camera (PR 86), checkpoint (PR 85), people in the car (PR 71) | yes | **no** | no | no |
| Guide and preview tool in the repository (`wip/camera-handover` 6d536da) | yes | nothing to compile | - | no |

Tested: `validate.js`, `validate_events.js`, `names.py`, and the rules comparison at each merge. These find broken data and code, not bad pictures. Independent reviews of the camera code were by reading and calculating. Nobody but the makers has judged the pictures of 5690683 for framing.

Noble on this area: asked for the cinematography of thrillers and horror, "to frame the scenes and the vibe" and for every choice to lead to a cutscene; sent one reference still (eye level, full bodies, a loose ring of people at different depths, one low warm light, blue-black surroundings; mood only, not to be copied). Noble has not commented on the rules, the sliders or a camera picture.

## Known problems

1. **Walt has no head in his close-ups at camp** (`characters/in-game-4/night_6`, `night_8`), while the wide shot shows him. Cause not found; found by the review thread. Probably the head mesh or its material close up, not the camera, but it ruins the close-up.
2. **Close-up of Mara at the last bridge** (`last-bridge/in-game-1/van_choices.jpg`): the winch hut, far too bright, fills the right half and Irene stands behind Mara's ear. `PickFocus` only checks that the line to the face is free, not what fills the rest of the picture. Meshes placed as instances (trees, for example) are not checked either.
3. The player stands large with the back to us in the first camera at camp. It gives depth, but covers the car and whoever crouches there.
4. Checkpoint, cameras 0 and 2: whoever has the first spot stands at the right edge, close, with the head cut off (preview). Cameras 0 and 2 are the same there on purpose.
5. Campfire camera 2: two people further back show their backs. Gas station camera 3: people half behind the car and a pump. Cabin and town, camera 2: people overlap in a bunch. Camera 1 at the church steps shows only the player beside the car. In the church hall the party's own places are outside the door. All from the preview.
6. Close-ups inside the car lack the empty side behind the head. A speaker who kneels at the fire may be filmed from the wrong side.
7. The text box covers hands and chest in close-ups, so whatever somebody holds is not seen while they speak.
8. The preview tool shows people as pillars and knows no imported meshes, trees, light or walls built in C++. A camera that looks fine there can stand behind a post in the game.

## Tried and dropped

- **A camera that always drifts and always pushes in** (the first version). If it always moves, movement means nothing. Still there as `cam.drift`.
- **Close-ups always from the front of the body.** Held poses were filmed from behind, because the head turns up to 88 degrees away from the body. Now the pose's own head turn counts.
- **Keeping a blocked side with a penalty.** It could still win; now the wide picture stays.
- **Letting only the scene light the speaker.** June and Dale became black shapes; hence the close-up light. Better scene light is still the real cure.
- **Unsteady camera for tension.** Kept only for somebody losing control; `cam.sway` is off.
- **Raising cameras by eye.** Cut heads again and again; calculate or use the preview.
- The older outdoor preview (project files `tense-moments/preview-tool/`) no longer compiles against today's headers. `tools/scenes/preview/` replaces it for resting cameras, not for acted moments.

## What comes next (not started)

1. Take pictures of the frightening choices: F8, `n_strangers` or `n_wolves`, at campfire, cabin, town and roadside, at once and after 45 s. The question is whether people 13 to 17 m away still read in the snow. If not, `watched` has to come nearer.
2. Then the "Camera" line in `docs/pc-queue.md`: June, Dale and Irene in close-up, June again with the light at 0, first play screens of the openings, camera 2 at campfire, back_room, narrows, iceroad and diner.
3. Fix the two close-up faults (Walt's head, the bright hut), then the other points above.
4. Show Noble one good and one frightening scene and ask whether this is the direction. That question is still open.

## Branches

`wip/camera-guide` (PR 24, still open on GitHub but completely inside `wip/second-build`), `wip/close-up-light` (73), `wip/scene-cameras` (81): merged, nothing left in them. `wip/camera-handover`: documents and the preview tool, PR 90, safe to merge, not merged when this was written. Nothing of this is on `main`.
