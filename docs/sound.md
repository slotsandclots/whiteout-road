# Sound

## Rules

1. The storm is always there, so its absence is the threat. When something is frightening, the wind is taken away, and the single sounds of the place stop too. It starts on the line that makes it so, not when the page opens, and most of the time no low tone comes with it: the same signal every time would be a warning.
2. No sound hit when something appears. The picture shows it; the sound only gets quieter. In an acted scene the quiet begins with the picture that shows it (`Hush` in WRMoments.cpp). It must not become a warning: the depth differs, some threats come in full storm (`depth` 0), and it also goes quiet a few times when nothing is wrong.
3. Speech stands at least 10 dB above everything else while somebody talks. Voices are recorded dry, and the game puts the place round them (car, room, hall, open air): first echoes, less top and less level with the distance from the camera. The storm gives way to speech slowly and only by half; a bed that jumps out of the way of every line sounds like a studio.
4. Each place has a few single sounds of its own, one at a time, half a minute or more apart, from one side.
5. Nothing repeats by the clock: the music of the road plays once and then rests.
6. Sound never treats the one who is "one over" differently from the others.
7. Friendly places are wrong by being too even: every machine in the diner works, and the people in the church hall breathe in time.

## What plays where: `data/sound.json`

`places` are stages (`campfire`, `cabin`, ...), `car` for any seat in a car, and `diner` and `hall`, which only events use.

- `voice`: `car`, `bus`, `room` or `hall`. Left out: outdoors.
- `singles`, `every`, `vol`: the sounds that come now and then, the shortest and longest wait in seconds, and how loud.
- `wind`, `bed`, `extra`, `music`: `{"sound": "...", "vol": 1}` instead of what the game would play there, or `{"times": 0.5}` to change only the volume.

`endings` go by the id of an acted ending and then by a moment of its scene, which `Cues()` in WREndings.inl calls by name (`deck`, `pier`, `line`, `empty`, `look`); `at` counts from that moment. The page behind the scene keeps the air of its last picture. The deck of `everybody_answers` has no wind at all: keep that for this place.

`events` go by event id: `place`, the same four loops, `quiet` (`on`: the line that takes the storm away; `at`: seconds after that line starts; `depth`: how much of the storm goes, 0 to 1; `dread`: how much of the low tone comes with it, 0 to 1), `after` (the place that is heard once the acted outcome is over), `cues` when the event begins, `choices` for what follows each choice.
A cue is `{"on": "How many are you", "end": true, "at": 0.3, "sound": "turn", "vol": 0.9, "side": 0.3}`: 0.3 seconds after the end of the line with those words. Without `end` it counts from the start of the line, without `on` from the opening of the page. A cue whose line is not said does not play, so a cue can belong to one outcome only. `hold` keeps the line on screen that much longer, so that the sound is heard before the next one. `alone` is the line to wait for when the player has nobody with them. With `"loop": "extra"` it changes that loop until the next page, and an empty `sound` ends it; without `on` and with `at` 0 it is already so when the text begins. `"bare": true` is for a sound that the acted scene (`WRMoments.cpp`) makes itself: the cue then plays only where the event is not acted.

Acted moments (`WRMoments.cpp`), intros (`data/intro_*.json`) and the wreck set their own sound and are not in this file. Sounds that a file in `Sfx` and the code both make come from the file.

`node reference/validate.js` checks that every sound, event, choice and line named here exists, that somebody who is alone hears each cue, and that every sound the code plays is there.

## Code

`WRSound.cpp` decides what is heard, `WRAudio.cpp` mixes it. Sliders are on the Sound page of the debug menu (F8).

## Where the sounds come from

Storm, engines, skid, crash, glass, creaking metal and the ship's horn are cut from CC0 recordings (`tools/sound/recordings/`, sources in `THIRD_PARTY.md`). Steps, wipers, doors, radio, rooms, single sounds and music are still made by `tools/sound/make_sounds.py`. The 19 original recordings are on the branch `recordings-files`, which is never merged: keep it. `tools/sound/checks/` mixes scenes outside Unreal.
