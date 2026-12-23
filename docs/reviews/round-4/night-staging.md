# Ten nights as cutscenes, wip/more-nights ae4b0b3
Two fresh reviewers: a horror director (pictures first, sampled frames) and a code and animation reviewer (rebuilt the preview, every ending at 24 fps, 0/1/2/3/5 companions, all allowed camps, four cars). Lines are WRNights.inl; R1 = first row after the opening. (checked) = confirmed by the review thread. Not compiled in Unreal.
Scores: chair 8, trees 7, dog 7, chimney 6, keys 6, who 5, midwife 5, above 5, tooth 4, buried 3.
## Must fix, faults
1. n_trees/drive (:407-415): the car leaves empty and turns 52 to 80 degrees in one frame at 0.83 s; everybody is still borrowed from the intro. Until = 0 for player and party; curve from the car's own axis, as Birth::Off.
2. n_midwife (:619-680, checked in the frames): the truck disappears in view, 18 m away in "away". Off() lasts longer than the scene. End the drive before S.Length, or cut or fade.
3. n_midwife/away (:679, checked in code): husband blinks out at 10.6 s beside the open door. Hide on a cut or behind the truck.
4. n_tooth/pull (:354, 365): with 4 or more companions the camera is 36 cm from the fourth; a thigh hides tooth and blood.
5. n_buried/window skipped (:1239, checked: height only in S.Tick): the player stays 50 to 73 cm too low, held picture is a bare hill. End cue.
6. n_trees/look, car camp with snowplow (:463-505): pine and rifle stand inside the cab. Place by CarFront().
7. Local `Car` (410, 456, 592, 610; checked) and `C` (719, 771, 1020) hide members of FWRNight; probably an error in Unreal's build settings (C4458). Rename.
## Must fix, pictures
8. n_midwife: all five endings hold the same empty road (checked). Birth: lit truck in frame. Faint cry: stay on the husband listening. Refusal: where he fell. The bundle floats beside the helper (checked); both arms, and her hand receiving it. The truck faces us as it leaves (checked); show the tail with hazards, doors closed.
9. n_buried: 15 of 21 frames look from outside through the windscreen, where the snow should be, so nobody seems buried. Camera inside, low, roof pressing down, white glass behind the faces. Still: soles on glass, cracks, snow bursting in. Window: from inside, up at the pale square; from above it looks like a grave.
10. n_tooth: legs fill the frame at 5.5 and 5.9 s. Snow between the boots: tooth, or blood and dropped pliers. Hands at the jaw, from behind, mouth hidden.
11. n_above: no hole, no bag, no dust; roofer already stands there. Legs through the hole, then the bag; dust on the blankets; prints with clean snow at both ends.
12. n_who R3 and R6 hold almost the same picture for a shared laugh and "There's a list!". R3 on Mara's face, R6 from behind the player, all faces on them.
## Should fix
Skipped n_chimney: snowflakes hang in the air (:761), flare light stays on (:945). Chimney: player overlaps the stove (:919); coat beside the pipe, not out of it; no embers; R5 and R6 alike. n_dog: stands in plain sight in shot one (:520) and looks like a donkey; only a flank and the head under his hand; raised hand without a leash; sack hidden. n_midwife: husband starts inside the hood (:247). n_keys: three endings hold the same headless arm; keys beside the pot. n_trees: folded arms read as cold, hand on the shoulder; they hide beside a blazing fire. Heads cut off in held pictures: tooth R4 and wait, dog R2 and no, above R2 and knock (:846), chair R3.
Text against picture: blankets "the door swings shut", doors stay open. Pole "one by one", only the player does it.
## Answers
Readable without captions: about 34 of 54 endings (who 2/6, tooth 2/5, trees 4/5, dog 5/6, midwife 4/5, above 2/6, chimney 3/6, chair 5/5, buried 3/5, keys 4/5).
Alike: yes. 33 of 218 frames are the same frontal campfire view, 19 the frontal windscreen; 20 of 54 held pictures come from four templates (campfire 9, road 5, windscreen 3, key hand 3). One campfire wide per event, held only if something in it has changed.
Better unseen: the dog, the mouth, the mother's body. To be seen: tooth, hole and dust, the snow on the glass.
Weakest: n_buried. Known films: nothing too close; the chimney coat must stay clearly empty.
Images to remember: feet in the light under the door, the abandoned rifle, the shape lying behind him, the held-up coat, keys on the folded glove, the arm through the snow, the red-lit truck. None yet for tooth.
Holds: a staging for every outcome, right people acting, no picture depends on who is one over, clean-up after scenes, nobody else pops.
Unreal only: compile, real cars and glass, smoke, faces, contact with the ground. Snowplow in the car camp: a tree may stand over the cameras of n_buried and n_keys.
