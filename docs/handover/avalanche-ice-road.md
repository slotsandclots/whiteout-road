# Handover: the Avalanche and Ice Road openings

State of Dec 23 2026, 00:25 UTC. Covers both acted intros and their first play screens. All game work is in `wip/second-build` (PRs 53, 56, 61; checked at cda0dd5). Nothing is in `main`. One small branch is left: `wip/snow-handover` (ed8c173), which only adds the generator scripts to the repository.

## Status, kept apart

| Part | Implemented | Compiled in Unreal | Tested | Seen in Unreal | Reviewed | Approved by Noble |
| --- | --- | --- | --- | --- | --- | --- |
| Both intros up to PR 56 | yes | yes | ran to the end on the PC | yes, `intros/round-2/` (stills only) | Avalanche 5/10, Ice Road 6/10 | no |
| Fixes of that review (PR 61) | yes | yes, it is part of 5690683, `Check.bat` PASS and MATCH (reported by the build thread) | rough preview and data checks only | **no** | no | no |
| First play screens, a picture for each speaker (PR 61) | yes | yes, same build | rough preview; the Ice Road cab also in Blender with the real snowplow | **no** | no | no |
| Later changes by others to the shared code and cameras (storm, close-ups, third camera) | yes | only up to 5690683 | by their threads | not for these two | no | no |

"Rough preview" is a stand-in renderer with ball-and-stick people. It shows framing, timing and pop-ins, not light, faces, clothes or materials. Nobody has judged movement or sound of either intro in the game, only stills. Noble was sent the round 2 pictures and has not commented on them.

## What happens

Times are intro seconds in the preview. They follow the length of the lines, so they move when voices are recorded. All lines: `snow-intros/dialogue.md`.

**Avalanche**, about 77 s, five shots. `steps`: guests load skis at the lodge, Priya asks who took down her rope. `hum` (from about 19 s): Irene and Dale at the window hear the glasses ring; the slide comes down behind Priya. `white` (about 34 s): the powder hits. `under` (about 38 to 60 s): from under a table in the wrecked hall Priya counts the living; Walt was in the shuttle. `ring`: people round a lantern, knocking from under the floor, then a horn. Play starts there.

**Ice Road**, about 93 s, five shots. `drive` (0 to 14 s): the last truck on the ice, Tove on the radio. `pickup` (to 43 s): Joss gets in, the radio says the crossing is safe, twice. `flags` (to 61 s): too many flags, the ice sings, and Joss's sister has become a brother. `crack` (to 74 s): the ice breaks and the truck sinks. `ring`: people shout from the shore, water round Joss's boots, "My door won't open. Say something." Play starts inside the cab.

## How it works

- `data/intro_avalanche.json`, `data/intro_iceroad.json`: everything in the intros. Format: `docs/intro-format.md`. `WRIntro.cpp` plays them. **They are generated**: edit `tools/intros/snow/ava.py`, `ice.py` or `snd.py` and follow the README there. I ran them from the repository and they give exactly the data that is in it.
- `data/moves_avalanche.json`, `data/moves_iceroad.json`: body movements, written by `tools/anim/make_snow_moves.py`, checked by `check_game_moves.py` (hands and feet within reach).
- `data/scenes.json`, scenes `avalanche` and `iceroad_lake`: the play screens. `tools/scenes/make_rooms.py` takes them from the last shots of the intros. Other people's camera values live in that script too.
- `voices` in a scene gives a speaker who is far away or not visible a picture of their own (Gus and Walt in the Avalanche; Tove, Dale, Irene, Mara and Toby on the shore). Read in `WRScenes.cpp`, used in `WRCine.cpp`.
- `haze` in `weather` (intro) or in a scene is the colour of the air. `dry` boxes keep snow and thick fog out of rooms and the cab.
- The rig is our own snowplow plus a trailer. Joss is `hitcher` in `data/wreck_people.json` and wears Walt's jacket.
- After a data change: `CopyData.bat` and restart, no build. After a text change also `node tools/voice_lines.js`.

Easy to get wrong:
- Every scene screen uses the THIRD camera of `shots`, tilted down by 0.12 x `fov` for the text. Aim higher or heads are cut off.
- The Avalanche has four sets far apart in one level, switched on per shot.
- Snow streaks close to a camera and seen end-on look like eggs. Materials with `glow` are unlit; that is what makes the crack truly black.
- Everyone must exist from the first frame. Noble noticed at once when somebody "spawns out of nowhere".

## Tools

- Rough preview: project files `intro-preview/` (setup is described in `handover/checkpoint.md`). `shot.py iceroad 66,72 out.png 640 2` for stills, `check24.py iceroad 95` for pop-ins on every frame.
- Known false alarms of `check24.py`: "props switched" at the crack, the glass and the powder, Joss and the player "jump" at 61 to 64.5 s (they sit in the moving truck), Dale's cut at 66 s between identical poses.
- Cab views with the real snowplow: `tools/intros/snow/check/`. Needs `bpy` and `snowplow.blend` (project files `vehicles/snowplow/source/`).
- Unreal: `Play.bat -WROpening=avalanche` or `iceroad`, with `-WRSeqFrom=60` to start later. For tests always `-WRSave=<temp file>`, so that Noble's save is not touched.
- Older versions of the generator (`*_r2` to `*_r4`): project files `snow-intros/generator/`.

## Pictures and reviews (project files)

- Unreal: `intros/round-1/intro_ava.jpg`, `intro_ice.jpg`; `intros/round-2/ava.jpg`, `ice.jpg`, `first_close_ups.jpg`. All from before PR 61.
- Rough preview of the current state: `snow-intros/avalanche-preview-pr61.png`, `iceroad-preview-pr61.png`. The orange box in the Ice Road sheet stands for the snowplow, and shore people seem to float because the preview's ground is flat. The files without `pr61` are older.
- Reviews: `reviews/round-4/snow-recheck.md`, `intros-real-1.md`, `intros-real-2.md` (the list PR 61 answers).

## Known problems

- Nothing from PR 61 has been seen in the game. That is the first thing to check.
- The lake play scene grew from about 450 to 1,056 props. Its frame time was never measured.
- 28 of the 34 lines have no recording and show as subtitles. The other six (`avalanche_priya`, `iceroad_tove_1` to `_3`, `iceroad_radio_1` and `_2`) use old placeholder voices.
- Avalanche: the drinking glasses are opaque. Priya has no head in the picture while she walks up to the table and away again.
- Ice Road: the radio display is blank, the ice reads as asphalt, Joss's hair touches the top edge in the intro, and the truck points left until 71.9 s but right at 78.9 s.
- Both had a clear sky and a hard horizon in the round 2 pictures. Haze (PR 61) and the new storm should change that; not seen.
- Round 1 pictures went black in mid-shot. Round 2 ran to the end. The cause was not found.
- Hands are placed by numbers. Fingers do not grip the rope, pole or case.

## Tried and dropped

- A narrator: Noble wants pure dialogue between characters.
- The slide as tumbling blocks with puffs: read as grey cubes. Now one tall powder front.
- The crack as a flat beige zigzag: now thin, black and branching.
- Snow lumps on people's clothes after the slide: looked like eggs.
- First Ice Road play screen from outside: headlight glare and a cropped cab. Now it stays inside with Joss.
- One picture of the truck for everybody who shouts from the shore: now one each.
- Smooth snow mounds in the wrecked hall: looked tidy. Now splintered timber and rough snow.

## Noble's wishes that apply here

A reference picture for mood and framing only, never its characters or place: people at different depths in a loose ring, one low warm light from the side, cold surroundings, haze, big flakes, tense poses. No narrator, radio voices may stay. Nobody appears from nowhere. Priya, Gus, Joss and Tove were invented by Claude and never confirmed by Noble.

## What comes next

1. Take pictures of PR 61 in the game. Avalanche: 27 to 34 s, 45 to 57 s, 61.3 s, 70.4 s (a floorboard lifts), the first play screen, each speaker. Ice Road: 64 to 73 s, 83 s, 86.8 s (water and a floating cup), 92 s, the first play screen in the cab, each speaker on the shore.
2. Measure the lake scene's frame time; thin out its ice plates and banks if it is slow.
3. Watch both as moving film with sound. Nobody has.
4. Then the known problems above, starting with the ice surface and Priya's missing head.

## Branches

Fully contained in `wip/second-build`: `wip/snow-intros-2`, `wip/snow-intros-3`, `wip/snow-intros-real`. PR 8 (`wip/snow-intros`) is still open but outdated; don't merge it.
