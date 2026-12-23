# Seven endings (wip/endings), played in the JS engine, C++ read only
Percent of runs, range over six openings, 2,000 runs each:
| Ending | Random | Sensible | Thoughtful | Learned | Aiming for it |
|---|---|---|---|---|---|
| save_a_seat | 0-0.1 | 0 | 0-0.1 | 0 | 1.5-3.7 |
| everybody_answers | 0.1-0.5 | 2.4-3.4 | 1.8-3.1 | 0.1-3.4 | 11-14 |
| everyone_but_you | 0-0.2 | 0 | 0-0.3 | 0 | 2.8-6.9 |
| all_home | 0.1-0.5 | 0* | 0* | 0 | 5-7 |
| mr_pell | 0-0.2 | 0* | 0* | 0 | 1.1-1.7 |
| the_lamplight | 0.2-1.0 | 0* | 0* | 0-0.1 | 2.3-4.9 |
| the_names | 0.1-0.5, Funeral 3.3 | 0* | 0* | 0 | 5.5-7, Funeral 62 |
*these test players refuse choices that end the run. Offered to a sensible player: "That's right." 0.8-1.6%, pen 0.2-0.8%, coat 3.4-6.7%, names 1.1-1.9% (Funeral 24%).
Must fix ((checked) = confirmed in the data by the review thread)
1. everybody_answers: people who "did not cross" answer at the harbor. x_narrows/thank lacks { "op": "unflag" } in both good outcomes (checked). Trace wreck/thoughtful/381362.
2. save_a_seat needs only overKept (checked), so it also plays after "Everyone but Mara" with a real Mara, and hides one_short. Require a flag set only by gate_all; JS and C++.
3. save_a_seat gives itself away before the last page (checked): real "The other one. Go on. I'm coming." / one over "Go on. I'll catch up." Same first line for both; the real one adds "Got it.", the other nothing.
4. "Ask them." with one over aboard: nobody is asked, 21% of those picks. Play the names first, then the passenger.
5. everyone_but_you with one person left: "They all say the same" after one speaker. With maxCompanions 1: "@marshal That's good enough for me." Skip gate.wait when this ending follows.
6. everybody_answers asks twice. Skip seats and close when askedThem; alone: "@marshal Just you? I have to hear you say it."
7. The cause is missing on the last page: save_a_seat "You took {actor} aside, and let them stay."; mr_pell "You told them which way he went."; the_names "You kept the page he gave you."; six newer helpers set flag, not mark, so no row.
Should fix: companions vanish in all_home, mr_pell, the_names: "Took the ferry from Port Ansel."; the_names reads "The vet." as a name, use Samuel Price etc.; "That's right." and "Give me the pen." need "You won't be on that boat."; helpers who answer are also listed as not on the ferry (offLedger); everyone_but_you is checked before the gate and can remove an earned choice; the_gap, x_narrows/offer has words only a one-over person says.
Filming: match-cut from the marshal's finger to the clerk's in all_home; mr_pell needs the radio voice just before; everybody_answers: bridge lights down behind the truck.
Works: hints and "I'll wait here" are the same for human and one over, no missing option gives anybody away, endings distinct, The Lamplight and mr_pell most dreadful.
