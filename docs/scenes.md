# The realistic scenes

`data/scenes.json` says where everything stands in the realistic version of a playable scene, how it is lit and from
where it is filmed. `WRScenes.cpp` builds it. People, vehicles, road and pines come from the same packs as the wreck
(see ART.md). After changing the file run `CopyData.bat` and restart; no build is needed.

**The two looks are never mixed.** A scene gets its realistic look only if every asset it names is on the machine and
every person of the game has a recipe in `wreck_people.json` or `crew_people.json`. Otherwise that whole scene keeps its
low-poly look, and the log says why (`Art:` lines). `"on": false` keeps a scene low-poly by choice.

Everything is built before the first screen and only shown or hidden afterwards, so nothing appears while it is watched.

## Units

Centimetres, counted from the origin of the stage. X is forward along the road, Y to the right, Z up. Yaw 0 looks along
X, 90 along Y. Unreal is left-handed: a camera that looks along +Y has +X on its left.

## `cars`

`name: { "like": <vehicle in art.json>, "paint": [r, g, b] }`. A vehicle of the wreck in another colour. Several are
stand-ins with the wrong body, because no pack has the right one: hatchback, estate. The ambulance, hearse, snowcat, snowplow and tent are our
own models with recipes in `art.json` (see `tools/vehicles/README.md`).

## `scenes`

One entry for each stage (`campfire`, `roadside`, `car_interior`, `cabin`, `town_street`, `coast`), and one for each place the low-poly look does
not have: the openings `checkpoint` and `iceroad`, and `night_car`.

| Field | Meaning |
| --- | --- |
| `on` | use the realistic look |
| `nofield` | there is no snowfield under this place: what is built is its ground (the last bridge, over water) |
| `moon`, `exposure` | strength of the moon; camera exposure |
| `day` | how much of the daylight gets here in the morning, on the road and at a stop, 0 to 1. Left out: 1, and 0.6 for a place with `dry` rooms. Everything else in the list is the light of the night (`docs/rendering.md`, Day and night) |
| `haze`, `moonfrom`, `moontint` | colour of the air; `[pitch, yaw]` and colour of the moon, or of the first daylight at the harbour |
| `fill` | `[pitch, yaw, strength]` of the cold light that touches only people and vehicles, without shadows |
| `car` | the party's own car: `at`, `yaw`, strength of its `lamps` and `cabin` light (0 is off), `shadows` from its headlights. A vehicle longer than a van moves back by itself so that its front stays where the van's is |
| `seated` | people are in the car |
| `origin` | a place of its own, built at this point of the world. With `opening`, that opening plays here until the first morning, instead of on the stage its file names |
| `until` | for a room: the car is not in it, and the opening leaves it when they go to the car (`car`), when the opening's choice has been made (`choice`) or already when it is put to them (`dilemma`). After an acted intro the room starts on the opening's second page |
| `then` | for a room: the scene the opening goes on in when it leaves the room, if not the stage its file names |
| `only` | only these companions are here; the others are out of sight |
| `nobodies` | whoever dies here is gone, no body stays (the lake) |
| `long` | the same scene with a vehicle as long as the snowplow: its own `car` (`at`, `yaw`) and `shots`. Its seats are high and far ahead of its middle, so the ordinary cameras miss them |
| `playerseat` | the player sits in a wrecked vehicle: `at` of the hips, `yaw`, `pitch`, `roll` |
| `sound` | `wind` (below 1: how much of it is heard inside), `loop` with `vol`, and `calls`: sounds that come back `every` so many seconds, with `who` only until that person is freed |
| `before` | things written like `set` that are here only until the opening's choice is made (the coffin) |
| `dry` | boxes (two corners, `x y z x y z`) where no snow falls |
| `set` | roads, cars, props and lights written like the set of an intro (`docs/intro-format.md`), without times. `flicker`, `phase` and `swing` work here too, and `stutter`: a lamp or glowing shape nearly goes out for half a second every so many seconds |
| `pinned` | somebody who is caught, until they are freed: `at` is where the hips of the one lying there are, `seat` where the hips of the one in a wrecked vehicle are; `yaw`, `pitch`; `move` and `moveAt` for another pose than the end of the wave |
| `player` | where the player stands. The event sequences are placed around this spot |
| `spots` | where the others stand, in order. With `sit` (height of the seat) and `yaw` that person sits; with `yaw` alone they keep facing that way; `move` is a movement from `data/moves*.json` they do there, and with `moveAt` they stay at that second of it; `mirror` swaps left and right. A third number in `at` is the height of the floor; `pitch` and `roll` lean somebody on a tilted floor, who then does not turn. After the opening the spots go, in this order, to those who are present |
| `wayin` | `[x, y]`, the direction the strangers come from at night |
| `shots` | cameras: `from`, `look`, `fov`. The first is the wide one, the second is for a vignette, the third for every screen that is a scene (so also the first one after an intro), the fourth takes turns with the first. The game tilts each of them down by 0.12 of its `fov` to leave room for the text: aim that much higher, or heads are cut off |
| `voices` | a picture of its own for whoever speaks: `who`, `from`, `look`, `fov`. Used while they cannot be seen; with `always` every time; with `pinned` also as long as they are trapped here |
| `watched` | one more camera, far out where strangers come from, for the frightening choices (`docs/camera.md`). Pines between it and the people are left out by themselves; walls and vehicles are not |
| `roads`, `rails` | stretches of road and guard rail, `from` and `to` |
| `trees` | random pines in `area`, none inside a `keep` box or within `r` of a `clear` line |
| `buildings` | houses, see below |
| `snow` | one piece, or a list of pieces, of the shaped snow around the people: `flat` places and `trails` of footprints |
| `crowd` | people who are only there: `who`, `at`, `yaw`, and `move` with `moveAt` for a pose; with `before` they are gone once the opening's choice is made |
| `fires` | `logs` width (60 or less: no logs, for a drum), height `z`, light `cd`, and `flames` as `[x, y, width, height]` |
| `rocks`, `bags`, `vehicles`, `lights` | things that stand there. A rock with `seat` is raised or sunk to that height. A vehicle with `own` is one the party can take: then their car stands in its place. A vehicle can have `z`, `pitch`, `roll` and `lamps` |
| `scroll` | the drive: `tiles` pieces of road (15.4 m each) with `trees` trees that go by at `speed`; `back` is the share of them behind the car. It never ends: a piece that has gone by comes again far ahead with new trees, which rise and sink slowly at both ends |

Somebody who is caught (`needsFreed`) and has no `pinned` place is out of sight until they are freed. They, and whoever
is pulled free, get to their spot while the picture is black.

Whoever dies stays where they fell until the others go somewhere else or another day comes.

## The rooms of the Avalanche, Hospital and Funeral, and the lake of the Ice Road

`tools/scenes/make_rooms.py` writes these four scenes: the last place of each acted intro as its last picture leaves it,
with everybody in the pose of that moment. Do not edit them by hand. After a change to one of those intros, run it again.
Where the player stands and the cameras are in the script.

## `buildings`

`WRBuildings.cpp` makes them: walls drawn by one shader in centimetres, with solid roofs, corners and doors.

| Field | Meaning |
| --- | --- |
| `at`, `yaw` | the middle of the house; the way its front faces |
| `size` | along the front, front to back, height of the walls |
| `of`, `color`, `trim` | `logs`, `boards`, `brick`, `plaster` or `steel`; colour of the wall, and of frames and corners |
| `windows` | `[columns, rows, width, height, height of the sill]`, on the front only |
| `lit` | how many of the windows have light, 0 to 1; `seed` changes which |
| `z`, `drift` | how high it starts (a ship's upper deck); how much snow lies against the wall, 0 to 1 |
| `gable`, `chimney`, `porch` | height of a pitched roof (none: flat); a chimney; how deep a porch is |
| `door` | `y` along the front. With `open` the light of the room falls out: `cd`, `cone`, `aim`, `pitch` |

A building with `"in": "<id>"` hangs on the prop group with that id and moves with it (the ferry at `coast`).

## `nights`

Which scene shows which shelter (`camps` in `config.json`). In the car it is `night_car`: parked under the pines, no
fire, almost dark unless the heater runs. Only sleeping outside keeps the camp fire.

## `sites`

The scavenging walks (`WRWalk.cpp`) in the same look. The game lays them out itself; `"on": false` keeps them low-poly.
`watcher` is somebody from `crew_people.json` who stands beside a tree outside the fence at about half the sites. Their eyes
follow the player. Looked at for two seconds, or come close to, they turn and walk off into the snow, and stand somewhere
else later. They never come in. Leave it out for no watcher.

## How people move on a stage

`WRStaging.cpp`. Nobody changes place or direction because the text goes on. They look first; if that takes more than 45
degrees, the feet follow, one step after the other. Whoever is hurt holds their arm. `tools/anim/make_scene_moves.py`
writes the movements that belong to spots.

## `crew_people.json`

`name: { "like": <person in wreck_people.json>, "tint": { <part>: [r, g, b] }, "hair": { "melanin", "white" } }`: the same
body in other clothes and with other hair.

## What still has no realistic version

- Places: the Avalanche, Hospital and Funeral openings play in the room their intro ends in until the car, then outside at
  the cabin and in the town. The hospital's basement and garage and the lodge's garage are only told.
- Things: a child, a wolf (only eyes in the dark), a tent (an army truck stands there instead), winter
  coats.

## Our own rooms
`diner` (The Lamplight Diner) is modelled by us in Blender, see `tools/rooms/README.md`. Its models must be imported on the
PC before it shows; without them the diner keeps its plain set of boxes. Not compiled or seen in Unreal yet. `export.py` writes the scene, so
change it in `tools/rooms/diner.py` (`GAME_LIGHTS`, `place`), not in the JSON.
