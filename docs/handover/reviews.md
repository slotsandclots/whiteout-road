# Reviews: what is still wrong, what was never looked at

By the thread "Review all cinematics and animation", written Dec 23 2026, about 00:20 UTC. The makers were still pushing their last commits then, so check the state of a fix in their own handover files and in the branch.

**How to read this**
- *Real picture*: a still from the game in Unreal. *Film*: moving pictures from the game. *Preview*: a blocky drawing made outside Unreal, good for placing and timing, useless for looks. *Blender*: a render of the model, not the game. *Read*: code or text was read, nothing ran.
- Scores are out of 10, given by independent reviewers (other Claude sessions with no knowledge of the maker's opinion). **A score is not Noble's approval.**
- "Fix reported" means the maker says so. Nobody has checked it in the game unless it says so.
- Nobody on this team can hear. Sound was only measured, never judged.

## 1. Fix these first
1. **Walt has no head in his own close-ups at camp.** Real pictures, `previews:in-game-4/night_6.jpg` and `night_8.jpg` (build 5690683): a hat above an empty collar. In the wide shot (`night_4.jpg`) the head is there. Cause unknown; the guess is a missing or broken detail level of the head mesh. His plaid shirt also cuts through the jacket in the same pictures. Not fixed, as far as known.
2. **Toby's face.** Not to be shown to Noble before a blind age guess of 13 to 16. See section 3.
3. **Bare skin through the clothes** of about five passengers when they bend forward (wreck film 4, 26.00 s).
4. **Snowbank vanishes** in the crash (wreck film 4, 24.38 to 24.46 s).

## 2. Cutscenes
| Piece | Last score | Judged from | Still open | List |
|---|---|---|---|---|
| Wreck, 0 to 28 s (film 4, `wreck_drive_4`) | 6 | Film, every frame | Points 3 and 4 above; Toby's close-up should come out; dark gashes in the hair in the first two frames after the cuts at 6.29 and 7.92; wipers stand still; identical navy sweaters instead of coats; a 7 s shot that sags. The drive, the tipping, the single landing and the light hold. | round-5/wreck-film-4.md |
| Wreck, from 41 s | no score | Film 3 and code | Four faults sent (Vivian, Dale's hand, Toby's shot, hidden choices clickable). Fix reported in 81cc853, not filmed since. | round-5/wreck-film-3.md |
| Checkpoint | 5.5, first play screen 3 | Real pictures (intros/round-3, older build) | Fixes reported (PR 78, PR 85), seen only in the preview. Both front cars have the same number plate. | round-4/intros-real-2.md; third round only as a message, summed up in section 5 |
| Hospital | 6.5, first play screen 7 | Real pictures (intros/round-3, older build) | Fixes reported (PR 80, PR 86). I saw six preview stills of PR 86; its last commit 370be44 was not looked at. New snow needs `intro_snow` imported. | same |
| Funeral | 6.5 | Real pictures (intros/round-2) | Fixes reported (PR 62, PR 63, later camera commits). No new pictures reviewed. | round-4/intros-real-2.md |
| Ice Road | 6 | Real pictures (intros/round-2) | Fixes reported (PR 61). No new pictures reviewed. | same |
| Avalanche | 5 | Real pictures (intros/round-2) | Fixes reported (PR 61). No new pictures reviewed. | same |
| Last bridge | 6 | Preview, plus 584 runs of the code outside Unreal | Three code faults are fixed in second-build (e7f9a55); the thread reported the staging fixes done but they were not pushed when this was written. First real pictures: section 4. | round-5/last-bridge.md |
| Endings you earn (7 cutscenes) | no overall score | Preview and code | Nine of ten must-fixes hold at 232e53b. Fixes for the four small rest points are reported (93b656c). Never photographed. | round-5/ending-scenes.md |
| Night cutscenes (17) | no overall score | Preview and code, four rounds | Closed on paper; the last two fixes (0c5d6ea) were not rechecked. The night pictures seen so far show camp talk, not these scenes. | round-4/night-staging*.md |
| Diner, radio voice, kid, town meeting | no overall score | Preview | Last must-fixes sent, not rechecked in pictures. | round-4/diner-2.md, king-staging-2.md |
| Road meetings | no overall score | Preview | Closed on paper. | round-4/guests-staging.md |
| Talking during cutscenes (PR 82) | writing 8, timing 5 | All 257 scenes read, code read | Two code faults and about 45 lines that speak before the picture; fixes reported, not checked. Not merged when this was written. | round-5/talking-scenes.md |
| People in the car (PR 71) | no number; "almost ready" | Preview film 2, every frame | Driver's grip, three listeners freeze at the end, Irene stands out. Fix reported (6b1d268), no third film. | round-5/car-talk.md; second round as a message, section 5 |

## 3. People, places, weather
| Piece | Last score | Judged from | Still open |
|---|---|---|---|
| Walt, Dale, Mara, Vivian, Irene | 7, 7, 6.5, 6, 5 | Real pictures, evenly lit studio (Dec 22, in-game-3) | Hair like a helmet with a hard front edge (Mara, Irene, Vivian); Irene's scarf cuts her chin and her fixed smile makes her look like the one who isn't human; a step across Vivian's sweater; hands held in the air. Walt: section 1. List: round-4/characters-5.md |
| Toby | 4 | Film close-up, blind reader | Guessed 10 (range 8 to 13); an earlier version was guessed 13 and 15. Hair like felt, flat black eyes with heavy lids, wide mouth without lips, waxy skin. |
| Player's coat | 6 | Blender | Good standing and walking. Seated: front hem rides up and the back hem would go through the seat. Raised arm pulls a web. Shoes are not winter boots. The seated shape was being made and is unfinished. |
| Hospital corridor, church, church hall (PR 72) | 6.5, 6, 7 | Blender | List round-5/own-rooms-2.md: IV pole through a head, inflated coats, broken beams, windows brighter than the night, British signs. Quick fixes were under way. Never seen in Unreal. |
| Storm and fog (PR 77, PR 87) | 5.5 for draft 1; draft 2 looked at by me only, no score | Preview with rough light | Draft 2 reads as night. Open: brightness in the game, ground nearly white in the headlights, snow curling behind tires, volumetric fog at low shadow quality. PR 87 was not compiled when merged. |
| Camp, stops, playable rooms | no score | Layouts and code (Dec 21 and 22) | round-3/stops.md, play-rooms.md. Whether each point is closed is not recorded: check before relying on the list. |
| Snowplow and other vehicles | no score | Snowplow seen in the game; ambulance, hearse, snowcat only as models | No independent review of the vehicles. |

## 4. New real pictures, looked at once by me, no independent reviewer
Branch `previews`, build 5690683 (before PR 87, PR 71 and PR 86 went in). Stills only.

**in-game-4** (21 pictures: car and camp)
- Works: the camp at night has depth and one warm light, the six are told apart by colour, and the player's coat reads at once and no longer looks like a suit.
- Walt's head and shirt: section 1.
- The six `car` pictures show the car from outside. Nobody can be seen, so seated people and seated coats are still unseen in the game.
- The map panel covers a good part of the car on the travel screen.
- Snow lies in hard-edged white patches on hats and shoulders, up close like flaking paint.
- Irene's hair is a smooth cap with a hard edge.

**bridge-1** (43 pictures: van jump, snowplow "stay")
- Works: the raised deck in red light, the lit hut with people around it, the plow crossing, the last wide shot with one person at the hut while the deck rises.
- The hut's lamp burns out everything near it: the player's face and coat at 18 and 20 s of "stay", the coat at 2 s of "jump", and a bright wall fills the middle of Mara's close-up (`van_choices.jpg`).
- `plow_stay_16s.jpg`: an empty, foggy road is held.
- The jump: inside the car after about 14 s it is so dark that the text has to tell what happens.
- The ferry is only two rows of pale dashes on blue, with no hull.
- The gory shot (`together`, outcome 2) was not among these pictures and has never been seen in the game.

## 5. Findings that were sent only as messages
- **Checkpoint, third round:** play screen filled by the helper's back, his head cut at the eyes; hands not under the mast; "Who's alive" close-up with two headless women; Holt's lines in the wrong order.
- **Hospital, third round:** drip stand through Toby's face; Mara's back fills a third; nobody looks at the door that rings; Agnes's ledger floats. Later: door pane dark in one shot and lit in the next.
- **Car talk, film 2:** at 9.8 to 13 and 16 to 21 s the driver's hands do not hold the wheel; at 18.2 to 21 s three people freeze; Irene's fixed gaze at 13 to 16 s; about 80 degrees of her turn in half a second.
- **Storm, draft 1:** too bright, gust weaker than calm, flakes strobe, ground snow like water, calm too pretty; no fallback when a shader fails; people in films lose or gain snow at once.
- **Coat:** as in section 3; also hood ends like sausages, pockets that fold into diamonds while walking.

## 6. Never reviewed
- **Playing the game**: nobody on the review side has seen a run played, in film or live. Scavenging on foot, walk speed, mouse and pace are untested.
- Start screen, unlock screen, last page, all text panels as design.
- The 25 newer stops on `wip/stops` (that thread had its own review of the first four).
- In Unreal pictures: stops, raids and tense encounters, the 17 night cutscenes, diner, town meeting, kid, road meetings, all endings, the three new rooms, seated people inside the car, the new storm.
- Movement in the game of anything except the wreck film. All other real pictures are stills.
- Frame rate and memory. Costs of the storm and of large casts were only read from code.
- "Upgrade rendering to AAA standards": Noble asked for it on Dec 22, 20:09 UTC. No result of it reached review.
- The combined code after 7fd0f52. Before that: no crash or lost save found by reading and tests outside Unreal; fast clicking could pick an unseen choice, fix reported in 81cc853 (round-5/combined-code.md).

## 7. What Noble has reacted to
Noble has not approved any cutscene, person or room as finished. On record:
- Wreck film 2 (Dec 22, 18:07 UTC): "Wreck looks very rough, Toby sounds like a grown man, the bus doesn't look like it's even moving, just the ground texture moving". Films 3 and 4 answer this and were held back, so Noble has not judged them.
- First wreck film: "the first character to crawl it literally spawns out of nowhere".
- Walt's bought jacket: "looks like it's molded into his body". Hence own clothes.
- From a voice call (Dec 22, about 03:52 UTC; saved words, speaker not verified): the snowplow "looks pretty good"; Toby "looks like a middle-aged woman"; Walt "look okay", with a belt clipping through his jacket.
- Framing reference picture: mood and framing only, it comes from another game. A copy is `reference.png` in `handover/review-tools/`; do not commit it to the repository.
- Gore: one or two gory scenes in the whole game. Adults only and never Toby is our reading. The last bridge keeps to it by reading of the code. Walt pinned at the wheel is not built.

## 8. Where things are, and how to review
- Lists: `/mnt/project-files/reviews/round-1/` to `round-5/`, newest round wins. This folder is not on Noble's PC and not in the repository, so **it has to be copied if Codex is to read it**.
- Pictures and films: branch `previews`; project files `intros/`, `wreck-opening/`, `last-bridge/preview/`, `cabin/`, `storm/`, `rooms/pictures-2/`, `characters/`.
- Preview tools outside Unreal: `intro-preview/`, `last-bridge/tool/`, `cabin/preview-tool/`, `tense-moments/preview-tool-2/`, `night-events/preview-tool.tgz`. They use stand-in types and can fall behind the code.
- Checks in the repository: `node reference/validate.js`, `tools/check/names.py`, `tools/check/paths.py`, `tools/check/sheet.py`; in the game log: `PopCheck` (did not follow seated people before a2879ef).
- The brief every reviewer got: `handover/review-tools/BRIEF.md`.

What worked: look at every frame around each cut, because people stood in a wrong pose for one frame there more than once. Judge films as movement by following a point from frame to frame; stills hid that the bus did not seem to move. Guess ages from a neutral crop with no name on it. Read the lines without the notes on what is shown. Check that nothing sets apart the person who isn't human: the same words, the same act, the same light.
