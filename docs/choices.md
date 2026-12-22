# How choices matter across a run

Prototype in the reference rules and data. **Not in the C++ yet**: do not merge before the port, or `Check.bat` and the game will stop on
conditions and effects they do not know.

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

## Data

- `mark { id, text }`: writes a line on the road behind you and sets the flag `id`. `came { text, id? }`: closes it (without `id`: the mark this event answers).
- `gone { who, line }`: leaves the car alive, on the ledger. `join { who }`: gets in, off the ledger, trust -1. `stay`: you hold the bridge. `next { event }`: another event follows at once. `offLedger { name }`: takes a name off the ledger.
- Event `answers: [{ mark, flags?, text?, met? }]`: the newest unanswered mark in the list decides the extra paragraph and flags; `met` is that person's name in the ledger (`{met}`), `friend` what is said of them at the bridge (`{stays}`, `{ride}`, `{cross}`, `{lost}`, `{lostName}`). `ledger` adds to a person's entry if they already have one. `meets: "left"`: picks somebody left behind.
- An outcome may have its own `actor`. A choice's `actor` is now also used in its label, and may have a `hint`. `{random}` and `{other}` are never the actor.
- Conditions: `actorBondMin/Max`, `anyBondMin/Max`, `noBondMin`, `dayMin`, `carMin/Max`, `freeSeat`, `leftBehind`, `leftClash`, `secret`. Selectors: `secret`, `left`, `clash`, `others` (everyone but the actor). Tokens: `{left}`, `{find}`, `{truth}`, `{expose}`, `{met}`, `{leftName}`, `{clash}`.
- Companion: `secret { find, truth, expose, kept, told }`, `stayed` (their line if you stay at the bridge), `noReturn: true` (cannot find you again). `ending.json`: `road`, `stayed`. `config.json`: `rations.warn`, `rules.because`, `rules.trust`, `rules.mutinyWarning`.

`node reference/impact.js 2000 all` compares play styles. `node reference/impact.js 40 wreck 100` replays runs from each choice and counts the ones that move somebody's odds.

## What the Unreal port needs

- `WRGame`: the conditions, effects, selectors and tokens above; the lists `marks`, `behind`, and `metBehind`; `answers` and `meets` in `RunEvent`;
  outcome `actor`; labels using the choice's actor; `Starving()`, `Seats()`, `Gone()`, `Join()`, `Clash()`, `Mutinous()`; `next`; the event before arrival; `EndStayed()`.
- `WRScreen.h` and `WRCheckCommandlet`: `because` on a scene and `road` on the ending, printed as `BC:` and `RD:` like `reference/trace.js`.
- `SWRHud`: the small line at the top of a scene, and the last page. `WRProfile`: nothing (the result text is in `unlocks.json`; staying at the bridge does not count as arriving).
- `WRDirector`: at camp, the person who trusts you least stands furthest away. One new set, the drawbridge.
- Scenes worth staging, in order: the Narrows (friend, grudge, somebody stays, you stay, the jump), the one you left, a person stepping in front of you in a raid.
- Voices: new lines need `VoiceLines.bat` and `GenerateVoices.bat`.
