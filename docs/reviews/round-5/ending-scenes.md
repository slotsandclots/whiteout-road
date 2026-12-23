# Cutscenes for the seven endings, wip/ending-scenes 6be1b83
Two fresh reviewers: director and script editor (stills of the blocky preview), code and paths (own preview, 24 fps, minivan and snowplow, 0/1/3/5 companions). (checked) = confirmed by the review thread. Not compiled in Unreal.
Scores: the_names 8.5, mr_pell 8, the_lamplight 7.5, save_a_seat 7, all_home 6.5, everyone_but_you 6.5, everybody_answers 5.5, arrived 5.
## Must fix, code
1. Black screen after the first epilogue (WREndings.inl:821; checked): LeaveEnding sets CutFade = 1, but WRDirector.cpp:1176 only lowers it in FadeState 2. After arrived with the glove, save_a_seat and everybody_answers. Set FadeState = 2 as well.
2. data/scenes.json:329-330 (checked): the doorway of the boat and its lamp are "in": "ferry" but stand before the group (332), so they stay on shore when the boat leaves. A black square behind your head in the last picture of everyone_but_you; it hides the waver in save_a_seat. Move the group up, in both copies.
3. Glove(), about 254: the snowplow fills the first shot of save_a_seat and arrived for 12 to 22 s.
4. Pell(), 436-507: it snows inside the office. Dry box, also while the ending page shows.
5. everybody_answers: SnowTarget = 0 from the start (WRDirector.cpp:303; checked), so nobody sees the snow stop (cue at 765). Add && !Seq.IsValid().
## Must fix, pictures
6. save_a_seat: the waver, the car and the glove end about 68 percent across, under the text of the ending page. Mirror the shot; waver at 25 to 35 percent, larger.
7. arrived, 30.1 to 35.1 (checked): she is nowhere, then beside you on the boat. Looks supernatural and so hints falsely that she is not human. Running from the car, up the ramp before it lifts, out of breath beside you, then the boat moves. Both on the left at the end, her face to us.
8. everybody_answers, 17.8-21.3: "And my three. Say it, kids. Loud." No children in the picture and nobody answers; reads as sinister or funny. Three children who shout, or cut to "Luis Ortega".
9. all_home, 5.9-7.8: "You missed one" has no visible cause. The finger touches the air for each person and passes over you. 27.8-34.6: the nearest chairs look empty and the sitters are under the text; row to the left, shoulders against every chair back.
10. save_a_seat and arrived, 0-12.1 (checked): the same picture without people while voices talk; the car is in fact empty. About 5 s, people getting out, the marshal seen.
## Length
everybody_answers, 65 s (109 s with everybody): no. About 47 s: first shot 5.5, father 3.8, the four singles as two shots of two with names overlapping (7.5 s together), marshal's look 3, deck 7. Bell, Owen and Edna stay whole. With many people let some answer from the group. Set an upper limit.
the_names, 60 s: nearly. About 45 s: without Edith Ware, Amos Tull, Clara Tull and Harriet Lund, page shot 7, hill 5. Keep both spoken Wares, John Lund, the names of this run and "Same again next winter?".
## Should fix
everyone_but_you: Irene small at the back when she condemns you; the marshal hidden from 10.5 s; same two car framings as all_home, so film it from the back seat with nobody meeting your eyes in the mirror. mr_pell: you sit on the middle line, move to 30 percent; headlights float like eyes, put them on a road. the_lamplight: second car is under the text, its lights should sweep the window on the left. everybody_answers: "I drive the school bus" beside a truck; Mara and Dale half inside others; camera inside the box of the plow at the marshal's look (738); helper "boy" can come twice. Snowplow probably sinks into the new slope (all_home, everybody_answers). Storm wind returns on the ending page (WRSound.cpp:25). F8 jump: title card covers the first 3 s (WRDebug.cpp:247). docs/moments.md: the page always lists the text, not only after a skip.
## Small movements, against stiffness
all_home: your hand sinks after "Here", a neighbour straightens your collar. save_a_seat: the wave slows and stops. arrived: hands on knees, she slaps the glove on your arm. everyone_but_you: eyes drop one after another; one step forward on the pier, then none. mr_pell: thumb hesitates on the switch. the_lamplight: she squares the last fork; the second hand ticks without going on. the_names: each figure lowers its head at its name. everybody_answers: hats off, somebody counts heads on deck and stops, smiling.
## Holds
No pop, no line over another, held picture equals the last frame, skipping gives the same picture, nothing left over in a new game, missing sound or movement does not stop it, no hint at who is one over apart from number 7.
Keep: the line struck out and then the empty hill, footprints that vanish, the bolted chair, coats behind you in the hall, "It's in your hand", "Once more, please", "Whose car is this?".

# Recheck, 232e53b
One fresh reviewer (24 fps, both vehicles, 0/1/3/5 companions); the review thread checked A and C in the code. Nine of the ten are fixed, number 3 partly. Lines are WREndings.inl.
Left before the build:
A. everybody_answers with many helpers: people appear out of nothing at 30.1, 34.0 and 37.5 s in an uncut shot (811-812, From = On for each caller). Everybody who calls stands there from the first caller on, Lily too.
B. Snowplow in save_a_seat and arrived: the left file walks through the blade (blade reaches y +6, people at -28 to -48). Line 242: y = bTall ? -270 : -170, then look at the last picture again.
C. Ortega's "my three" (834): in the market he has two kids and a wife (events.json:742, s_market). One grown woman and two children, not three; and roadkid is the girl in the purple snowsuit whom the player may know.
D. Glove scenes: "That's the engine off. Somebody has to open a door." is said while you walk on the pier (7.3-11.5 s). Leave it out there.
Should: slower walk at 271 when the driver's lines are long; Owen, Ben and Ortega's children have the same face; "my partner, on his feet" is not there; hand through the car in the first frame with five.
Lengths are right now: everybody_answers 37 to 63 s, the_names 47 s. No hint at who is one over; the two glove versions are identical until the split.
