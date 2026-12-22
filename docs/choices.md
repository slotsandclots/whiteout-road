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

Measured with `impact.js 800 <opening>` on Dec 22, after the second difficulty review. An independent reviewer's thoughtful player lands higher (65 to 70%).
Do not tune the overall number further until real people have played. You survive:

| Player | Survives | Everyone who got in gets home, you as well |
|---|---|---|
| sensible (nothing cruel, nothing reckless while there is another way) | 48 to 54% in all six openings | 5 to 10% |
| skilled (knows what each night asks for) | 48 to 62% | 7 to 23% |
| learned (has played 6,000 runs and takes the answer that ended best) | 71 to 75% | 8 to 27% |
| cold | 37 to 52% | 2 to 4% |

"learned" is there to find safe answers: if it nears 100%, some choice has stopped being one. The old "careful" player picks among the harmless
answers without reading them, and often stays at the bridge; do not balance on it.

## Data

- `mark { id, text }`: writes a line on the road behind you and sets the flag `id`. `came { text, id? }`: closes it (without `id`: the mark this event answers). The last page lists only the marks that led to something.
- `gone { who, line }`: leaves the car alive, on the ledger. `join { who }`: gets in, off the ledger, trust -1. `stay`: you hold the bridge. `next { event }`: another event follows at once. `offLedger { name }`: takes a name off the ledger.
- Event `answers: [{ mark, flags?, text?, met? }]`: the newest unanswered mark in the list decides the extra paragraph and flags; `met` is that person's name in the ledger (`{met}`), `friend` what is said of them at the bridge (`{stays}`, `{ride}`, `{cross}`, `{lost}`, `{lostName}`). `ledger` adds to a person's entry if they already have one. `meets: "left"`: picks somebody left behind.
- An outcome may have its own `actor`. A choice's `actor` is now also used in its label, and may have a `hint`. `{random}` and `{other}` are never the actor.
- Conditions: `actorBondMin/Max`, `anyBondMin/Max`, `noBondMin`, `resMax` (at most this much left), `actorAwake`, `asleepBeside` (somebody other than this selector is asleep), `dayMin`, `carMin/Max`, `freeSeat`, `leftBehind`, `leftClash`, `secret`. Selectors: `secret`, `left`, `clash`, `others` (everyone but the actor). Tokens: `{left}`, `{find}`, `{truth}`, `{expose}`, `{met}`, `{leftName}`, `{clash}`.
- Companion: `secret { find, truth, expose, kept, told }`, `stayed` (their line if you stay at the bridge), `noReturn: true` (cannot find you again). `ending.json`: `road`, `stayed`. `config.json`: `rations.warn` (`too`: what the second, third and later person says), `rules.because`, `rules.trust`, `rules.mutinyWarning`.

`node reference/impact.js 2000 all` compares play styles. `node reference/impact.js 40 wreck 100` replays runs from each choice and counts the ones that move somebody's odds.

## Speech

There is no narrator: people say things. Any text a player reads can be a string (shown as it is) or an array of lines, each marked with who says it:

- `"@other|you Words."` is said by the first of these who can say it. If nobody can, the line is left out. Who speaks never uses the run's random numbers, so words can change without changing a run.
- `@you` is the player. `@self`: the player, if the scene is about them. `@alone`: the player, if there is nobody else left. `@us`: the player talking to the others; left out when there is nobody to talk to, or the scene is about the player.
- `@actor`, `@other`, `@random`, `@left`, `@clash`, `@medic`: that companion, if alive. `@met`: whoever waits at the bridge (the `voice` of the matched entry in `answers`, or else the companion you left).
- A companion's id (`@walt`): only while they are in the car, during the opening, or in their own texts. A stranger's id from `speakers` in `config.json` (id: name on screen): always.
- `"# Words."` is on the screen and silent.
- `{ "if": { conditions }, "text": ... }` in place of a line: only when the conditions hold. A choice's `label` and `hint` can be a list of these too (plain words, no speaker).
- At a stop, `@other` and `@random` are people who got out, if anybody else did. An event with `"other": "asleep"` picks somebody who is asleep.
- A line that is only a token, such as `"{truth}"` or `"{stays}"`, becomes that text's own lines when it is an array.

`see` on an event or an outcome says what happens there. It is never shown. The staging looks for words in it: "ditch" (r_whiteout), "back end drops" (r_ice), "He fires" (r_checkpoint).
Sentences the game puts together itself are in `config.json`, `lines`: about one person (`{actor}`), with `other` somebody else in the car.
The ledger states what happened in a few plain words and never judges the player. Everybody uses American words (gas, truck, hood), like the signs and the map.
One marked line is one recording, named after its words without the mark. The ledger and the last page are read, never spoken: names and `line` texts take no marks.

## In Unreal

- Done: all the rules in `WRGame`; `Because` and `Road` in `WRScreen.h`; the small line above the text and the last page in `SWRHud`; the harbour
  without you when you stay (`WRDirector`). The small line and the last page are read, not spoken.
- `WRProfile` needs nothing: the result text is in `unlocks.json`, and staying at the bridge does not count as arriving.
- To do, in `WRDirector`: at camp, the person who trusts you least stands furthest away. One new set, the drawbridge; until then the Narrows plays at the roadside.
- Scenes worth staging, in order: the Narrows (friend, grudge, somebody stays, you stay, the jump), the one you left, a person stepping in front of you in a raid.
- Voices: the lists are up to date; the new lines still have to be made with `GenerateVoices.bat`.
