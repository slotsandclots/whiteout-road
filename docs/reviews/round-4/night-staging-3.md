# Recheck of the seventeen nights, fa039fb
Two new reviewers who had not seen the first versions. Pictures: stills only. Code: 887 endings stepped at 24 fps and 1,238 skips in an adapted preview (minivan and an approximate snowplow; outside the campfire mostly with the full car only). N = WRNights.inl, M = WRNightsMore.inl, 0/1 after a choice = outcome index. (checked) = confirmed by the review thread. Not compiled in Unreal.
Scores: buried 8 (was 3), chair 8, ellen 8, otherfire 8, above 7, cell 7, keys 7, midwife 7, ringing 7, awake 6, birthday 6, dog 6, tooth 6, trees 6, chimney 5, exhaust 5, who 5.
Readable without captions: 70 of 93 (before: about 57 of 93). Different reviewers, so compare the scores loosely.
Old faults: 10 of 13 fixed, 3 partly (2.1 parked vehicle in town, 2.2 the car now spins on the spot, 2.4 hips overlap 23 cm in n_cell/fight 1 at 1.67 s, M:364). Skipping holds everywhere except n_above/out 1, where the roofing strip ends 81 cm short (N:1029).
## Must fix, faults
1. One frame of people standing at a cut (N:82 and N:1456 checked in code). The act starts 0.001 to 0.01 s after its Place, and Place clears the pose. Seen: n_ellen/share 1 at 4.00 s, n_buried/pole at 7.00 s with heads through the roof. Simulated: n_chimney/hook 5.00 s (N:1092, 1108), n_cell/fight 1 5.21 s (M:376). About 21 places. Same T for both, Place added first, also in Put. This is the fault Noble saw in the first wreck film, so it comes first.
2. Driving away (N:488): the car turns 91 to 130 degrees a second at walking pace, so it spins on the spot. Longer straight, wider curve. Snowplow passes 6 to 24 cm from the camera and nobody inside is visible until about 3 s (N:533, M:394, 478): measure the camera from the front of the car.
3. People or camera inside vehicles. Snowplow at night_car: n_cell gun 1 (M:323, held), listen 1, fight 1; n_ringing/go from 1.8 s, camera from 5.8 s (M:436, 441); n_ellen share 1, ask 0, away 0. Town: the couple in n_ellen/share 1 walks through a parked vehicle. n_awake/honest 1 at night_car, every car: held camera in the bodywork (M:611). Use the search of n_trees/look (N:538-545) for all of them, parked vehicles and cameras included.
4. n_buried, snowplow with a companion: the middle passenger's back fills the picture (N:1364, 1398, 1481, 1488). Other camera points for three abreast.
5. n_keys, snowplow: glove, coats and pot float over the blade (N:1531, 1582). Use the "bonnet" point as in WRMoments.cpp:4259.
6. n_cell/fight 0.21 s: the player jumps from sitting to standing (M:332-333). n_dog/help, n_trees/look, n_ringing/go: the player slides while rising. Leave the player out of that Ring.
## Must fix, pictures
7. The last push cuts heads off in the held picture: cell 12.0 and 14.0, dog/help 13.0 (checked), tooth pacing 13.0, midwife blankets 12.0 (there the blanket itself is out of frame too, N:795), exhaust 11.0 and 13.0, chair 14.0 twice and the opening 14.5. Push less, or tilt so that heads stay in frame.
8. n_otherfire, dark on both hills (checked): the ridge has left the frame at 11.0, so the second fire dies unseen. Lock the framing of 5.0.
9. n_exhaust, does not wake (checked): still sits upright on both arms, reads as tired. Arms down, head hanging or on the glass, somebody's hand on them.
10. n_chimney, the stove cools: the firebox still glows in the held picture.
11. n_cell: the rifle is not readable behind the player at 1.9, and at 5.5 the player walks off with their back to us instead of backing out. Raided car: feet hover, the red can is still there.
12. n_trees, near miss: the branch seems to go through the neck. n_dog, lifts the leash: no leash in the raised hand.
## Should fix
n_exhaust/medic 2.1: the wide lens stretches the player's head; it could be taken for a clue, move them off the edge. n_who: both "Me" endings differ only by a turned head. n_dog 6.2: only the head, not the body. n_midwife: a tree covers half the truck at 19.2; the bundle needs a small face or hand. n_otherfire: a pot or cups between the strangers. Inserts hovering above their shadows (tooth, pliers, glove). n_birthday/excuse: player covers the lead's face. n_trees/low: neck in a rock. Large parties: somebody 14 to 30 cm from the lens in n_tooth/wait, n_birthday/sing 1, n_cell/listen 0, n_who/nobody 0, n_chimney.
Still alike: 10 frontal campfire wides held (7 openings, 3 endings), 6 close-ups of Walt beside the wheel. Acceptable for openings, vary two or three of them if cheap.
## What works
Buried from inside, the backward wave, the raised arm, the pipe above the snow, cups full and empty, the chair with the footprints, our camp from the ridge. Nothing copies a known film. Nothing depends on who is one over.
