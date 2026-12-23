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
A person at 0 who is still in the car at the harbor is the bad ending.

## Who you leave

After the seats are filled you decide what the others get (food, blankets, half of the baby monitor) and what you tell them. They have hold too.
Without blankets some freeze the first night. The scene has its own words when seats stay empty (`introFree`, `truthTextFree`) and when only one person stands there (`...One`).
Only somebody who was in the car when you promised to come back can hold it against you. The rest may find you, be found, reach the ferry, or stand on the ice at the end.

## Saying things again

A text that comes back every day is a list of texts, said with `turn(key, list)`: one after the other, the last one from then on. An empty list at the end means
it is not said again. Used for the weather, scavenging, the cook, seats at camp, the storm, the sled and the monitor.

## Six people

| Who | Power | Cost |
|---|---|---|
| Toby | knows who is next | loud storms pull twice as hard at him |
| Mara | tells one person's state a night | none beyond her flaw |
| Walt | drives through a storm, no weather cost | worn out, and lower hold next morning |
| Dale | finds the tracks of people you left | worn out by it |
| Irene | an equal meal helps everybody hold on | gives some of hers away on half rations |
| Vivian | calms the people you leave | always says she is cold |

## Strange finds

Eight, `strange` in `config.json` `items`; you keep three. Everybody starts with one. `found` is said in the opening, `later` at a stop. The baby monitor
turns up only in the opening (`openingOnly`), because that is when you can leave half of it with somebody.

## The map

`map.gen`: stops per day, taken from `places`, never the same place twice in a run. Roads never cross. The storm may close one of today's roads, never all.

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
