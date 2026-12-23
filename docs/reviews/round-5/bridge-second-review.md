# The last bridge, second picture review (Dec 22 2026)

By a fresh reviewer who had not seen the first version, from the rough preview before the last fixes. Findings are the reviewer's own words. "Far" = 1426. The lines "Done" are by the thread that built the scenes, and nobody has checked them. The current sheets are in `last-bridge/preview/` and show the state after the fixes.

## Scores
Opening / pin is back 7.5, thank 8, together 5.5, leap / jump 7, own 8, force 5 (force_0 7.5, force_1 3), stay_with 9, jam 6.5, offer 6.5 (offer_0 8, offer_1 5), order 7.5, stay 6.5. Overall 7.

"The bridge geography is clear and the ideas are strong. The weak spot is contact and arrival: hands that never touch, people who change place on a cut, landings that happen off screen."

## The nine that must change

**1. MUST – force_1, 3.2–4.6 s.** The blood-on-the-winch insert is a dark slab with an orange strip. The player stands about 37 cm in front of the lens, so for 1.4 s nothing can be read.
- Fix: move all three to their closing places at `Hit` (3.2) instead of `Hit+1.4`. That should clear the lens.
- Done: as proposed.

**2. MUST – together_2 adult and child, 12.4–13.5 s.** The rescue does not happen. Dale/Toby stands in the player's own lane (both y = -70). The player passes through him and lands behind his back, while his arms still reach over the empty deck. No hand touches.
- Fix: put the rescuer at (Far+15, -115), turned towards the lane. Bring the player down at (Far+20, -65).
- Lock hand to forearm from `Off+0.42`, and hold it at least 0.5 s before the strike or cut.
- Done differently: rescuer at (Far+8, -128), player lands at (Far+46, -34), they turn to each other as they land and hold for more than a second. The shot is now taken from the road. The hands are placed by pose, not locked.

**3. MUST – together_1, 12.45 → 12.7 s.** The townswoman is in full stride one step behind the player. One cut later she does not exist, although the deck where she ran is in frame. It reads as a deletion, not a fall.
- Fix: open the landing shot on the far road only, e.g. eye (1860, 300, 92), look (Far+190, -60, 60), FOV 44, with the player falling into frame.
- Show the empty deck edge only afterwards.
- Done: nearly as proposed (FOV 42). A corner of the deck is still in the frame on the left.

**4. MUST – stay_0, 25.0–26.9 s.** Both jumpers leave frame right and the camera holds on the deck side. The landing ("lands badly, does not let go") is off screen.
- Fix: at `min(Off)+0.05`, cut to the landing shot together_0 already uses: eye (1860, 300, 92), look (Far+60, -110, 90), FOV 58.
- Done: as proposed.

**5. MUST – offer_1, 11.3 → 11.7 s.** The player is at the wheel of a car that is still rolling, then 0.4 s later stands on the bank with no car in sight. Dale is at once outside the hut while the deck still lies flat, though nobody holds the handle.
- Fix: hold the side view until the car stops (`Out+2.2`).
- Show the player leaving the car or walking into frame.
- Keep Dale in the window until the deck visibly rises (about 13 s), then bring him out.
- Done: side view until `Out+2.0`, then the window until the handle has been let go, then the player walks into the frame while the other one comes out of the hut.

**6. MUST – leap_2, jump_2, jam_1, from about 12.2 s (order_1 similar with its own victim).** Dale is visibly aboard until 11.3 s, then his seat is simply empty. "No one wants to turn round" needs someone there; now it reads as a vanished passenger.
- Fix: keep him slumped against the rail-side window with his head below the sill, only a shoulder showing, no wound.
- Done: folded forward below the window, no wound. Of anybody under 18 there is only the empty seat. Not looked at closely in order_1.

**7. MUST – stay_2, 12.9 → 13.2 s.** Dale sits in the car, then stands motionless behind it.
- Fix: reuse stay_0's shot of him coming round the car (about 1 s), then let him stop and look back.
- Done: he walks round the back of the car in view and stops there.

**8. MUST – jam_0, 4.7–6.0 s.** There is no slap. The woman runs along the car; when her gesture starts (about 5.55) she is level with the rear wheel, and her hand meets nothing.
- Fix: start her at (X+60, Y-30) and slap at `Seated+0.35`, on the driver's window, before the car gains speed.
- SHOULD: this shot also reverses screen direction (car goes left; every other shot goes right).
- Done: slap at `Seated+0.4` on the driver's window, and the car starts a second later. The screen direction is unchanged.

**9. MUST – opening_wronged_woman, 11.7 s to the held picture.** Irene is completely hidden behind Dale. In opening_wronged_family the second child is lost behind Walt.
- Fix: Irene to about (-392, -214); `child1` to about (-306, -322).
- Done: as proposed.

## The five that should change

**10. SHOULD – together_2_adult, 14.2–14.7 s.** The edge is already away from Dale's body when he rises, so he floats up beside it, legs dangling.
- Fix: tie his chest to the deck tip from the strike, and cut away about 0.35 s after it instead of 0.62.
- Done: he rises with the edge, cut after 0.42 s.

**11. SHOULD – leap_2, jump_2, jam_1, 11.5–12.1 s.** The car drives straight out of frame, then an empty road holds for about half a second. The hit on the rail is never seen; the broken rail appears with the next cut.
- Fix: aim the landing camera at x ≈ 2150 instead of 1840. Keep the swerve and impact in frame.
- Partly done: the camera moved and looks at 2040. The hit on the rail is still at the edge of the frame or outside it.

**12. SHOULD – stay_0, 27.4 s to held.** They sit apart, each hugging their own knees, while the line is "I'm not letting go of your collar".
- Fix: about 50 cm between them, Dale's near hand on the player's collar.
- Partly done: they sit closer, about 65 cm. No hand on the collar.

**13. SHOULD – together_4, 12 s to held.** We see the car's back and people facing away from the bridge. "Nobody is standing in them" has no empty place to look at.
- Fix: shoot from ahead of the car looking back: faces turned to the rear window, red light on empty road, raised deck beyond.
- Done differently: still from behind, further back, with more empty road in the red light.

**14. SHOULD – leap_4, 11.5–13.8 s (jam_3 looks the same on its sheet).** The front wheels never visibly touch the far road; they stay behind the deck side.
- Fix: insert 0.6 s low at the joint, one wheel on the road, before the lift.
- Done: a low shot at the joint, about one second.

## Do not touch
- stay_with_0's ending (flare light, two people sitting apart), own_0's row of faces turning away, the calm face in the window (order), and the glove picture itself.
- The deck coming down towards us with the lit hut behind it, the windscreen filling with sky, and offer_0's final hand-over-hand hold.
