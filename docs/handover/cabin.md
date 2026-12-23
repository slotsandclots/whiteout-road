# Handover: people in the car

Written Dec 23 2026, by the thread "Bring car passengers to life". Covers how seated people in the car look, talk, gesture and ride along.

Noble's wish (Dec 22), about xQc's The Last Drive: "Notice the little things like the animations of the passengers talking in the car". We took it as: this quality in our drives, with our own movements and no copies.

## Status

Merged into `wip/second-build` as PR 71 (merge 94e1af4, last work commit 3ac5ca7). No unmerged work.

| | State |
|---|---|
| Implemented | Looks, listening, gestures, small idles, driver at the wheel, jolts, car rocking on its springs, lips in ordinary dialogue, blinks, sliders, camera inside the car (switched off) |
| Compiled in Unreal | **No.** The last version compiled on the PC (5690683) is older |
| Compiled outside Unreal | `WRCabin.cpp` and the seated pose, against stand-in types. `WRCabinStage.cpp` only by syntax, with known gaps. The changes in `WRCine.cpp`, `SWRHud.cpp`, `WRDirector.*`, `WRWreck.cpp`: not at all |
| Tested | Movement measured in the preview at 10 to 144 frames a second. Names, both validators and the rules comparison for six openings passed on 3ac5ca7. Never played |
| Visually reviewed | Two preview films by an independent reviewer (`reviews/round-5/car-talk.md` has the first; the second came as a message, its points are below). Three last fixes were made after that and not re-reviewed. No picture from the game exists |
| Approved by Noble | **Nothing yet.** The third film was given to Noble on Dec 22; no answer about it |

## How it works

The rules are in `docs/cabin.md`. The flow, each frame:

1. `AWRDirector::TickCabin` (`WRCabinStage.cpp`) collects who sits in the car, who speaks and how loud, whether the car moves and whether something frightening is going on.
2. `FWRCabin::Tick` (`WRCabin.h/.cpp`, no Unreal objects) turns that into one `FWRSeatAct` a person: angles for head, eyes, chest; places for the hands; blink, shrug, wheel.
3. `UWRSitAnim::Live` hands it to `FWRPoseProxy`; `PoseSeatAct` in `WRPoseAnim.cpp` bends the sitting pose: spine and head by angles, arms by two-bone IK (`SolveLimb`), fingers by curl.
4. `UWRFaceAnim::Live` sets eyes and blink on the face, over the mood clip.

There are no animation files and no motion capture in this. Everything is made in code.

**Looks.** `Choose` picks where to look when nobody speaks, `LookTo` starts a look. Eyes first, head after, chest last. Neck at most 62 degrees, turns over 90 stop half way, nobody holds one look longer than about 2 s. Driver: glances of 0.6 s at most, then at least 1.5 s of road.

**Gestures.** Start on a loud word of the speaker (`Begin`, `PoseHands`). Hands are eased to a target, not timed, so any interruption takes them home smoothly. Habits per person in `data/cabin.json`: Walt `heavy`, Mara `exact`, Toby `small`, Irene `fingers`, the others open hands.

**Lips.** `BeginTalk` loads the WAV of the line; `FWRSpeech::Load` makes jaw opening from loudness and lip shapes from the letters of the text; `TickTalk` plays it into the `CTRL_expressions_` curves, which the MetaHuman face rig (RigLogic) turns into muscles. New here: `StartLine` in `WRCine.cpp` calls it, so it also happens in ordinary dialogue, not only in cutscenes. Without a recording only the body moves.

**Car.** `FWRCabin::RideAt` gives the rocking and potholes. The body of the car (`RealCar`) and the people move with it, the wheels are turned back so that they stay on the road.

**Fear.** `CabinFear` keeps everybody tense through the page that tells the outcome of a frightening choice.

**Must stay true:** nothing may depend on who is "one over" (the passenger who isn't human).

## Files

- Code: `WRCabin.h`, `WRCabin.cpp`, `WRCabinStage.cpp`, `WRPoseAnim.h/.cpp` (`PoseSeatAct`), small places in `WRCine.cpp`, `WRDirector.h/.cpp`, `WRWreck.cpp`, `SWRHud.cpp`.
- Data: `data/cabin.json`, copied to `WhiteoutRoad/Content/Data/`.
- Sliders: F8, Pace, "People in the car" (`data/debug.json`): `cabin.life`, `look`, `hands`, `idle`, `road`, and the switch `cabin.inside`.
- Preview without Unreal: `tools/cabin-preview/` on branch `wip/cabin-handover` (README there), also project files `cabin/preview-tool/`. Needs the character FBX files, which come from licensed packs and stay out of git, as do pictures made from them.
- Films: project files `cabin/car-talk-preview.mp4`, `-2.mp4`, `-3.mp4` (newest). No sound. Car, wheel, light, fingers and mouth are stand-ins; Vivian stands in for the player.

## Known problems and open points

- **The real steering wheel's place is not known here.** The hands hold a guessed wheel of 18 cm radius: `Hub` in `PoseSeatAct`, from the older pose. One place for every car, though the cars differ.
- **Camera inside the car** (`IsCabinView`, `GetFocusView`): off. Nobody has seen the interiors. Look at each car from inside first, also with six people, the fourth seat of the snowplow, and snow inside. It probably needs a weak lamp without shadows. The lens hardly rocks with the car.
- Toby's cuff looks like an empty ring beside the hand in the preview. Not examined; the preview draws no real hands, so check it in the game.
- Irene's fixed faint smile comes from her face or mood, not from this code. With long looks it made her seem the one who isn't human.
- Headrests cover faces in the back in the wide preview picture. Whether they do in the game is open.
- PR 82 (acted scenes that speak) conflicts in two places; keep both sides. `SWRHud.cpp`, `FinishText`: `D->EndLines(bBySkip);`, then the `IsLeading` line. `WRCine.cpp`, `TickSequence`: `BeginTalk(Lips, File, Said);`, then the `CabinSays` line.
- Not done from the review: a slight overshoot on fast turns, swallowing.

## Tried and dropped

- Hands timed by a fixed curve: they jumped when a line was cut off. Now eased.
- Holding on with the inner hand after a jolt: the hands landed in the neighbour's lap. Now the door side only, one person at a time.
- One two-handed gesture with palms up for everybody: looked cloned. Now habits, and something large at most every third line.
- Gestures faster than about 2 m/s: looked like twitching.
- Folded hands under a wide coat: Walt's vanished between his legs. Off for him and for Dale, who has the same setting but was never previewed.
- Wiping the glass with a flat palm: the wrist turned 144 degrees. Now the side of the fist.
- Elbows bent past about 115 degrees: the sleeves fold up.

## What comes next

1. Compile and fix what Unreal finds.
2. Film about 20 s of an ordinary drive with a full car and recorded lines. Look at lips, looks, hands, and wheels on the road.
3. Look closely at the driver's hands and move `Hub`, better one per car from `data/art.json`.
4. One still from inside each car with `cabin.inside` on, then decide about that camera.
5. Show Noble.
