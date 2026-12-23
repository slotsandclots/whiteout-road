# Wreck film 3
## Part 1, bus drive and crash (wreck_drive_3.mp4, 0-30 s): NOT YET
One fresh reviewer for movement; the review thread looked at the frames too. (checked) = seen by both.
Bus moving: solved, 0 to 24 s. The pass-by at 2.8-4.9 is the best proof (checked). "Very rough" would still be said about 25 to 28.7 s.
Would be rejected:
1. 25.5-26.4 a tree goes through the bus: trunk in front of the side, then the roof swallows it (checked). Nothing standing within 4 m of the whole swept path, branches included.
2. 24.4-25.2 the bus tips before it hits anything (checked: already leaning at 24.8, clods from 25.4; sound 25.25). Level and sliding until the wheels strike; bank under the wheels' path and beyond the front wheel; roll, spray, shake, sound on one frame. In the code (7fd0f52, WRWreck.cpp:1501, 1214) the last bank piece ends well before the front wheel, and the rear wheel crosses the strip without a reaction.
3. 25.6-26.6 the bank shows as a white wedge through the lower side. Flatten or swap it at contact, denser snow over it.
4. 27.2 and 28.0-28.7 it lands twice: slam outside, half a second still, people fall inside, second hit at 28.4. Cut inside on the contact frame, people already falling, one main impact.
Should fix: hangs at about 40 degrees 26.0-26.7, take out about 0.4 s. Shake at 27.2-27.5 moves the picture by up to a quarter of its height; one kick, 8 to 10 frames of decay, a third of the size. First two frames inside show an empty aisle. 22.8-24 the bus hardly grows; start 0.8 s later, posts at the side. Snow chunks are flat white discs (checked). Round ball of mist behind the bus 2.8-3.7. Motion blur is off (DefaultEngine.ini:12); on for film, with a look at the pass-by and the shake.
Works: pass-by, depth in the windscreen, posts and trees at different speeds, Walt pulling the wheel, light and mood. No one pops at any cut.
## Part 2, from 41 s, read in the code before filming (7fd0f52, WRWreck.cpp)
1. Vivian climbs out twice (145, 1676): outside with the case at film 50.25-53.0, at the opening again from 54.75. Never let her story time fall below 72.
2. "There were eleven of us" has no recording (1329): text with a closed mouth. 2.0 s at most.
3. Dale's fist still in the air 42.1-44.0 (1660), same movement as before. Hand on the real frame, or start at 44.0.
4. The radio is never seen (1662, 1693): cb_radio and cb_handset have no slot in art.json, so both pictures drop out. Any box with a red lamp would do.
5. Mara's shoulder at the left edge of Toby's shot 64.15-64.3 (1683): start at story 79.4.
6. The clods and debris have no art slot and are skipped.
PopCheck cannot see faults across cuts such as number 1. Lines from 42 s do not overlap. Skipping resets everything.
