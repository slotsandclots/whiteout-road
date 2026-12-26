# The roguelike test

Five nights, a new road map each run, people who can slip away, strange finds, and events the game puts together itself.
Rules: `reference/engine.js` and, the same, `WRGame.cpp` and `WRGameHold.cpp`. `tools/check/cpp-check/run.sh` compares them.
Numbers and text: `data/config.json` (`hold`), `data/parts.json`, `data/events_call.json`, `data/events_stops.json`, `data/map.json` (`gen`, `places`).
Set `hold.on` to 0 for the older rule ("one over" in `docs/choices.md`); the built events go away with it.

## Hold

How firmly each person is still themselves, 0 to 4. It is never shown as a number. Every dawn it moves: down for a loud storm, a watch alone,
hunger with no sleep, a death the day before, broken trust; up for a warm camp, trust, and a meal shared equally. In the evening you hear it in how
they talk: the tune, then slow words, then no cold. Take somebody aside and ask if they are cold; at 2 or more they say yes. Two answers
cannot be trusted: Vivian lies, and whoever wears the dry coat feels nothing.

Nobody goes from 2 or more to 0 in one dawn, so there is always one evening on which it can be heard. The first night of somebody you let in costs them nothing.

At 0 they get up in the night and walk to the sea. Whoever is awake can call them back: with what matters to them (`matters` in `companions.json`,
and in an opening's `crew` where the job is another one), by name if they trust you, with the bell, or by force. You learn what matters by asking.
A person at 0 who is still in the car at the harbor is the bad ending, unless you reach them on the dock. How every run ends: "The dawn" in `docs/choices.md`.


## The night watch, on foot

When you are awake on watch, the night begins with a choice: stand it on foot, or sit still (35 % that you doze off and miss who gets up). On foot it lasts about 85 seconds:
keep the fire (or the tailpipe) going, sit with somebody who talks in their sleep, and listen. Whoever is close to letting go hums before getting up, and leaves one line of footprints that snows under.

| What you did | What it leads to |
|---|---|
| Fire burning 75 % of the night | counts as a warm night |
| Fire burning less than 35 % | no warmth, morale -1 |
| Sat with somebody at 2 or less | +1 for them at dawn |
| Reached whoever the Sleeper has, early / late | three words to try / one |
| Lost them | gone, and the one who trusts you least trusts you less. The others say whether you went after them or never saw it |
| Somebody half asleep brought back / not | +1 / -1 (never below 1), worn out |
| You froze | worn out, and sick |

Rules: `nightWatch` in `reference/engine.js` and `WRGameHold.cpp`. How it plays: `WRWatchSim.h`, no engine in it; `bash tools/watch/run.sh` plays it with four kinds of player in a few seconds and says how many they lose.
What is seen and heard: `WRWatch.cpp`. Numbers: `hold.watch` in `config.json`, or F8, Rules, "The night watch"; jumps under "On foot".

## Who you leave

After the seats are filled you decide what the others get (food, blankets, half of the baby monitor) and what you tell them. They have hold too.
Without blankets some freeze the first night. The scene has its own words when seats stay empty (`introFree`, `truthTextFree`) and when only one person stands there (`...One`).
Only somebody who was in the car when you promised to come back can hold it against you. The rest may find you, be found, reach the ferry, or stand on the ice at the end.

## Saying things again

A text that comes back every day is a list of texts, said with `turn(key, list)`: one after the other, the last one from then on. An empty list at the end means
it is not said again. Used for the weather, scavenging, the cook, short water, a cold night, what flaws do, seats at camp, the storm, the sled and the monitor.

## Seventeen people

One power each (`power` in `hold`), used while they are in the car, well enough and hold is on. New lines, costs and numbers sit in `hold` under the
name of the power. `tonight` in the state is what has been done for this one night.

| Who | Power | Cost |
|---|---|---|
| Toby | knows who is next | loud storms pull twice as hard at him |
| Mara | tells one person's state a night | none beyond her flaw |
| Walt | drives through a storm, no weather cost | worn out, and lower hold next morning |
| Dale | finds the tracks of people you left | worn out by it |
| Irene | an equal meal helps everybody hold on | gives some of hers away on half rations |
| Vivian | calms the people you leave | always says she is cold |
| Priya | goes out after whoever walked off last night, and may bring them back | hours, worn out; on a loud night without a light she goes outside |
| Gus | mends the heat: any camp is warm for a night | hours, worn out |
| Holt | knows an army road to a place yours does not reach | lower hold each time |
| Lucille | drives while the others sleep | medicine, and lower hold |
| Sam | talks to the people you left: they hold on | worn out; sick if already worn out. The CB radio does it for free |
| Agnes | puts one person to sleep: no slipping, no walking off | medicine; they are worn out and cannot watch |
| Joss | knows places that are on no map | fuel and hours, and there may be nothing |
| Tove | drives over the ice: less fuel, fewer hours | somebody trusts you less, and the ice may crack |
| Conrad | talks everybody round, every other day | they trust him and not you, unless he trusts you |
| June | sees in the dark: looking at a stop is free, camps are safer | on a loud night with no light and nobody awake she runs, and you look for her |
| Emil | a death does not pull at the others | it pulls twice at him |

## Strange finds

Twenty, `strange` in `config.json` `items`; you keep three. Everybody starts with one. `found` is said in the opening, `later` at a stop. The baby monitor
turns up only in the opening (`openingOnly`), because that is when you can leave half of it with somebody.
The later twelve: harbor chart, flare gun, camp heater, jar of water, handcuffs, rope, snow globe, photo album, weathervane, CB radio, wallets, plank from the old dock.

## The map

`map.gen`: stops per day, taken from `places`, never the same place twice in a run. Roads never cross. The storm may close one of today's roads, never all.

## Places to end up

Noble, Dec 23 2026: not every run should end with the Sleeper. A run starts for the port, and can end in one of four places: Port Ansel, the ranger's cabin at
Hollow Pine (`forest`), the empty city of Carrow (`city`), or the train at Ellis Yard (`train`). Words and numbers: `data/places.json`; the scenes at
the three inland places: `data/events_ends.json`; how the port ends: "The dawn" in `docs/choices.md`. Set `on` to 0 and every run goes to the port.

- **Hearing of them.** The first `known` (2) mornings each tell of one place, drawn from the seed (`hear`, on the radio or found). Somebody you helped tells of the third (`tip`).
- **The fork**, on the morning of day `day` (3). Everybody in the car says where they would go (`wants`), if it is the port or a place you know of. Whoever gets their way trusts you more by 1,
  whoever does not trusts you less by 1, and somebody at `leaveAt` (-2) or less who does not get their way takes their bag and goes. The hint names them (`loses`). A child never gets out by the road.
- **Inland** the same hours run, until the storm closes the road (`lines`, the keys that end in `In`). Too late is not the end there: you dig your way through (`late`), hurt and worn out. The nights pull less on hold (`nightly`), and stops with `coast: true` in `map.json` become the ones in `inland`. Roads, ids and gas stay the same.
- **The last leg** leads to `start`, the first of a short chain of events. The first entry of `ends` whose `if` holds is the ending; the last entry has no `if`, so
  there always is one. Each person then has a line for that place (`people`, or one of `low` if they no longer trust you), unless the ending has `noAfter`, or `after`: lines about a player who is gone or alone with what they did.
- **Nobody is required.** No place asks for a certain person or skill. A skill opens a better answer.
- **Fewer runs die early**: once a run somebody who likes you gives you their food before you starve (`lines.fed`), and walking for gas works more often.
- In `fail`, words that replace those of `ending.json` when a run ends badly away from the sea.

| Place | Endings, in the order they are tried |
|---|---|
| forest | `what_you_ate`, `forest_chair` (you gave the others your food), `forest_door` (one of yours went out to the lights), `forest_alone`, `forest_lights` (you hid), `forest_winter` (somebody was lost there), `forest_spring` |
| city | `what_you_ate`, `city_apart` (the house fell out), `city_alone`, `city_shut` (you kept the door shut, and people heard), `city_tower`, `city_lights` |
| train | `what_you_ate`, `train_pin` (you stayed behind), `train_cut` (you left the last car), `train_loop` (you drove through the people on the track), `train_through` |

What you did there comes back in the last scene: the man you sent on or shut out, the people from the school, whoever you put out, the sleepers who help push the train.

No good ending is certain: hanging out the sheet needs food and a door that holds, the pass can break the coupling or take whoever cannot run, and spring needs all four of food, wood, meat and a roof, or luck in February.

New in the data: conditions `dest: [places]` (where the car is going, `port` until the fork), `flagMin` and `flagMax` `{ n, of: [flags] }` (at least or at most `n` of these flags),
`actorHurt`; selectors `hurt` (worst first) and `lowHold`; `skip` on an event (the one that follows when its own `if` does not hold and it was reached with `next`).
An event that only makes sense on the way to the sea needs `dest: ["port"]`. A new survivor needs an entry in `wants` and in `people` of each place; `validate_events.js` says so.

Measured with `QUICK=1 impact.js 200` in all six openings: the car gets somewhere in 66 to 76% of runs for a sensible player, 81 to 90% for a thoughtful one, 64 to 87% for
a kind one, 19 to 30% for one who answers at random. Of the 3 or 4 people taken along, 0.8 to 1.6 get there, up to 1.8 with a kind player. No ending comes up in more than about a quarter of the runs.

## Nights 4 and 5

From night `rules.lateNights` (config.json) on, `rules.lateChance` of the nights draw only from the night events marked `"late": true`, as long as one fits that has not been seen. The other nights draw from all of them. Marked are the scenes made for these nights (`data/events_last.json`) and the older events that answer something you did (the man with the coat, the ribbon, the one you left and so on), and `n_boots` and `n_stars`, which start on night 3. The rest are ordinary nights, so that the end of a run is not the same every time.

- `n_warm`: the person who trusts you most takes off their coat. The cold (hold 3 or more) or the Sleeper (2 or less): the words before the choice differ, and so does which answer hurts. Asking always tells you, and always hurts one of you.
- `n_school`, `n_school_out`: a dark school by the road, and then the people in the other cars. Going out for them sets `schoolHelped`, a helper like the others at the end. The op `camp` moves you indoors for the rest of the night.
- `n_lights`, from night 5: people you met drive up in a line. `{arrivals}` picks up to two you helped (`helpers[].brings` in ending.json) and one you did not (`lights.people`, each with an `if` where the line would not be true); on the way to the port, nobody who can wait at the last bridge (`x_narrows`) comes, so that nobody is met twice; somebody you left behind may ride with them (`hears: left`). A new helper needs a `brings`. The last lines depend on where the car is going.

## What carries over between runs

`data/unlocks.json`, `pools`: twelve unlocks that add a find, two places, a stranger, somebody to meet or an event to what a run can draw from. They
make runs more varied, never easier. Everything that is not in a pool is there from the first run. `when` counts what happened over all runs (`COUNTERS` in
`reference/profile.js`), `after` opens it after so many runs in any case. Old saves open what their totals have already earned. A replayed seed, and a
run without a profile, has everything open; the pages of 1911 you have are still known when a seed is replayed. Items are written `kind:id`, with kind `event`, `place`, `find`, `guest`, `who`, `want`, `secret`, `where`, `goods` or `catch`.

## 1911

On two days of a run (`perRun`, from `days`) the road screen has one more choice: an old road, for 1 gas and 2 hours. At its end is the next of eight pages by Cora
Dahl, who was fourteen and deaf when the town of Ansel walked out onto the ice on January 9, 1911. The pages come in order, one a day at the most, and stay with
the profile however the run ends. Together they tell what the Sleeper is and what the tune is: the town's own voices. Each page has five names. With all forty you can
stay on the dock and read them out (`gate_names`, `fail.the_names`), and everybody who walked in this run gets up from the ice. Irene is Cora's granddaughter.

Text and rules: `data/names1911.json` and `data/events_1911.json`. In an event, `{letter}` on a line of its own is the page, and the op `page` keeps it.
`node reference/career.js` plays many players until everything is open: typically six or seven runs for all eight pages.

## Events the game builds

A stranger is four parts: who, what they want, what they hide, and where you meet. How they come back depends on whether you helped. Five a run, plus six
small surprises at stops (something good, and what is wrong with it). No part is used twice in a run while others are left.

A stop can be built too: a place, what happened there, who is there now, what is hidden, and what is wrong (`place`, `before`, `here`, `hidden`, `wrong`).
Each part changes something: what happened decides how you search and what it costs, who is there decides whether you can ask and what it costs to
take, what is hidden is the find, and what is wrong is the danger, with a choice of its own. `perRun.stop` are ready for each kind of road, about 2.5 are met
in a run, and whoever you help (`did`) or rob there can come back through `backs`. Ids: `p_<place>_<before>_<here>_<hidden>_<wrong>`.

- A place is next door to wherever you stopped ("There's a motel right next door"), so that it fits every place on the map.
- `sign` is what you can tell about who is there from the car. `finds`: the car finds the hidden thing, not the stranger, who has no breath for it.
- `from` on something wrong: not before that day. `noItem` on something hidden: not while you already have that find.
- Written stops: a place on the map that is one building lists in `own` the ones that can happen in it. Any other plays next door, after a line from
  `config.json` `lines.nextDoor`. `notAt` on an event is stronger: it never happens there at all.

To add a part, write it so that it makes sense beside every other one. Where it cannot, name the other part in `not` (both may appear on either side),
or a return in `notBack`. Rules for the words:

- `@st` and `{st}` are the stranger. `{st}` must read well as "the nurse", so no "{st}'s arm".
- A clue comes right after the request, so it opens with something the car noticed.
- Lines at a night camp and on the road are the same lines: no "drive safe", no "next car".
- What can go wrong is said in `hint` on the secret.
- Whoever goes in may be the player: write `@actor|self`, not `@actor`, or a player who is alone hears nothing. The check fails on a silent screen.
- `@other|random` is dropped when you are alone; add `@alone`, or `minCompanions` and `maxCompanions` blocks, if the next line needs it.

`node reference/validate_events.js` builds every stranger, and every two parts of a stop that can meet, and proves that no draw can come up empty.
