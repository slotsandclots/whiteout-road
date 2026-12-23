# 28 new events (wip/roguelike c7b2eb6)
A cold reader (script only) and a rules tester (every outcome through the engine, 1,000 runs per opening before and after, 7,704 paired tests).
Overall: balance holds (sensible 42.0 to 41.1%, thoughtful 52.6 to 53.5%), a player sees 56 different events in 10 runs instead of 34, repeats from the run before fall from 2.6 to 0.56. No event gives away who is one over. No loss missing on the ledger.
Must fix
1. n_cell contradicts every path: "How did you get out?" also after you freed him; "I said I'd remember" only fits if you did; in 67% of the visits after leaving him he comes the same night and says "Two days I shouted". Split by cellOpened / keys / left, never on the same day.
2. The cellar and its camp follow-up explain One Over: the sign THAT IS NOT ELLEN, "He thinks I'm somebody else", "He never could count", "He's shaking his head". Sign: DON'T TALK TO HER, read aloud by somebody. "He's not well. He's stopped using my name." Camp: "He's not looking at her. He's looking at our car." Keep "It's about even."
3. s_vet/treat is open when nobody is hurt (96% of visits), costs food, and a healthy person says "It doesn't hurt as much".
4. n_exhaust death: "Somebody help me get them out!" when the only companion is the one who died; nobody says who. Use the name.
5. Harm without a hint: s_honesty/take (sick 50%, and no line says so), r_noise/stop (you, 33%), n_exhaust/dig (you, 25%), r_deer/wait (car 50%), r_plow/pass (car 50%), r_plow/follow, n_cell/listen and /fire after leaving him (certain loss), n_ellen/drive (car, certain). r_hitch: the snowless hat is only in the stage note; "There's no snow on your hat." / "I shook it off."
6. Fewer people wait at the Narrows (sensible 61 to 47%). hunterHelped, vetHelped, cashierHelped, paramedicHelped, diggerHelped, hamHelped are set and never read: make them marks that can wait there.
Should fix
7. Alike: n_snowmen, n_otherfire, s_table and the birthday voice. Keep the other fire and the table, cut the snowmen (also close to Nesbo's The Snowman). Eight scenes play with head counts: two or three at most per run. One phone scene per run.
8. "Read his file first" and "Ask her something only his wife would know" end the scene. Go back to the choice, or free him after the file so "Is there a bridge on it?" can land.
9. A man left locked in vanishes in 60% of runs: put him on the last page.
10. s_ambulance/take: noScavFlaw frail spares exactly the frail. Reversed.
11. Watch scenes are spoken by somebody who wasn't on watch (296 of 376).
12. Weak answers: dryers wait beats take; snowmen scarf free; plow "get past" only harms; tanker "check the cab" free gain; table "don't touch it" only costs.
13. Too close, move away: phone ringing with a cut cord (The Black Phone), cord into the snow (Twilight Zone, Night Call), deer staring (Leave the World Behind), silent couple hand in hand (Us). From memory, not looked up.
14. Content/Data is stale on the branch: events_more.json missing, config, debug, map, voices differ. Play.bat doesn't copy.
Nice to have: "we" alone (s_ambulance, s_buses/bags, s_ham, tree, ellen); orders to nobody (tanker, phone, buses); 25 exact doubled phrases in 458 lines; mittens called blankets; busCount never read.
Keep: "Fifty-one. And then he didn't count any more.", "I've only got the one ready.", "Who's that sitting at our fire?", "Did you see in the cab?" / "I was watching the road." / "Good."
