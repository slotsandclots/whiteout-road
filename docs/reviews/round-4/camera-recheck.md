# Camera recheck, fcfa6a3 (code and numbers only)
Fixed: 1, 2 (but A), 4, 6 and all nice-to-haves except cam.zoom. Partly: 3, 5, 7. No state left on. No view blocked, no camera inside anything.
Should fix
A. n_window: GetFocusView refuses close-ups while Hold.bMen (WRCine.cpp:155), but StartLine still sets FocusId; the wide zooms under the talk and snaps back (about 42.7 to 44) when lines end. Leave FocusId empty while Hold.bMen.
B. FacingSide (WRCine.cpp:269-283) ignores IsActing: acting people never make the 34 degree turn but get the odd/even side (n_wolves, borrowed people). Add && !IsActing(F.Key) at :278.
C. Town [1502,267] crosses the line: 6 of 10 pairs swap sides against the main wide (2 before). About [1450,-660] gives 2, smallest gap 31 cm, clear lines.
D. Kneeler at the campfire: head turns up to 58 degrees, side can be wrong. People in the car still lack the empty side behind the head.
Only a picture decides: faces at 13 to 17 m in snow, the town car in the right quarter, fire glare.
