# Diner: staging and the first own room
Two independent reviewers (art; code). (checked) = confirmed again by the review thread. Nothing here has been seen in Unreal.
Staging 6.5/10, room 7.5/10.
## Staging (events thread)
Must fix
1. The extra plate is at the wrong table (staging-1 bottom): four sit in one booth and Irene alone in the next, opposite the extra place, so it reads as a spare setting. Put it at the party's own table; end on one person seeing it and looking at another. At 16 s nobody looks.
2. The latecomer (staging-2 middle, checked): walks well, but sits with his back to camera, opposite Irene, a booth away from the player he talks to. Cut to a reverse: his face, the fork, the player opposite.
3. The latecomer walks through a seated person with a party of 2, 3, 6 or 7 (checked in code): WRMoments.cpp `Side = Seat.Y + 58`, inner seats give y 102, somebody sits at y 108. Give him an outer seat.
4. Clock (staging-2 bottom, checked): one small dial, both hands in one line, nobody looks up, mostly backs of heads. Readable ten past, shown on arrival and again, one face turning to it.
5. No picture of the kid from the mile marker, the most personal payoff: slow push past the party to the kid, red snowsuit over the seat, then the player's face.
6. The bill cannot be counted (staging-4 bottom). "6 dinners", large, with a hand or face.
7. diner-coat.jpg arrived after this review; not judged yet.
Should fix: Dale's coats read as a pile of boards, his full cup has no close-up; Mara's body blocks Dale at staging-3 1.4 s; the laugh is a clump of people, cut to one local's face as it stops; the lamps going out isn't in the text.
Keep: locals turning together, the dome light dying in an empty car, the latecomer's single take, Dale through the glass (staging-3 12.7 s, best picture).
## Room (camps and stops thread)
Must fix
1. Faces at the tables get almost no light: spots point down at z 156, 62 degree half angle; a seated face gets 3.7 lux instead of about 20, the side towards the table 0.8 instead of 8.6 (calculated). Add a shadowless omni per pendant, 5 to 7 cd, z 150, as in the Blender preview.
2. Menus at (624,31) and (794,31) stand through the plates of seats 3 and 7 at (624,35) and (794,35) (numbers checked); seat 2's fork runs through salt and pepper.
3. "The cup is full" (camera 642,-34,104): menu in the line of sight, camera outside the frosted glass. Raise to z 135 or move inside.
Should fix: a faulty import still replaces the plain room (WRScenes.cpp:168-185 only checks existence); re-import keeps old materials; `_blender/import/diner` is never deleted on the PC (Noble's rule: clean up); Content/Own missing from .gitignore; import command may need -EnablePlugins=PythonScriptPlugin; snow can fall in kitchen and passage (dry box ends x 1100, y 612); 17 lights, 8 with shadows: measure frame time; window rail covers the top of the clock from (704,-210,130).
Look: too cosy. Five even white globes: dim them, one dead near the restrooms, dark far end. Outside is a clear blue evening: driving snow, haze, half-filled tracks. Six near-identical coats are the most asset-like thing: vary them, leave one hook empty for the ending. Clear the frost where the car and Dale are seen through the glass. "OPEN" on the door is unreadable next to the neon.
Differences to the staging: green and white lamps in the room, red in the staging.
Holds: fallback, units and axes, door, walking routes, collision, clean-up, other scenes untouched.
