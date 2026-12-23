# Seven more nights as cutscenes, wip/night-acting 61ce8ab
Two fresh reviewers: a horror director (still frames from the sheets) and a code and animation reviewer (rebuilt the preview; every ending at 24 fps with 0/1/3/5 companions, allowed camps, minivan and snowplow). More = WRNightsMore.inl, Nights = WRNights.inl. (checked) = confirmed by the review thread. Not compiled in Unreal.
Scores: ringing 8, ellen 7, otherfire 7, cell 6, awake 5, exhaust 5, birthday 4.
## Must fix, faults
1. Cabin and town_street: Woods() points at the building, its wall is about 5 m from the fire. n_ringing/go (More:388-428): phone, caller and cameras are inside, the first held picture is a wall. n_cell gun/cellLeft (More:303-307): the man cannot be seen. n_cell and n_ellen: people leave through the wall (More:251, 298, 349, 442, 483). Give these camps their own Base and check that 3 to 18 m is clear.
2. n_ringing/drive (0.8 s) and n_ellen/drive (0.6 s), More:366, 450: car turns 52 to 166 degrees in one frame, depending on the camp. Leave (Nights:448) must start along the car's own axis. n_trees uses it too. Board did fix the empty car.
3. n_awake/quiet, "short laugh" (More:558): the sleeper stands upright from 4.6 to 5.8 s, then lies down. lie_wake needs bHold = true.
4. n_cell/gun (More:291), any companion: the player stands 20 cm from the seated lead, legs through them, held picture included. fight (More:313): 31 cm.
5. n_cell/fight, cellLeft (Hurt(), More:24, checked in code): takes the first person who is hurt, so an older wound is shown instead of the new one. Compare before and after, or pass the victim's id.
6. n_otherfire/out, "stand, look" (More:806): figures swap from sitting to standing in one frame at 5.6 s and back at 9.0 s, in view, heads cut off (cropping checked). Swap on a cut or in the dark, wider lens.
## Must fix, pictures
7. n_otherfire/signal (More:784, checked): opposite outcomes hold the same picture. Reply: ours dark, theirs lit. Together: both lit.
8. n_otherfire, arm raised, 9.6/12.5 s (checked): the arm is cut by the left edge, and it is the whole point. Figure inward, air above the hand.
9. n_otherfire, dark on both hills: the ridge fire is never in frame before it is gone (checked). One locked wide: ours dies, a beat, theirs dies.
10. n_exhaust, does not wake: Dale sits upright, reads as talking. Head against the pillar, one hand open, others recoiled; hold on the hand. The driver who collapses at 11.0 s must not look dead: up on one elbow.
11. n_ellen/ask him, 6.2 s: the back of his head from a new side looks like a staging error. Keep the side of 2.0 s, head turning slightly, face still hidden.
12. n_cell, knife: no blade or wound seen. The blade for a moment, then a dark sleeve and drops in the snow.
## Should fix
Code: `C` hides a member at More:196, 328, 717, 798 and Nights:451, 497, 634, 652, 761, 813, 1062. n_cell/fire with 3+: man 30 cm from a sleeper (More:261), woodpile over their legs (More:270). n_exhaust death with one squeezed in: clamp at More:738 puts the body in a living person's seat. n_exhaust/crack: window box hides the player's face (More:727). Lost on skip: 14 snowflakes (More:731), 16 sparks (More:620), signal lamps stay lit (More:774). Gas-can marks lie under the bumper (More:278). n_ellen/drive: husband's back fills the left edge; open door at fixed x = 10 is wrong for the snowplow (More:452). n_awake/honest: heads touch (More:576).
Pictures: n_cell opening, his bag must be seen; the two rifle endings are alike, hold empty snow and tracks in the first; cans gone, open car door and one tipped can. Birthday, hold the match while it burns. Ringing, camp much smaller behind the phone. From the ridge, stay at the 6.6 s distance. Exhaust, frame the gap with snow coming in.
## Answers
Readable without captions: 23 of 39 (cell 6/8, ringing 3/4, ellen 4/5, awake 3/5, birthday 1/4, exhaust 3/6, otherfire 3/7).
Weakest: birthday. Give it actions: the match; everyone frozen in mid-song, one head turned to the trees; for the refusal, the birthday person alone while the others lie down.
Alike: 23 of 46 held pictures from four templates; the frontal campfire wide alone 14.
Ellen's husband: reads as something wrong with him, not as a mistake, apart from 6.2 s. In the cups row part of his profile shows at 1.9 s; crop it. He does not explain the rule, shock stays possible. Never show a blank face.
Known films: four silhouettes standing in a row recall Us, stagger heights and gaps. The doubled camp is near Coherence, another reason to stay far away.
Images to remember: the woodpile among the sleepers, the caller between the trunks, the backward wave, the full cup, two backs at the low fire, the match in the cracker, red glow on the drift, our own camp seen from the ridge with people in it.
Holds: every outcome staged, the real victim dies in n_exhaust, no death without companions, no vehicle vanishes at the end, nothing depends on who is one over.
Unreal only: compile, bodies in seats, hands on cups and phone, breath and smoke, whether the ridge reads through the haze, sound.
