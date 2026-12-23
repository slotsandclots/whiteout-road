# Events, stops and nights: replay content

State of Dec 23 2026, 00:45 UTC. Branch `wip/stops` 343f795 (PR 65), which contains `wip/second-build` ea89abd. C++ is in `WhiteoutRoad/Source/WhiteoutRoad/`. "Project files" is `/mnt/project-files/`.

> Update, 01:00 UTC: PR 65 is merged into `wip/second-build`, compiled in Unreal without errors and passed `Check.bat`. Two stops (`s_mail`, `s_honesty`) ran and were photographed (`previews`, `final-stops`). Pictures called "project files" below are on the branch `handover-files`, `pictures/night-events/stops/`.

## Status, kept apart

| Piece | Implemented | Compiled in Unreal | Tested | Visually reviewed | Approved by Noble |
|---|---|---|---|---|---|
| Runs that vary: map drawn per run, events held back, second stop, endings counter (PR 29, 37, 45) | yes, in `wip/second-build` | yes, in 5690683 | rules match JS in all six openings | not a visual piece | Noble merged PR 29 and 37 into `wip/king-events`. Nothing said about the content |
| 9 road meetings `g_*` (PR 48) | yes, in `wip/second-build` | yes, in 5690683 | stepped at 24 fps in the blocky preview | blocky preview only | no |
| 17 nights `n_*` with scenes (PR 54, 57) | yes, in `wip/second-build` | yes, in 5690683 | same, with minivan and snowplow | four rounds, blocky preview only | no |
| 25 stops `s_*` with scenes (PR 65) | yes, on `wip/stops` | **no** | same, 1,128 runs; compiles against stand-in types only | two rounds, blocky preview only. The fixes were not reviewed again | no |

"Approved" is "no" everywhere because Noble has not been shown these scenes in a real picture. **No real picture of any of them exists.** Nobody has heard them.

What Noble did say (voice, Dec 22): "I feel like there's not enough content. Isn't this supposed to be like a $20-hour game?", "I kind of wanted it to be like a roguelike". The people, places and events themselves are Claude's inventions and unconfirmed.

## How an event becomes a scene

- Events: `data/events.json` (49) and `data/events_more.json` (60). `n_` night, `s_` stop, `r_` road, `g_` somebody from another opening met on the road, `x_` follow-up. After every data change copy `data/*.json` to `WhiteoutRoad/Content/Data/`. The rules exist twice (`reference/engine.js`, `WRGame.cpp`).
- `AWRDirector::BuildEventIntro` and `BuildEventOutcome` (`WRMoments.cpp`) choose by event id:
  - `MoIsStop(id)`: `StopIntro`, `StopOutcome` in `WRStops.inl` (ambulance, honesty, mail, digger), which hand on to `FWRStopA` to `FWRStopE`:
    A cashier, buses, phone, dryers. B cells, vet, cellar, table. C hunter, ham, keys, pins. D machines, pawn, bell, vault. E loft, ring, under, sled, wood.
  - `MoNight(id)`: `NightIntro`, `NightOutcome` in `WRNights.inl` and `WRNightsMore.inl`. 1 is round the camp fire, 2 the stage `back_room`, 3 in the car.
  - `MoGuestOf(id)`: `GuestIntro`, `GuestOutcome`.
  - The others by name in the same two functions.
- Several outcomes of one choice are told apart by words in the outcome's `see` note (`Text.Contains(...)`). **Changing a `see` text can switch a scene off or show the wrong one.** A scene without a camera falls back to text only, so nothing breaks, it just gets quiet.
- `FWRStop` is an `FWRNight`. `Here(Near, Right, High)` places things from the parked car. `Keep` is the last shot and stays behind the text. `DriveOn` puts everybody back in the car and drives off. `Onlookers` places whoever is alive, for any party size.
- Movements come from `tools/anim/make_moment_moves.py` (writes `data/moves_moments.json`; running it reproduces the file exactly). People who are not in the crew: `data/crew_people.json`.
- Rules for making them: `docs/moments.md`, "The ten nights" and "The stops". New stops also need `glimpse` lines or the validator complains.
- To see one in the game: F8, "Go to", then the event.

## With and without scenes

66 of 109 events are acted out: the 25 stops of `events_more.json`, 17 nights, 9 road meetings, and 15 older ones (`n_headlights`, `r_checkpoint`, `r_flare`, `n_strangers`, `n_wolves`, `n_window`, `r_walker`, `r_diner`, `r_kid`, `x_kid`, `r_voice`, `n_meeting`, `n_boxes`, `x_narrows`, `x_narrows_hold`; those belong to other notes).

43 have no scene of their own, only the stage, its standing people and the text:

- Nights (11): `n_theft`, `n_fever`, `n_promise`, `n_walker`, `n_ribbon`, `n_stew`, `n_voice`, `n_red_bag`, `n_frequency`, `n_secret`, `n_left`
- Stops (10): `s_pumps`, `s_convoy`, `s_semi`, `s_pharmacy`, `s_market`, `s_school`, `s_farm`, `s_blind`, `s_host`, `s_open_door`
- Road (17): `r_pileup`, `r_whiteout`, `r_argument`, `r_ice`, `r_broadcast`, `r_standing`, `r_roadcrew`, `r_stew`, `r_same_car`, `r_grey_coats`, `r_tree`, `r_plow`, `r_hitch`, `r_deer`, `r_noise`, `r_song`, `r_tanker`. Two single outcomes have a short scene: the ditch in `r_whiteout`/push, the lake in `r_ice`/cross.
- Follow-ups (5): `x_empty_tank`, `x_last_resort`, `x_aside`, `x_cell_file`, `x_cellar_door`

## Checks on 343f795

- Staging code compiles against stand-in types, no shadowed names. `names.py`, `validate.js`, `validate_events.js` (109) OK. Rules match and WRCheck passes in all six openings. Save test OK at the merge before (0f27507).
- 25 stops, every outcome, four party sizes, minivan and snowplow, 24 fps: 60 findings. All are either riders on the moving tractor in `s_ring` (meant), somebody in free fall in `s_loft`/cross (meant), or the two small faults named below.

## Known problems

- First Unreal compile of the stops is still to do. If it fails: take the id out of the group's `Has()` (or out of `MoIsStop`) and that stop is a plain text event again. Reverting the merge of PR 65 takes all of it out; saves are not affected.
- `s_mail`/read: a hand goes about 3 cm into the car's hood. `s_honesty`/pay: two heads slightly cut in the held picture.
- Second review, groups C and D (hunter, ham, keys, pins, machines, pawn, bell, vault): worked in as far as it was under way. Not every point was ticked off one by one. Compare `review-2/` with the pictures.
- Props, buildings and strangers in the stops are basic shapes, built in code. The preview says nothing about light, snow, faces, clothes or how a hand really closes on a thing.
- The night `n_above`, `n_chimney`, `n_chair` need the stage `back_room`.
- Stops have no sounds of their own beyond the shared ones. `siren.wav` is synthetic, made at the end because the ambulance scene asked for a sound that did not exist. Not listened to.
- Words over the scene (PR 82) are spread evenly over the stops; nobody placed single lines there.
- The length of a run was never timed in the real game. Estimate: half an hour. Repeats, estimated by simulation: 7% of the third run already seen, 25% of the fifth.

## What comes next

1. Compile, then look at each stop once through F8, both by day and in snow. Expect camera and height corrections.
2. Real pictures of the 17 nights and 9 road meetings. They are compiled and have never been looked at.
3. Scenes for the 43 events above. The older nights and stops come up as often as the new ones.
4. Real models for the props that stay in the picture longest: ambulance doors, vault door, tractor, pay phone, vending machines.

## Where things are

- Pictures of every stop as it is now: project files `night-events/stops/final/` (one row per outcome, two columns of outcomes; times in the corner). Before the fixes: `before-fixes/`.
- Reviews: `night-events/stops/review-1/`, `review-2/`; the nights in `reviews/round-4/night-staging*.md`; road meetings in `reviews/round-4/roguelike-guests.md`.
- Nights: `night-events/` and `night-events/more/`. Road meetings: `road-meetings/`.
- Preview tool: in the repo `tools/moment-preview/`. The version with the 24 fps fault finder (`nc.py`, `run.sh`), the picture sheets (`st.sh`) and the save test: `night-events/stops/preview-tool.tgz`. It expects the folders in `/tmp` and the repo in `/home/claude/whiteout-road`; change the paths at the top.
- Working rules used for the stops: `night-events/stops/BRIEF-stops.md`, `REVIEW.md`, `FIX.md`.

## Branches

`wip/roguelike-3` (PR 45), `wip/guests` (PR 48), `wip/more-nights` (PR 54), `wip/night-acting` (PR 57): every commit is in `wip/second-build`. `wip/stops` (PR 65): final, safe to merge, then compile. Nothing of this is in `main`.
