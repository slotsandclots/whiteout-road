# Game text without a narrator: round 2 (PR 16, wip/no-narrator a0d8e78)
One fresh reader; every outcome printed through the engine with 0, 1 and 3 companions, 3,600 simulated runs without a crash or text problem. Not seen on screen or heard.
Of the 13 earlier must-fix items 11 are fixed; 2 (alone) and 13 (last page) partly.

## Must fix
1. Alone, the player still talks to a group.
   - stormScavenge "Sit down, all of you" (also wrong with one): "I'm covered in ice. Sit down. Just for a minute."
   - desertion when the last one leaves: the player asks and answers. "Two tins gone, and a bottle. Those are {actor}'s tracks. They go back the way we came."
   - arrival.condition 1 "Look at the state of you": "One headlight and no mirrors. It got me here."
   - n_left "How did you find us?": "me"
   - "we/us/our": s_farm open, s_open_door take 2 and leave, scavenge intro, r_same_car open, r_checkpoint/detour, r_grey_coats, r_ice/cross, r_pileup/squeeze, n_frequency open and move, n_walker/chase, n_window/horn, coldNight, x_narrows jump
2. Hunger warnings: up to four people say the identical line in a row (266 of 3,339 ration screens; also found by the play tester). One says it, the others: "Me too." / "Don't look at me. Look at the bag."
3. "What it came to" on the last page is still a narrator ("Nothing came of it. Not this time."). Cut the empty rows, bare facts for the rest.

## Should fix
- x_narrows/jam: they hold the pin, the winch won't turn without it, yet it works. "The tire iron fits where the pin goes. It's coming down! Get in!"
- x_narrows open: "If the car's in good enough shape" promises safety; a sound car falls short about half the time. "I wouldn't bet on it, not even in a good car."
- x_narrows with one companion: order "Is anybody going to say anything?"; jump/leap/jam "Somebody look at Walt" when Walt was the only one.
- together with a returning friend, 2nd and 4th: ends on "Give me your hand!", only the ledger says they fell. "I can't see them."
- r_standing/van with one companion, r_walker/truth and s_semi/rob alone: self-answers.
- Pinned last words share a screen with boarding; give them their own.
- Hints: a choice that can kill keeps a hint (agreed with the balance work), but it shouldn't give away the trick. n_voice/go "It knows how to sound like somebody you trust" and x_narrows/order "Think about why they would keep hold of it" ("They haven't looked at you all day.") say too much.
- British leftovers: licence, "Budge up", "plug lead" (Walt); "love" (Irene: "hon"); "the cutting" (Dale); "quay" (Toby); "lorry driver"; "civilised"; "Tannoy:" (PA:); "turn round"; "changing down"; "caretaker's store"; whisky, travelling, harbour.
Nice to have: Checkpoint pinned "There's no time" with actions unspent; the raider calls the player "he".
Works: Walt's "Is somebody coming back for me?", the ledger as bare facts, "I put it down there so you'd have to bend for it."
