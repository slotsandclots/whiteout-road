# Nine road meetings (wip/guests 326aea6), JS engine, C++ not played
The nine sound like themselves. 176 forced outcomes with 0, 1 and 3 companions, free and full car: no crash, stray token or duplicate passenger. Never met twice, aboard, dead or in their own opening. Nothing gives away who is one over, except the noise in point 2.
Must fix
1. n_left, answer guestLeft, "You slowed down. I saw you slow down." is wrong in 138 of 153 plays: the player had stopped and dealt with them. One mark per choice: Emil "I got to forty. Then I started on you." Agnes "You have my bag, dear." Holt "They didn't come back for the barrier." Gus "How's that hinge holding?" The current line only for `pass`. Require metBehind to be the guest (Avalanche seed 3896148: Dale speaks Lucille's reminder).
2. Evening signs ignore who joined today: crying ("You were crying last night"), sleep, own_tove, count. False on the joining day, so they look like a clue. Block all four when flags.met === day.
3. Hidden harm: g_gus/squeeze and g_sam/squeeze bring them in sick. "He comes in sick, and will need medicine"; medicine also in both take hints.
4. Sam can't walk ("It's my ankles") but in n_left "I walked... Then I walked." Instead: "Somebody put me down here. They said you'd be along."
Should fix
- Names: only Holt and Sam ever say theirs, yet r_voice and n_left have the player use it. Name in each opening: "Gus Lindqvist. I'm quite all right!"
- 83% of meetings come with a full car, so the best scenes (joss/truth, holt/relieve, every take) are usually locked. Let truth and relieve lead into squeeze.
- g_holt/relieve needs a negotiator, but keepActor lets anybody speak.
- Hints: agnes/bag alone "Everybody will watch you do it"; emil/count alone "Everybody will be tired"; priya/round may damage the car; priya/follow she stays behind; tove/pull may hurt somebody; every pass costs morale; agnes/squeeze gives a medicine nobody mentions.
- Facts: Sam's hospital was evacuated, "due on a dialysis machine". Joss: truck, not car.
- Lines: Tove "It was a good truck."; Priya "There's short, and there's road. Pick."
Numbers, "careful" test player only, at most 500 runs per opening: with guests 56%, without 58%, within noise. Met in 52% of runs, aboard in 31%; of those who joined 28% reached the coast.
Best lines: "So I can put you after them.", "I'd have left me.", "I'd love it if you didn't.", "Can I sit by a door?", "You don't throw food off a bus."
