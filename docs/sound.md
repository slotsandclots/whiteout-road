# Sound

## Rules

1. The storm is always there, so its absence is the threat. When a choice is frightening, the wind is taken away, and the single sounds of the place stop too.
2. No sound hit when something appears. The picture shows it; the sound only gets quieter.
3. Speech stands at least 10 dB above everything else while somebody talks. Voices are recorded dry, and the game puts the place round them (car, room, hall).
4. Each place has a few single sounds of its own, one at a time, half a minute or more apart, from one side.
5. Nothing repeats by the clock: the music of the road plays once and then rests.
6. Sound never treats the one who is "one over" differently from the others.
7. Friendly places are wrong by being too even: every machine in the diner works, and the people in the church hall breathe in time.

## What plays where: `data/sound.json`

`places` are stages (`campfire`, `cabin`, ...), `car` for any seat in a car, and `diner` and `hall`, which only events use.

- `voice`: `car`, `room` or `hall`. Left out: outdoors, dry.
- `singles`, `every`, `vol`: the sounds that come now and then, the shortest and longest wait in seconds, and how loud.
- `wind`, `bed`, `extra`, `music`: `{"sound": "...", "vol": 1}` instead of what the game would play there, or `{"times": 0.5}` to change only the volume.

`events` go by event id: `place`, the same four loops, `hush` (the quiet, for events that are not in `IsTenseChoice`), `cues` when the event begins, `choices` for what follows each choice.
A cue is `{"on": "How many are you", "end": true, "at": 0.3, "sound": "turn", "vol": 0.9, "side": 0.3}`: 0.3 seconds after the end of the line with those words. Without `end` it counts from the start of the line, without `on` from the opening of the page. A cue whose line is not said does not play, so a cue can belong to one outcome only. With `"loop": "extra"` it changes that loop instead, and an empty `sound` ends it. `"bare": true` is for a sound that the acted scene (`WRMoments.cpp`) makes itself: the cue then plays only where the event is not acted.

Acted moments (`WRMoments.cpp`), intros (`data/intro_*.json`) and the wreck set their own sound and are not in this file. Sounds that a file in `Sfx` and the code both make come from the file.

`node reference/validate.js` checks that every sound, event, choice and line named here exists.

## Code

`WRSound.cpp` decides what is heard, `WRAudio.cpp` mixes it. Sliders are on the Sound page of the debug menu (F8).
