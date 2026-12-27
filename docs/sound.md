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

Storm, engines, skid, crash, glass, creaking metal, the ship's horn, steps in snow, creaking boards and trees, trains, the dog, the barn door, tins, the hockey rink, wipers, fire, knocks, the car door, wolves, telephone, bells, the far siren, clocks and dripping water are cut from CC0 recordings (`tools/sound/recordings/`, sources in `THIRD_PARTY.md`). Radio, engine rooms and shops, paper, cups and chairs, heart and breath are still made by `tools/sound/make_sounds.py`. The 19 original recordings are on the branch `recordings-files`, which is never merged: keep it. `tools/sound/checks/` mixes scenes outside Unreal.

## The Sleeper's tune

D A B flat F E, and it does not come home to D before the dawn. One tune, everywhere: the storm sings it, the called hum it, the music grows out of it, and it is on tapes and radios. Anything new that belongs to the Sleeper uses it (`TUNE` in `tools/sound/sleeper.py`). Never play it where a player could work out from it who has been taken: the humming of a person goes with the line that says they hum.

| File | What |
| --- | --- |
| `call_far` `call_near` `call_breath` | The Sleeper: over the horizon, close, a groan while it turns over. The cry of an animal nobody knows: real cows and lions (CC0), slowed and drawn out, the deepest of three voices, chosen by Noble. It has no notes, or it turns into an orchestra. `over` in `index.json` (0.5) is how far storm, music and all else give way while it is heard; F8, Sound, "The Sleeper's call" sets how loud it is. Always `vol` 1, and `hold` so that nobody speaks over the first cry |
| `call_dawn` | It stands up: three groans, the last and greatest at 19 seconds. For the dawn only |
| `wind_call` | The loudest storm with the tune in its gusts; replaces `wind3` in a whiteout from the second day on (`WRSound.cpp`) |
| `hum_woman` `hum_man` `hum_young` `hum_stop` `hum_door` | One person humming; broken off when somebody says their name; five people behind a door. Real humming (CC0): an old lullaby whose first three notes are ours, cut so that it goes on as our tune |
| `hum_room` `hum_shore` | Loops: a room full of people, fifty people far off |
| `m_road` `m_warm` `m_still` `m_arrival` `m_tense` | The music the game plays by itself, made again with sampled instruments |
| `m_seats` `m_walkoff` `m_return` `m_bridge` `m_dawn` `m_sleeper` | The big scenes: who gets a seat, somebody walks off, somebody comes back, the last bridge, the dawn, it is awake |
| `m_taken` `m_named` `m_hit` `m_secret` | Played once: a seat is empty, a name brought somebody back, something stands there, a page of 1911 |
| `train_slow` `train_gone` `a_train` `house_creak` `ship_groan` `rink_hit` | A freight train at walking pace, its end, one miles away; a house on a trailer; ship's timbers; a body check behind doors |
| `dog_bark` `dog_far` `dog_howl` `dog_growl` `dog_whine` | The dog |
| `steps_many` `steps_by` `barn_door` `tins` | Fifty people walking (loop); one who walks past; a barn door; tin cans on a string |
| `greenhouse` `hut` `clocks` `water_room` `crowd_shut` `tape_song` | Loops of new stops |
| `handbell` `shutter_up` `ice_under` `clocks_stop` `phone_buzz` `scissors` `frost` `radio_tune` | Single sounds of new stops and events |

Not used yet, ready for the scenes and stops that need them: `hum_stop`, `m_taken`, `m_hit`, `clocks_stop`, `frost`, `tape_song`, `dog_bark`, `dog_howl`, `dog_growl`, `steps_by`.

The endings (`WRSound.cpp`): `m_dawn` for `everybody_answers` and `by_name`, `m_sleeper` for `one_over` and `the_ice`, `m_arrival` when you are on the boat, `m_still` for the rest (`it_sleeps` and `the_names` end in quiet). `dawn` in `sound.json` does the rest for the text of every ending: the wind and the music stop on "The wind's stopped", the call stands up on the line that sees it, and the music comes back after it.

Stops that the game builds from `data/parts.json` share one entry, `built`: its cues wait for the lines of the parts (six people humming, the wet floor, the clocks, a radio that isn't plugged in). A new part with a sound needs one line there.
