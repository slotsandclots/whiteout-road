# Final check of the nights, 7e2b69a, plus the camera change in 5da0d53
One fresh reviewer (code and sampled runs at 24 and 60 fps) on 7e2b69a. The review thread read the diff of 5da0d53 and looked at driving-away.png: only cameras changed, so A and B below still apply. N = WRNights.inl, M = WRNightsMore.inl. Not compiled in Unreal.
Must-fix items of night-staging-3.md: fixed 1, 4, 6, 7, 8, 10, 11, 12. Partly 2 (drives), 3 (new collision A), 5 (new collision B), 9 (the collapse reads, the hand on them is not visible).
The three preview claims (plow position, stove glow, leash) were checked against the game's code and are true.
## Must fix before the build
A. n_ellen/drive at night_car, minivan and pickup: our car drives through the waving couple, 2.1 to 4.1 s. The new lane (N:510, 518 in 7e2b69a) crosses Hers/His (M:460). Put both at least 2 m beside the lane, also at the second Place (M:480), and aim that shot again; or let Clear() test the lane.
B. n_keys with the snowplow (ask, search, wire): companions stand in the blade, partly in the held picture. Edge (N:1565 in 7e2b69a) turns "sideways" into the length of the truck. With bTall keep sideways at 40 or less and forward at 45 or more (N:1580, 1588, 1600, 1623, 1658).
## nc.py misses these
It finds our car by exact equality, but prints positions with 2 decimals and the car with 1, so a moving car and the plow at three camps are checked with the wrong box. Use a tolerance of 0.2 cm. It also skips people against vehicles in every drive and in buried, keys and exhaust. It reports the first turn over the limit, not the peak.
## Should fix
Turning is still 41 to 53 degrees a second for the minivan at night_car and the plow at the campfire. In driving-away.png most of the drives leave in reverse until they are out of sight; it reads as careful at first and odd after about 3 s, so turn round or cut earlier. Parked car, 3.6 s: the car nearly fills the left of the new rear view, start that shot a little later. n_exhaust/crack (M:803): the hand is inside the chest. n_dog/fire, cabin with plow: he brushes the blade at 6.3 s (N:677). Town with plow: camera inside the box of the blade in the n_otherfire opening. Local `Gone` (M:764) has the name of the new method, rename it.
## Holds
No wrong pose at any cut, 24 and 60 fps. Skipping at 2, 50 and 93 % ends the same. 615 other intros and endings are unchanged, apart from 22 guest endings that lose a one-frame stand.
