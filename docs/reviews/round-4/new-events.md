# Four new events (wip/king-events c145d26)
A cold reader (script only) and a rules tester (6,408 screens, 2,000 runs per opening before and after). Must-fix 1 and 2 confirmed in the data and engine by the review thread.
Overall: understandable from the lines, the kid is truly ambiguous, the town is friendly in the right wrong way. Balance unchanged (thoughtful 53/53, sensible 43/42). Nothing dominates.
Must fix
1. r_voice/turn, clash: the one outside always says "No. Not with {clash}", but in half of the cases (816 of 1,640) it is the one in the car who refuses. Funeral: Conrad refuses June. Use the refuser's refuseText as n_left does, and a neutral "came" line.
2. n_boxes picks a new "left" person and overwrites who was on the radio (engine.js:710, same in WRGame.cpp). Then the wrong person comes back with "You turned me off." Use S.heard if they can still return.
3. Alone, about ten lines answer or address nobody: r_voice/turn 3 and 4 ("Nowhere. They just stop.", "Days.", "Stay in the car"), n_boxes/eat ("Pass it round"), x_kid opening ("Everybody back in"), x_kid/onward and search, r_diner/warm, n_meeting intro, burn, decline, tell, slip.
4. x_kid/search 2: the companion says "My boot's full. I can't feel my foot", but the player is hurt.
5. Town: they "sit in the dark" while everybody sees smiles and reads chair names, and a camp turns into the church hall without a word. "The church hall's lit up. It's full of people." and "All settled? Then we'll put the lamps out and read the names."
Should fix: fair warning
6. r_diner/warm hint "somebody who is tired of you": 438 of 641 losses were people at neutral trust. Condition -1, or "Somebody may not want to get up again."
7. n_meeting/answer loses somebody 40-45% and doesn't say so: "Somebody may go on answering."
8. n_meeting ignores that somebody was on watch (74% of meetings), against the game's own rule.
Should fix: choices
9. Weak answers: diner "one more" and "leave", radio "off" against "can't come back", kid "food and blanket" costs more than "through the glass" for the same (pay off in the diner: "She's still got our blanket"), boxes "burn" is pure loss while "put it out" is free gas, r_diner/lie worse than count.
10. The kid you leave never reaches the last page: "The kid at the mile marker. Left there on day {day}." Take it off if she is seen in the diner.
11. Older road events lose about 40% of their turns (r_standing 12 to 5%). Weights: r_diner and r_kid 2, r_voice 4.
Too close
12. A stranger found in a decades-old record ("nineteen-eleven") recalls The Shining's ending; snowed-in "town meeting" plus giving up a person recalls Storm of the Century. Rename the meeting ("All Home") and use "It's the same handwriting, all the way up the page." The 1911 date itself is part of our own story, so the photo-in-the-past effect is the thing to avoid. The radio voice is fine as long as nothing is ever shown imitating.
Nice to have: "You've spoiled it now" breaks the friendliness, try "Oh, now you've seen. Never mind. Take something for the road."; kid in the diner needs one ordinary explanation ("Somebody stopped."); diner clock joke only works alone; men answering to "Ruth"; flag "diner" never read; "Days. They're frozen right through" for somebody put out last night.
Keep: "I'll wait for the next one.", "How many are you now?", "Honey, we just got home.", "Then leave me something. I'll walk behind.", "There's nobody here called that, hon.", "Good night, Thomas. Sleep well!"
