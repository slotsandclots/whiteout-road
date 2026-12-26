# Acted intros as data

`data/intro_<opening>.json` describes one acted intro. `WRIntro.cpp` builds it when a run of that opening starts; an opening without the file starts on its first screen.
Changing the file needs `CopyData.bat` and a restart, not a build. The Checkpoint is the first one. The Wreck has its own code (`WRWreck.cpp`).

    Play.bat -WROpening=checkpoint                    the intro
    Play.bat -WROpening=checkpoint -WRSeqFrom=36      from 36 seconds in
    Play.bat -WROpening=checkpoint -WRLowPoly         the basic-shape look, also used when a pack is missing

The log prints where every shot starts and ends (`Intro: shot 'dark' ...`).

## Places and times

Centimetres and degrees. Positions are relative to `origin`: x towards the barrier, y to the right, z up. Yaw 0 looks along x, 90 along y. Anything with `in` is relative to that car.

Shots last as long as what is said in them, so times are written relative to a shot:

| Time | Means |
| --- | --- |
| `12.5` | seconds from the start |
| `"dark"`, `"dark+1.6"` | the start of that shot, and after it |
| `"window.said-0.4"` | the end of its `talk` (or narration) |
| `"window.yes"`, `"window.yes.said+0.2"` | the start and the end of the line with the `id` `yes` |
| `"window.quiet+1"` | the end of everything said in it |
| `"ring.end"` | its cut |

## The parts

- `shots`: `talk` is what the people in it say, one line after another: `{"id": "yes", "who": "june", "text": "...", "gap": 0.6}`. `who` is a person of `data/voices.json`, `gap` the pause before it (0.4 unless it says otherwise). A stranger can borrow a voice with `voice`, and `label` is the name in the subtitle if it is not `who`'s. No `-`, `+` or `.` in an `id`. `{"line": ...}` in `talk` plays a line of `data/radio_lines.json` between them. `say` is the older way: the paragraph of the opening's `cinematic` that a narrator reads. `then` adds lines of `data/radio_lines.json` (the scene named after the opening), each `gap` seconds after the last. `lead`, `tail`, `min`: seconds before the voice, after it, and at least. `cams`: `from` and `look` are where the camera starts and ends, `mm` the lens, `focus` the distance that is sharp, `shake`, and `t` for a second camera in the same shot. `wait`, `mmTo`, `focusTo`, `focusAt`, `stop`: see `docs/camera.md`. `roll`: degrees at the start and the end. `in`: a car or prop it travels with; `from` and `look` are then relative to that, and it leans with it.
- `people`: somebody new, `like` a person of `wreck_people.json` with other clothes colours in `tint`. `hold`: a mesh in the right hand. `crew`: use the crew's own recipe for that name if there is one.
- `roads`, `rails`, `trees` (`keep`: rectangles left empty).
- `cars`: `v` is a vehicle of `art.json`. `paint`, `snow` (middle, half length, half width of the snow on its roof), `lamps` (`head`, `tail`, `cabin` in candela, `on`, `off`), `ride` (`t`, `to`, `speed`), or `keys` as for props.
- `props`: `box`, `sphere` or `cylinder`; `glow` makes one shine. With `sway` (pitch, yaw, roll) it moves in the wind around `at`, and `hang` is where its middle is from there. See below for the rest. `lights`: a spot if it has `to`, otherwise a point; `panel` shows the lamps, `mast` the pole.
- `cast`: `who`, `at`, `yaw`, seen `from` and `until`, `seat` in a car, `sit` (how high the hips are, on anything else), `wears` (small shapes on a bone; or `"shape": "model"` with a `mesh` made with the bone at its origin and x the way they face), `torch`, `coat` (basic-shape look only), `real` (left out of the basic-shape look), and what they do in `does`: `go` along points at a `speed`, `face` a direction, `move` (one from the file named in `moves`; `hold` keeps its last pose, `ready` is a time from which they wait in its first pose), `stop`, `place`. The same person may appear in several shots, as separate entries. A movement goes over into the next one in `in` seconds (0.35 unless it says otherwise). Nobody and nothing may appear or vanish inside a shot: `from`, `until` and a prop's `on` and `off` belong on a cut, and people come out of a car, from behind something or from outside the frame.
- `sounds`: `loop` on `wind`, `bed`, `extra` or `music` (an empty `sound` fades it out), or `once`. `after`: a loop that goes on over the opening's screens until day one. `weather`, `dry` (no snow inside that `car`, or inside a `box`: two corners, x y z x y z), `fades` (from, to, darkness at each end). A `weather` entry may have `haze`, the colour of the air from then on.

## Props that do more

- `shape: "group"` with an `id` is an empty holder. Anything later in the file, a person or a light too, can be `in` it: it moves, turns and disappears with it. (`in` also takes the `id` of any other prop, but a prop with a `size` stretches what hangs on it.)
- `shape: "strokes"`: writing or cracks. `lines` are rows of [right, up] points as the reader sees them, on a surface that faces the prop's x; `wide`, `thick`; `grow`: [from, to] draws them one after another.
- `shape: "art"`: `slot` of `art.json`, `high` centimetres high. Nothing appears if it is not on this machine.
- `shape: "model"`: `mesh` is one of our own models, as big as it was made. With `surface` (and `tile`) it takes that surface instead of its own.
- `shape: "puff"`: soft powder or smoke that always faces the camera. `size` is [width, height], with `color` and `opacity`; `keys` move and grow it. Use a few large ones, not many small ones: each is see-through and costs drawing time.
- `kits` holds named lists of props; `kit` places one. `repeat`: [how many, [step], rows, [step]]. `shade`: 0.2 varies the colour by up to a fifth from copy to copy.
- `surface`: a material slot of `art.json` such as `snow_ground`, with `tile`.
- `keys`: `t`, and any of `at`, `rot` (pitch, yaw, roll) and `scale` (times its own size). What a key leaves out stays as it was. Keep keys inside their shot (`shot.end` helps): the log warns when one lands before the key written above it. Before the first key it is where the first key says. `ease` is how it gets to that key: smooth, `linear`, or `fall` (faster and faster).
- `swing`: `rot` degrees to either side, `every` so many seconds, `phase`.
- `levels`: [[time, factor], ...] dims a light, a car's lamps or a glowing prop; `flicker`: 0 to 1; `phase`, so that a lamp and its light flicker together.

## Sounds of its own

`make`: a name, then `len`, `peak`, `loop`, and `layers` added together. A layer is a tone (`hz`, or [start, end]; `harm`: how many overtones) or noise (`noise`: any number), filtered by `low` and `high`, and shaped by `at` (delay), `len`, `in` (attack), `fade` (how fast it dies), `beat` ([times a second, depth]) and `vol`. They are made when the intro is built, so there is no file to ship.

## Using a set without an intro

`AWRDirector::BuildSet(J, Land, bReal, Named)` builds only the `roads`, `rails`, `trees`, `cars`, `props` (with their `kits`) and `lights` of a block like this under a group. It has no timeline: everything in the block is there and lit, whatever its `on` and `off` say, and nothing moves, flickers or dims.

## Movements

A movement may have `toeL` and `toeR`, which way a foot points in degrees, for somebody who steps round (`step_round`). People never turn on the spot by `face` where it can be seen: use such a movement.

`data/moves_<opening>.json`, in the format of `data/moves.json`. The Checkpoint's are written by `tools/anim/make_intro_moves.py`.
`python3 tools/anim/check_game_moves.py data/moves_checkpoint.json --draw out.png` checks and draws them without Unreal.

- `finish` on a box, sphere or cylinder says what it is made of: `paint`, `metal`, `wood`, `snow`, `plaster`, `cloth`, `rubber`, `skin`, `tile`, `card`. It only shows with the new picture (docs/rendering.md); without it the game guesses.
