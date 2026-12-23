# Combined build, code, wip/second-build 7fd0f52
One fresh reviewer; no crash and no lost save found in normal play. Rules C++ and JS identical in all six openings (300 runs each), 2,000 runs each without a dead end, save round trip passes. Paths in WhiteoutRoad/Source/WhiteoutRoad/.
## Must fix
1. Fast clicking picks a choice nobody has seen (read; SWRHud.cpp:692, 384, 623, 657; WRCine.cpp:58). After the last line the buttons are there at once, invisible for 0.25 s and faded in over 0.6 s, but they take clicks. Not clickable until about 0.6 s after the last line, also on screens without lines.
2. F8, jump to a road guest: can crash (tested, 39 of 32,640). DebugMeet removes the old guest (WRGameDebug.cpp:215), MetBehind still names them, Fmt uses FindChecked (WRGame.cpp:2084, 576). Clear MetBehind, Heard, Doubted, Guards.
3. F8, jump to a backroads stop on a map without backroads: night without choices (tested, 59 of 32,640; WRGameDebug.cpp:135). Fall back to any stop.
## Should fix
4. A forgotten rules slider makes every later run a test run that is not recorded (WRDirector.cpp:229, WRMenu.cpp:61). Say so on the start and ending pages.
5. Two inputs inside the 0.22 s fade can leave the wrong set behind the text (WRDirector.cpp:328, 1168). Update the pending values while fading.
6. A locked save file falls back to the .bak without a word, and two saves later the good file is gone (FWRProfile::Load). Retry, then copy aside.
7. look.storm: a value saved earlier in F8 is now three times as strong. Reset that one entry.
Not covered: anything running in Unreal, frame time, WRPoseAnim, WRBuildings, WRArt.
