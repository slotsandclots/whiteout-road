# Acted moments, stops and camps: review from code, round 1 (commit b947de5)
One reviewer. No pictures exist, so all of it is read from code.

## Must fix
1. **Raid: three raiders switch on inside the 8.6-12.6 s shot** (at 10.2, 10.9, 11.6 s; WRCine.cpp:652). In "slip" the whole party vanishes at 0.8 s, after the fade-in (:797). (Both lines checked.)
2. **Everyone turns to the camera** when nobody speaks, also during acted moments (TickFigures, WRDirector.cpp:1123), so they turn their backs on raiders and wolves. Give each moment something to look at; elsewhere look at each other.
3. Raid victim lies dead from 0 s; the shots come at 1.5 and 4.2 s (WRCine.cpp:358).
4. The car drives empty in ice, ram and slip (:797, :888, :913). Seat the party.
5. Ram drives through the parked lorry (:914, WRDirector.cpp:612).
6. Outcomes contradict the text: raiders' cars never leave; after "slip" the party is back at the fire; the woman still stands there when "in the morning they are gone" (:777, WRDirector.cpp:317).
7. Wolves shot: the player's head fills the frame at about 4.3 s (:745).
8. No staging for tense events: n_window (no men, and the parked car is shown driving) and r_walker first; then n_walker, r_roadcrew, r_grey_coats, r_stew, n_red_bag. They also miss the tense music list (:196).

## Should fix
9. Outcome shots are from 5-10 m up; use eye level. One low, warm, shadow-casting side light per set: roadside, town and cabin have none.
10. Everyone who walks slides as a rigid shape. Fleeing raiders pass through their cars; paid raider 4 stops 20 cm from the fire's centre.
11. Openings cut from realistic people to cone figures when play starts. Carry one look through a whole opening.
12. Walk sites: followers glide and vanish within 1.1 m of the player. Coast: 22 rigid figures.
