# One Over: seven more endings

For whoever builds the rules and the cutscenes. Story: https://claude.ai/artifact/3v8dfe7aos9DcBmxenoZ7H . Format: `docs/choices.md`, Speech.
Flags are from `wip/choices-matter` 32dc7c7 and `wip/king-events` c145d26. Noble asked for five to seven more endings; the ideas here are Claude's.
One independent review was worked in. The conditions are not simulated in this form.

Already in the game: arrived, what_you_ate, one_over, one_short, you_stayed, the_gap, starved, out_of_gas, raided, killed, abandoned.

## Rules for all seven
- Each comes from something the player did, and a player can look back and see where.
- Each has its own cutscene of 20 to 40 seconds: one place, a still camera, one last picture. No gore.
- Only the last page says who was who. Nothing is explained aloud. 1911 is only seen on paper.
- **The gate has to appear for a player who is alone too.** Today `endArrival` skips it, so 3, 4 and 6 could never happen.

Order at the gate: (a) the name, only with 3's flag; (b) the pen, only with 4's flag; (c) the count, with "Ask them." for 7 and "Stay and read the names." for 6 when they are earned.
If the run then goes on, the first that fits plays: `what_you_ate`, 2, 1, `one_over`, `one_short`, arrived. 5 ends the run earlier, on the road.

## 1. Save me a seat  (`save_a_seat`)
**Earned by:** one over is aboard, trusts you (bond 2 or more), you took them aside at some point and still kept them, and you say "All of us." It replaces `one_over` for that case only.
**Cutscene:** the ramp. Everybody walks on. {actor} stops one step short of it.
- "@actor I left my glove in the car. Save me a seat."
- "@you It's in your hand."
A real person you took aside, kept, and who trusts you says the same first line in an ordinary arrival, and then comes running up the ramp: "@actor Got it."
- "@actor Go on. I'll catch up." (only the one over)
**Last picture:** from the stern, the dock getting smaller, one person beside your car. Snow lies on their shoulders. They wave with the glove.
**Last page:** the usual one-over line. Survives.

## 2. Everyone but you  (`everyone_but_you`)
**Earned by:** you put out or named at least two people who had been in your car, whoever they were, at least one person is still with you, and nobody aboard has a bond above -1. People you refused in the opening don't count. Warn on any second one: "@actor We've been talking. Not you."
**Cutscene:** the marshal doesn't ask you. He leans in at the back window.
- "@marshal How many? I want to hear it from them."
- "@actor Everyone but the driver."
- "@you I'm right here. Tell him. Tell him!"
- "@marshal They all say the same."
**Last picture:** you on the dock, the boat's lights going, your own footprints filling up.
**Last page:** "You. Left on the dock at Port Ansel." and "It really was you."

## 3. All home  (`all_home`)
**Earned by:** you yourself answered to Thomas Ware in the church hall (a new flag, because `otherName` is also set when a companion answers), and you say yes to it at the gate:
- "@marshal I've got you down already. Thomas Ware. It says you got home."
- **"That's right."** (hint: "He'll stop looking for you.") leads here.
- **"That isn't my name."** The run always goes on. It costs some trust.
**Cutscene:** the marshal ticks the page. Then he counts the car, and his finger passes over you.
- "@you You missed one."
- "@marshal That's everybody."
- "@other|random Whose car is this?" (left out when you are alone)
Cut to the church hall, dark. You are on your chair.
- "@clerk Thomas Ware."
- "@you Here."
- "@townswoman All home."
**Last picture:** the row of chairs from behind, every one of them taken.
**Last page:** "You. Answered to another name at {place}, night {day}."

## 4. Mr. Pell  (`mr_pell`)
**Earned by:** you gave up the man with the red bag (`toldThem`), and you take the grey coats' offer at the gate:
- "@grey I need you to sign this, Mr. Pell. It says that everybody got home."
- **"Give me the pen."** (hint: "A warm room, and everybody in your car goes to the front of the line.") leads here. Everybody aboard gets on the ferry, whoever they are.
- **"No."** The gate goes on as normal.
**Cutscene:** a small warm office over the harbor, a chair bolted to the floor, a microphone, a page. The voice on the radio is now yours.
- "@you This message concerns the ongoing situation. Everybody is accounted for. The roads are open, and safe."
- "@grey Once more, please."
- "@you The roads are open. And safe."
**Last picture:** through the window behind you, far up the mountain, a line of headlights coming down.
**Last page:** "You. Signed for everybody at Port Ansel."

## 5. The Lamplight  (`the_lamplight`)
**Earned by:** at the diner, a new choice that only shows when you are alone or morale is very low: **"Take your coat off."** (hint: "You won't want to get up again. It ends here.")
**Cutscene:** the booth. The waitress lays exactly the right number of places.
- "@waitress There. That's everybody."
- "@you What time is it?"
- "@waitress Ten past, hon."
**Last picture:** from the road, the lit window with all of you in it. Your car outside is already white. Another car's headlights slow down.
**Last page:** "You. Stayed at the Lamplight diner, day {day}." Anybody with you: "Stayed at the Lamplight diner with you, day {day}."

## 6. The names  (`the_names`), the rare one
**Earned by:** carrying the list to the harbor, and choosing to stay and read it. The list is easy to pass over:
- "Look in the bag" at the red bag. He takes the bag back, as now, but tears a page out first: "@redbag Keep that one. Somebody should." / "@you It's only names."
- in the Funeral opening: "@conrad That's his list. Leave it. No. Take it."
At the gate, only with the list: **"Stay and read the names."** (hint: "The ferry won't wait for you.")
**Cutscene:** the dock at first light. The ferry pulls out behind you. People stand in the snow on the hill, evenly spaced, facing you. We never see a face.
- "@marshal Speak up."
- "@you Thomas Ware. Did not get home."
- "@you Ruth Ware. Did not get home."
One figure turns around and walks up the hill. Then another. After that the names are silent text on the screen, the last of them from your own ledger, people only. The hill empties.
- "@marshal That's all of them. Same again next winter?"
**Last picture:** the page in your hand: "Pinegate, 1911. Thirty-three. All home. S. Pell, clerk." You cross out "All home".
**Last page:** "You. Stayed at Port Ansel. Reads the names." The truth about anybody who was one over is told only here, as always, and reading the names saved the boat from them.

## 7. Everybody answers  (`everybody_answers`), the best one
**Earned by:** at least two people you helped can still come (`flareHelped`, `familyHelped`, `womanHelped`, `hostHelped`, `townHelped`, `bagHidden` without `toldThem`, and from `wip/roguelike` `paramedicHelped`, `cashierHelped`, `vetHelped`, `diggerHelped`, `hunterHelped`, `hamHelped`; not anybody lost at the bridge), and you put nobody out. If one over is aboard, it doesn't open. To keep that from giving them away, show "Ask them." whenever the first two conditions fit, and let it lead to `one_over` in that case.
At the gate: **"Ask them."**
**Cutscene:** headlights come down the hill behind you: Peter Lund's school bus if he is one of them, otherwise a truck.
- "@marshal How many? I have to hear you say it."
- "@you Ask them."
One at a time, out of the dark, people say their own names: the ones you helped, then everybody in your car. The marshal looks at you. Cut before you speak.
**Last picture:** the deck, crowded, everybody looking back at the mountain. No snow is falling.
**Last page:** the ledger as it is. Survives.
