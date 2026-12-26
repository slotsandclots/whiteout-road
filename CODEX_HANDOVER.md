# Whiteout Road: handover to Codex

Written December 23 2026 by the Claude threads that worked on the game, for Codex, which takes over cinematics, 3D art, animation and visual presentation. Times are UTC unless they say PC time (PST, 8 hours earlier).

**Status words, never mixed in this file**

| Word | Meaning |
| --- | --- |
| implemented | The work is on the named branch |
| compiled | Unreal built it on Noble's PC |
| tested | It ran, or a named check passed. A cloud check is named as such |
| reviewed | An independent reviewer (another Claude session) looked at it. Scores are out of 10. **Not Noble's opinion** |
| approved | Noble said so, with the words quoted |
| unknown | Nobody recorded it |

## 1. The short version

- **`main` is the tested game since December 23, 06:05 UTC** (f7ea3fd). Noble: "Merge whatever PRs are clean and no conflicts. Fix or rework if necessary". PR 36 and the 25 older ones it contained are merged. `wip/second-build` held the same code at that moment; start new branches from `main`. A later change needs Noble's approval again before it goes into `main`.
- It compiles in Unreal without errors (December 23, 00:34). What ran and what was seen of that build: section 2. Most pictures in the reviews are from older builds.
- **Noble has approved no cutscene, no person and no room as finished.** Section 4 lists everything Noble did say.
- Most acted scenes have never been seen in Unreal, only in rough previews.
- **The shape of the game is settled; the story and the dialogue are being rewritten.** See "The new direction" just below. The build still tells the old story.
- **Voices belong to Codex too.** Noble, December 23, 01:51: "Yes Codex rakes over voicing too." The question asked about voices and sound together, so Claude reads this as including sound; Noble named only voicing.
- **The GitHub repository is public, and Noble is keeping it so** ("Whiteout road still public", the same message; Claude's reading). Everything you push, on any branch, is visible to everybody at once, and deleting it later does not take it back. **Never push anything made from Epic's City Sample or MetaHumans**, the Fab packs, `_blender`, `_voices` or `Content\Characters`. Section 13 has the list.

### The new direction (Noble, December 23)

**Confirmed, in Noble's words**

| Time | Words |
| --- | --- |
| 02:08 | "YES I love you, perfect. Roguelike with scavenging and choices, handcrafted scenes and set pieces for big cinematic moments" |
| 00:57 | "Yeah no walking dead. Just people entranced or mind controlled by the sleeper. The storm may be linked to that." |
| 00:49 | "Yeah keep the people at the heart of it. Abandoning/saving them should be meaningful" |
| 00:46 | "A strong winter storm comes upon us. The cause is the return of a Cthulhu-like figure. The endings basically merge or at least heavily hint at this." |
| 00:34 | on the old story: "Feedback, the counting story doesn't make sense to me. The dialogue also doesn't make sense either" |

**The proposal the 02:08 "YES" answered** (Claude's words): a run takes 60 to 90 minutes and has about six big acted scenes, which play out differently depending on who is alive. Everything between them is random: roads, stops, scavenging, storms, strangers. The full story of the Sleeper takes about 5 to 6 hours, spread over several runs. The earlier idea of one single 5 to 6 hour story is off.

| Big scene | What exists in this build |
| --- | --- |
| The crash | the wreck film, four known faults (section 5); new text in PR 96 |
| Who gets a seat | choices on a playable screen, no big acted scene |
| Somebody walks off at night | nothing for the new story |
| Somebody you left comes back | the rules and text of the old story, no acted scene |
| The last bridge | acted, with an outcome for every choice (`last-bridge.md`) |
| The dawn | nothing. The seven ending scenes belong to the old story |

Claude's story thread is writing the text and rules now, on its own branches. The draft is at https://claude.ai/artifact/BA2hbGyeywEZhgsxooLTR5 (Noble can open it). **Its details are not approved one by one**: how the Sleeper looks, how much of it is seen, how entranced people move. Ask Noble for the current text before staging a scene. **Lines will change, and with them the timing of acted scenes, so don't lock scenes to the present wording.** Sets, people, vehicles, weather and cameras can go on without waiting.

### Where to begin

1. Read sections 1 to 4, 13 and 14, then `docs/handover/reviews.md` (what is still wrong).
2. Build it yourself once and run `Check.bat` (section 11). Look in the log for `Storm: the shaders are good` and for `Art: our own '...' is not on this machine`.
3. Take pictures of what was never seen. Use the picture lists in `docs/pc-queue.md` (items 3, 8, 9 and 11) **and nothing else from that file: its orders for imports, voices and clean-up are cancelled.** First: the bus drive-by of the wreck film, which drowns in the new storm's haze; then the Hospital corridor with its new snow, one frightening choice at the campfire, the storm sheet `tools/storm/sheet.txt`.
4. Give the game a frame limit (section 14). Then fix the faults that hurt most: the four faults of the wreck film (section 5), Toby's face, bare skin through clothes, the lamp in the winch hut of the last bridge.
5. Then the rendering upgrade Noble asked for on December 22 and which was **not built**: `docs/rendering.md`, step 1 of its plan is small and safe.
6. Show Noble one good scene as moving film, not ten half-done ones.

## 2. Branches, versions and the final build

| Version | What it is | Compiled | `Check.bat` | Seen |
| --- | --- | --- | --- | --- |
| ded3190 | first low-poly demo, what `main` was until December 23, 06:05 | yes | yes | unknown |
| **`main` f7ea3fd** | the final build of the last row; `WhiteoutRoad/` and `data/` identical to 343f795 | as 343f795 | as 343f795 | as the last row |
| 847078b | new crash, new people | yes | PASS, MATCH x6 | film `wreck_drive_4`, 0 to 28.5 s |
| 5690683 | + first new storm, seven ending scenes, last bridge, Toby's voice | yes, no errors | PASS, MATCH x6 | 20 pictures of people, 42 of the last bridge |
| `wip/second-build`, this file's branch | everything finished | **yes**, 00:34 UTC on Dec 23, first attempt, no errors, two harmless warnings about deprecated names in `WRStorm.cpp` (lines 175 and 321) | PASS, MATCH x6 | 14 stills of a short scripted run, `previews` folder `final-1` |

What came in after 5690683, all of it compiled for the first time in the final build: people in the car (PR 71), hospital round 4 (86), checkpoint fixes (85), storm version 2 (87), real sound recordings (84), people talking during scenes (82), last bridge fixes (83, 95), bounds of people, the likely cure for vanishing heads (92), own trees and snow (94, does nothing until imported), own hospital corridor, church and church hall (72, does nothing until imported), 25 acted stops (65).

**The final code was built twice**, first as 101ce23 and then with the 25 acted stops as 343f795 (00:45 UTC). Both compiled without errors and passed `Check.bat`. `WhiteoutRoad/` and `data/` on this branch are identical to 343f795 (`git diff --stat 343f795 HEAD -- WhiteoutRoad data` is empty); everything later is documents and tools.

**What ran at 101ce23** (by script, temporary save, 27 to 30 frames a second under the 30 cap, no errors in the log): the Wreck opening, the first play screen, the road, a camp, a stop on foot, the next morning, a normal exit. The log says `Storm: the shaders are good`.

**What ran at 343f795:** the stops `s_mail` (answer "read") and `s_honesty` (answer "pay"), each with opening, choice and outcome, 28 frames a second, normal exit; and the start screen through `Play.bat`, where nobody clicked an opening. Pictures: `previews`, folder `final-stops`. Nothing broken. Weak: the player keeps their arms folded while paying and beside the letters, writing is dark bars, jars are plain cylinders.

**Not run with the final build:** the other 23 stops, the endings, the second half of the wreck film, the other five openings, a whole run from start to end.

**What was seen** (stills only, by two Claude threads, no independent review, not by Noble):
- Walt's head is there again in both kneeling close-ups. His plaid shirt still cuts through the front of the jacket.
- Camp, the first play screen, the road and the stop on foot read well.
- **The bus driving past at 8 s of the wreck film is nearly all white haze.** The film was tuned before the new storm. `look.newstorm` 0 brings the old snow back for comparison.
- At camp the player's head is so dark that it disappears against the trees.

**Imported for this build:** `intro_snow` (snow in the Hospital corridor), 0 faults. Nobody has looked at that corridor since. **Still not imported:** the hospital, church and church hall rooms, and our own trees and snow shapes; plain sets and the old trees stand in.

**In the cloud** the final branch passed: `validate.js`, `validate_events.js`, `names.py`, equal copies of `data/`, a build of the rules with stand-in types, and the same results from C++ and JavaScript in all six openings (`tools/check/merge.sh --check`). None of these says anything about pictures.

### Work that is not in `main`

- **PR 97, `wip/roguelike-test` (contains PR 96, `wip/sleeper-story`): the new story as a test of five nights.** Being worked on by Claude's story thread. **Don't merge it**: it waits for a build on the PC and for Noble's word.
- **PR 98, `claude/project-thread-vec7hr`: a test Toby made with MetaHuman in Unreal.** Being worked on by Claude at Noble's request. Leave it alone.
- **PR 32, `wip/visible-supplies`: supplies you can see on the car.** Brought up to date with `main` on December 23, measured on our own vehicles, off by default (F8, Pace). Not compiled in Unreal, never seen; the objects are plain coloured shapes and need real models.

### Branches that are stores. Never merge them, never delete them

| Branch | What is in it |
| --- | --- |
| `previews` | films and pictures **from the game** (about 296 MB), `assets.txt` (names of all assets on the PC) |
| `handover-files` | pictures, sounds and Blender sources that existed only in Claude's project files (about 120 MB); its README is the index |
| `room-files` d4a8b8c | import files of diner, intro_props, intro_snow, hospital, funeral, church_hall |
| `vehicle-files` 1ca7077 | Blender files of our vehicles, import files of trees and snow, pictures |
| `checkpoint-files` 1388838 | import files of the army truck and the checkpoint props |
| `voice-tool` 2ee8072 | every voice take, the recorder and its lists (about 370 MB) |
| `recordings-files` b2e1633 | the 19 CC0 original sound recordings. Not on the PC any more |

### Open pull requests

| Pull requests | State |
| --- | --- |
| 97 (with 96), 98, 32 | open, see above |
| 1, 2, 3, 5 to 11, 13, 17, 22, 24 to 27, 31, 34, 35, 45, 48, 49, 54, 57 | **merged** into `main` on December 23 together with 36 |

All other `wip/*` branches are fully contained in `main`. No branch was deleted.

## 3. What the game is

A solo survival-horror roguelike: a blizzard evacuation, strangers in one car, a drive to the last ferry at Port Ansel. The player clicks through events, scavenges on foot against the clock, and watches short acted scenes of what the choices cost. Direction from Noble: realistic survival horror with cinematic storytelling inspired by *Until Dawn*, with hands-on scavenging, resource management and unpredictable runs. "This game tries to replicate survival horrors like "Until Dawn". Choices should matter." Our reading: same genre and strengths, our own story, people, places and shots.

Six openings (Wreck first, then Avalanche, Checkpoint, Hospital, Ice Road, Funeral), 109 events, about 11 a run, seven earned endings plus the failures. Run length in play was never measured; the estimate is half an hour. The aim is now 60 to 90 minutes a run (section 1).

It is Unreal Engine 5.9, **all C++**: no Blueprints and no maps of our own. Every set is built at run time from `data/*.json`. The rules exist twice on purpose, in `reference/engine.js` and `WRGame.cpp`, and `Check.bat` compares them. If the art packs are missing, the game starts anyway and shows low-poly stand-ins.

| Read | For |
| --- | --- |
| `README.md` | layout, data format, openings, voices, command line |
| `docs/choices.md`, `docs/story/` | rules and story |
| `docs/debug-menu.md` | F8 menu, sliders, scripts that play the game and take pictures |
| `docs/handover/*.md` | one page per area, written by whoever built it, with known faults and dropped ideas. They were written before the last merges and the final build: **where a page differs about what is merged or compiled, this file is right** |
| `docs/handover-pc.md` | the PC: folders, sizes, versions, exact commands |
| `docs/reviews/round-1` to `round-5` | every review list. The newest round wins |

`PROGRESS.md` and `ART.md` describe the earliest stage. They are history. The MetaHuman Blueprint route in them was dropped.

**Reading the older pages:** where a page says "project files", that is Claude's own storage, which you cannot open. Use this table.

| "Project files" folder | Where it is for you |
| --- | --- |
| `reviews/`, `story/` | `docs/reviews/`, `docs/story/` |
| `handover/*.md` | `docs/handover/` |
| `handover/pc.md` | `docs/handover-pc.md`, plus section 5 here |
| `intro-preview/` | `tools/intros/preview/` |
| `last-bridge/tool-2/` | `handover-files`: `tools/last-bridge-check/` |
| `integration/` | `tools/check/merge.sh`, `tools/check/cpp-check/` |
| `camera/scene-preview/`, `cabin/preview-tool/`, `tense-moments/preview-tool*` | `tools/scenes/preview/`, `tools/cabin-preview/`, `tools/moment-preview/` |
| `intros/`, `characters/in-game-*`, `last-bridge/in-game-1`, `wreck-opening/` | `previews`, and `handover-files`: `pictures/intros-in-game/` |
| all other previews and pictures | `handover-files`: `pictures/<same name>/` |
| `rooms/<room>/import/`, `vehicles/.../import/` | `room-files`, `checkpoint-files`, `vehicle-files`, and `_blender\import` on the PC |
| `rooms/intro-preview-models/` | not copied. `tools/intros/preview/` with `models_as_boxes.py` is the nearest replacement |
| `characters/<name>/import/`, `handover/characters-sources/`, renders of people, `cabin/*.mp4` | meshes and textures made from Epic's City Sample never go into git. The renders and films were simply not copied. Meshes on the PC in `_blender\import` and `_blender\work\characters`; the renders and the three cabin films only in Noble's Claude project library |

## 4. What Noble has said

**Approved, or close to it**

| What | Noble's words |
| --- | --- |
| Toby's voice (`toby_d2`) | picked from samples (Dec 22) |
| The crash, after it was remade with real recordings | "Crash is okay, the "hold on, everybody" voice sounds too mechanical and not panicky enough" |
| Walt's "Hold on" take 1 | "I like one, needs to be rougher." |
| Recording voices in one step | "better" |
| Four special events: diner, radio voice, kid, town meeting | the ideas, not the scenes |
| Two gory scenes in the whole game: Walt at the wheel, one death at the last bridge | "Yes", for the ideas (from a voice call, speaker not verified). Neither staging was seen |
| No narrator | "I'd rather just have pure dialogue between characters" |
| The story "One Over" | chosen on a card on Dec 22, **replaced on Dec 23** (section 1) |

**Reactions that are not approval.** Rooms and endings in Blender and preview pictures: "Okay these scenes look promising, all placeholder models right". Snowplow, in Blender pictures: "looks pretty good" (from a voice call). Walt: "look okay", but the belt clipped through the jacket (repaired since, no comment).

**Complaints to remember**
- "the first character to crawl it literally spawns out of nowhere". Nobody may appear or vanish inside a scene.
- Wreck film 2: "Wreck looks very rough, Toby sounds like a grown man, the bus doesn't look like it's even moving, just the ground texture moving". Films 3 and 4 answer this. Noble commented only on the crash of film 4.
- Toby: "does not look like a kid. He looks like a middle-aged woman" (voice call, speaker not verified). **Don't show Noble a new Toby before a blind guess of the age from an in-game picture says 13 to 16.**
- Walt's bought jacket "looks like it's molded into his body": clothes are separate, heavy garments with a gap.
- A realistic MetaHuman among low-poly figures was "really, really bad": never two styles in one scene, no frozen figures.
- Voices and effects: "Still sounds somewhat "AI" and not natural".

**Standing wishes**
- Own models made in Blender on a MetaHuman base: people, vehicles, rooms, later the surroundings too.
- "Upgrade the entire rendering pipeline to AAA standards", consistently, "Preserve gameplay and optimise for real-time performance". Full text in `docs/rendering.md`. **Not built.**
- "We need better storm and fog effects". Built in two versions, never commented on.
- "Every event, every choice kind of leads to like a cutscene", "very cinematic". Study thrillers and horror films for framing.
- Notice "the little things like the animations of the passengers talking in the car" in xQc's *The Last Drive*. Quality to match, not to copy.
- The car keeps driving for as long as the player is choosing.
- The town meeting is "more of like a cultist event", people "smiling and friendly, but give off that aura that something sinister or wrong is behind that facade". The kid by the road stays ambiguous.
- Clothes fit a blizzard: coats, layers, hats, boots.
- A reference picture for mood and framing only, from another game: eye level, full bodies, people in a loose ring at different depths, one low warm light from the side, long shadows on lumpy snow, rim light, half-lit faces that still read, blue-black cold, haze, big soft flakes. Never copy its people or place. Noble has the picture; it is not in the repository because it isn't ours.
- Debug menus so that Noble can tune things (F8). New tunable values go there.
- Small on disk; clean up after yourself; never delete source, data or anything the game needs. Ask before any purchase or large download and name the size.
- Short updates; show results early; do things for Noble where you can.

**Open decisions for Noble**
1. The details of the new story: how the Sleeper looks, how much of it is ever seen, how entranced people move, what happens at dawn.
2. Is the camera direction right? One calm and one frightening scene were to be shown; not done.
3. Do the acted Hospital and Funeral intros move into our own modelled rooms? The Hospital one is built, the Funeral one is not.
4. Supplies on the car (PR 32): good enough as plain shapes, or only with real models?
5. Does "voicing" include sound? Claude reads it so (section 1).
6. The gory scene with Walt: still wanted? Never started.
7. Several opening characters (Priya, Gus, Holt, Lucille, Sam, Agnes, Joss, Tove, Conrad, June, Father Emil) are Claude's inventions, never confirmed.

## 5. State of every piece

"Merged" means in `wip/second-build`. "Compiled: yes" means by 5690683 or earlier. **Everything merged compiled in the final build** (section 2); parts marked "except PR ..." or "final build only" compiled there for the first time.

### Cinematics

| Piece | Implemented | Compiled | Tested or seen in the game | Reviewed | Approved | Page |
| --- | --- | --- | --- | --- | --- | --- |
| Wreck film, 0 to 28 s | merged | yes | film 4 | 6 | only "Crash is okay" | below |
| Wreck film, 39 s to the end | merged | yes | **not in this cut**; older films only | faults sent, fixes not filmed | no | below |
| Checkpoint intro | merged | yes, except PR 85 | stills, older version | 5.5, first play screen 3; fixed since, not seen | no | `checkpoint.md` |
| Hospital intro | merged | yes, except PR 86 and 72 | stills, older version | 6.5, first play screen 7 | no | `hospital-funeral.md` |
| Funeral intro | merged | yes | stills, older version | 6.5 | no | `hospital-funeral.md` |
| Avalanche intro | merged | yes | stills, older version | 5 | no | `avalanche-ice-road.md` |
| Ice Road intro | merged | yes | stills, older version | 6 | no | `avalanche-ice-road.md` |
| Last bridge | merged | yes, except PR 83, 95 | 42 stills, older version | 6, preview only | no | `last-bridge.md` |
| Raids and tense encounters | merged | yes | **never** | preview only | no | `last-bridge.md` |
| Diner, radio voice, kid, town meeting | merged | yes | **never** | preview only | ideas only | `talking-scenes.md` |
| 17 night scenes | merged | yes | **never** | preview, four rounds | no | `talking-scenes.md` |
| Nine road meetings | merged | yes | **never** | preview | no | `talking-scenes.md` |
| Seven earned endings | merged | yes | **never** | preview and code | no | `talking-scenes.md` |
| People talk while a scene plays (PR 82) | merged | final build only | no | writing 8, timing 5; about 45 lines moved since | no | `talking-scenes.md` |
| 25 newer stops (`s_*`) | merged (PR 65) | yes, 343f795 | two of them ran, 26 stills | preview only, two rounds; last fixes not reviewed | no | `replay.md` |
| 43 older nights, stops and road events | merged; **no scene of their own**, listed in `replay.md` | yes | partly | no | no | `docs/moments.md` |
| Walt pinned at the wheel | **not started** | | | | idea only | |

### Everything else

| Piece | Implemented | Compiled, imported | Seen in the game | Reviewed | Approved | Page |
| --- | --- | --- | --- | --- | --- | --- |
| Six people in own clothes, and the player's coat | merged | yes, imported | yes, stills | Walt 7, Dale 7, Mara 6.5, Vivian 6, Irene 5, **Toby 4**, player 6 (Blender) | no | `characters.md` |
| Heads vanish in close-ups: fix (PR 92) | merged | final build only | yes, two stills: works | no | no | `characters.md` |
| Lips, moods, blinking | merged | yes | wreck film | part of the film | no | `characters.md`, `voices.md` |
| People in the car (PR 71) | merged | final build only | no | two preview films, three must-fix points, their repair not reviewed | no | `cabin.md` |
| Camera: calm pictures | merged | yes | yes, camp works | by calculation | no | `camera.md` |
| Camera: frightening choices | merged | yes | **never** | by calculation | no | `camera.md` |
| Storm, version 1 | merged | yes | stills | preview 5.5 | no | `storm.md` |
| Storm, version 2 | merged | final build only | a few stills; too white in the wreck film | no | no | `storm.md` |
| Camp, roadside, drive, cabin, town, harbor | merged | yes | camp and drive, stills | old lists, closing not recorded | no | `sets.md` |
| Lamplight Diner model | merged | code yes; **on the PC in `Content\Own`**, import not described anywhere | no | Blender, twice | no | `sets.md` |
| Hospital corridor, church, church hall models (PR 72) | merged | final build; **not imported** | no | Blender: 6.5, 6, 7 | no (reaction in section 4) | `sets.md` |
| Snow for the Hospital corridor (`intro_snow`) | merged | **yes, imported** Dec 23, 0 faults | no | no | no | `hospital-funeral.md` |
| Snowplow, ambulance, hearse, snowcat, tent, radio, wreck props | merged | yes, imported | hardly | Blender | no (reaction to the snowplow in section 4) | `vehicles.md` |
| Army truck, checkpoint props | merged | yes, imported | yes, stills | with the scene | no | `checkpoint.md` |
| Own conifers, drifts, snow caps (PR 94) | merged | final build; **not imported** | no | code read only | no | `vehicles.md`, `docs/snow.md` |
| Rendering upgrade | **only a plan and three sky pictures** | nothing | no | no | no | `docs/rendering.md` |
| Sound from real recordings (PR 84) | merged | final build only | no | nobody but Noble can hear | crash only | `sound.md` |
| Voices | 35 of 3,480 lines, all in the Wreck; 16 old placeholders | n/a | wreck film | measured only | Toby | `voices.md` |
| Scavenging on foot | merged | yes | a run was never filmed or reviewed | no | wish confirmed, look not | README |
| Motion capture, scanned faces, cloth simulation in the game | **none** | | | | | |

### The Wreck film

Code: `WRWreck.cpp`, `AWRDirector::BuildRealCrash`. Movements: `data/moves.json`, made by `tools/anim/leave_bus.js`. People: `data/wreck_people.json`. Lines: `data/radio_lines.json`. One clock, in seconds from the first picture:

| Name in the code | Second | What happens |
| --- | --- | --- |
| start, 2.9 | 0 | the bus far off through a long lens, then it drives past |
| `Aisle` | 5 | inside, down the aisle. Until here the bus really moves; after it the bus stands and the land goes by |
| `Seats2`, `Driver`, `Road`, `Wheel0` | 8, 15.3, 17.9, 19.7 | Irene answers; Walt; the windscreen; hands on the wheel |
| `Slide0`, `Bump` | 22.9, 24.45 | the slide from outside; the wheels strike the bank. Roll, snow, shake and sound all start from `Bump` |
| `WkHit`, `WkBlack` | 26.1, 26.85 | cut to the inside; black |
| `WkBack`, `WkOut` | 28.5, 39.4 | hanging in the belt; people climb out |

After `WkOut` people run on story time: `WkParts` cuts pieces out of the movements, `WkFilm` and `WkStory` convert. Lines wait for the real length of the recording (`Say` returns the end of a line).

**Four faults of film 4, found in review, none started** (`docs/reviews/round-5/wreck-film-4.md`). The builder's advice:
1. *The first inside frame shows bare skin through clothes, and people still in the seat pose.* Add `Cut = WkHit + 0.125f` and use it instead of `Hit` for the inside camera, `S.Before`, `bSlide`, the glows, the shards and the burst. Keep `Hit` for sound, lamps and the bodies, so that the inside is already moving at the cut. The real cure is to hide body skin under clothes.
2. *The struck snowbank vanishes in two or three frames.* `Struck` is flattened in 0.13 s. Sink it over about 0.37 s and leave a lower, ragged bank (a variant of `WkBank`) at the same place from the start. About 20 dense puffs at the wheels in the first tenth of a second.
3. *Toby's close-up, 6.4 to 8 s, is not good enough.* Leave out the camera at `Aisle + 1.4f` and stay on the aisle.
4. *Black gashes in hair for two frames after a cut.* `SetGameCameraCutThisFrame` clears the history of the antialiasing. For films, hold the clock for about 10 unsaved frames after a cut. `-WRFilm` saves every frame today; keep `-WRSoundTrack` in step.

Also from that review: the bus wipers stand still (welded into the pack mesh), "Hold on" should start at about 20.35 s, "Hello?" half a second into the black, the Irene shot should end at about 14.1 s.

## 6. How the systems work

### Cinematics
- **`FWRSequence`** (`WRDirector.h`, played by `TickSequence` in `WRCine.cpp`) is one acted scene: cuts, movements, cues at a time, fades, sounds, and what stays on screen behind the choices (`FWRHold`).
- **The five intros are data**: `data/intro_<opening>.json`, played by `WRIntro.cpp`, format in `docs/intro-format.md`. Hospital, Funeral, Avalanche and Ice Road are **generated** by `tools/intros/`: change the Python, not the JSON. Checkpoint's JSON is edited by hand. The Wreck is C++.
- **Event scenes** are C++: `BuildEventIntro` and `BuildEventOutcome` in `WRMoments.cpp`, with `WRBridge.inl`, `WREndings.inl`, `WRNights.inl`, `WRNightsMore.inl`. They pick a scene by event, choice and **words in the outcome's `see` text**: change those words and the scene has to follow. Rules and helper functions: `docs/moments.md`.
- **Words over scenes**: `WRTalk.cpp` with `data/talk.json`. Longer or shorter lines move cuts that hang on them. After any text change run `node tools/voice_lines.js` and `node reference/pace.js`, and measure `tools/check/scene_lengths.json` again if a scene changed.
- **Playable places**: `data/scenes.json` (`docs/scenes.md`), built by `WRScenes.cpp` and `WRBuildings.cpp`, people placed by `WRStaging.cpp`. Rooms after an intro are generated by `tools/scenes/make_rooms.py`, the bridge by `make_bridge.py`.

### Camera
`GetShotView`, `UpdateCamera`, `OnScreenChanged` (`WRDirector.cpp`); close-ups `PickFocus`, `GetFocusView`, light on faces `AimFaceKey`, frightening choices `IsTenseChoice` (`WRCine.cpp`). Rules for makers `docs/camera.md`, the filming guide `docs/camera-guide.md`.
- Still by default; slow push after 5 s in calm scenes; in front of a frightening choice the lens closes to 80% over 45 s.
- **Every shot in `scenes.json` is tilted down by 0.12 x fov** so that people stand above the text, and a bar covers the top 13%. Aim higher or heads are cut off. Check with `tools/scenes/preview/` in a second.
- A screen of kind `scene` uses the third camera of `shots`, the first play screen the first one.

### Animation
There are **no animation files for the acted scenes and no motion capture**. Movements are key poses over time in JSON, written by Python scripts and played by `WRPoseAnim.cpp`, with two-bone IK for hands and feet.

| Movement data | Made by |
| --- | --- |
| `moves.json` (Wreck) | `tools/anim/leave_bus.js` (`make_moves.py` is the older version) |
| `moves_checkpoint.json` | `make_intro_moves.py` |
| `moves_hospital.json`, `moves_funeral.json` | `make_room_moves.py` |
| `moves_avalanche.json`, `moves_iceroad.json` | `make_snow_moves.py` |
| `moves_moments.json`, `moves_scenes.json` | `make_moment_moves.py`, `make_scene_moves.py` |

Check them with `python3 tools/anim/check_game_moves.py <file>`. Moods and some walk and idle clips come from City Sample Crowds. Seated people are bent live by `WRCabin.cpp` and `PoseSeatAct` (`docs/cabin.md`). Hands don't grip: fingers curl by numbers. There is no physics between people and things.

### Faces and lips
City Sample faces keep Epic's face rig. `UWRFaceAnim` drives its curves: a mood clip, softened per person by `feel`, blinks and eyes on top. Lips: `FWRSpeech::Load` reads the WAV and the text when a line starts; loudness opens the jaw, letters shape the lips. No lip-sync tool, no saved face animation. Without a voice file lips stay still.

### Characters and clothes
The method: export a City Sample face and body, reshape by position only in Blender so that bones and talking keep working, drape clothes with cloth simulation arms down, turn them back to the A-pose, export, import. Scripts in `tools/characters/` (README), run with the Python package `bpy`; `CHARACTER=<name>` picks the person. In the game a person is a recipe of parts in `data/wreck_people.json` and `data/crew_people.json`, built by `AddRealPerson` (`WRWreck.cpp`). Everybody else on screen is a pack person. Lessons and what is wrong with each face: `docs/handover/characters.md`; how the export is built: `characters-unreal-export.md`.

### Rooms, buildings, vehicles, props
- Rooms: Python in `tools/rooms/` (**the scripts are the source**, there are no `.blend` files). A place has `set` (boxes) and optionally `own` (our models); `own` is used only if every model is imported.
- Houses are built in code by `WRBuildings.cpp`.
- Vehicles and props: `tools/vehicles/`, modelled, baked and exported by script. Slots in `data/art.json`; `else` names a stand-in. **A missing mesh under `"wreck"` without `else` turns the whole game low-poly**; slots under `environment` are safe.
- Trees, rocks, road and ground still come from packs. Our own trees and snow wait for import.

### Light, weather, effects
- Light is all movable, with fixed exposure. No sky light, no bounced light, no Lumen. People get extra lights on channel 1. The full inventory with function names is in `docs/rendering.md`.
- Storm, fog, gusts, snow on clothes and off roofs: `WRStorm.cpp`, shaders written as text and compiled in the editor build (`docs/storm.md`). **A packaged game would lose the new storm**, because that code is editor only.
- Snow stays out of rooms only where a `dry` box says so.
- Water, ice, breath, smoke and puffs are simple shapes and materials made in code. Breath fog was never built.

### Voices and sound (yours too, see section 1)
Voice files are plain WAVs under `Content/Audio`, read straight from the folder; an id is made from the words of the line, so a changed line loses its recording. Recorder: Qwen3-TTS on the PC, one heavy job. How to make one, cast one and get it into the game: `docs/handover/voices.md`. Sound cues hang on words of spoken lines (`data/sound.json`, `docs/sound.md`): changing event text can break them, and `validate.js` finds that. Prepared but not recorded: `scene.json`, the whole Wreck in the way Noble called "better". Five more CC0 recordings are approved but not downloaded (end of `docs/pc-queue.md`).

## 7. Asset workflows

**From Blender into Unreal**
1. Run the scripts, on Linux or anywhere with Python and `bpy`. Blender 5.2.6 is on the PC, but the scripts ran in the cloud with `bpy` 5.3.1 and were never run on the PC.
2. Put the result in `F:\Whiteout Road\_blender\import\<name>\` (people: loose files in `import\`).
3. Write the wanted lines into `tools/pc/import.py` and run it through `heavy.sh` (section 11). Scripts: `tools/characters/import_<who>.py` (Walt first, he makes the shared cloth material), `tools/vehicles/import_vehicle.py <names>`, `tools/rooms/import_room.py <room>`.
4. **Always give `import_vehicle.py` names.** Without names it imports every folder there, the new snow set too.
5. **`import_room.py` deletes `_blender\import\<room>` after a good import.** Give it a copy; the branch `room-files` keeps the original.
6. An import can end quietly and still have failed: search the log for `FAILED`, `import failed`, `no material for`. Rooms must say `0 faults`.

**Waiting to be imported, in this order:** from `room-files` `hospital`, `church_hall`, and `funeral` last, because the acted Funeral intro still uses boxes and would jump to our church when it ends. `snow_trees` and `snow_shapes` are in `_blender\import`: take pictures of the same scenes before and after, and measure the frame rate.

**Data:** `data/` is the source. The game reads `WhiteoutRoad/Content/Data/`, a tracked copy that must be identical: run `CopyData.bat` after every change. Data alone needs no build. `CopyData.bat` copies only `*.json`, so the sky pictures would need a line of their own.

**Axes:** Unreal here is centimetres, x forward, y right, z up. Blender's y is mirrored on the way in.

## 8. Where everything is

| What | Where |
| --- | --- |
| Game code | `WhiteoutRoad/Source/WhiteoutRoad/` (about 31,000 lines) |
| Data | `data/`, copy in `WhiteoutRoad/Content/Data/` |
| Rules reference and measuring | `reference/` |
| Tools | `tools/anim`, `characters`, `vehicles`, `rooms`, `scenes`, `intros`, `moment-preview`, `cabin-preview`, `storm`, `render`, `sound`, `radio`, `check`, `pc` |
| Imported assets | on the PC: `WhiteoutRoad\Content\Characters`, `Vehicles`, `Own`; not in git |
| Source assets | people: `_blender\work\characters` and `_blender\import` on the PC. Vehicles: `vehicle-files`, army truck in `handover-files`. Rooms: the scripts |
| Films from the game | `previews`: `wreck_crash_3.mp4`, `wreck_ending_3.mp4`, `wreck_escape_1.mp4`, `_2`, `wreck_talk_1.mp4`, and the folders `wreck_drive_3`, `wreck_drive_4` (**newest film**), `wreck_talk_2` |
| Pictures from the game | `previews`: `final-1` and `final-stops` (final build), `in-game-4` (people), `bridge-1` (last bridge, newest), `hospital_2`, `checkpoint_2`, `characters_own*`, `people_3`, `intros_2`, `haze`. `handover-files`: `pictures/intros-in-game` |
| Previews and Blender pictures | `handover-files`: `pictures/` |

## 9. Only on Noble's PC

`F:\Whiteout Road`. Sizes and origins of every folder: `docs/handover-pc.md`, section 2.

| Folder | Size | If it is lost |
| --- | --- | --- |
| `WhiteoutRoad\Content\CitySampleVehicles`, `CitySampleCrowd` | 7.5 and 6.1 GB | add again from Fab, Noble signed in |
| `Content\TileableForestRoad`, `Fab` | 74 and 38 MB | from Fab |
| `Content\Characters`, `Vehicles`, `Own` | 678, 184, 33 MB | import again |
| **`_blender\import`** | 505 MB | for the people this is close to the only ready copy; backed up, see below the table |
| `_blender\work\characters` | about 300 MB zipped | working files of the people; a second copy is in Noble's Claude project library |
| `_blender\export` | 144 MB | export again from the pack |
| `_voices` | 16 GB | about 12 GB download; voices and lists are on `voice-tool` |
| `WhiteoutRoad\Saved\SaveGames` | small | **Noble's progress. Never touch, never test in it.** On Dec 23 no saved run was there yet; the game writes one when a run ends |

**Backup of the whole `F:\Whiteout Road\_blender`** (Noble asked for it on December 23): `C:\Whiteout Road backup 2026-12-22\_blender`, 359 files, 1,000,736,111 bytes. Every file was compared by SHA-256: no differences, none missing. `README.txt` and `SHA256.txt` lie beside it. C: is another physical drive than F:, but in the same PC, so it doesn't cover the loss of the PC. It was made once and doesn't update itself: files you change later are not in it. **Never upload it, never put it in git and don't delete it.**

The pines come from the engine plugin Procedural Vegetation Editor. Nothing in the game uses `Content\Outfits` (123 MB), but don't delete it without asking.

## 10. Checks that need no PC

    bash tools/check/merge.sh --check        validators, name check and rules comparison in one go, about a minute; it also rewrites the voice lists (Linux, g++ with C++20, Node, Python)
    node reference/validate.js ; node reference/validate_events.js
    python3 tools/check/names.py             local names that hide members: they stop the Unreal build (C4458)
    bash tools/check/cpp-check/run.sh 600    C++ rules against JavaScript, must say MATCH six times
    python3 tools/check/paths.py assets.txt  asset paths against the list on `previews`
    node reference/simulate.js 3000 sensible ; node reference/pace.js

Previews without Unreal compile the game's own staging code against stand-in types and draw ball-and-stick people. They are right about place, timing, framing and people who pop in. They are silent about light, faces, cloth and materials. READMEs in `tools/intros`, `tools/moment-preview`, `tools/scenes/preview`, `tools/cabin-preview`; for the storm `docs/storm.md`.

`data/voice_lines.csv` conflicts at nearly every merge: take either side, then run `node tools/voice_lines.js`. Never merge it by hand.

## 11. Build, test, debug and record on the PC

Unreal 5.9.0, Visual Studio 2022 Build Tools, Node 26, Git Bash. No general Python and no ffmpeg. Run everything heavy through `heavy.sh`: it looks for a crash first, waits for other heavy programs, pauses, and logs heat and memory.

    cd "/f/Whiteout Road/tools/pc"
    bash heavy.sh build bash build.sh                                   half the processor; first CopyData.bat if data changed
    bash heavy.sh check "/f/Whiteout Road/Check.bat" </dev/null         must say PASS, and MATCH six times
    bash heavy.sh ppl bash run.sh ppl <folder> 220                      plays tours/ppl.txt, saves named pictures and the log
    bash heavy.sh film bash recp.sh e3 0 28.5 24 1280 720               film with sound: name, from, to, frames, size
    powershell -NoProfile -ExecutionPolicy Bypass -File mp4.ps1 <frames> <wav> <out.mp4> 2 <last> 24 5000000
    bash heavy.sh import bash import.sh

The scripts were moved into the repository on December 22 and lost their fixed paths in doing so. Really started from the repository since: `run.sh`, `prevdir.sh`, and the self-test of `heavy.sh`. The others only ran as their originals, so read them before the first use.

- **Playing:** `Play.bat`. `-WROpening=hospital` picks an opening, `-WRSeqFrom=36` starts late in an intro, `-WRLowPoly` shows the simple look. **For tests always `-WRSave=<temp file>`.**
- **F8** opens the debug menu: jump to any event, stage or ending, sliders for camera, light, weather, pace, rules (`docs/debug-menu.md`). Noble's values are in `Saved\SaveGames\WhiteoutRoadTuning.json`; a saved value beats a new default. An old saved `look.storm` is three times too strong.
- **Scripts** (`-WRScript=`) play the game and take pictures: `opening`, `go`, `event`, `choose`, `shot`, `state`. Ready but not run with the last build: `tve` (vehicles), `tend` (endings), `tev` (events), `tka` to `tkf`, `stm` (storm).
- `-WRPopCheck` logs people who appear, vanish or jump. If it watched 0 people, it saw nothing.
- Search the log for `Art:`, `Intro:`, `Storm:`, `Script`, `Warning`, `Error`, `There is no sound`.
- Judge films as movement at 24 fps **and** frame by frame around every cut. Both kinds of fault got through when only one was done.
- Push pictures to `previews` with `prevdir.sh`.
- Frame rate: tests run at a 30 limit, so use GPU times. **No frame time was ever measured** for the storm, our rooms, large casts or the lake.

## 12. Known problems

Most visible first. Each page in `docs/handover/` has its own full list.

1. **The bus drive-by in the wreck film is drowned in white haze** since the new storm (section 2). Before that: Walt's head vanished in close-ups when he knelt (5690683). `WRPersonBounds` (PR 92) cures it as far as seen: in the final build the head is there in both close-ups. Check it in other poses.
2. **Toby** looks about 10, with doll skin and hair like a cap.
3. **Bare skin through clothes** when people bend; Walt's shirt cuts through his jacket.
4. The four wreck film faults (section 5).
5. **Last bridge:** the lamp in the winch hut burns out coats, hair and faces; the jump is too dark from 12 s on; a head sticks out through the minivan's roof at 4 s; the ferry is only two rows of lights.
6. Hair like helmets (Mara, Irene, Vivian); Irene's fixed smile makes her look like the one who isn't human (a problem while the present story stands).
7. People look cut out: strong fill lights on people, very little on the world (`docs/rendering.md`).
8. The Hospital corridor with its imported snow has not been looked at.
9. Storm version 2 may be too dark; its brightness was set from a rough preview. `look.haze` at 3.5 gives roughly the old brightness.
10. The lake scene has over 1,000 props. Its cost is unknown.
11. Holt, Lucille, the helper and other pack people are dressed too lightly for a blizzard. Too few different faces.
12. Seats and hands on the wheel were never checked in the ambulance, hearse and snowcat. The place of the steering wheel is a guess for every car.
13. Seated people inside the car have never been seen in the game by anybody.
14. In the first camera at camp the player's back covers the car; some third cameras show people from behind (`camera.md`).
15. Room intros and play screens differ in look: boxes in one, models in the other, once the rooms are imported.
16. Rounds 1 and 2 of the intro pictures sometimes went black in mid-shot. The cause was never found.
17. Nobody on Claude's side can hear. Sound and voices were measured, never judged by ear, except by Noble.

**Technical limits:** editor build only (storm); no Lumen, no sky light; no cloth or hair simulation in the game; no contact between hands and things; a full play-through was never filmed or reviewed.

## 13. Licences: what may never leave the PC

- **Epic City Sample Vehicles and Crowds, and everything made from them** (our people's meshes, `_blender`, `Content\Characters`): for Unreal products only. **Never in git, never published, never given to an AI generator.** Renders and films from the game are fine.
- Tileable Forest Road by Serkan CINAR: **CC BY, a released game must name the author.**
- Free Fab clothes, Megascans: use in the game, don't redistribute.
- Our own vehicles, props, rooms and trees contain no bought or downloaded parts and may be in git.
- Sound recordings: CC0. Voices: Qwen3-TTS, Apache 2.0; no voice copies a real person.
- Full list: `THIRD_PARTY.md`. The repository is public, so a wrong commit is published at once, on any branch. Before each push look at `git diff --stat origin/<branch>` for `.fbx`, `.uasset`, `.blend` and textures of people.
- Nothing has been bought. Ask Noble before paying or downloading.

## 14. The PC: what to be careful about

On December 22 at about 18:23 UTC (10:23 PC time) the PC had a **blue screen: 0x133, DPC watchdog**, while the voice tool used the graphics card and an Unreal build ran. The cause is **not proven**. Noble had undervolted and power-limited the RTX 4090; that is the strongest suspect and no more. No second one was seen up to the last session.

- **One heavy job at a time:** Unreal build, game or editor, Blender, voice tool. About a minute between them. Builds on 8 of 16 threads. Game at 30 frames, one copy.
- **The game has no frame limit of its own.** Through `Play.bat` the start screen ran at about 108 frames a second and drew 311 W, the card's limit. After the blue screen, adding a limit in the game is one of the first things to do. It was found at the very end and not changed. The test scripts set 30 themselves.
- Before each job look for a new crash (`tools/pc/bad.ps1`). If there is one, start nothing and tell Noble.
- After a restart, start nothing by itself.
- **Never change** Windows settings, drivers, BIOS, power plan or the settings of the graphics card.
- **Never touch** `WhiteoutRoad\Saved\SaveGames`, other projects on that drive, or programs you didn't start. Close only your own, by process id.
- Noble plays on this PC. If the game is open and you didn't open it, wait.
- Free memory fell to 0.8 GB and the card to 315 W and 67 °C during the last bridge pictures: watch memory with several programs open.
- When a job is finished, delete only the files that job made (test pictures, logs, intermediates). **Leave recordings, previews, sources and unfinished work, whoever made them.** Noble: "Preserve everything".
- **Never `git add -A` on the PC.** Add files by name: licensed files lie next to the code.

## 15. Tried and dropped, so nobody does it twice

| Dropped | Why |
| --- | --- |
| Web or text prototypes, code-drawn concept art | Noble wants the real thing in Unreal |
| MetaHuman Blueprints of the six people | 225 to 314 MB each, no winter clothes, stiff beside low-poly figures |
| Bought or free Fab clothes fitted to our people | looked moulded to the body; replaced by own draped clothes |
| Re-dressing pack people for main characters | replaced by own people |
| A narrator | Noble: "kinda ruins it" |
| A camera that always drifts and pushes in | if it always moves, movement means nothing |
| Close-ups always from the front of the body | held poses turn the head away; the pose's own head turn counts now |
| Lighting speakers only by the scene | faces became black shapes; hence the weak close-up light |
| Cosy, even light in rooms | failed every review |
| Wreckage, blankets, drip bags, masts from boxes and balls | read as toys; modelled since |
| Loose props for things in hands | they float; put them on `wears` with bone `hand_r` |
| Fog colour through Fog Inscattering Color | no effect within the first 90 m; use the emissive of the volumetric fog |
| Random turning of trees | snow would lie on every side; 15 degrees either way now |
| Fixed cut times at the bridge | wrong for the second vehicle; cuts follow one calculation |
| Judging movement from stills | hid that the bus wheels stood still and people popped |
| Two-step voice recording, "softer" voices, Kokoro | less natural by Noble's ear |
| Synthetic crash and storm sounds | "Still sounds somewhat "AI""; real recordings now |

## 16. Rules that keep the game whole

- Everybody and everything is there from the first frame of a shot. Changes happen on a cut.
- Never two styles in one scene.
- While the present story stands: **nothing visual may hint at which passenger is not human**: same words, same act, same light, same blood.
- Numbers in the text fit the people in the picture (eleven on the bus: seven get out, four stay).
- No narrator. Radio, loudspeaker and priest are voices in the world.
- Gore only in the two agreed scenes. "Adults only, never Toby" is Claude's rule, not Noble's words.
- The original comes first: no characters, plots or shots taken from *Until Dawn*, King or *The Last Drive*.
- Not `main` without Noble.
