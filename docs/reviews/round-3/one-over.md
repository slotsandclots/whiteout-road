# "One Over" (played at 0ca49a1; findings checked against 6f3095c by the review thread)
Two reviewers: a blind player (10 whole runs, told only that something was hidden) and a rules tester (own policies, 2,000-3,000 runs per opening). 6f3095c changes only what asking does and two lines; the full numbers were not measured again on it.

## Answers
- Noticeable and fair without a hint? Yes. By the third evening one over shows two or more slips 88% of the time, a given real person 6%. The blind player understood it by the second run, but was told to look for something, so an unprompted player may be slower.
- Does a line give it away? No: 0 differences in about 32,600 paired comparisons (0ca49a1). Too much: the ferry hint "If one of you isn't who they were, it comes aboard with you" states the rule.
- Asking alone? At 90/35 no: a slip after asking is weaker evidence than one without (about 2.6 to 1, against 5.3 to 1). So asking costs trust AND blurs the sign: nobody who understands it should ask. Before the change it already had no measurable value (64.0% with and without).
- About half? Split instead:
  careful, ignores signs 34 | careful, attentive 64 | kind, inattentive 28 | kind, attentive 57 | cold 40 | random 14 | learner 69 (before the mechanic: careful 69, kind 63)
  Ignoring the signs costs a careful player 30 points, not 10-19.
- Kind punished too hard? Not for being kind, for not paying attention. Attentive kind is viable at 57.

## Must fix
1. Naming somebody at the gate is free: a real person left on the dock still ends as a normal arrival. Always naming the likeliest gives the same 64 as full attention; naming at random without watching 47 against 34. Give a wrong name its own result ("One short") and let the last page say it.
2. The last page doesn't say when you put out or left a real person, or that nobody was over. The blind player threw out innocent Conrad after two slips and was never told; felt like cheating. Bare fact, e.g. "Put out of the car at Pinegate, night 2. Was Conrad."
3. "Ask what they remember" has no use. Either give it one (something a player can check against the opening) or remove it. If "same words" must stay, let asking lower the chance that a real person slips again, so it can clear somebody at the price of trust.
4. Ignoring the signs is too deadly for a rule nobody is told. Tried: chance 0.5, sign 0.6, humanSign 0.25, "thank" failing 2.5 instead of 1.2 in a sound car: ignoring 40, attentive 55, kind attentive 51. Innocents removed rise from 14 to 37 per 100 runs, so only together with 1 and 2. chance 0.5 alone: 43 and 66.

## Should fix
5. Eight signs, one wording each: the birthday and the head count came in 4 of 10 runs, and by the third time it is a checklist. Two or three versions per sign, some tied to the person.
6. False signals: "Over here. I kept your place" (always innocent, 7 times), "you've stopped shivering" (fever), "You sat in the car at the last stop" on day 1. Biscuit is also the dying trucker's dog.
7. Staying at the bridge: one over rides on and still gets a warm epilogue in 906 of 2,035 such endings.
8. Put out, and back at the car minutes later the same night (220 of 6,727). Not before the next night.
9. "You were crying last night" / "You were asleep": the speaker was on watch in 18%. Block it.
10. Conrad and June (family) can say the birthday and dog lines; Lucille, a long-haul trucker, the barn line.
11. Several deaths in one morning play as identical scenes in a row; merge.
12. The coat man says "not the number you gave me" when none was given. "It's worse this morning" from two wounded people at once.
Nice to have: "The one over" starves like anybody else; "I had mine" after no ration; docs: 10-19 points, learned 51-63 (a learner that sees slips reaches 69).

## Keep
"Can I keep the blanket?", "You were asleep." "Yes.", "Should I be?", "How many? I have to hear you say it.", "Then why's it snowing in here?"

# Game text recheck (wip/no-narrator 51f2513)
The three must-fix points of game-text-2.md are in, spot-checked in the data; both validators pass. s_semi/rob: agreed, leave it. Next look on screen.

# Round 2 (78877a7; dba4fdd only rewords two last-page lines)
Blind player, 10 runs one after another: right 4 times in 10. Rules tester, own policies, 2,000 runs per opening (means ±0.9), clean / One short / total:
ignores signs 37.0/0/37.0 | attentive 47.7/0.8/48.5 | asks before acting 46.8/1.3/48.1 | paranoid 44.2/7.3/51.5 | kind attentive 40.0/1.1/41.1 | kind inattentive 31.1/0/31.1 | cold 38.2 | random 12.5/2.5/15.0 | names likeliest at the gate only 17.9/33.3/51.3 | learner 65.9 (58.0 clean when rewarded for clean only) | puts somebody out every night 47.4/0/47.4
Attentive careful is now "about half", which is what Noble chose. No leaks in 910,000 paired screens. Fixed: gate, last page, asking (as a way to clear somebody), warm epilogue, same-night return, wrong people, variety.
Must fix
1. Putting people out is free: a real person put out still ends "clean" (every night: 47.4, same as paying attention). Let it end as One short too, unless you took them back.
2. The signs became too noisy: two slips are wrong 62% of the time, a real person shows two or more in 14% of cases (was 6), and in run 10 an innocent had four, the guilty one one. sign 0.65 with humanSign 0.15 measured: attentive 51.9, innocents removed 38 -> 14 per 100 runs, ignoring unchanged at 37.
3. The answer to "Ask what they remember" is word for word the same for everybody (7 of 7 for the blind player). Keep "same words for real and over", but write one per person, or it reads as broken.
Should fix
4. Asking on the last night costs trust and can do nothing. Hide it then.
5. Turn away a returner who was over, and the last page says nobody was. 6. A returner without an odd line is proven real (0 of 6,220). 7. Put the reveal on its own last line; behind a starvation line it was nearly missed. 8. Several deaths in one morning repeat the scene (957 of 3,268 such mornings). 9. "And who ate more than me?" when shares were equal. 10. People left in the car still speak at a stop. 11. "Build the fire up" when sleeping in the car. 12. "Him or me" card: the second option sometimes evicts, sometimes refuses the newcomer.
For later, on screen: thirst in a blizzard with a heater needs a reason; "It's only light snow. Keep the wipers going." on nearly every drive.
Third round is not needed on paper. Next: people playing it.
