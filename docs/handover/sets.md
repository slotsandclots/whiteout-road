# Handover: sets, rooms and their light

By the thread "Make camps and stops look realistic", Dec 23 2026. It covers the playable places (camp, roadside, drive, cabin, town, harbor, stops, rooms of the openings) and the rooms modelled in Blender. Vehicles, props, people, camera, storm and rendering have their own notes.

Words: **implemented** = in a branch. **compiled** = built by Unreal on Noble's PC. **ran** = started there by script. **seen** = somebody looked at pictures from the game. **approved** = Noble said so.

## 1. Where things stand

| Piece | Implemented | Compiled | In Unreal | Seen / reviewed | Approved by Noble |
|---|---|---|---|---|---|
| Playable places from packs and boxes: camp, roadside, drive, cabin, town, harbor, stops, night in the car | `wip/second-build` | yes, 5690683 | ran; `Check.bat` PASS | pictures and reviews in `reviews/`; the camp is closest to Noble's reference picture | no |
| Playable rooms after an acted intro (Hospital, Funeral, Avalanche, Ice Road lake), box version | `wip/second-build` | yes | first screens seen | "need work" (`reviews/round-4/intros-real-2.md`) | no |
| Lamplight Diner, own model | `wip/second-build` | the code, yes | **no record that it was imported** | Blender pictures only, reviewed twice (`diner.md`, `diner-2.md`) | shown twice, no reaction |
| Single things for two intros (`intro_props`) | `wip/second-build` | yes | imported | with the intros | no |
| Snow in the Hospital corridor (`intro_snow`) | `wip/second-build` | code yes | import failed once, cause fixed since (section 6) | Blender only | no |
| Hospital corridor, church, church hall, own models | PR 72, `wip/own-rooms-2` | **no** | **no** | Blender only. Independent review: hall 7, ward 6.5, church 6 of 10. The quick must-fixes are in since then and have not been reviewed again | Noble, Dec 22: "Okay these scenes look promising", on seeing the three rooms and the endings. A first impression, not a sign-off |
| Acted Hospital intro in our own models (ward, long corridor, last corridor) | PR 72 | **no** (it passes a stand-in compiler in the cloud) | **no** | Blender only, seen by its maker, no independent review | not shown |
| Acted Funeral intro in our own models | **not started**. The mechanism is ready, the design is in section 7 | | | | |
| `gas_stop` (where the kid gets out) in Blender | not started | | | | |

Trees, rocks and ground still come from packs. Noble asked for "all the characters and models and environments in Blender"; those were planned last.

## 2. How a place is described

- `data/scenes.json` holds every playable place: what stands there, light, cameras, where people stand. Format: `docs/scenes.md`. After a change run `CopyData.bat` (the file exists twice, `data/` and `WhiteoutRoad/Content/Data/`, and both must be equal). No build is needed.
- Code, all in `WhiteoutRoad/Source/WhiteoutRoad/`: `WRScenes.cpp` builds the places, `WRBuildings.cpp` makes houses in code, `WRStaging.cpp` decides who stands where and which place a screen shows, `WRIntro.cpp` has `BuildSet`, which builds props and lights for both intros and places. `WRMoments.cpp` has things the town meeting and the diner add themselves (`AddChair`, `DinerModel`, `OwnModel`).
- Units: centimetres, x forward, y right, z up, left-handed. Somebody looking towards +x has +y on their right. Get it wrong and writing is mirrored.
- The rooms after the Hospital, Funeral and Avalanche intros and the Ice Road lake are **generated** from the last picture of the intro: `python3 tools/scenes/make_rooms.py`. Don't edit their `set` by hand. The script leaves `own` alone.
- `church_steps` is written by hand.

### Two versions of a room
A place can have `set` (boxes) and `own` (our models). `own` is used only if every model it names and the asset `/Game/Own/<Room>/Ready` exist; otherwise the boxes. New in PR 72: `data/intro_<opening>.json` can have `own` too, a list that stands in for `props`. Cameras, people, lights and times stay as they are. If somebody moves a prop in `props`, `own` has to follow: change `tools/rooms/<room>_intro.py` and write it again.

### Rules
- Never two styles in one scene. Everything and everyone is there from the first frame, and switches happen on a cut. Noble complained about people who "spawn out of nowhere".
- Only packs already on Noble's PC, no purchases or downloads. Nothing from a pack goes into git or an AI tool.
- Keep files small.

## 3. How the Blender rooms are made

Everything is Python in `tools/rooms/`. There are no `.blend` files: **the scripts are the source**. `tools/rooms/README.md` has the commands.

| File | What it is |
|---|---|
| `kit.py` | modelling tools, materials, camera, `place()` |
| `textures.py`, `signs.py`, `ward_signs.py`, `hall_signs.py` | paint the surfaces and everything that is written |
| `diner.py`, `hospital.py`, `funeral.py`, `church_hall.py` | the four rooms; at the end of each: where things stand, `GAME_LIGHTS`, `SHOTS` |
| `hospital_intro.py` | what only the acted Hospital intro needs, and its list of props |
| `intros.py` | writes such a list into the intro file, and makes pictures of an intro at any second |
| `intro_props.py`, `intro_snow.py` | single things and snow |
| `export.py <room>` | FBX, textures, `room.json`, and the scene in both copies of `scenes.json` |
| `import_room.py <room>` | runs inside Unreal |

Needed: Python with `bpy` (Blender 5.3.1 as a package), `numpy`, `pillow`. All of it ran in the cloud, not on Noble's PC. About 30 s for one picture of 960 x 540 on four cores.

    export ROOM_WORK=<folder outside the repo>
    python textures.py $ROOM_WORK/tex; python signs.py $ROOM_WORK/tex; python ward_signs.py $ROOM_WORK/tex; python hall_signs.py $ROOM_WORK/tex
    python hospital.py look cam0,cam1
    python export.py hospital

Pictures of an intro: build the preview program (project files `intro-preview/`, `build.sh`; it compiles the game's own `WRIntro.cpp` against stand-ins), set `INTRO_PREVIEW` to its folder, then `python intros.py look hospital 2,41,75`. The preview program must print model names when `MESH` is set; the version that does is in project files `rooms/intro-preview-models/`.

### Sizes
| Room | Models | Triangles (each model once) | Import folder |
|---|---|---|---|
| hospital (corridor and acted intro) | 60 | 236,450 | 27.1 MB |
| funeral (church) | 38 | 221,252 | 20.3 MB |
| church_hall | 58 | 112,616 (about 300,000 as placed) | 23.3 MB |

## 4. Import into Unreal

Branch `room-files` (never merge it) holds one folder per room; the same folders are in project files `rooms/<room>/import/`.

1. Copy the folder to `F:\Whiteout Road\_blender\import\<room>`.
2. `UnrealEditor-Cmd WhiteoutRoad.uproject -EnablePlugins=PythonScriptPlugin -run=pythonscript -script="<repo>/tools/rooms/import_room.py <room>"`
3. The last line must read `0 faults`. Only then does it write `Ready` and remove the import folder.
4. Order: `diner`, `intro_snow`, `hospital`, `church_hall`, `funeral`. The Hospital needs `intro_snow` for its acted intro. Without a room's import the game keeps the boxes, so nothing breaks.

One heavy job at a time on that PC (see `pc.md`).

## 5. Light

- Values are in `scenes.json`, in candela, per place. For our rooms they are written from `GAME_LIGHTS` in the room's file. Exposure is fixed (manual), so nothing adapts by itself.
- `fill` is a weak cold light on people and vehicles only. In rooms, faces also get a small warm lamp without shadow; without one, reviewers called faces black shapes.
- `flicker`, `phase`, `stutter` (a lamp nearly goes out every so many seconds) and `swing` work in places too. The code for this has not been compiled in Unreal.
- **All light values of the Blender rooms are guesses** made in Cycles, which has bounced light. The game has none (see `rendering.md`), so expect the rooms to be darker and harder there, first of all the back rows of the church hall. Tune from real pictures. F8 has sliders.
- The intro lights were set for pale box walls. The new walls are darker and glossier.
- The storm thread gave the near air a colour, so outdoor night scenes changed after our last look at them.

## 6. Known problems

From the review (`reviews/round-5/own-rooms-2.md`), **still open**:
1. Coats in the church hall look inflated: round shoulders, stuck-on sleeves, fur like a roll. They need sagging cloth on a narrow hanger. The scene depends on them.
2. Broken beams in the church are flat wedges on a cap with a seam. Cut the break into the beam.
3. The broken pane in the hospital's end window is a black oval. It needs shards with thickness and dark snow behind.
4. Stove in the church: the pane is nearly white, coals are smooth balls, the door frame has open corners.
5. The ledger is in a typed font and its names repeat in order. The cracks in the vending machine look like wires. The same patches of peeling paint are everywhere. The bell rope runs into a head in church cam2, the stovepipe behind one in cam1.
6. The church hall is too tidy: wet boots, gloves, cups are missing.
7. The coffin has the old six-sided shape. The place is the US Northeast, where a rectangular casket is usual.

**Changed after the review, not reviewed again:** drip stand no longer in front of a head; windows darker than before; ELEVATORS and EXIT instead of British words; plain bell rope; 24 different names in the hall. The stove's glow was lowered in the script, but its pane is still nearly white in the preview. The corridor follows the new staging of the Hospital intro: the first door on the left rings, with a light behind it and the red lamp beside it.

Other:
- `import_room.py` stopped with `KeyError 'T_Plain_D'` on `intro_snow`. The missing texture was added to `room-files`, and the script now falls back to another texture. Without that change the three new rooms would have failed in the same way. **The fix has not run in Unreal.**
- Thin tubes, wire glass and cracks may shimmer in the game.
- Frame time in our rooms was never measured.
- In the long corridor of the Hospital intro, the windows look bright blue in the Blender preview.
- When the acted Funeral intro ends, the room will jump from boxes to our models as soon as `funeral` is imported. Import the church last, or finish its intro first.
- `wip/stops` (PR 65) and `wip/talking-scenes` (PR 82) belong to other threads.

## 7. What was planned next

1. See the diner and the three rooms in Unreal, fix the light and the cameras.
2. Open points 1 to 3 above, before anybody sees the hall up close.
3. The acted Funeral intro in our own models. Design: until the cut to `name`, the right half of the roof is seven whole pieces whose edges follow `tear()` in `funeral.py`, so that they fit the roof that stays, plus six whole rafters that hide the stubs; they fall with the keys of `slab0` to `slab6`. From `name` on, use the finished room: broken pews, slabs, wreckage, drift. Windows need a sash without the snow glow, with the old glowing boxes behind it, because they turn white one by one. Keep the bell rope, tray, case, lantern (from `ring`), hymn book and sandwiches as in `props`. Write it as `funeral_intro.py`, next to `hospital_intro.py`.
4. `gas_stop`. Pumps, fence and positions are repeated in `WRMoments.cpp`, so keep them. Reference pictures: project files `king-events/gas-1.jpg`, `gas-2.jpg`.
5. Trees, rocks, ground.

## 8. Tried and dropped

- Rooms of plain boxes: clear, but they never looked real. They stay as the fallback.
- Re-dressing pack people for new characters (`crew_people.json`): replaced by our own people. Do no more of it.
- Cosy or evenly lit rooms failed every review. So did rooms where faces had no lamp of their own.
- Fine bumps in the wall paint looked like orange peel; kept low now.
- Two boxes that share a face flicker in the game. `kit.py` avoids it.
- Things judged only from the scene's cameras failed at 60 cm. Look from there too.
- Modelling our own snow for the Hospital corridor: dropped for `intro_snow.py`, which was made at the same time and is imported by other work.

## 9. What Noble said about it

- "Can you make all the characters and models and environments in Blender? That should work, right?" (Dec 22, voice)
- "Do independent work and thinking." "Okay anyways just work and swarm it."
- Reference picture for mood and framing only: dark, night, firelight, realistic.
- "Okay these scenes look promising, all placeholder models right" (Dec 22, 19:44 UTC). The rooms are the real models; the bald figures in the pictures are stand-ins for size.
- Keep it small on disk. Nothing merges into `main` without Noble.

## 10. Where things are

- Code and data: PR 72, branch `wip/own-rooms-2`. Last change to code and data: 0a0d517 (Dec 23; only this page came after it), which already contains `wip/second-build` at a5a3652. Checks in the cloud passed: `validate.js`, `validate_events.js` (109), `names.py`, equal copies of the data files. Import files: `room-files` at d4a8b8c.
- Import files: branch `room-files`, and project files `rooms/<room>/import/`.
- Pictures: project files `rooms/pictures-2/` (before the last changes), `rooms/pictures-3/` (after them, and the acted Hospital intro), `rooms/diner/`, `realistic-scenes/` (layout plans).
- Reviews: project files `reviews/`.
- Older branches `wip/realistic-scenes` (PR 7), `wip/own-rooms`: their work is in `wip/second-build`. Nothing there is waiting.
