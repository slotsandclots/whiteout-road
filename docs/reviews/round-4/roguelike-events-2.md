# Twelve stop events and recheck (wip/roguelike-2 eae88c7), JS engine, C++ not run
Six earlier must-fixes: 2 to 6 fixed, 1 (n_cell) partly.
Must fix
1. s_ring/talk explains the hidden rule (checked): "That's what I say to them. When they come and tell me they're her." Last line instead: "She calls me in for supper. Every night. I don't go."
2. x_cell_file/open sets cellFreed, so he says "I said I'd remember what you look like", which he only says in s_cells/open (21 of 49 freed visits). Own flag: "You read what I did, and you opened the door anyway."
3. Last page still says "Left locked in at..." after he robbed or cut somebody (35 of 184). offLedger or "Got out. Found your camp on night {day}."
4. s_keys: "Every tag says back soon" against "They wrote where they were going." Fix: "Turn them over. They wrote where they were going."
5. s_pawn/trade takes 2 medicine for nothing if you own blankets (61 of 116). Lock it or pay in gas.
Should fix
- Exactly one companion: bare @other lines vanish (s_sled/onward, s_pins/strip, s_mail/carry, s_keys/onward). @other|actor.
- s_honesty/take sick: the sick person asks themselves "How many did you say?" Give it to @you.
- Alone: s_bell/rob "We came in.", s_ambulance/pass_in "We're walking away now.", s_under/take "Come on.", s_vault "Everybody in, quick".
- s_keys/tags, s_pins/notes, s_mail/read are one scene: alike group, one per run.
- s_silo corn: "Soak it overnight and you can eat it." s_ring/fuel_her needs 2 gas, costs 1. s_wood/fire is free: hint that smoke is seen. s_silo/rope safe 4 food against 5 with injury 1 in 3. s_under: "Dad said not to open it for anybody."
- x_cellar_door and x_cell_file dropped an answer each. s_host, r_walker, r_kid also ask how many you are and are outside the head-count group.
- From memory: s_silo close to A Quiet Place, s_ring close to Gogol's Viy.
Numbers, 600 runs per opening and style: sensible 48-52% (49.4), thoughtful 62-71% (66.0). Noble's target: careful player about half. The twelve change nothing overall; the six new friends at the Narrows add about 8 to thoughtful (58.3 to 66.8). Only s_bell pushes (+14 when forced). Let only help and rig earn the mark, friends come only sometimes, remeasure.
Best lines: "I put that I was.", "She says six. But she counts naps.", "I just told you to look at the line.", "Oh, we are home. We're just letting everybody know.", "There's a chair next to it."
