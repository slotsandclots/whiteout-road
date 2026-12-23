# Realistic camp, roadside, Checkpoint stage, drive (wip/realistic-scenes f059f77; layouts, numbers and code)
Must fix
1. The map panel (x 1316-1896, y 86-426, shown from day 1, SWRHud.cpp:451) covers faces in every camp shot; shot 2, used for 28 outcomes, loses spots 0, 1, 3 and 5. Show the map only for route choices, or keep faces left of x 1300.
2. Parked car still drives: IsParked (WRScenes.cpp:635) is true only at night. Morning, rations, "Back at the car" and x_empty_tank scroll at 13 m/s; the engine loop also plays while parked.
3. Ice Road opening: lake text on a pine road, no car yet, so only flat fill that hits backs. Own stage or at least a warm side key.
4. "Sleep in the car, engine off" still shows everyone round a blazing fire. A dark version, fire out. This is a choice the player must see.
5. Checkpoint shots 0 and 3: the choice panel covers Holt while you decide whether to free him.
6. Everyone snaps to yaw 0 and swivels on the opening's first three screens (WRDirector.cpp:930, :292). Keep yaw if the spot is unchanged.
7. People rotate on planted feet (WRCine.cpp:357). Head and chest first, a step-turn above 45 degrees; the Checkpoint's step_round exists.
8. Ice Road rig: the third passenger stands on the road beside the moving truck (WRDirector.cpp:794, :971-973).
9. Holt appears from nowhere as a tipped-over standing idle (WRScenes.cpp:692), can't get a close-up, and vanishes if not freed.
Should fix
10. Spots go by crew order, not who is present: camp spot 5 and roadside spot 3 fall out of frame. 11. Roadside headlights give chests 8 lux and faces 0.01 at spot 2; add a warm side key or move spots 2 and 4 forward 150 cm. 12. Camp is an even circle (209-225 cm) of upright people: vary 150-380 cm, a pair, one apart facing the dark, a crouch; hurt people look healthy. 13. Camp shots 0 and 3 are 24 degrees apart and read as a jump; shot 1 crops the sitter. 14. Checkpoint shot 2: Toby stands exactly in front of Mara; the player is out of frame. 15. 72 passing pines cast moving shadows (WRScenes.cpp:311). 16. Soldiers, trucks and raiders pop off the picture on the click, before the fade (WRDirector.cpp:324). 17. The dead and the campfire sitter are stiff.
