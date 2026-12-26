# How choices matter across a run

The rules are in `reference/engine.js` and, the same, in `WRGame.cpp`; `Check.bat` compares them. The C++ has been compiled and compared
in the cloud with stand-in Unreal types only: the Unreal build, and how the screens look, still have to be checked on the PC.

## The rules

1. **Trust decides the crises.** Trust is the existing bond, -3 to 3. In a raid the person who trusts you most steps in front of you, and the
   person who trusts you least is the one standing too far away. With a dry tank, a trusted person is likelier to come back with the can, and one
   you have treated badly fills it, leaves it for you and keeps walking. There is no meter: at camp the game says who has kept the place next to
   you (trust 2 or more) and who has moved away (-2 or less).
2. **Secrets.** Each of the six companions has one (`secret` in `companions.json`). A night event finds it. Keep it, tell the car, or put it back.
   It moves trust a lot, and it changes how that person's story ends.
3. **People come back.** The man with the flare, the woman and her boy, the family at the market and the woman at the cabin remember you. So does
   somebody you refused a seat in the opening, who can walk into camp on night 2 or 3.
4. **The Narrows.** The last leg always ends at a drawbridge that somebody has to hold down. Who is waiting there depends on the last unanswered
   thing you did to somebody. A friend offers to hold it and be left behind, or you hold it together and run for it, and one of you, or somebody
   from the car, may not make it. Someone you wronged has the
   handle pin: you get it back in front of the whole car, which costs you everyone's trust, or by force, or you stay there with them. With nobody
   waiting, a person in the car stays, or you do, or you drive at the gap. If you stay and somebody trusts you, they may come back for you, and get
   hurt, or be left there with you. If not, the car goes on without you: a new ending.
5. **How the player learns.** Small writing at the top of a scene names the day and the thing you did ("Day 1. You did not slow down for the man
   with the flare."). The last page, "What it came to", lists each of those and what came of it, or "Nothing came of it. Not this time."
6. **Nobody is lost by surprise.** The ration screen says who will not wake up tomorrow without food. The crew never takes the car without a warning first.
   People who refused to share a car in the opening still refuse when one of them comes back.

## How hard it is

Noble chose on Dec 22 2026 that a careful player should survive about half the time, with everyone home rare. The danger is in the nights and at the
Narrows, not in hunger.

- **No answer at the Narrows is safe.** The car can fall short whoever holds the bridge, more often in a damaged car or when the one holding it has no
  reason to trust you. That ends the run ("The gap"), and everyone in the car goes into the ledger. Each answer's hint says what can go wrong.
- **Nights warn first.** Every answer that can cost a person has a hint. Somebody awake on watch always makes a night safer, never worse.

With hold on and more than one place to end up, these numbers no longer hold: see "Places to end up" in `docs/roguelike.md`.

Measured with `impact.js 800 <opening>` on Dec 22, with one over in the rules.
Do not tune the overall number further until real people have played. You survive:

| Player | Survives | Every real person who got in gets home, you as well |
|---|---|---|
| sensible (nothing cruel, nothing reckless while there is another way) | 41 to 46% in all six openings, and 3 to 4% more one short | 4 to 6% |
| thoughtful (reads the hints, counts what people let slip) | 47 to 55%, and 4 to 6% more one short | 2 to 6% |
| unaware (the same, but never notices the slips) | 43 to 51% | 7 to 15% |
| skilled (knows what each night asks for) | 38 to 49%, and 2 to 5% more one short | 4 to 8% |
| learned (has played 6,000 runs and takes the answer that ended best) | 42 to 57% | 1 to 11% |
| kind (always "All of us", and often stays at the bridge) | 12 to 33% | 9 to 21% |
| cold | 30 to 37%, and 6 to 12% more one short | 1 to 3% |

"learned" is there to find safe answers: if it nears 100%, some choice has stopped being one. The old "careful" player picks among the harmless
answers without reading them, and often stays at the bridge; do not balance on it.

## One over

This is the older rule. It only runs with `hold.on` at 0 (`docs/roguelike.md`); with hold on, the Sleeper has whoever is at 0, and "The dawn" below replaces the harbor.

The story (chosen by Noble on Dec 22 2026): the snow takes people nobody is counting and sends them home almost right. In about half the runs
one person in the car is "one over", picked after boarding. The game never says so before the last page.

- **Everything about it draws from its own random numbers** (`Game.snow`, `SnowState`), so the rest of a run does not change.
- **Signs.** At camp somebody may say something that is not quite right (`config.json`, `over.signs`). One who is over does it on 65% of evenings, a person on 15%. One slip proves nothing; two are a reason, never proof. The code counts them in the flag `signs`, which is never shown. `not`: people it does not fit; `only`: people it belongs to; `w`: weight, 1 if left out; `slept`: only if `them` or `you` slept the night before; `ate`: only if they were given food that day. Give a sign several versions rather than one that comes back.
- **Take somebody aside**, once a night from the second. Asking costs trust, and makes the evenings after easier to read: one who is over then slips 85% of the time, a person 5%. That can nearly clear somebody, but never proves anything. It is not offered on the last night, when no evening is left to listen on. What each of them answers is `recalls` on the companion (their own lines, the same whether they are over or not); without it, `lines.recalls` in `config.json`. Putting them out may cost you a real person, and the others trust you less. A real person you put out can find you again, and is then often one over.
- **Nights** that can lose somebody are 1.25 times as likely to while one over is in the car.
- **The Narrows.** A trusted one over offers to hold the bridge in the same words as anybody, and more often lets go.
- **The harbor.** The marshal asks how many you are. Say "All of us" with one over aboard and the run ends as `one_over`; name somebody and they stay on the dock. A real person you put out or named, and never took back, makes the run end as `one_short` (flag `oneShort`; `leftAtGate` picks the words for somebody left on the dock).
- **A person and a one over always say the same words** when asked, put out, holding the bridge or named at the gate. Only the last rows of the ledger on the last page tell the truth ("Found at the bus, the first night."; "It really was Conrad." for a real person you put out or named; "The count: There was never one too many."). Keep this rule when you change any of these lines.
- The one you left who comes back can be one over too (40%; 70% if you put them out yourself), but not on the night you put them out. One who is over gets something wrong on the way in 75% of the time (`returnedOdd`), a person as often as they slip at camp. Turn one away and the last page says what it was.
- **The dead of one morning**: the first is a scene, any others are a few words (`lines.alsoDead`).

## Endings you earn

Ten endings come from something the player did. Words, conditions, last pictures (`see`) and last-page lines are all in `ending.json`; to drop one, remove its entry and the choice that leads to it.

| Ending | How | Where in the data |
|---|---|---|
| `save_a_seat` | one over is aboard, trusts you (1 or more), you took them aside once and kept them, and you say "All of us." Survives. The words are the same as those of a real person you doubted, who only adds "Got it." | `bad`, condition `overKept` |
| `everybody_answers` | three helped people can still come (`ending.json`, `helpers`), you put nobody out, and you say "Ask them." With one over aboard it leads to `one_over` instead. Survives | `arrival.gate.more`, `bad` |
| `everyone_but_you` | you put out or named two people, taken back or not, and nobody aboard has trust above -1 | `arrival.refused`, `fail` |
| `all_home` | you answered to Thomas Ware yourself, and say "That's right." at the gate | `arrival.gate.first`, `fail` |
| `mr_pell` | you gave up the man with the red bag, and read the message for the men in grey coats | `arrival.gate.first`, `fail` |
| `the_lamplight` | "Take your coat off" at the diner, offered when you are alone or morale is 2 or less | `r_diner`, `fail` |
| `the_names` | you know all eight pages of 1911 (`docs/roguelike.md`), and stay to read the names | `arrival.gate.more`, `fail` |
| `it_sleeps` | you let the ferry go and call your people off the ice; at least half of those you call turn around, and there are enough voices (`call.voices`) | `arrival.gate.more`, `call`, `fail` |
| `by_name` | the same, but too few turn or too few of you call | the same |
| `the_ice` | the same, and nobody turns | the same |

- **The gate** asks `gate.first` in order, each only if its `if` holds, then the count with the choices of `gate.more` that are open. A player who is alone meets the gate only when one of these is open.
- **`helpers`** in `ending.json`: everybody the player can help, with the flag that says so, their name in the ledger (and `lost`, if somebody else is written down when the bridge takes them), their own name and what they say at the harbor. When they answer they leave the ledger, and their mark closes with `helpersCame`. Add a helper with a `mark` of the same id, and take the flag away with `unflag` if they can no longer come.
- **`why`** on an ending adds a row to "What it came to" when no mark explains it. **`ferry`** gives the people who got on without you a line.
- **Order after the gate:** `what_you_ate`, `save_a_seat`, `everybody_answers`, `one_over`, `one_short`. `everyone_but_you` comes before all of them unless you ate.
- Conditions: `putOutMin/Max`, `helpedMin`, `overKept`, `aloneOrMorale` (alone, or morale at most this). Ops: `unflag { flag? }` (without a flag: the mark the event answers), `fate { ending, line }` (your last line if the run ends that way). Tokens that become lines: `{answers}` (the helpers who can come, then everybody aboard, say their names), `{roll}` (everybody in the ledger who has a name, silent).
- How often: `everybody_answers` about 1% for careful players, 1 to 3% for kind ones, 4 to 5% for a test player who takes every chance to help. A player who aims for it gets `save_a_seat` in about 3% and `everyone_but_you` in about 7%. The others are rare unless chosen.
- `save_a_seat` is titled "Port Ansel" like an ordinary arrival, so the title does not give away who is one over.

Paying attention is worth it: a player who never notices the slips takes a one over aboard about twice as often, and one who put somebody out every night did worst (measured before the softening).

## The dawn

With hold on, every ending at the port meets the same dawn (the forest, the city and the train have their own, see `docs/roguelike.md`): the wind stops, the called stand on the ice, and the Sleeper rises. What differs is where you see it from.
All words are in `ending.json`, `dawn` and `call`. It is never seen whole, never speaks, and what you took for a mountain is what gets up.

- **Views** (`dawn.views`): `{dawnFerry}`, `{dawnIce}`, `{dawnDock}`, `{dawnStorm}`, `{dawnWater}`, `{dawnBridge}`. Put one on a line of its own in an ending. Inside a view, `{riseFar}` and `{riseNear}` pick one of several versions by the run's seed.
- **Your people** (`dawn.people`, one entry for each of the 17): `seen` (you spot them on the ice), `ice` (they talk to you there), `kind` and `cold` (you meet them on the ferry, and you had left them with something or the truth, or with nothing), `back` (you called them with what matters to them, and they turned). `dawn.lied` and `dawn.putOut` are for people you lied to or put out. `{iceSeen}`, `{iceMet}` and `{boat}` are these lines. A new survivor needs an entry; `validate_events.js` says so if one is missing.
- **The gate.** The marshal asks everybody if they are cold (`{cold}`). Once, you can take aside somebody who does not say yes (`gate.talk`): it can bring back a called person, shows that a cold person is only tired or in the dry coat, and loses them to the ice if it fails.
- **Calling them back** (`gate_call`, open when `iceMin` 1). You miss the ferry. You call up to `call.most` people, one after the other, with what matters to them, by name or with the bell. Whoever trusts you at 2 or more stays on the dock and gives you one more try each. Being right works if they trust you at all, or if you left them with something and did not lie to them; otherwise it is a chance (`hold.walk.doubt`). If you know all eight pages of 1911, it always goes on into `the_names`: your own people first, then the forty. `gate_names` is only offered when nobody of yours is on the ice, so there is one way to stay, never two. Voices are everybody who turned, everybody you helped on the road, and the friend who stayed.
- Whoever the Sleeper has in your car does not take the ferry: they walk out as it leaves (`call.leave`), and are the first you call. In every ending with `ferry`, they are in the ledger as gone, not among those who got on.
- `gone` with `sea: true` puts somebody among the called: they are on the ice at the end. Use it when the words say the tracks go to the sea.
- `there: true` on an entry of `fail`: the last page says who was seen on the ice or got to the ferry.
- Conditions `iceMin`, `iceMax`: how many of your people are out on the ice. Speaker `@own`: whoever the line is about, wherever they are. Token `{returned}`: the first who came back.
- F8 has the numbers under "The dawn".
- How often, for test players (60 runs in each opening): a kind one who lets the ferry go half the time gets `by_name` in 2 to 18%, `the_ice` in 0 to 8% and `it_sleeps` in 2 to 7%.
- Acted: the dawn, the three endings above and the ferry endings (`docs/big-scenes.md`, "The dawn"). The calling is acted too, page by page. Only the talk in front of the ferry is read.

## Data

- `mark { id, text }`: writes a line on the road behind you and sets the flag `id`. `came { text, id? }`: closes it (without `id`: the mark this event answers). The last page lists only the marks that led to something.
- `gone { who, line }`: leaves the car alive, on the ledger. `join { who }`: gets in, off the ledger, trust -1. `putOut { who, line }`: sent out into the snow. `stay`: you hold the bridge. `lost { who }`: somebody left behind is found dead and cannot come back (add a `ledger` line yourself). `next { event }`: another event follows at once. `offLedger { name }`: takes a name off the ledger.
- `guest: true` on an entry of `answers`: only if the one who comes is the person met on the road this run. Conditions `left`, `notLeft`: it is (not) this person who has come. `knew` on a sign: not on the day they got in (nor any sign with `slept`).
- `chance` on an entry of `answers`: this person only turns up so often (0.5: half the time); otherwise the next older mark is tried. Condition `noItem`: you do not have this item.
- Event `answers: [{ mark, flags?, text?, met? }]`: the newest unanswered mark in the list decides the extra paragraph and flags; `met` is that person's name in the ledger (`{met}`), `friend` what is said of them at the bridge (`{stays}`, `{ride}`, `{cross}`, `{lost}`, `{lostName}`). `ledger` adds to a person's entry if they already have one. `meets: "left"`: picks somebody left behind, and they are here. `hears: "left"`: picks somebody left behind who only speaks (`{left}`, `@left`), from wherever they are; if anybody turns up later it is that person. Whether they are still themselves is drawn once, the first time you hear or meet them. `weightIfFlag: [flag, weight]`: the weight once that flag is set.
- An outcome may have its own `actor`. A choice's `actor` is now also used in its label, and may have a `hint`. `{random}` and `{other}` are never the actor.
- Conditions: `actorBondMin/Max`, `anyBondMin/Max`, `noBondMin`, `resMax` (at most this much left), `actorAwake`, `actorChild` (under 18), `asleepBeside` (somebody other than this selector is asleep), `dayMin/Max`, `otherFlag`, `carMin/Max`, `freeSeat`, `leftBehind`, `leftClash`, `leftRefuses` (it is the one outside who says no), `leftOdd` (who came back got something wrong), `actorOver`, `overAboard`, `secret`. Selectors: `secret`, `left`, `clash`, `others` (everyone but the actor). Tokens: `{left}`, `{find}`, `{truth}`, `{expose}`, `{met}`, `{leftName}`, `{clash}`.
- Companion: `secret { find, truth, expose, kept, told }`, `stayed` (their line if you stay at the bridge), `noReturn: true` (cannot find you again). `ending.json`: `road`, `stayed`. `config.json`: `rations.warn` (`too`: what the second, third and later person says), `rules.because`, `rules.trust`, `rules.mutinyWarning`.

`node reference/impact.js 2000 all` compares play styles. `node reference/impact.js 40 wreck 100` replays runs from each choice and counts the ones that move somebody's odds.

## Speech

There is no narrator: people say things. Any text a player reads can be a string (shown as it is) or an array of lines, each marked with who says it:

- `"@other|you Words."` is said by the first of these who can say it. If nobody can, the line is left out. Who speaks never uses the run's random numbers, so words can change without changing a run.
- `@you` is the player. `@self`: the player, if the scene is about them. `@alone`: the player, if there is nobody else left, or they went into a stop by themselves while the others wait in the car (then `@other` and `@random` are silent, and `minCompanions` and `maxCompanions` blocks count nobody). `@us`: the player talking to the others; left out when there is nobody to talk to, or the scene is about the player.
- `@actor`, `@other`, `@random`, `@left`, `@clash`, `@medic`: that companion, if alive. `@met`: whoever waits at the bridge (the `voice` of the matched entry in `answers`, or else the companion you left).
- A companion's id (`@walt`): only while they are in the car, during the opening, or in their own texts. A stranger's id from `speakers` in `config.json` (id: name on screen): always.
- `"# Words."` is on the screen and silent.
- `{ "if": { conditions }, "text": ... }` in place of a line: only when the conditions hold. A choice's `label` and `hint` can be a list of these too (plain words, no speaker).
- At a stop, `@other` and `@random` are people who got out, if anybody else did. An event with `"other": "asleep"` picks somebody who is asleep.
- A line that is only a token, such as `"{truth}"`, `"{recalls}"` or `"{stays}"`, becomes that text's own lines when it is an array.

`see` on an event or an outcome says what happens there. It is never shown. The staging looks for words in it: "ditch" (r_whiteout), "back end drops" (r_ice), "He fires" (r_checkpoint).
Sentences the game puts together itself are in `config.json`, `lines`: about one person (`{actor}`), with `other` somebody else in the car.
The ledger states what happened in a few plain words and never judges the player. Everybody uses American words (gas, truck, hood), like the signs and the map.
One marked line is one recording, named after its words without the mark. The ledger and the last page are read, never spoken: names and `line` texts take no marks.

## In Unreal

- Done: all the rules in `WRGame`; `Because` and `Road` in `WRScreen.h`; the small line above the text and the last page in `SWRHud`; the harbour
  without you when you stay (`WRDirector`). The small line and the last page are read, not spoken.
- `WRProfile` needs nothing: the result text is in `unlocks.json`, and staying at the bridge does not count as arriving.
- To do, in `WRDirector`: at camp, the person who trusts you least stands furthest away.
- The Narrows has its own place (`narrows` in `scenes.json`) and an acted scene for every outcome, in `WRBridge.inl`: see `docs/moments.md`, "The last bridge". Not built or seen in Unreal yet.
- **Blood at the Narrows.** Only two scenes in the whole game are gory: Walt at the wheel after the crash, and one death here (agreed with Noble on Dec 22 2026). It is
  `x_narrows`/`together`, the outcome where somebody comes back to the edge to catch you. Staged like this; Noble has not seen it:
  they pull you in onto your knees and are still leaning out over the gap, your hand in theirs, when the edge of the rising deck comes up under them. One short, clear shot (about a second, half a second of it after the blow), then we stay on the faces in the car.
  - If it is Toby, or anybody under 18, nothing is shown: only the empty glove. The words already differ (`actorChild`).
  - One over is hurt exactly like a person. Blood never tells who was real.
  - Every other death at the bridge stays implied.
- Scenes worth staging, in order: the one you left, a person stepping in front of you in a raid.
- Voices: the lists are up to date; the new lines still have to be made with `GenerateVoices.bat`.

## Hours until the harbor freezes

`config.json` `clock`. A run starts with `hours`; every road (`drive`, plus one for each gas of the leg, plus `weather`), stop (`look`, then `inside` if anybody goes in), second stop (`side`) and night takes some. The road and the camp say how many are left and how many the driving and the nights will take; the rest is what stops can cost. The top bar always shows them: amber under 4 to spare, red when it is not enough.

- **The alarm** at camp saves `alarm` hours, costs `alarmMorale`, and everybody is worn out the next day.
- **Flat out**: only on the last leg, and only when you are too late. Saves `push.hours`, costs `push.car` condition, just before the bridge.
- **Too late** at the harbor is the ending `too_late` ("Solid"), before the Narrows.
- An event can take time too: the effect `hours`. If somebody says how long it took, use it.
- `ice`: the harbor on the radio, each report once, when fewer than `under` hours are left.

## Stops you see before you know what they are

`config.json` `unknown`. The road is chosen by its kind (`roads`), with the hint of the place only if you have the radio; the map shows "?" until you have been there. On arrival the car is still moving (`Something ahead`), the stop event is already drawn, and its `glimpse` says what can be made out. A stop that cannot be in a place names it in `notAt` (names from `map.json`). **Every stop event needs a `glimpse`**: two short lines, `@other|you` and `@you`, about a shape, a light or a sound, never what it is, and nothing that a place's own line on the next screen denies. In a whiteout nothing is seen: `blind` is said instead, except for the sounds in `heard`. A second stop has a `shape` in `map.json` for its button. Whoever drives on sleeps at the side of the road: no building, no cabin (`camps`).

Both are switched off in the debug menu (F8, Rules) or with `on: 0`; then the game is as it was, with the same random numbers.

## How long it takes from a choice to the next

`node reference/pace.js` adds up the acted scenes and the spoken words, which run together (docs/moments.md, "Words over the scene"), and lists the slowest; `node reference/pace.js 600 15 silent` shows how it was with the words after the scene (15% over 30 seconds, now 8%). The lengths of the scenes are in `tools/check/scene_lengths.json`, measured in the preview tool on Dec 22 2026: measure again after changing a scene.
