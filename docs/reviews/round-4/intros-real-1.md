# First real Unreal pictures of the five other intros (intros/round-1, older build)
Two independent reviewers, one for the snow intros, one for the rooms. Stills only: no movement, timing or sound judged. (checked) = confirmed by the review thread. Line numbers are in data/intro_*.json at e191fe0.
| | Story | Picture | Dread |
|---|---|---|---|
| Checkpoint | 5 | 5 | 4 |
| Avalanche | 4 | 4 | 3 (ending unseen) |
| Ice Road | 5 | 4 | 4 (climax unseen) |
| Hospital | 5 | 4 | 5 (ending unseen) |
| Funeral | 7 | 6 | 6 |
All: ava_23-34, ice_24-36 and hos_25-36 are black without the skip hint, which the films' own blackouts do show. No fade in the data explains it, so probably the capture ended or the game stopped. Read the log, recapture from there with -WRSeqFrom. All three endings and hand-overs are therefore unreviewed.
All: no blizzard. Few flakes, clear navy sky, hard horizon. More fog, large near flakes, hide the horizon. Blazers and sweaters in the snow are the known limit until our own models are in.
## Checkpoint
1. Holt's trap can't be read (chk_20-29): back to us, looks buried in gravel, mast reads as a kerb. Ring camera (chk:23) low on the barrier side, his face and the mast across his legs in front; snow over the bare road patch.
2. Flat dark slabs hide people (chk_11-14, checked): car doors made of boxes (chk:70-71). Delete them.
3. The soldier's head is a 29 cm ball (chk_6, checked; chk:90, 92), then he stands behind the door pillar for "Twenty minutes". Real helmet or crop above the shoulders; stop him about 50 cm earlier (x about -2840).
4. The convoy is garbage trucks with boxes pushed through (chk_15-19, checked): only wheels and silhouettes behind the barrier. The hand at the canvas can't be seen.
5. Hand-over (chk_30-36): a dark back covers Holt, player at [-560,122] stands on the line of sight; move to y about 260. The text panel is empty.
Should: kneeling man stands and kneels again (chk_24-26, first kneel_by lacks hold, chk:102); one locked frame for 10 of 29 stills; roof snow looks like surfboards and comes through the ceiling (WRIntro.cpp:489); "Debug (F8)" on screen.
Works: queue under floodlights, lights dying, headlight shadows.
## Avalanche
1. The slide is floor tiles, cubes and round puffs (ava_13-14; ava:151 on). One wide powder front, swallow trees, black sooner.
2. Priya has white eggs on both shins (ava_19-22, checked): `wears` without shape becomes a sphere (ava:630, 632). Remove.
3. A lit window floats in the sky (ava_1-8, checked): backdrop of the bar set (ava:79-82). "on":"hum","off":"white" for the whole bar set.
4. Priya stands in a default pose through the rope argument (ava_4-8, checked: no `does`, ava:615). Give her the cut rope and a step towards Dale.
5. After the slide nobody looks hurt or buried (ava_17-22). Snow and broken timber between us and them; Irene turns to us on "Somebody's breathing".
Should: glasses are opaque black (ava_9-10); Priya's warning looks like covering her ears, put palms on the glass; Vivian's case is a white box.
Works: backs against the big window, our own hand, Priya crouching to us (ava_21).
## Ice Road
1. It doesn't look like ice (ice_1-8, 18-20, checked): black asphalt with white discs and rows of domes (ice:26, 108). Glossy ice, white pressure cracks, uneven banks, headlight reflections.
2. A garbage truck joined to a black box (ice_1-6, checked); its guard bars cross the view and Joss (ice_7-8). Camera ahead of the bars (ice:16, 17); outside only tail lights and silhouette.
3. The cab is lit like a studio (ice_9-23, checked). Halve the cabin light (ice:630), light from the dashboard, dark behind him.
Should: Joss's head cropped (ice_16-17); grey patch through his collar; three near-identical profiles, make one a reflection; blank white radio display; the second tyre tracks aren't visible.
Works: Joss at "Why did they say it twice?" (ice_17), best close-up.
## Hospital (thread says fixes are in 9fc258f, recheck running)
1. Nobody is seen in hos_1-24 (checked): five voices, no bodies. 2. Prints and snow read as pebbles on a plank between boulders. 3. The wheelchair at the doorway is black on black.
Should: drip bag is an opaque card; pale ellipsoid on the floor; hard overlapping window light; clock cropped; Sam reads out the board (close to narration), keep "Nobody will be left behind."; hos_22-24 the same.
Works: ceiling view, "And tell them what?", bare prints returning, the brown-out.
## Funeral (fixes in 9fc258f, recheck running)
1. No wreckage, hole or casualties after the collapse (fun_23-36, checked): everything fallen is outside the frame. 2. Grey-white wash (checked). 3. Irene's tray floats. 4. Hand-over: empty panel over the casualty.
Should: June and two mourners share a face; June shouts "Get up" while all sit; June black at the bell-rope line and no rope; Emil doesn't look like a priest; eight stills on one push, cut to June and Conrad on "nine years".
Works: opening composition, faces and whitening windows, stove shadows, the falling roof (fun_21), "Nine years. Don't you dare."
