# First playable rooms after the intros (wip/realistic-scenes 87601b1; one reviewer, layout, numbers and code)
Before the first Unreal pictures:
1. Joss stands up through the cab on every lake screen: RealMove (WRWreck.cpp:802) does not load moves_iceroad.json, the only file with sit_door. Add it; have the checker confirm every move named in scenes.json loads.
2. First buttons contradict the picture (WRGame.cpp:762-766): Hospital "Pull out the drip" in the corridor among the others; Avalanche "Dig yourself out" from standing height; Funeral "Stand up". After an acted intro go straight to the survivors, or a button that fits.
3. Title, survivors and dilemma all use camera 2 (WRDirector.cpp:269). Hospital: Mara off screen (x -630). Funeral: June off screen (x 2286), the wounded man's head behind the text (y 983). Avalanche: Dale behind Priya. Alternate two shots.
4. Ice Road choices show no result: "let the truck go" still shows both in the cab (WRStaging.cpp:23, WRGame.cpp:822). Leave the lake at the outcome; an empty hole for "joss".
5. Funeral's coffin choice has no coffin, church, tower or hearse: it cuts to town_street. A small church-steps scene, or stay in the church for now.
6. Avalanche: the knock and horn stop when the intro ends, just as the player decides about Gus and Walt. The lake loses its water. All rooms jump to full wind3, even indoors.
7. Priya's face flips at the join: `mirror` dropped (make_rooms.py:148, HoldStaged).
8. An engine idles indoors after the choice in Avalanche and Hospital (WRCine.cpp:263): use ShowsCar().
Can wait for pictures: 9. Lake text describes people on the shore, no camera shows it; Hospital's switch choice plays over the tea group. 10. Everyone holds one frame through long reading; short loops, a focus person per paragraph; Emil's close-up shows the back of his head; Joss's head is 40 px high.
No finding: skipping, leaving the rooms, compile by reading, wreck and Checkpoint, originality.
