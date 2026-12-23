# Talking scenes, endings, and the diner, radio, kid and town meeting

State of Dec 23 2026, 00:20 UTC, branch `wip/talking-scenes` 5b7f60d, PR 82. Paths are in the repository unless "project files" is said. C++ is in `WhiteoutRoad/Source/WhiteoutRoad/`.

## Status, kept apart

| Piece | Implemented | Compiled in Unreal | Tested | Visually reviewed | Approved by Noble |
|---|---|---|---|---|---|
| Seven endings plus "arrived" with a forgotten glove | yes, in `wip/second-build` | yes, in 5690683 | rules match JS; staging stepped at 24 fps in the blocky preview | twice, blocky preview only. No real picture exists | no. Shown one sheet of blocky last pictures, no reaction |
| Diner, radio voice, kid, back seat at the gas stop, town meeting, pie boxes | yes, in `wip/second-build` (PR 26 is still open on GitHub, its work is in) | yes, in 5690683 | same | two rounds, blocky preview only. No real picture of the acted scenes | the ideas yes (see below), the scenes no |
| People talk while a scene plays (PR 82, `wip/talking-scenes`) | yes, NOT merged | **no** | C++ and JS place the lines of 259 scenes the same; rules match in all six openings; name check and validators pass | one review of all scenes and of the code, on paper. Its fixes were not re-reviewed | no. A decision of Claude's coordinator after Noble sent the Last Drive video |

Nobody has heard any of it: many new lines have no recording, and every length is an estimate at 2.6 words a second.

## How it works

Read `docs/moments.md` first. It explains movement keys, camera cuts, the held picture behind the choices, each event, "Endings" and "Words over the scene".

- **An acted scene** is an `FWRSequence` (`WRDirector.h`): cameras, moves, cues, fades, lines. `BuildEventIntro` and `BuildEventOutcome` (`WRMoments.cpp`) build it from the event and the outcome's text. `TickSequence` (`WRCine.cpp`) plays it, `TickMoment` moves the people.
- **Endings**: `WREndings.inl`, one function per ending.
- **Diner** `Diner*`, **kid** `Kid*`, **gas stop** `Gas*`, **radio** `Voice*`, **town meeting** `Hall*`, **pie** `Box*`, **road meetings** `Guest*`: all in `WRMoments.cpp`. Movements: `data/moves_moments.json`, made by `tools/anim/make_moment_moves.py`. People: `data/crew_people.json`.
- **Words over the scene**: `WRTalk.cpp`. `SayDuring` spreads the page's lines over the scene; `data/talk.json` names the lines that wait for a picture and whose lips move for a stranger. The last picture is held until everything is said (`HoldAt`, `SeqOver`). `Until = MoLast` keeps somebody there until the scene is over. `Listen` is the picture of whoever answers from inside the car.
- **Lines on the way** (weather, dozing, a guard asleep) are spoken before the scene: `LeadParas`, `IsLeading`, `OnLeadSaid`.
- **Off switch**: F8, Pace, "People talk while a scene plays" (`pace.talkover`). Scenes that were re-timed for the talk keep their new lengths.
- **See a scene**: F8, "Go to", the event or the ending.

Rules exist twice and must stay the same: `reference/engine.js` and `WRGame.cpp`. Edit `data/*.json`, then copy to `WhiteoutRoad/Content/Data/`.

## Tools

- `tools/moment-preview/` (new on this branch, README inside): runs the real staging code without Unreal and draws capsule people. Best way to check cuts, positions and timing quickly.
- `reference/talk.js`, `reference/pace.js` (slowest waits between choices), `tools/check/scene_lengths.json`, `reference/validate.js`, `tools/check/names.py`.

Project files: `talking-scenes/when-each-line-comes.txt` (every cut and line; one session's snapshot), `talking-scenes/pace-before.txt` and `pace-after.txt`, `ending-scenes/`, `king-events/`, `diner/` (with `set-brief.md`), `tense-moments/`, reviews in `reviews/round-4/` (diner, king-staging) and `reviews/round-5/` (ending-scenes, talking-scenes). All pictures there are blocky previews.

## What Noble has said

- "Every event, every choice kind of, leads to like a cutscene", very cinematic.
- Liked the ideas of the diner, the radio, the kid and the town meeting.
- Kid: "Perfect, perfect", "Let's just keep it ambiguous". A real, cold child who only asks how many you are. Never explained.
- Town meeting: "more of like a cultist event"; "smiling and friendly, but give off that aura that something sinister or wrong is behind that facade". Agreed: they read out dead people's names and have a chair for each of you. No vote, no sacrifice.
- No narrator.
- Claude's own additions Noble has not reacted to: the clerk and register, the names (Thomas Ware, Peter Lund), the row of coats, most single choices.

## Fixed at the end

- `FWRRide` was defined in both `WREndings.inl` and `WRCabin.h`. **`wip/second-build` cda0dd5 should not compile because of it.** Renamed to `FWREndRide` on `wip/talking-scenes`. If PR 82 is not merged, take that one change over.
- Men round the car vanished before the scene was over; a new game's intro could run ahead of its cameras; "Subtitles: Off" was ignored; a fast click could land on a choice.
- About 45 lines moved to the moment the picture shows them; at least 0.4 s between lines, 0.8 s after the last.

## Known problems

Talking scenes
- `WRCine.cpp`, `SWRHud.cpp`, `WRSound.cpp`, `WRDirector.cpp` and `WRDebug.cpp` changes were only read, never compiled. `WRTalk.cpp`, `WRMoments.cpp` and `WRNightsMore.inl` compile against stand-in types.
- The last bridge (`x_narrows`) has no measured cuts, so its lines are only spread evenly.
- Long still pictures are left: `g_priya/take` about 20 s inside the car; the road meetings 16 to 25 s, broken up by the picture from inside the car.
- The picture from inside the car is untested with real cars: roof edge, glass, steering wheel, the lamp in the roof.
- `n_otherfire/go` outcome 1: "They gave us coffee" is said in front of the people it is about. `r_kid/stop` outcome 1: "I only stopped to clear the windshield" sounds like narration.
- 8% of the waits between choices are still over 30 s (15% before). Mostly events with words only, and the town meeting (35 s).
- Four changed lines need recordings: n_boxes/eat 1, n_window/still 0 and 2 (n_boxes/eat 0 only changed its condition).

Endings
- To check in the game: feet on the hill (`the_names`), the marshal's height beside the snowplow (`all_home`), people walking up the ramp and into the boat, the children's faces, frame rate with 18 people on the hill.
- Owen, Ben and Ortega's children have the same face. Ending `too_late` ("Solid") has no cutscene.

Diner, radio, kid, meeting
- `di_laugh` is acted now, made by `tools/sound/mix_laugh.py`. Names on the chair papers are missing. Hats on real people and the coat leaving the shoulders were never seen.
- `gas_stop` is plain boxes. The church hall's modelled room is in PR 72 (own rooms), not merged. The diner is modelled but was not seen in Unreal by this thread.

Trap: a `MoPlace` key after `MoGo` cancels the walk and the person silently stands still. Only pictures show it.

## Tried and dropped

- Playing the scene first and the words afterwards: up to 41 s until a choice, and the picture waited silently.
- Lines on fixed seconds: recordings are longer or shorter than the estimate, so lines wait for a cut and for the line before.
- Adding the extra time to people's exit times: fails when recordings run long. Hence `MoLast`.
- Sending somebody out into the snow by vote in the town meeting: replaced by the names and chairs.
- The kid in a red snowsuit: purple now.
- Edith Ware, Amos and Clara Tull and Harriet Lund in `the_names`: cut for length.
- Everybody appearing one after another in `everybody_answers`: looked like spawning. Whoever is in a shot stands there from its cut on.

## What comes next

1. Compile. Then play r_diner, r_kid, n_meeting, g_holt, r_walker, n_window and one ending with sound.
2. Check lips of strangers, whether words fit the picture, and that clicking through halfway shows the whole text.
3. Real pictures of the endings against the list above.
4. Give the last bridge its lines in `data/talk.json`.
5. Record the missing lines, then listen to the timing again.
