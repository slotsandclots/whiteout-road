# Whiteout Road

> **Branch `v2/vertical-slice` (UE 5.9 Reboot):** This branch switches the project to real Unreal Engine 5.9 workflows (**Chaos Vehicles**, **Enhanced Input**, **Lumen GI**, **Volumetric Fog**, **Niagara snow**, **real mocap + AnimBlueprints + IK Retargeter**, and **Sequencer**) for a focused 15-minute vertical slice (*Pacific Drive* meets *Until Dawn*). Start here: **[docs/V2_EDITOR_SETUP.md](docs/V2_EDITOR_SETUP.md)**. The older all-C++ builds remain untouched on `main` and `wip/roguelike-test`.

A solo, choice-driven winter survival game. An evacuation bus crashes in a blizzard; you take a car
and whoever fits, and drive five nights for the ferry at Port Ansel. You click through events, make
hard calls, and watch what they cost. Everyone you leave behind is counted in the ledger at the end.

This repository holds the first playable demo: six openings (The Wreck, and five that unlock), a branching map drawn anew every run (8 stops from 32 places, three road layouts),
6 companions and 11 people who belong to one opening, 90 events (35 stop, 23 road, 24 night, plus 8 special), the arrival ending with ledger and
epilogues, five ways to fail, and one bad arrival.

## Layout

| Path | What it is |
| --- | --- |
| `data/` | All demo content as JSON. This is the single source of truth; the game loads it at runtime. |
| `reference/engine.js` | The rules, as a small headless engine. The UE5 game logic is a port of this file. |
| `reference/simulate.js` | Plays thousands of random runs to check balance and catch broken text. `node reference/simulate.js 3000 sensible` |
| `reference/impact.js` | Measures how often a choice changes who lives and how it ends. |
| `WhiteoutRoad/` | The UE5 project. |

## Data files

- `config.json`: starting supplies, ration levels, health and morale limits, weather, the four cars, skills, flaws (with their after-scavenge hooks), camp types, cinematic stages, rule texts.
- `companions.json`: six companions. Each has a skill, a flaw, a look line for the bus, an ask line at the car, ledger lines, and epilogues (first one whose `if` passes is played).
- `opening_wreck.json`: the crash cinematic, the salvage options (5 actions; the bus lurches after 3), the boarding rules and the last look.
- `map.json`: nodes (type, day, fuel cost, camp options, map position) and edges. `places` on a node: other places that can stand there, each with its own name, type, camps, desc and hint. `shapes`: other sets of edges. `sides`: the second stop of a day. See Replaying.
- `events.json`, `events_more.json`, `events_call.json`, `events_stops.json`: every written event, added in that order. `parts.json`: what the game builds more events from (`docs/roguelike.md`). `deck` is `stop`, `road`, `night` or `special`.
- `scavenge.json`: hands-on scavenging. The light timer (base, weather, scout bonus), carry limit, the cost of being late, what each kind of site holds (`pickups` range and `loot` weights), what each skill adds, the rare items, how far from the car the better finds sit, and the look of each pickup.
- `moves.json`: how the survivors get out of the bus, as key poses over time (`WRPoseAnim` plays them).
- `radio_lines.json`: the voice on the bus radio in the opening: words, and seconds after the crash. Voices are made with `tools/radio`.
- `wreck_people.json`: which body, clothes and hair each person has in the realistic wreck scene.
- `scenes.json`, `crew_people.json`: the realistic night camp, roadside stop and drive, and the people met later. See `docs/scenes.md`.
- `stop_sets.json`, `own_buildings.json`: places that belong to one event, such as the train or the ferry. See `docs/stop-sets.md`.
- `supplies.json`: what the car carries, shown on it: tins, bottles and cans that thin out as the stock runs down. See `docs/supplies.md`.
- `unlocks.json`: which opening is there from the start, what unlocks the others, their line on the start screen, how each result is worded in the run history.
- `ending.json`: arrival text, ledger, the player's closing lines, the bad arrival, and the fail endings.

### Event shape

```
event   { id, deck, title, stage, if, weight, actor, text, choices[] }
choice  { id, label, requires, outcomes[], actor?, hideIfLocked?, keepActor? }
outcome { text, fx[], w, cine, if? }          cine: vignette | scene | death
effect  { op, who?, res?, n?, item?, flag?, kind?, line?, name?, text?, ending? }
```

Every object type uses a fixed set of keys, so each maps to one struct.

- Conditions (`if`, `requires`): `skill`, `flaw`, `noFlaw`, `scavSkill`, `scavFlaw`, `noScavFlaw`, `actorFlaw`, `noActorFlaw`, `noActorSkill`, `item`, `res`, `minScav`, `minCompanions`, `maxCompanions`, `minWatch`, `maxWatch`, `camp`, `weather`, `moraleMax`, `flag`, `noFlag`, `nodeType`, `ledgerMax`, and the per-person `bondMin`, `bondMax`, `pflagMin`.
- Selectors (`who`, `actor`): `actor`, `other`, `random`, `player`, `all`, `everyone`, `guard`, `watcher`, `lowBond`, `highBond`, `flaw:x`, `skill:x`, `scavFlaw:x`, `id:x`. `a|b` means the first that resolves.
- Effect ops: `res`, `loseHalf`, `fuelToCost`, `item`, `bond`, `morale`, `hurt`, `heal`, `tired`, `hunger`, `kill`, `ledger`, `ledgerAmend`, `flag`, `pflag`, `car`, `fail`.
- Text tokens: `{actor}`, `{other}`, `{random}`, `{medic}`, `{dead}`, `{place}`, `{day}`, `{names}`, and the grammar tokens `{s}`, `{es}`, `{ies}`, `{is}`, `{has}`, `{they}`, `{their}`, `{them}`, which switch to second person when the actor is the player.

### Events that come back

Some choices set a run flag, and a heavily weighted later event waits for it. The rules need nothing new for this: the later event has `if: { flag }`, and its outcomes can test other flags to remember exactly what was done.

| First | Flag | Comes back as |
| --- | --- | --- |
| `r_broadcast` (the ongoing situation) | `heard`, `answered` | `n_frequency`, `r_standing`, a closing line |
| `r_walker` (the man in the long coat) | `walker`, `walkerTruth` | `n_walker` |
| `r_roadcrew` | `ribbon` if you pay, `marked` if you break through | `n_ribbon`, or more `n_headlights` |
| `r_stew` | `stew`, `stewKnown` | `n_stew`, a closing line |
| `r_diner` | `dinerBoxes`: they have food from there | `n_boxes` |
| `r_kid` | `kidLeft` | she is in `r_diner`, looking fine; if you took her, `x_kid` follows at once |
| `r_voice` (somebody you left, on the radio) | `voiceTold`, `voiceFed`, `voiceOff` | the same person in `n_left` |
| `n_meeting` | `townHelped`, `otherName` | the man from the hall at `x_narrows`; a closing line |
| `n_red_bag` | `redBag`, `hidBag`, `toldThem` | `r_grey_coats`, a closing line |
| `s_phone`, if you accept the call | `called` | `n_ringing` |
| `s_cells`, `x_cell_file` | `cell`, `cellOpened` or `cellLeft`, and `cellFreed` or `cellKeys` | `n_cell`, from the next day on: the same man, for good or ill |
| `s_cellar`, `x_cellar_door`, if you break the lock | `cellarOpened` | `n_ellen` |

The radio and the men are never explained; keep it that way. Crews differ by opening, so events never name a companion. There is no narrator: every line starts with who says it (`docs/choices.md`, Speech), and a stranger needs a name in `config.json` `speakers` and a voice in `voices.json`.
`node reference/validate_events.js` checks the event file.

### Choices that matter across a run

Trust, secrets, people who come back, the last bridge and the page that shows what your choices led to: see `docs/choices.md`. The C++ has the same rules, not yet built in Unreal.

### Openings

One file each: `data/opening_<id>.json` (`wreck`, `avalanche`, `checkpoint`, `hospital`, `iceroad`, `funeral`). `node reference/validate.js` checks them;
`node reference/simulate.js 3000 sensible <id>` plays them. Order: cinematic, survivors, dilemma, car, salvage, boarding, last look.

- `start`: overrides for this opening: `res`, `morale`, `items`, `flags`. `unlock`: how the opening is unlocked, in words; the start screen shows it while it is locked. The rule itself is in `unlocks.json`.
- `crew`: who is here, in the order their `look` lines are read. Each entry is laid over the companion with the same id in `companions.json` (one level deep, so `epilogues` is replaced whole), or is a complete new companion. Without `crew` the six companions are used as they are.
  Extra keys: `boardFx` and `boardText` (what getting in with this person costs; `who` is `actor`).
- `cars`: this opening's own cars, same shape as in `config.json`. Without it, the four standard cars. A car with a new id also needs `arrival`, its line for the ending.
- `dilemma`: `{ title, text[], choices[] }`, the signature choice. A choice is `{ id, label, hint?, text, fx[] }` plus any of `car` (a car id), `frees` (list of crew ids), `lost` (`[{id, line}]`, straight to the ledger), `actions` (added to the salvage actions, may be negative), `load: false` (no random load), `cine`.
- `loads`: `[{ id, text, fx }]`, one is picked at random when the car is shown.
- `radio`: optional list of radio lines the opening's cinematic may play; the rules ignore it.
- `salvage.timeUp`, `boarding.waiting` ("Still on the slope"), `survivors.next` (button), `survivors.title`, `salvage.title`: wording that differs from the wreck. `pinned` on somebody with `needsFreed`: what is heard when they are left trapped. `refused` on a companion: what they answer when you say there is no room; `@other` in it is the first person already in the car.

### Unlocking and the profile

The Wreck is open from the start. The others are opened by what happens in finished runs, and each also opens after a number
of finished runs whatever happened, so nobody gets stuck.

| Opening | Opens when | Or after |
| --- | --- | --- |
| Avalanche | any run is finished | |
| Checkpoint | you reach the coast | 2 runs |
| Ice Road | the tank runs dry on the road | 3 runs |
| Hospital | a companion dies of sickness | 4 runs |
| Funeral | you reach the coast with nobody else in the car | 5 runs |

In `unlocks.json`, `when` compares totals over all finished runs (`runs`, `arrived`, `alone`, `fever`, `emptyTank`, `saved`, `ledger`, `walked`, `woken`, `stranded`, `pages`), `after` is the number of runs.
`reference/profile.js` is the tested version of these rules; `node reference/career.js` plays whole careers and shows how many runs each opening takes.

The game opens on a start screen: the openings, a random one ("Let the road decide", which prefers the ones you have played least and never repeats the last), and your past runs.
The profile is `WhiteoutRoad/Saved/SaveGames/WhiteoutRoad.json`, a few KB, with the last 50 runs and a `.bak` of the version before. **Do not delete that folder when cleaning up `Saved`.**
A run is recorded when it ends; leaving one halfway records nothing.

## Replaying

A run draws about 11 events, two or three of them at a second stop. These things keep runs apart; they are in `reference/engine.js` and `WRGame.cpp`.

- **The roguelike test.** With `gen` in `map.json` the map below is replaced by one made for the run, and much else changes: `docs/roguelike.md`.
- **The map.** Each stop is one of four places, and the roads between them one of three layouts, drawn from the seed with its own random numbers (`mapOf`, `DrawMap`). A place keeps the day, fuel cost, position and id of its stop, so events and the debug menu still use the ids in `map.json`.
- **What you saw lately.** The profile keeps the events of each run. An event of the last run keeps 8% of its chance, then 20, 40, 60 and 80%; one never seen gets 1.5 times its chance (`config.json`, `fresh`). Events that lead to an ending the player has not seen get another 1.5 times (`leadBoost`, `leads`: event, then its endings); the start screen says how many endings have been found. Raids and wolves keep at least 60%, so a second run is not a safer one. Events that answer something you did in this run are never held back. `alike` lists scenes built on the same idea (counting heads) and how many of them one run may show. A run started with `-WRSeed=` ignores the history, so a seed gives the same run every time.

- **A second stop.** After the day's stop there may be light for one more place (`beforeDark`): two of the 16 in `map.json`, `sides`, are offered. It costs 1 fuel, gives 15 seconds less light, and whoever goes in is worn out that night; come back late from the first stop and it is not offered (`config.json`, `side`).
- **Somebody on the road.** Each run draws one person from another opening who could be met (`drawGuest`): nobody the crew already knows or will not ride with, and less often somebody met lately. About half of all runs meet them, in their own road event (`g_<id>`, `"meets": "guest"`, condition `guest`). Taken along, they are a companion like any other, with their own signs, answers and epilogue; now and then they are the one over (`guest.over`). Left there, they can still be heard and turn up later. A new one needs a row in `config.json`, `guest`, and an event `g_<id>`; only that event may use their name.

An event must also work for a player with nobody left: use `{ "if": { "maxCompanions": 0 }, "text": [...] }` beside the version for several people, or the player answers their own questions.

## The loop

1. **Opening.** Crash, survivors, a random car, 5 salvage actions, then survivors come to the car one at a time.
2. **Each of 5 days.** Dawn report (starvation, untreated wounds, desertion, mutiny, weather). Morning: treat, repair, hand out rations. Road: pick the next stop, pay fuel, one road event. Stop: send up to two scavengers, one stop event, then walk the site yourself. Before dark: one more place, if you want it. Night: pick a camp, set the watch, one night event.
3. **Day 4.** The last leg to the coast, then the arrival, the ledger and the epilogues.

### Scavenging on foot

After the stop event, if anybody went, you get out of the car and walk the place in first person (W A S D, mouse, E or click to pick up, E at the car to leave). There are four kinds of site: highway services, main street, farm, cabin. What is lying around is rolled from `scavenge.json` with the run seed: each pickup is one unit of a resource, or rarely an item. The better finds sit further from the car or indoors. You have about 75 seconds of light (less in a storm, more with a Scout) and can carry 6 things per scavenger. Stay out past dark and you drop half of what you carry, the scavengers are worn out and morale falls. Scrounger: 3 more things to find. Scout: finds glow. Mechanic, Medic, Cook: extra fuel, medicine, food.

The rules side is one more screen type, `scavenge`, which lists the pickups; the answer is `{ picked: [indexes], late: bool }`. Driving stays choice-based.

Runs end early by starvation, an empty tank, a raid, untreated wounds, or the crew taking the car and leaving you.

## Playing and building (Windows, Unreal Engine 5.9)

| File | What it does |
| --- | --- |
| `Play.bat` | Starts the game in a window. Builds it first if it has never been built. `Play.bat -WRSeed=1234` replays a seed. |
| `Build.bat` | Copies `data/` into the project and recompiles the C++. |
| `CopyData.bat` | Only copies `data/*.json` to `WhiteoutRoad/Content/Data` (run after editing content). |
| `Check.bat` | For every opening, plays 2000 automatic runs through the C++ rules and compares 300 of them, line by line, with the JavaScript reference. `Check.bat iceroad` checks one. |
| `VoiceLines.bat` | Lists every line the game can say into `data/voice_lines.csv` and `data/voice_variants.csv`. `VoiceLines.bat check` compares the list with what the C++ game says. |
| `GenerateVoices.bat` | Makes the voice files that are not there yet with an offline voice tool (see `tools/README.md`, `THIRD_PARTY.md`). Casting is `data/voices.json`. |
| `FindArt.bat` | Lists the MetaHumans and Megascans assets on this machine and matches them to `data/art.json`. `FindArt.bat write` fills the empty slots. See `ART.md`. |

The game itself is C++, and today it has no map or Blueprint assets: every place is put together when the game starts, from `data/scenes.json`
and our own and Epic's models. A first real map, the camp fire, is planned in `docs/map-trial.md`.
Most models are not in this repository, because Epic's content may not be shared here. Without them the game still runs, with simple stand-in shapes. See `ART.md`.

### Cinematics

Big moments are staged sequences: 6 to 30 seconds of camera cuts, things moving on simple paths, light and sound cues and
subtitles, built in `WRCine.cpp` (the realistic crash, about 70 seconds, in `WRWreck.cpp`). A sequence is built after the rules have already decided what happens and plays over the
new screen, so it can never change an outcome; right-click or Escape skips it.

| Sequence | When |
| --- | --- |
| The bus crash | every new run (the Wreck opening); its subtitles are the opening's four paragraphs. In the realistic look the survivors then come out of the bus one by one while the radio breaks up |
| Headlights, doors, five figures walking in | `n_headlights` comes up; then one scene per choice (slip, pay, shoot, fight), by how it ends |
| Checkpoint; ramming the barrier | `r_checkpoint`, and its `ram` choice |
| The man with the flare; driving past him | `r_flare`, and its `pass` choice |
| The woman carrying the boy; the food; her leaving | `n_strangers`, and its `share` and `away` choices |
| Eyes at the edge of the firelight; driven off | `n_wolves`, and its `fire` and `shot` choices |
| Men standing round the car, looking in | `n_window`; then one scene per choice, by how it ends |
| The man in the long coat | `r_walker`; then one scene per choice |
| The ditch; the ice crossing | the bad roll of `r_whiteout` push; `r_ice` cross |

How these moments are made: `docs/moments.md`.

The five other intros are data, `data/intro_<opening>.json`, played by `WRIntro.cpp` (`docs/intro-format.md`).

Text arrives one line at a time: click or Space for the next line, right-click to show the whole screen, **Log** for
everything said so far, **Settings** for the four volumes and the subtitles.

### Voices

Every line has a stable id: an FNV-1a hash (8 hex digits) of `N|` (silent text without a speaker) or `D|` (speech) followed by the line as it is
written in the data file, before names are filled in. A line with names in it also has a variant: the same hash of the final
words. The game looks for `WhiteoutRoad/Content/Audio/VO/<speaker>/<id>_<variant>.wav`, then `<id>.wav` (mono WAV, 16-bit or IMA ADPCM).
The voices in the repository are synthetic placeholders made by `GenerateVoices.bat`; a recording dropped over a file replaces it.
The ending is read aloud too: arrival, the ledger name by name, the epilogues. In a staged sequence a line is never cut off: the next waits for it.
With a file, the line lasts as long as the voice; without one it is a timed subtitle. Lines the game assembles itself
("Dale is worse this morning.") are grouped by pattern (`{name}`, `{place}`, `{n}`); status read-outs ("You: hungry") are never voiced.

Test flags: `-WRAutoEvent=<event id|mirror|ending>` plays on until that comes up, `-WRAutoChoice=<id> -WRAutoChoiceAt=<sec>`
makes a choice, `-WRShots=5,12,20` takes screenshots, `-WRNoIntro` skips the crash,
`-WRSeqFrom=<sec>` starts it part way through, `-WRLowPoly` forces the simple look of the wreck.
`-WRScript=<file>` plays a list of steps with pictures (`docs/debug-menu.md`); its `state` also logs who stands where. `-WRFilm` with `-benchmark -fps=24` writes every frame
as a picture and `-WRSoundTrack=<wav>` the sound to go with it; `-WRPopCheck` logs people who appear, vanish or jump in view.
`-WROpening=<id>` starts with another opening (default `wreck`), locked or not.
**F8** opens the debug menu: go to any scene, change the run, and set light, camera, sound, pace and odds while playing (`docs/debug-menu.md`).

Any `-WR...` flag skips the start screen; `-WRMenu` shows it anyway. Runs that play themselves are never recorded; `-WRNoSave` does the same for any run, and `-WRSave=<file>` uses another save file.

| Source file (`WhiteoutRoad/Source/WhiteoutRoad`) | Role |
| --- | --- |
| `WRGame` | The rules (`UWRGame`): a 1:1 port of `reference/engine.js`. One screen out, one input in. |
| `WRProfile` | What is kept between runs: unlocks, totals, history and the save file. The rules are a port of `reference/profile.js`. |
| `WRMenu.cpp` | The director's side of the start screen: when it is up, starting a run from it, recording a finished run. |
| `WRScreen.h` | The screen struct the UI draws. |
| `WRJson` | Small JSON reader that keeps key order, so the port reads data the way the reference does. |
| `WRWalk.cpp` | The first-person walk: builds the four kinds of site, collision, pickups, the light timer. Part of `WRDirector`. |
| `WRDirector` | Game mode, the seven sets, the car, the people, camera shots, snow, fades. |
| `WRCine.cpp` | The cinematic layer of the director: title cards, who the camera looks at, the mirror shot, sound cues, and the staged sequences. |
| `WRWreck.cpp` | The realistic wreck scene: bus, road, snow, people, light, the crash, and getting out. |
| `WRScenes.cpp` | The realistic scenes, built from `data/scenes.json`. |
| `WRStopSets.cpp` | The places that belong to one event, built from `data/stop_sets.json` when the event comes. |
| `WRBuildings.cpp` | The houses in those scenes. |
| `WRRender.cpp` | The new picture (sky light, bounced light, surfaces, tone), off by default. See `docs/rendering.md`. |
| `WRStaging.cpp` | Where people stand, sit or lie in them, how they turn, and which place a screen shows. |
| `WRIntro.cpp` | Plays an acted intro written as data, `data/intro_<opening>.json`. See `docs/intro-format.md`. |
| `WRPoseAnim` | Movement in code: standing, breathing, and the movements of `data/moves.json`. |
| `WRArt.cpp` | Art slots: loads what `data/art.json` names, falls back to the basic-shape stand-in. |
| `WRAudio` | The mixer: loops, single sounds and voices, four volume buses, the room round a voice. The sounds are small files made by `tools/sound`. |
| `WRSound.cpp` | Which sound belongs to which place and event, from `data/sound.json`. See `docs/sound.md`. |
| `WRLines` | Cuts a paragraph into subtitle lines, works out who speaks, gives each line its voice id. |
| `WRVoiceCommandlet`, `WRFindArtCommandlet` | The tools behind `VoiceLines.bat` and `FindArt.bat`. |
| `SWRHud` | The interface in Slate: status strip, map, text and choices, people picker, rations, the walk overlay, ending and ledger. |
| `SWRDebug`, `WRDebug.cpp`, `WRGameDebug.cpp`, `WRTuning` | The debug menu (F8). See `docs/debug-menu.md`. |
| `WRCheckCommandlet` | The headless check (`-run=WRCheck`). |
| `reference/trace.js` | Writes the same transcript from the reference, for the comparison. |
