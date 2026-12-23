# Checkpoint intro: independent review, round 1
Two reviewers, from the data, the code and the blocky preview (commit b947de5). Real door and roof lines may differ.

## Must fix
1. **"dark" 25.1-30 s: people already sit in the open beside their cars** while the floodlights are on. Keep each fully hidden behind a car until they rise, or add open doors.
2. **Toby gets out of Vivian's door.** She sits alone in a3 in "window" and until "trucks"; he starts at about (-2862, -288), the same door, at dark+3. Move him to another car.
3. **"ring" 57.8-60.7 s: people rotate on the spot.** by_man 156 degrees in 1.6 s, Toby 72 in 0.8 s, Lucille 60 in 0.9 s, with walk weight 0. Needs a stepping turn, or head and chest first. Same in "dark" from 35.3 s.
4. **"ring" 58.6-62.1 s: the ring becomes a line-up facing the lens.** Only two look towards the horn; others look at Dale, Mara, the handset; spread the starts over about 2 s; keep two backs to us.
5. **"trucks" second camera 47.9-49.5 s: the arm pokes through a solid box** and a round light patch travels with a truck that has its lights off. Dark opening with a moving flap; wide, soft, fixed light.
6. **After the intro the picture falls back to low-poly people and a different place** (UseLook in WRWreck.cpp allows the realistic look only on bus_wreck or during an intro; stage "roadside" has no barrier or queue). Shared with "Make camps and stops look realistic".

## Should fix
7. "window" 11.4-18.5 s: nothing moves for seven seconds. Start the soldier 3-4 s earlier. Vivian's head is cut by the roof and she hides him at 19 s; his tap lands below the roofline. Best place to shorten the 62 s.
8. "ring" 51.3-57.1 s: nobody reacts to "Do not tell them why". One looks at the handset, one at them.
9. After the blackout: about 5 stops darker by calculation, then the sky light switches on at dark+3. Have a low, stronger sky light from the start; check in Unreal.
10. The people rising in "dark" barely read (heads behind roofs). Lower camera, two of them rise in the clear, backlit.
11. The next screens rewind: "Open the door", doors opening and the last truck crossing have all just been shown. Lucille leaves a minivan but her text says a jackknifed lorry. Holt should be pinned under the mast, but Stand() stands him with the others.
12. The horn stops at the end of the intro (UpdateAudio clears the channel) while the dilemma says it is still going.
13. "Twenty minutes." looks like the narrator repeating himself. Label it Soldier.
14. Four breaker thuds, only three light steps, one of them behind the camera. Turn the barrier light off at dark+2.5.
15. Headlight key misses by_man (45 degrees off, cone 34) and grazes Vivian. Mara's face is behind the roof edge and pillar.
16. -WRSeqFrom gives the wrong sound and weather: NewRun calls JumpSequence before OnScreenChanged (WRDirector.cpp:237-240). Matters because reviews use it.

## Nice to have
17. The 820 cm pole at (190,-470) appears unexplained and lines up with Dale's hip. Show it falling or move it.

Traced without finding a fault: skip, second run, leftover cars and lights, missing packs. Not judged: sound, Unreal light and haze.
