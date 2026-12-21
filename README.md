# Whiteout Road

A solo, choice-driven winter survival game. An evacuation bus crashes in a blizzard; you take a car
and whoever fits, and drive three days for the ferry at Port Ansel. You click through events, make
hard calls, and watch what they cost. Everyone you leave behind is counted in the ledger at the end.

This repository holds the first playable demo: one opening (The Wreck), a branching map with 8 stops,
6 companions, 22 events (10 stop, 6 road, 6 night, plus 2 special), the arrival ending with ledger and
epilogues, five ways to fail, and one bad arrival.

## Layout

| Path | What it is |
| --- | --- |
| `data/` | All demo content as JSON. This is the single source of truth; the game loads it at runtime. |
| `reference/engine.js` | The rules, as a small headless engine. The UE5 game logic is a port of this file. |
| `reference/simulate.js` | Plays thousands of random runs to check balance and catch broken text. `node reference/simulate.js 3000 sensible` |
| `WhiteoutRoad/` | The UE5 project. |

## Data files

- `config.json`: starting supplies, ration levels, health and morale limits, weather, the four cars, skills, flaws (with their after-scavenge hooks), camp types, cinematic stages, rule texts.
- `companions.json`: six companions. Each has a skill, a flaw, a look line for the bus, an ask line at the car, ledger lines, and epilogues (first one whose `if` passes is played).
- `opening_wreck.json`: the crash cinematic, the salvage options (5 actions; the bus lurches after 3), the boarding rules and the last look.
- `map.json`: nodes (type, day, fuel cost, camp options, map position) and edges.
- `events.json`: every event. `deck` is `stop`, `road`, `night` or `special`.
- `ending.json`: arrival text, ledger, the player's closing lines, the bad arrival, and the fail endings.

### Event shape

```
event   { id, deck, title, stage, if, weight, actor, text, choices[] }
choice  { id, label, requires, outcomes[], actor?, hideIfLocked?, keepActor? }
outcome { text, fx[], w, cine, if? }          cine: vignette | scene | death
effect  { op, who?, res?, n?, item?, flag?, kind?, line?, name?, text?, ending? }
```

Every object type uses a fixed set of keys, so each maps to one struct.

- Conditions (`if`, `requires`): `skill`, `flaw`, `noFlaw`, `scavSkill`, `scavFlaw`, `noScavFlaw`, `actorFlaw`, `noActorFlaw`, `item`, `res`, `minScav`, `minCompanions`, `maxCompanions`, `minWatch`, `maxWatch`, `camp`, `weather`, `moraleMax`, `flag`, `noFlag`, `nodeType`, `ledgerMax`, and the per-person `bondMin`, `bondMax`, `pflagMin`.
- Selectors (`who`, `actor`): `actor`, `other`, `random`, `player`, `all`, `everyone`, `guard`, `watcher`, `lowBond`, `highBond`, `flaw:x`, `skill:x`, `scavFlaw:x`, `id:x`. `a|b` means the first that resolves.
- Effect ops: `res`, `loseHalf`, `fuelToCost`, `item`, `bond`, `morale`, `hurt`, `heal`, `tired`, `hunger`, `kill`, `ledger`, `ledgerAmend`, `flag`, `pflag`, `car`, `fail`.
- Text tokens: `{actor}`, `{other}`, `{random}`, `{medic}`, `{dead}`, `{place}`, `{day}`, `{names}`, and the grammar tokens `{s}`, `{es}`, `{ies}`, `{is}`, `{has}`, `{they}`, `{their}`, `{them}`, which switch to second person when the actor is the player.

## The loop

1. **Opening.** Crash, survivors, a random car, 5 salvage actions, then survivors come to the car one at a time.
2. **Each of 3 days.** Dawn report (starvation, untreated wounds, desertion, mutiny, weather). Morning: treat, repair, hand out rations. Road: pick the next stop, pay fuel, one road event. Stop: send up to two scavengers, one stop event. Night: pick a camp, set the watch, one night event.
3. **Day 4.** The last leg to the coast, then the arrival, the ledger and the epilogues.

Runs end early by starvation, an empty tank, a raid, untreated wounds, or the crew taking the car and leaving you.

## Playing and building (Windows, Unreal Engine 5.9)

| File | What it does |
| --- | --- |
| `Play.bat` | Starts the game in a window. Builds it first if it has never been built. `Play.bat -WRSeed=1234` replays a seed. |
| `Build.bat` | Copies `data/` into the project and recompiles the C++. |
| `CopyData.bat` | Only copies `data/*.json` to `WhiteoutRoad/Content/Data` (run after editing content). |
| `Check.bat` | Plays 2000 automatic runs through the C++ rules and compares 300 of them, line by line, with the JavaScript reference. |

The whole game is C++; there are no Blueprint or map assets. The world is built from the engine's basic shapes when the game starts.

| Source file (`WhiteoutRoad/Source/WhiteoutRoad`) | Role |
| --- | --- |
| `WRGame` | The rules (`UWRGame`): a 1:1 port of `reference/engine.js`. One screen out, one input in. |
| `WRScreen.h` | The screen struct the UI draws. |
| `WRJson` | Small JSON reader that keeps key order, so the port reads data the way the reference does. |
| `WRDirector` | Game mode, the seven sets, the car, the people, camera shots, snow, fades. |
| `SWRHud` | The interface in Slate: status strip, map, text and choices, people picker, rations, ending and ledger. |
| `WRCheckCommandlet` | The headless check (`-run=WRCheck`). |
| `reference/trace.js` | Writes the same transcript from the reference, for the comparison. |
