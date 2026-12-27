# The big scenes of the Sleeper's story

Four scenes of the rules are acted out: `WRSleeper.inl`, a part of `WRMoments.cpp`. Everything about acted scenes in general is in [moments.md](moments.md), everything about framing in [camera-guide.md](camera-guide.md). They have been seen in the block preview and, the first one, in a Blender film. **None has been seen in Unreal yet.**

| Scene | Page | Measured from | What it shows |
|---|---|---|---|
| Somebody walks off | `Act` = `h_walk`, then `h_walk/<how>` | the fire: `Path(along, aside)` is the lane into the dark | the boots that stayed, their face, how far the dark goes, the others going the same way |
| Who gets a seat | `h_seat/<page>` | the car: `G(X, Y, Z)`, on the side the others are on | what the last answer led to, then the next one who asks |
| Somebody you left comes back | event `n_left` | the fire: `Edge()` is where they stop | one too many at your fire. Whoever the Sleeper has stands still and is not cold |
| You drive back for them | event `x_found` | the front of the car: `F(X, Y, Z)` | their tracks, their back, their face |

## Pages that are not events
The first two are written by the rules, not by an event file. The page says what it shows:
- `Act`: the scene and how it goes on, `ActWho`: who it happens to.
- `ActWas`: what the last answer led to, `in:toby` or `out:toby`. It is shown first.
- `ActParas`: how many paragraphs belong to that. The lines after them wait for the next face (`FWRSequence::LateFrom`, `LateAt`).

Nothing in the picture changes the rules. A page without `Act` is shown as before.

## The dawn

`WRDawn.inl` (part of the endings) and `WRDawn.cpp`. It is shown in the endings of the table. The endings on the way (`starved`, `out_of_gas`, `abandoned`, `raided`, `killed`, `the_gap`) and `the_lamplight` have words about it in `data/ending.json` and are still only read. The place is built far away from the harbor and only while an ending plays: the sea ice, about 520 plain figures who all look the same way, up to three of your own people close enough to be known (from behind, barefoot, holding still), and the Sleeper about two kilometers out.

| Ending | Seen from | What happens |
|---|---|---|
| `arrived`, `save_a_seat`, `everybody_answers` | the ferry's rail | their own scene first, then the dawn |
| `arrived` without the glove, `one_short`, `what_you_ate` | the ferry's rail | what the marshal asks is asked at your window first |
| `one_over` | the ferry's rail | one of yours already stands outside the rail, and strangers get up and go to it; nobody is seen to fall. Toby stands on this side of it |
| `everyone_but_you` | the end of the dock | your car leaves without you, then the dawn |
| `all_home` | the ice | after the hall you stand among them |
| `mr_pell` | high above the harbor | |
| `the_ice` | the ice | you walk past them all, and a light opens under the ice |
| `by_name` | the shore road | somebody comes when you call them, and you walk away together without looking back |
| `it_sleeps` | the ice | people wake up and walk home, and it lies down again |
| `too_late` | the harbor, from above | the ferry is held fast in the ice |

- **The order never changes** (`tools/sleeper/README.md` on the model's branch): the wind stops, it rises slowly, and only when it stands do its hands part and the light shows. When it lies down again the hands close first.
- **Calling them off the ice** (`Call()`) is staged in the same place, a page at a time. The rules say what a page is: `h_call/next`, `h_call/again`, `h_call/end`, and in `ActWas` what came of the last answer (`open:`, `back:toby`, `bell:toby`, `wrong:toby`, `lost:toby`). Whoever has come back stays beside you on the next pages, whoever did not is a few steps further out. The friend who stayed with you is there too, also in the three endings after it. The talk in front of the ferry is only read.
- **The Sleeper is only data here.** `data/sleeper.json` says which parts there are, where they belong and how it lies, rises and stands. Import the parts as `/Game/Own/TheSleeper/SM_Sleeper_<Part>`; until then plain round shapes stand in. Another model needs only another file.
- **Clear air:** the fog of the storm would hide it completely, so `DawnFog` replaces it from the cut on and stays behind the page (`bDawnShown`).
- **Sound:** the endings play as a spoken page (`S.bPage`), so the cues of `sound.json` that hang on a line are heard. The call starts just after the line that says it moves, so its last note is heard while the Sleeper is up. `Tune()` counts from the same line. A new line that calls belongs in `sound.json` and in `DaCalls()`.
- **The last picture** leaves the right half free for the page. The Sleeper and whoever it is about are in the left half.

## Rules these scenes keep
- Whoever goes is gone at a cut, or walks until the picture is dark. Nobody disappears while you look.
- Whoever was told no goes back to the others and stays in the picture until the car has left.
- Sam cannot walk. They sit, and change places only at a cut.
- The others the Sleeper has (`Others`) are small, far off and never mentioned.
- When a scene has to wait for its lines, use `SayLength`, not a fixed time.

## How people walk and turn
`WRSteps.inl` looks at the whole way of everybody in a scene and gives every step a place on the ground. `PoseFeet` (`WRPoseAnim.cpp`) puts the legs there, so a foot that stands does not slide. In a turn the head goes first, then the shoulders; the hips wait for the feet. `MoGo` and `MoFace` are used as before: a turn takes at least a second for 140 degrees, corners are cut a little, and nobody walks on sideways. Kneeling, sitting and running keep their own feet.

The walk of the called, and the walk in the films, are those of recorded people (`tools/anim/record_walk.py`). The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. It may be in a game that is sold, but may not be sold by itself.

F8, "How people move in the acted scenes", turns both down to nothing.

## Coats and hands
Below the belt our coats are bound to the thighs, so a long step lifts the hem like a board and the other leg can come through. In the films that is solved: `tools/film/cloth.py` hangs the skirt of the coat on a net of cloth that the hips hold and the legs push aside. In Unreal it is not: other bone weights were tried and measured, the hem hangs right with them, but twice as many points of the lining end up inside a leg. It needs real cloth (Chaos Cloth) or bones for the skirt, both on the PC.

Hands are kept out of the coat in both: `ClearArms` (`WRPoseAnim.cpp`) moves the whole arm out from the shoulder when a hand would be inside. F8, "Hands beside the coat".

## Walks
What makes a walk hard is worked out from the place and from the rules (`WeighOn` in `WRMoments.cpp`, steps in `WRSteps.inl`, body in `PoseFeet`). F8: "How deep they walk in snow", "Tired, cold and hurt people walk like it".

| What | How it shows | What it goes by |
|---|---|---|
| Snow, 3 to 6 cm by place | feet go in and come out upwards before they go on, land nearly flat, wider apart, shorter steps, bent forward | on packed snow and loose rock knee and hip bend more and the foot lands flatter: [snowshoes](https://mountainscholar.org/handle/10217/38191), [loose rock](https://pure.psu.edu/en/publications/kinematic-strategies-for-walking-across-a-destabilizing-rock-surf/) |
| Worn out (`bTired`, very hungry, sick) | feet hardly lifted, head down, arms swing less, no step quite like the last | what changes when people tire is mostly how uneven the steps are, not how long: [firefighters](https://researchconnect.buffalo.edu/en/publications/effect-of-fatigue-and-hypohydration-on-gait-characteristics-durin/) |
| Hurt | short time on the leg that hurts, the other foot hurries past and comes down early, the body falls to that side | [antalgic gait](https://www.pubmed.gov/32644669/) |
| Cold | shoulders up, elbows bent, chin down | our own eyes; no study found |

The numbers are ours, set by eye: the studies give the direction, not the size. Nobody goes into the snow on ice, planks or floors.

## Cars on snow
`WRDrive.h` works out from nothing but where a car is how it moves on its springs: it dips when it brakes and nods back when it stands, leans out of a bend, and its tail comes round late on snow. `TickCabin` uses it for the party's car in every scene, `MoDrive` for the cars of others (`bRocks`). Wheels (`SM_Wheel_...`) turn and the front ones steer, against the slide. F8: "Dips, leans and slides as it is driven".

- Grip: about 0.2 to 0.3 of the weight on snow, 0.05 to 0.1 on ice ([distances](https://aaafrictions.ca/snow-stopping-distance/), [tyre pressure study](https://www.researchgate.net/publication/329288624_Influence_of_tire_pressure_on_the_braking_distance_when_driving_on_snow_and_asphalt)). Whatever a scene asks for, the springs never feel more than 0.4.
- People: passengers' heads go out of a bend, the driver's goes into it ([Wada and others](https://arxiv.org/pdf/1711.00747)); braking throws them forward and they come back when the car stands ([braking](https://www.frontiersin.org/articles/10.3389/fbioe.2024.1270181)). Whoever drives moves half as much, somebody asleep more and later.
- The angles are about twice the real ones, or nobody would see them at night.
- Heads and the roof: `roof` of a vehicle in `data/art.json` is the height of its ceiling over the ground (cm). The seats go down until the tallest person in a hat fits under it. Without `roof` it is 7 cm under the highest point of the body. The minivan's 163 is read off a picture, not measured.
- Shoes and the floor: `floor` of a vehicle is how high its floor is over the ground. Without it that is 30 cm, less in a low car. When a seat is too low for hanging legs, the knees come up and the feet go forward (`SeatLegs` in WRWreck.cpp, `Legs` of the sitting pose, `LegsUp` for people who act a movement in a seat). No floor has been measured yet.

## Bare feet and boots
Made by `tools/film/feet.py` (the shape in `foot.json` is from the MakeHuman base mesh, which its makers gave away under CC0) and `tools/film/boots.py`, brought into Unreal with `tools/film/import_feet.py`. Until that is done the walker keeps the boots on and the pair in the snow is made of simple shapes.

## Trying them
- In the game: F8, "Go to", "Somebody walks off". `n_left` and `x_found` are in the list of events.
- Without Unreal: [tools/moment-preview](../tools/moment-preview/README.md).
- As a film without Unreal: [tools/film](../tools/film/README.md).
