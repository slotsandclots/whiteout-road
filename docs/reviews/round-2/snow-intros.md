# Avalanche and Ice Road intros (wip/snow-intros 68bda78, blocky preview and code)
## Avalanche, 56 s
Must fix
1. 16.5-33 s: the player is outside behind Priya when the slide takes them, then wakes under a table indoors; Priya walks past on clean legs at 38 s. Shoot the slope from inside the hall through the window, table edge in front; Priya on the porch near cover.
2. 25-26.6 s: the slide never hits a lodge. Window bursts, lantern dies, a beam drops, then white. Or 0.8 s of shuttle lights and porch being swallowed.
3. Same shot: the slide is about 75 solid balls and a hard-edged white dome. Soft powder in front, chunks only as dark glimpses.
Should fix
4. The "pencil line" is a thick bar and five ticks show on the ridge at 17.0 s before it grows (line0-line6). 5. Ring 47-56 s: Priya and Dale both face away for 9 s; by_man loops hug_cold through knock and horn, then is missing from the first screens. 6. "Snow packed to your ribs" but the view is clean: snow over the bottom third, the player's sleeve. 7. Cut at 47.1 s reads as a jump cut (nice to have).

## Ice Road, 73 s
Must fix
1. The truck and the camera in it fly backwards. Checked in the data: "drive" lasts 13.5 s but has a key at drive+16, which sorts into the next shot (line 22; WRIntro.cpp:713). At 15.5-16.2 s the cab goes 32300 -> 13600 -> 32848. flags+16 does the same at 53.2 s. Delete both keys; warn when keys sort out of file order.
2. Joss stands up through the cab at 31.2 s: a new movement restarts its weight at 0, and the standing idle shows through (WRIntro.cpp:219, :263; WRPoseAnim.cpp:299-316). Blend from the previous movement.
3. Crack: yes, faster. It runs at one constant speed and is cut before it ends. 0.45-0.6 s in all: 5 m in 0.15 s, stop 0.25 s, then under the lens in 0.15 s, and hold about 1 s.
4. 57-64.6 s: the trailer seems to sink into solid ice. Camera to 200-250 cm, tilting plates, a surge of water, lamplight on black water.
5. Ring 64.6-73.2 s: the danger leaves the picture (truck is two dots), then the first button is "Kill the engine" in the cab. Shore about 5 s, then 2-3 s in the tilted cab: water at the boots, Joss's hand on the door handle, looking at you.
Should fix
6. Toby "runs" at 175 cm/s then idles 4 s; Dale is 115 m from the truck, the text says thirty yards. 7. Tove's tow truck at the landing is missing. 8. "Then none" is never shown: two flags still ahead at 44.6 s; Joss asks facing away. 9. The truck stops 0.6 s before the crack; unopened crack pieces show as a speck from 49.5 s. 10. Snow drifts as if parked in the moving cab (WRDirector.cpp:1079, :1092). 11. Trim 6-8 s: the first threat comes at 55 s.

## Shared intro player (all openings)
A. One-frame wrong pose is still possible (checked in the code): hidden people are skipped before their pose is set (WRIntro.cpp:964), so the first drawn frame can be a standing idle. Same fault as the wreck. Set the pose for hidden people at max(T, From), and make each body tick after the director. B. WRDirector.h:60 uses ULightComponent without a forward declaration. C. Log unknown `in`, `shape`, sound and shot names. D. `art` props with keys lose their pivot correction (WRArt.cpp:78, WRIntro.cpp:939). E. One-shot sounds go on after a skip.
