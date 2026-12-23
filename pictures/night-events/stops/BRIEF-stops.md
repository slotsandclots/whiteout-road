# Acting out stops for "Whiteout Road" (UE 5.9 C++, survival horror in the spirit of "Until Dawn")

You own ONE file group G (a letter). Work only in your own copies:
- code: `/home/claude/wG` (git worktree, branch `wip/stops-G`), preview tool: `/tmp/moG` (already points at wG). Never touch `/home/claude/whiteout-road`, `/tmp/mo` or another letter's folders.
- your scenes: `/home/claude/wG/WhiteoutRoad/Source/WhiteoutRoad/WRStopsG.inl` (stub is there: fill `Has`, `Intro`, `Outcome`; add one method pair per stop). Don't edit `WRStops.inl`, `WRMoments.cpp`, `WRDirector.h`, `WRNights*.inl`.
- new body moves (only if no existing one fits): in `tools/anim/make_moment_moves.py`, under the line "moves of the stops in WRStopsG.inl"; run `python3 tools/anim/make_moment_moves.py`, copy `data/moves_moments.json` to `WhiteoutRoad/Content/Data/`, check with `python3 tools/anim/check_game_moves.py data/moves_moments.json | grep yourmove`. Prefix new names with the stop's name.
- new people: one line each in `data/crew_people.json` next to `"digger"` (copy to `WhiteoutRoad/Content/Data/` too). Children/teens: never hurt, never shown as a threat beyond what the text says.

READ FIRST: `docs/moments.md` ("One place, one opening shot...", "The stops"), all of `WRStops.inl` (the model: FWRStop and four finished stops), top ~230 lines of `WRNights.inl` (FWRNight: Still, Keep, Show, Later, Dark, Prints, Sound, Put, Mate, Lead...), `docs/camera.md` briefly. Your stops: `python3 /tmp/moG/stops.py` for the list (last column = what each outcome must SHOW) and `data/events_more.json` for the full text (id, outcomes with `see` and lines). Outcomes of one choice are told apart in `Outcome()` by words of their `see` (`Text.Contains(TEXT("..."))`).

## What to make
For each stop an opening (2-3 shots, 10-12 s, last one via `Keep`) and for EVERY outcome its own short scene (usually 2 shots, 9-13 s; last via `Keep`, that picture stays behind the text). Build the place out of boxes/spheres/cylinders (`D.Box`, `D.AddShape`, `D.AddPointLight`), grouped with `Part()` and named so outcomes find it again. Dread by restraint: still cameras, empty space, one wrong detail. No gore, no copying of known films/games.

## Rules
- Coordinates: `Here(Near, Right, High)` in cm; the party walks up facing +X (yaw 0), somebody who faces the party has yaw 180. The parked car (up to a snowplow) covers Near >= 210 with Right -375..5: no feet, cameras or props there. Roadside has no trees near; road runs along world y=-300 from the stage origin. If your stop has another stage than `roadside` (s_table: cabin; check), look at that stage in `data/scenes.json` and place things to fit; override or ignore `Site` in your own code.
- Moves: local +y forward, +x to THEIR LEFT. Hand positions at the hold (L / R): set_can R(-26,24,43) down then up; pick_up both (±12,37,33) low then up at 96; palm_high R(-16,46,151); hand_on R(-14,50,124); hall_give R(-4,40,106); lay_place R(-13,50,87) loop; take_out R(-8,58,92) then back past the side, loop; write_on R(-7,38,111) loop; coats both (±13,34,104) carrying; open_hands (±40,24,107); tie_bag both ~(±6,39,98) loop (good for holding bowls, letters, small things); pot_pour R(-13,54,111); kneel_work both (±8,42,56) loop; kneel_by L(9,44,30); wipe_snow R low loop; hold_shoulder R(14,17,141); dig/lean_shovel/point_out with FMoProp::Shovel; pull_down reach 115-166; eat_box, stool_eat, bench/sit moves exist; idles: kid_cold (arms folded), cold_feet, warm_hands, hold_arm, look_down, look_in, look_up. `Reach(who, T, target, yaw, act, ahead, right, rate)` puts the hand on a target (`Right` = -x). A walk (`MoGo`) cancels an act: loads in both hands only standing still.
- An act starts at the same time as its Place (Put/Reach do that), or people stand wrong for one frame at a cut.
- Props in hands: `D.HoldProp(P, FMoProp::Crate|Jar|Bag|Can|Shovel|..., From, DropT, DropAt)` or a group attached to `P->Fig` with `Small(group, T, bThere)`. Anything `Later()`/`Small()` at 0.
- Leaving: `DriveOn(T)`.
- `BorrowPlayer`/Put return null if absent. Must work with nobody left but the player (Party empty: Lead() == "player", Mate() == "player"), 1, 3 and 5 companions. Never put the same person in two places.
- No local variable may use a member name of FWRNight/FWRStop (D,S,M,O,C,Fire,Base,Party,Car,Front,Back,Seat,Stage,Site,You,Still,Keep,Show,...): the game compiles with shadow warnings as errors.
- A non-looping sound goes with `Sound(T, name, vol)`; use only names already used in WRMoments/WRNights/WRStops.
- Movement of an object: `MoSlide(S, comp, T0, T1, PosA, PosB, RotA, RotB)` in world space; `S.Tick` moves need an end cue at `S.Length - 0.001f` (see the ambulance lamps).

## What the reviewer faulted in the first four stops. Do not repeat it
1. A reach that loops while the thing never moves. Every contact must CHANGE something: the jar gone after the hand was there (one `Small`/`Show` per reach), the drawer open, the flag down.
2. The outcome already there at 0 s. Show the before, then the change.
3. The proof (paper, jars, hand in snow) at floor height while the camera aims at chests. Aim at the proof; lift it onto something.
4. The doer standing between camera and what they handle. Film from the far side, faces towards us.
5. Somebody's back as the largest thing in the held picture.
6. The same angle for several answers of one stop, or the opening's angle again.
7. Hand props placed by number without looking: inside a lid, behind a pillar.
8. Two shots of the same people doing the same; heads cut by roofs or the upper edge.
9. Everybody in one pose. Use `Onlookers` with places beside the line of sight, or own poses.

## How to look
In /tmp/moG: `sh mo_build.sh 2>&1 | grep error` (20 s; the rt.cpp message is harmless only outside the folder), then
`bash st.sh 3 300 n4 s_x:- s_x:choice:0 s_x:choice:1` -> `/tmp/moG/o/st.png` (columns, width, times: n4 = 4 frames per shot, or 1.0,2.5,...; env PARTY=walt or PARTY=, for nobody, CAR=snowplow, O=name for the output file). Read the picture. Capsule people with name tags; a "player" tag without a body is a quirk. The stage background is drawn too.
Then `bash run.sh s_x s_y ...` steps every frame at 24 fps with 4 party sizes and 2 cars and lists faults (pops, jumps, people/cameras in the car, heads cut in the held picture). Get it to 0 or explain what is left. It does NOT know your own furniture: check that people do not stand in it.
Only 4 CPU cores are shared by five people: do few, well-chosen renders.
Shadow check at the end: `cd /tmp/moG; g++ -std=c++20 -include clocale -Iinc -I. -I/home/claude/wG/WhiteoutRoad/Source/WhiteoutRoad -Wshadow -fsyntax-only unity.cpp 2>&1 | grep warning | grep StopsG`

Iterate: at least three rounds of looking at every scene as a picky reviewer would. Then commit in /home/claude/wG on `wip/stops-G` (message in plain words, ending with the two lines
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01VJvHUSyg8DRh6w3J7qwzFW ). Do NOT push, merge, open PRs, or use hearthbot/memory/messaging tools. Code comments: plain, short, in the tone of WRStops.inl.
Final report: under 200 words: per stop what each held picture shows, what is left over, anything in shared files.
