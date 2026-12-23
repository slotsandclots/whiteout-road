# Wreck opening, video 1: independent review, round 1
Three reviewers (movement; camera and light; story, sound, subtitles). Times are in wreck_escape_1.mp4 (24 fps). "In code" means it will survive into video 2 unless changed.

## Must fix
1. **One-frame ghosts (in code; checked in the frames).** wreck-one-frame-ghosts.jpg: rows are frames 128-130, 291-293, 415-417, 522-524. Dale stands full height in front of the bus for exactly one frame at 5.38 s, then is on his hands. Toby at 12.17 s (a black leg at the right edge). Mara at 21.79 s (inside Toby). Likely cause: TickLeavers (WRWreck.cpp) shows and poses the figure in the same tick, so the first drawn frame has the walk/idle pose. Pose each person for a few frames while hidden, then show them. Check at 24 fps; 12 fps misses it.
2. **Nobody is seen coming out.** Vivian (17.33 s) is whole beside an empty doorway one frame later. Start fully inside and dark, 1.5-2 s earlier, hands first through the frame, visible before their shot starts.
3. **No crash in the clip.** It starts 29 s into the 70 s sequence. Record and send the whole sequence from 0 s.
4. **No subtitles or fades in the recording** (they are drawn by the HUD). Record with the HUD.
5. **The hazard light repaints the whole scene once a second.** Snow beside the bus goes from RGB 76,85,92 to 171,155,120 in one frame and looks like sand. About 70% weaker, shorter reach, 0.15-0.2 s ramp.
6. **The player appears from nowhere at 41.5 s** as a large sixth person in the foreground. Show them getting up or walking in, or leave them out.
7. **Opening shot is hard to read.** Rolled about 70 degrees; the empty snow is the brightest thing. Roll 15-25 degrees, windscreen in the centre, darker near snow.

## Should fix
8. Bracing hand holds air: Vivian 17.3-18.8 s looks like waving; Toby 12.2-13 s. stoop_out handR is not tied to the bus.
9. Five people, two exits: Toby and Vivian share stoop_out, Dale and Irene crawl_out, and Mara's first 3.8 s equal stoop_out. Give Vivian her own (case first) and change Mara's start.
10. Dale's rise 14.2-15.5 s: rump out, back arched; reads as comic. Tuck the pelvis, round the back, hand off the knee.
11. Mara 25.3-31 s: knees out of frame, hands under the chin and still from 28 s. Frame the snow, put hands to temple and brow at different times.
12. Headless people at the frame edges: 13.0, 19.5-22.5, 25-28 s. Next person out hidden by the current one: 22-24, 27-30 s.
13. Faces black at 12-13, 22-24.5, 26-30 s. Key 40-60 degrees to the side, weak cool fill, one head lift per shot.
14. Toby bends in front of Dale and both merge, 15.5-19.4 s. Separate by a body width.
15. 31-41.5 s is one shot in which the others stand with arms down. Someone turns to the radio, someone goes to Irene, someone looks back at the driver.
16. Narration "You are hanging sideways in your seat belt" plays over an exterior view (1-10.7 s).
17. Radio voice about -28.5 dB against narrator -20.7 dB (measured). Raise 3-5 dB.
18. Ends on a static group after silence. End on something that pushes the player on: a groan or lurch of the bus, distant headlights.

## Nice to have
19. Snowflakes are hard white dots; soft, denser, no huge ones near the lens. 20. Radio subtitles need a "Radio:" label. 21. Group shot against the reference: keep all heads in frame, one narrow warm pool instead of broad bright snow, more haze and rim light, tighter ring, eye contact.

Not judged: how anything sounds. Nobody here can hear it.
