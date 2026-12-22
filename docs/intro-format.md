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
| `"window.said-0.4"` | the end of its narration |
| `"window.quiet+1"` | the end of everything said in it |
| `"ring.end"` | its cut |

## The parts

- `shots`: `say` is the paragraph of the opening's `cinematic` it speaks. `then` adds lines of `data/radio_lines.json` (the scene named after the opening), each `gap` seconds after the last. `lead`, `tail`, `min`: seconds before the voice, after it, and at least. `cams`: `from` and `look` are where the camera starts and ends, `mm` the lens, `focus` the distance that is sharp, `shake`, and `t` for a second camera in the same shot.
- `people`: somebody new, `like` a person of `wreck_people.json` with other clothes colours in `tint`.
- `roads`, `rails`, `trees` (`keep`: rectangles left empty).
- `cars`: `v` is a vehicle of `art.json`. `paint`, `snow` (middle, half length, half width of the snow on its roof), `lamps` (`head`, `tail`, `cabin` in candela, `on`, `off`), `ride` (`t`, `to`, `speed`).
- `props`: `box`, `sphere` or `cylinder`. With `sway` (pitch, yaw, roll) it moves in the wind around `at`, and `hang` is where its middle is from there. `lights`: a spot if it has `to`, otherwise a point; `panel` shows the lamps, `mast` the pole.
- `cast`: `who`, `at`, `yaw`, seen `from` and `until`, `seat` in a car, `wears` (small shapes on a bone), `torch`, `coat` (basic-shape look only), `real` (left out of the basic-shape look), and what they do in `does`: `go` along points at a `speed`, `face` a direction, `move` (one from the file named in `moves`; `hold` keeps its last pose, `ready` is a time from which they wait in its first pose), `stop`, `place`. The same person may appear in several shots, as separate entries. Nobody and nothing may appear or vanish inside a shot: `from`, `until` and a prop's `on` and `off` belong on a cut, and people come out of a car, from behind something or from outside the frame.
- `sounds`: `loop` on `wind`, `bed`, `extra` or `music` (an empty `sound` fades it out), or `once`. `after`: a loop that goes on over the opening's screens until day one. `weather`, `dry` (no snow inside that car), `fades` (from, to, darkness at each end).

## Using a set without an intro

`AWRDirector::BuildSet(J, Land, bReal, Named)` builds only the `roads`, `rails`, `trees`, `cars`, `props` and `lights` of a block like this under a group. It has no timeline: everything in the block is there and lit, whatever its `on` and `off` say.

## Movements

A movement may have `toeL` and `toeR`, which way a foot points in degrees, for somebody who steps round (`step_round`). People never turn on the spot by `face` where it can be seen: use such a movement.


`data/moves_<opening>.json`, in the format of `data/moves.json`. The Checkpoint's are written by `tools/anim/make_intro_moves.py`.
`python3 tools/anim/check_game_moves.py data/moves_checkpoint.json --draw out.png` checks and draws them without Unreal.
