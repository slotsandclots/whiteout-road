# People in the car, wip/lively-passengers 2d33ede (PR 71)
Two fresh reviewers: animator (film at 640x360, neighbouring frames, tracked heads), code (WRCabin.cpp run with stand-ins). (checked) = seen by the review thread too. Not compiled in Unreal.
Verdict: half alive. Turns and bumps work; between turns people hold like statues, and everybody has the same gesture at the same speed.
## Must fix, movement
1. 16.0-17.3 (checked): the hands of both neighbours lie in Irene's lap for 0.6 s, she does not react. Reads as groping, funniest moment. No hand over the line between two seats; after a jolt own thigh or seat in front, one person only.
2. 6.58-7.42 Irene turns her head 130 to 150 degrees in 20 frames, chest still. Head against chest at most 60-65, chest 20-25, eyes the rest; over 90 degrees 1.1 to 1.4 s with a short stop. She also has a fixed faint smile and stares long: players will take her for the one over, and it must not come from the system. Same limits and habits for everybody.
3. 16.6-18.4 the driver looks left and right for 1.7 s and never at the road. Glance at most 0.6 s and 35 degrees of head, then at least 1.5 s of road.
4. 10.7-12.5 (checked) both hands of the driver leave the wheel, no steering anywhere. One hand always on the rim, the other up to 8 cm for 0.5 s; corrections of 3 to 6 degrees every 0.8 to 2 s, shoulders follow.
5. Listeners freeze: 18.5-21.0 three people hold one look while Walt speaks; Toby 0.9-3.8. Every 1.2 to 3 s one small thing: nod 3-6 degrees, tilt 2-4, look away 0.3-0.6 s, shift, swallow; never two people within 0.3 s.
6. One gesture for all: Toby 4.8-5.75 and Mara 6.6-7.4 make the same mirrored offer with palms up. A big gesture in at most one of three lines; second hand 3-6 frames later and 30 percent smaller; 1-2 beats of 2-4 cm while it is up; down 1.5 times slower. Own habits: Walt one heavy hand, Toby small and close, Mara exact, Irene only fingers.
## Must fix, code
7. WRCabinStage.cpp:89: after the answer to a frightening event bTenseShot is false, so people rub hands and wipe glass while they flee. Keep the tension until the outcome is over.
8. WRCabinStage.cpp:74: the squeezed sixth person gets a window (Y = 21, limit 20), stares through the neighbour and wipes the air. Only the outermost person in a row.
## Should fix
Code: hand of the last speaker stays up 1.25 to 1.9 s into the next line (WRCabin.cpp:283). Clicking the last line away: voice goes on, mouth shut (SWRHud.cpp:683). Wheels rock with the body, about 5 cm at the tyres (WRCabinStage.cpp:57). Films that move CarRoot do not rock anybody (48, 53). Falling asleep in a gesture: hand drops in one frame, eyes stay open (WRCabin.cpp:229, 333). Skipping: speaker goes on miming (WRCine.cpp:626).
Movement: all turns take 18-24 frames, vary 9 to 30 with 2-4 degrees of overshoot on fast ones. All reactions 0.4-0.7 s, spread 0.2 to 1.1, sometimes only the eyes. Walt 0.6-3.8 three wide sweeps of the head in one line. Walt's hands sink between his thighs.
Camera inside: hats and hair cropped, hands come in from below (checked); up 8 percent or 10-15 percent wider. Before it is switched on: six in the minivan, fourth seat of the snowplow, snow inside, lens does not rock with the car.
## Holds
Eyes lead the head, jolts hit everybody differently, sleeves and shoulders clean, no pop, no loop. Nothing depends on who is one over, rules' random numbers untouched, same at 10 to 144 fps, no null or thread fault found.
