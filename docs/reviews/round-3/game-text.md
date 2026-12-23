# Game text without a narrator: round 1 (read at 20f8f0f)
Three independent reviewers: a cold reader of the 42 events, a cold reader of openings and endings, and one who checked roles, small groups and lost meaning by script. Reading only: nobody has played this text on screen or heard it. Suggested lines are examples.
Overall: it works. No event is silent with any crew size, no dead or departed person speaks, and rules, weights and effects are unchanged. Losses are mostly still clear. Below is what isn't.

Checked by the review thread in the engine at 7eba8bf: A1 and A2 are real there (ctx.other is null with one companion; @you always plays, @self and @alone play as well), B7 too ({ride} only in the staging notes). The engine does show notes such as "Walt is hurt" or "+2 fuel", so gains and injuries that are only unspoken are not must-fix; deaths and cause are.

## Must fix
A. One companion, or none
1. With exactly one companion nobody is "@other": 78 of 270 reachable passages lose lines, and in 34 of them the @alone replacement doesn't play either. x_narrows then never mentions the winch; s_pharmacy loses the steel door. Let @other fall back to a companion who hasn't spoken in that passage, else to @alone; put essential facts on @you.
2. Alone, 45 passages play both versions or have the player answer themself: r_whiteout/push, r_ice/cross, s_pumps/bucket ("Let me see your wrist"), s_blind/lock, r_standing/drive, n_headlights/shoot ("Get down!"), n_wolves/car. Mark those @you lines "only with company".

B. Wrong person, wrong fact
3. Walt's secret "You drove a bus" and "the depot": false in the Avalanche (shuttle) and Funeral (gravedigger).
4. offer, x_narrows, x_narrows_hold: "I'll run. I'm quick." said by Irene, Gus, Sam, Agnes or Walt. "I'll hold it. Get the back wheels over, then shout, and I'll come."
5. n_headlights/shoot: @actor now threatens to fire, but the ledger says "You fired first." Give it to @you.
6. n_left/swap: "I told you that at the start" can come from the person who was refused and never said it. "Then I'm out. You can't have both of us."
7. x_narrows/together: {ride} is missing from the spoken text, so the family and the woman never cross.
8. Funeral: "Lower him" into the dug plot, where Walt may lie; and "Excuse me, Dad" in the wake hall, where he isn't.

C. The player can't tell what happened
9. Trapped people you don't save (Walt, Holt, Tove) die without a word; only the ledger says so. A line at timeUp when they are still pinned: "Walt's still in there!" / "I know he is."
10. The goal is easy to miss: ferry, port and deadline are only in an optional radio choice, and the Hospital has none. Put it in a line nobody can skip.
11. n_walker/let 3rd outcome when alone, n_ribbon/still 4th, together 2nd and 4th (you are hurt, never said), n_headlights/fight 2nd (a death that reads as a hug), x_narrows/order 2nd.
12. x_narrows with a grudge: "Looking for this pin?" but nobody has mentioned a pin.

D. The narrator is still there
13. The ledger, desertion and failure lines are second-person prose that judges the player ("You had given them every reason", "You spent the time on other things"). As silent text, reduce them to bare fact: "Walt Brennan. In the bus when it fell." Or let the marshal ask and the player answer.

## Losses with no spoken hint (check against the new hints in wip/choices-matter 7eba8bf)
n_voice/hold, n_headlights/pay, n_window/still and drive, s_farm/barn ("You can stop there. It's loaded."), s_blind/lock (wire on the chain), x_narrows/order, x_empty_tank/send, r_checkpoint (armed soldier), s_pharmacy/back.

## Should fix
- n_voice: the thing outside is tagged @other or @actor, whose body is visibly asleep. Its own speaker.
- Narration in disguise: s_pumps (reads the sign aloud), s_convoy, r_pileup, map ranger/kessler/keeper, Checkpoint "follow" when alone. Many @alone lines only describe; silence is scarier.
- Unclear: s_market/share 3rd, n_voice/wake 2nd, s_open_door/take 2nd, n_wolves/car 2nd; n_secret not judged.
- Lost meaning: r_same_car/search (names in your handwriting) with company; n_left/shut_out (gone by morning).
- Epilogues that claim things you may not have done: priya_high, priya_low. Winning never shows the ferry leaving, and the epilogues disagree about where people are.
- "Everybody fed" (starved) and "all of you" when alone. Passengers forgotten in starved, out_of_gas, raided, killed.
- x_last_resort: "Who's got the knife?" from Father Emil or Toby (15).
- Two dialects: "petrol", "lorry" beside "trunk", "tire". Dale and Holt sound as British as Irene.

## Habits to thin out
Doubled phrases ("Hold still. Hold still!") about 70 lines in 23 events; "That's a/the/my..." as the reveal about 50 scenes; outcomes ending on an unanswered question 22.

## Works, keep
n_headlights/pay "Those are good. Can you carry?", n_stew/excuse, r_ice "Do you see any coming off the other side?", x_empty_tank/order "could see the car", Hospital "Is that you, Peter?", Ice Road "Joss? Joss! Joss!", arriving alone.
Originality: nothing lifted found. Snowbound lodge with a chairlift resembles Until Dawn's setting only.
