# Handover: the last bridge and the acted moments

Written Dec 23 2026. Branch `wip/last-bridge`, last commit **5391272**, PR 95 into `wip/second-build`. It is built on `wip/second-build` 5e40ef2, which already holds the talking scenes (PR 82); compared with that, it changes only the last bridge.

"Acted moments" are the scenes played by people on a set when something happens on the road or at night: raids, the men round the car, the man in the long coat, the checkpoint, the last bridge. The night events, the diner, the endings and the timing of spoken lines are in `talking-scenes.md`. Cameras in general: `camera.md`.

## What is true now

| What | Built | Compiled in Unreal | Tested outside Unreal | Seen by a reviewer | Approved by Noble |
| --- | --- | --- | --- | --- | --- |
| Raids and tense encounters | yes | yes, as part of 5690683 (no errors) | stand-in types, 24 fps preview | preview only, two rounds; the second round's fixes were not looked at again. Never in the game | no |
| Last bridge as of PR 74 | yes | yes, as part of 5690683 (no errors) | 584 combinations | preview 5.5, 7, then 6 of 10. 42 pictures from the game: the opening, one jump, one "stay" | no |
| Three small fixes (PR 83) | yes | **no** | yes | by nobody after the change | no |
| Final fixes (PR 95) | yes | **no** | yes | only by their maker, in the preview | no |

What Noble did agree to (voice call, Dec 22): one or two gory scenes in the whole game, and one death at the last bridge being one of them. "Adults only, never Toby" is how it was carried out. Noble has not seen the staging.

"584 combinations" means: `x_narrows` and `x_narrows_hold`, every outcome, different friends and party sizes, minivan and snowplow, at 24 frames a second, looking for people who jump, slide, sink, overlap or stand in the car, and heads outside the picture. 494 are clean. The other 90 have messages I looked at and accepted: landings and first running steps, heads close to the top edge, a hand at the car window, and two or three small faults listed below.

## How a scene works

1. A choice in `data/events.json` has outcomes. Each has `text` (what is said) and `see` (what the picture must show).
2. `BuildEventIntro` / `BuildEventOutcome` in `WRMoments.cpp` pick the scene by event, choice and **words in `see`**. Change those words and the scene must change too.
3. The scene fills an `FWRSequence`: camera cuts, moves, things that happen at a time, fades, and `During` / `After` (`FWRHold`): what the set looks like behind the choices and the text.
4. People are borrowed from the party (`BorrowPlayer`) and follow keys: `MoPlace` (stand here), `MoGo` (walk or run), `MoFace` (turn), `MoAct` (do a movement).
5. `TickSequence` (`WRCine.cpp`) plays it. Lines come from `SayDuring` (`WRTalk.cpp`) with the times in `data/talk.json`.

Full notes: `docs/moments.md`. Rules of the last bridge, blood included: `docs/choices.md`.

Traps:
- A `MoPlace` key after a `MoGo` cancels the walk, and the person silently stands still.
- An act must start at the same time as its `MoPlace`, or somebody stands up straight for one frame at the cut.
- Walking ends an act.
- Unreal's `Contains` ignores upper and lower case.
- A local variable with the name of a class member stops the build. `python3 tools/check/names.py` finds them.

## The last bridge

`WRBridge.inl` (included by `WRMoments.cpp`), struct `FWRBridge`. x runs along the road, 0 is the near edge, `Far` = 1426 the far one, y is negative on the side of the hut.

- **Everything follows from one calculation.** `Drive` steps through the car and the deck 60 times a second, from when the handle is turned (`Begin`, `TurnEnd`), let go (`Go`) and how fast the deck rises (`Pull`, `Fastest`, `Stop`). Cuts are measured from its results (`Touch`, `Over`, `Leaves`, `Down`, `Drops`, `Climbs`), so the same code fits the minivan and the snowplow. Call it again after changing any of these.
- `Lowers`, `Window`, `Edge`, `Joint`, `Ahead`, `Faces`, `Lands`, `Slides`, `Claws`, `Beside`, `Behind`: ready-made shots. `Keep` is the one that stays behind the text.
- `Falls`: the car does not make it. `Halfway`: the one at the handle lets go. `Jumps`: over the gap. `Crosses`, `Behind`, `Together`, `Hurt`: the rest.
- `Caught`: the bloody scene. Only when somebody comes back to the edge to catch you (`together`, third outcome). One short shot, then faces in the car. Of anybody under 18 only the empty glove is seen. Somebody who is secretly not human ("one over") is hurt and filmed like everybody else, and nothing before may give them away.
- `Below` hides somebody under the ground. Call it after `RunAndJump`, which sets the same height.

## Files and tools

| What | Where |
| --- | --- |
| Scenes | `WhiteoutRoad/Source/WhiteoutRoad/WRMoments.cpp`, `WRBridge.inl` |
| Movements | `tools/anim/make_moment_moves.py` writes `data/moves_moments.json`; check with `python3 tools/anim/check_game_moves.py data/moves_moments.json` |
| The set | `tools/scenes/make_bridge.py` writes the scene `narrows` in `data/scenes.json` |
| Texts | `data/events.json`. After a change: `node tools/voice_lines.js` |
| Times of lines | `data/talk.json`, `tools/check/scene_lengths.json` |
| Preview without Unreal | project files `last-bridge/tool-2/moment-preview.tgz` (with the check of all combinations of the bridge). In the repository, for every acted scene: `tools/moment-preview/`. `last-bridge/tool/` and `tense-moments/preview-tool*` are older |
| Preview pictures of the last state | project files `last-bridge/preview-2/` (39 sheets); before the last fixes: `last-bridge/preview/` |
| When each line is said | project files `last-bridge/when-each-line-comes.txt` |
| Pictures from the game | project files `last-bridge/in-game-1/` (the state before PR 83 and 95) |
| Raids in the preview | project files `tense-moments/latest/` |
| Reviews | project files `reviews/round-5/last-bridge.md` (third, 6 of 10), `reviews/round-5/bridge-second-review.md` |

**Every file in `data/` exists twice.** Copy what you change to `WhiteoutRoad/Content/Data/`.

Preview: unpack into `/tmp/mo` on Linux with g++, Python and Pillow; the repository is expected at `/home/claude/whiteout-road` (the path is written in the scripts). `sh mo_build.sh` builds, `python3 revs.py` draws the 39 sheets, `python3 brc.py` checks the combinations, `python3 cuts.py` writes the cuts of the bridge into `scene_lengths.json`, `node say.js x_narrows` prints when each line comes. It runs the real staging code with stand-in types: right for places, timing and framing, silent about light, faces and cloth.

Nothing of this lies only on Noble's PC. The people and vehicles in these scenes do; see `pc.md`.

## What PR 95 changed

- The edge of the deck now really reaches the one who leans out to catch you, and hands meet. Before, it hit air.
- Slow car, "the front wheels make it": the back wheels hang in the gap for 1.2 s and climb out. Before, the car flew over whole.
- Crooked landings: the hit on the rail is in the picture.
- Lines wait for their picture. Before, lines of the dead came after the film, over the survivors. The line "It's coming back up!" was cut from the shout at the edge, because it took longer than the event.

## Known problems

Seen in the game (pictures of 5690683):
- The lamp in the winch hut is far too bright: coats, hair and faces near it burn out, and a white wall fills half of Mara's close-up.
- The jump is very dark from about 12 s on; inside the car hardly anything can be read.
- The ferry is only two rows of lights: no hull, no water.
- One shot of "stay" (16 s) holds an empty, foggy road.

Known from the code and the preview:
- Hut, winch, bridge and rails are plain boxes. Sounds named `br_*` are made in code from simple noise.
- With five people in the minivan, one camera inside the car is 40 cm from Walt's head.
- In the "stay" scenes somebody slides a little at the start of a run.
- When all lines take longer than the scene, everything stands still at the last picture until they are said.
- In the snowplow, the shot of the back wheels in the gap is mostly the side of the truck.
- Several jumps that end well share the same last picture. The waves goodbye in `offer` and `thank` are small and dark.
- The movements `caught` and `torn_off` fail the movement check: a blow is meant to be faster than its limit, but a knee of `torn_off` also goes slightly into the ground, which is a small fault.
- Acted moments: the boy is a small seated adult, wolves are only eyes, props are simple shapes.

## Tried and dropped

- Red left on the deck and drops on the road behind the faces: it stayed in the last picture.
- Own words and movement for somebody who is not human and fails at the handle: it gave the secret away.
- The catching scene filmed from the other side (+y): the player hides the other one. The side of the hut works.
- The helper turning their back to the gap: the edge could not reach them.
- A back wheel that drops into a narrow gap: the tail of the car would go through the deck. The hinge therefore rolls back further in that scene (`Roll`).
- Fixed times for cuts: they were wrong for the second vehicle.

## Where to go on

1. Compile 5391272. It has not been compiled.
2. Take pictures of `together` third outcome (nobody has ever seen the bloody shot in the game), `jump` second outcome with both vehicles, `order` second outcome, and one raid. In the game: F8 opens the debug menu, which can jump to an event.
3. In those pictures look first at: hands on the handle and on each other, people tilting with the car on the deck, the edge against the chest, mitten height on the bonnet in `n_window`.
4. Then the light: hut lamp down, light in the car during the jump up.
5. Model the hut, the winch, the bridge and the ferry.

Not started: Walt pinned at the wheel, the other gory scene Noble agreed to.
