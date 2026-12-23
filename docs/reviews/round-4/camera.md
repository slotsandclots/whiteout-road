# Camera work, PR 24 (wip/camera-guide 7f4b4f2)
One independent reviewer, code and maths by reading; nothing compiled or run in Unreal. No certain compile error found. 1 to 3 confirmed in the code by the review thread.
Must fix
1. IsTenseChoice (WRCine.cpp:267) looks at the last SEEN event, so after n_wolves the morning and the map are still "tense", and after a road event the camp menu gets the far watching camera and the zoom. Test PendingEvent == E (set at the event, cleared after its choice).
2. ShotTime starts with the screen and runs on under the close-ups (WRDirector.cpp:1168). After 25 s of talk the wide shot appears mid-zoom, after 50 s the zoom is over. Set ShotTime = 0 in EndLines(), and in StartLine when FocusId goes from somebody to nobody.
3. FocusSide is locked from the body on the first frame, then TickFigures turns the speaker 34 degrees to one side by list index. About half of standing speakers end up with the empty room in front of the face. Take the side from that aim (odd Index faces frame left: -1, even: +1), or let FocusSide choose the sign. Keep the body test for people sitting and fixed ones.
Should fix
4. bTense flips on the click while the old shot is still up for the 0.22 s fade: a visible jump. Keep a separate flag set together with CurShot.
5. Watched cameras hide people behind each other: town spot 2 behind 0 (7 cm apart sideways), 4 behind 3 (3 cm); roadside 0 and 2 behind 1; cabin 0 and 2 behind 1, 3 behind 6; campfire 3 behind 1. Walt and Dale overlap in the preview. Suggested cameras: roadside [685,-1328], cabin [772,-1513], campfire [771,-1530], each with its own clear line; in town move the spots.
6. Roadside: a pine may stand 1.7 m from the lens, depending on the compiler. Clear a circle of 450 round the camera.
7. Seated close-ups return early (WRCine.cpp:181-211) and ignore the tense rules; n_theft and n_frequency play in the car.
Nice to have: scale the offset with the lens (cam.empty 2 with cam.close 0.6 loses the face); checkpoint zoom 32 to 27 in 2.4 s is a push, use 30 (WRMoments.cpp:850); close-ups still bob 2 cm; clamp mmTo 0 (WRIntro.cpp:946).
Stillness: most likely dead are the hospital footprints (about 4 s, nothing else moves) and the 11 s tail of the walker's gun outcome (trim to 8). The rest has people, cars or snow moving. Motion sickness risk low.
Fine: watched cameras above ground, no rock, wall or trunk across a person, zoom holds after a minute, data copies identical, the 14 changed intro shots keep their framing.
