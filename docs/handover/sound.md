# Sound: handover

As of Dec 23 2026, 00:15 UTC. Written by the sound thread. Everything is in `wip/second-build`, except the small closing branch `wip/sound-handover` (667318d, PR 89: documentation and a test tool, no game code). It is safe to merge.

Sound is not on Noble's list of areas that go to Codex. It is written down here because every scene depends on it.

## State, kept apart

| Piece | Implemented | Compiled in Unreal | Checked outside Unreal | Heard and approved by Noble |
| --- | --- | --- | --- | --- |
| Sound system: places, silence, cues, choices (PR 33, 39, 41, 50) | yes | yes, in 5690683 | cue timing for normal, clicked and skipped text; rules check | not judged; only samples mixed outside the game were made |
| Breaking glass, computer-made (PR 58) | yes, now replaced | yes, in 5690683 | level, sound tagger | yes: "Crash 1 heavy pieces is good" |
| Ending sounds (PR 67) | yes | yes, in 5690683 | mixed scenes | not judged |
| Voices placed in car, bus, room, hall, open air; distance (PR 70) | yes | yes, in 5690683 | levels in every place at 1.6 and 6 m | heard only as part of the crash sample |
| Real recordings for storm, engines, skid, crash, glass, creaks, horn (PR 84) | yes | **no** (05d6ed7 is newer than the last compiled version) | mixed scenes, nothing clips, tagger | crash: "Crash is okay". Storm, car and horn: no answer yet |
| Walt's "Hold on" (PR 88, voices thread) | yes | **no** | in the mix | the take was picked, but "needs to be rougher" |

**No sound recorded from the running game has been checked by the sound thread.** Nobody who worked on this can hear; they measured. Only Noble's ear counts.

Noble in full: "Crash sound with glass breaking sounds more like jingling than glass shattering" (before PR 58); "Still sounds somewhat "AI" and not natural" and, asked what, "Everything really" (before the recordings); "Crash is okay, the "hold on, everybody" voice sounds too mechanical and not panicky enough" (after the recordings).

## How it works

- `WhiteoutRoad/Source/WhiteoutRoad/WRSound.cpp` decides what is heard, once per page and once per spoken line. `WRAudio.cpp/.h` mixes it: four looping channels (wind, bed, extra, music), single sounds, one voice. Sounds are plain wav files that the game reads itself; they are **not** Unreal assets, so there is nothing to import.
- `data/sound.json`: the sounds of places, events, choices and endings. The copy in `WhiteoutRoad/Content/Data/` must be identical (`CopyData.bat`).
- Cues hang on the **words of a spoken line**. Whoever changes event text can break one; `node reference/validate.js` finds it.
- Acted scenes make their own sound in code: `WRMoments.cpp` (`Hush(T)` starts the silence with the picture that shows the threat), `WREndings.inl` (`Cues(T, TEXT("mark"))` calls moments named in `sound.json`), `WRWreck.cpp`, `WRBridge.inl`, nights in `WRNights*.inl`. The five other openings have a `sounds` list in `data/intro_*.json`, timed to their shots.
- **If a cut moves, its sound must move with it.** In the wreck film: skid at `Slide0`, bank at `Bump`, `crash_bus` at `Hit - 0.1` (the file starts with 0.1 s of silence, and the blow must land on the cut to the inside), `ring` at `Black + 0.15`. `crash_bus` is 8 s long.
- Voices are recorded dry and mono. `PutInRoom` in `WRAudio.cpp` adds the place; `VoicePan` in `WRWreck.cpp` gives side and distance from the camera. A new set needs `"voice"` in its place in `sound.json` (`car`, `bus`, `room`, `hall`; left out means outdoors) or `SetVoiceRoom` in an acted scene.
- The new storm (`WRStorm.cpp`, PR 77) moves the wind's loudness with the gusts and calms the picture when the silence starts (`bHush`).
- Debug menu F8, Sound page: every channel, `sound.duck` (how far other sound gives way to speech), `sound.place`, silence, low music, heartbeat.
- `-WRSoundTrack=<file.wav>` writes the sound of a run, for films.

The rules are in `docs/sound.md`. The main one: the storm is always there, so taking it away is the threat. No hit when something appears. Nothing may hint who is "one over". This is Claude's idea, and Noble has not judged it.

## Making and changing sounds

- 73 files, 10.5 MB: `WhiteoutRoad/Content/Audio/Sfx/`; `index.json` there holds loudness and width.
- From recordings: `python3 tools/sound/recordings/cut.py <folder with 32 kHz mono wav> [names]` makes `bus drive idle skid bank crash_bus settle a_metal a_metal2 a_metal3 ring crash glass horn wind1 wind2 wind3 wind_car`.
- Still computer-made: `python3 tools/sound/make_sounds.py [names]` makes steps, wipers, doors, radio, rooms, trees and boards, ship's engine, music. `di_laugh` is acted (`mix_laugh.py`).
- About twenty more are made in C++ when the game starts, for one scene each: names with `in_`, `mo_`, `br_` (`Audio->Add` in `WRIntro.cpp`, `WRMoments.cpp`, `WRBridge.inl`) and the `av_` sounds described in the opening's own data file. A wav of the same name in `Sfx` replaces them.
- Needs Python with numpy and scipy, and ffmpeg to convert. The game needs none of it.
- Scenes outside Unreal: `sh tools/sound/checks/run.sh crash quiet` (needs g++), on `wip/sound-handover`.

## Recordings, sources and licences

- The 19 originals (69.7 MB) are on the branch **`recordings-files` (b2e1633)**. It is never merged. **Keep it.** They are not on the PC.
- All are CC0, free for a sold game and without credit: USC Cinema and Sunset Editorial sound libraries on archive.org, and BigSoundBank. The list is in `tools/sound/recordings/list.json`, the sources in `THIRD_PARTY.md`.
- `belly.wav` and `windows.wav` begin with somebody saying the title. Never use their first seconds.
- Nothing has cost money.

## Known problems

- PR 84 is not compiled. The C++ change is small (`WRWreck.cpp`, sound cues only).
- The sound tagger often takes the new storm for the sea. Noble was asked whether it sounds like waves and has not answered.
- `ring` and the creaks are quiet and may drown in the storm. Not heard in play.
- The wreck film's sound was fitted to the cut of 5690683 on paper and never heard with the picture.
- Samples outside the game have different timing from the game.

## Outstanding

1. After the next build, listen to the wreck film from the slide until ten seconds after the crash, to half a minute of driving, and to the checks in `docs/pc-queue.md`, step 10.
2. Get Noble's answer on the storm, car and horn.
3. Five more recordings: snow steps, car door, car interior, ferry deck, creaking metal door (about 16 MB, CC0, BigSoundBank sounds 2890, 1524, 0505, 0697, 0616). Noble approved the download on Dec 22, 20:12 UTC, but it was stopped for this handover. **Not downloaded, as far as the sound thread knows.** List: `tools/sound/recordings/list-2.json`; command: end of `docs/pc-queue.md`.
4. With them, replace steps, doors, car interior and ferry. Then the rest of the computer-made sounds.
5. Remix the crash sample when the rougher shout and the other new wreck voices exist.

## What failed, and why

- Sounds made from noise and sines: Noble heard them as artificial. Breaking glass out of a few clean notes sounds like keys; many short clashing pieces work better.
- A real storm in trees alone sounds like the sea. It is now mostly wind recorded from inside a house, with a wind machine and a little of the trees.
- Pushing the storm down by 10 dB for every line sounded like a studio. It now gives way by half, slowly.
- One long flat crash: without a short, hard blow and a dip after it, nobody hears how hard it was.
- Sonniss was left out because it is one 7.5 GB bundle, USF ClipAudio because it forbids commercial use.

## Where things are

- Samples page: https://claude.ai/artifact/7QnwjcHGU1fVhLdX3N2twd (private to Noble).
- Project files: `sound/samples/` (MP3), `sound/recordings/` (list with links, smaller copies of the originals), `sound/checks/`. Reviews: `reviews/round-4/sound-2.md`.
- Old branches `wip/horror-sound`, `wip/sound-fixes`, `wip/hall-sound`, `wip/glass`, `wip/ending-sound`, `wip/diner-laugh`, `wip/voice-place`, `wip/recordings` and `wip/recordings-2` are all contained in `wip/second-build`.
