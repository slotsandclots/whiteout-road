# Sound

Five scripts fill the same folder:

- `recordings/cut.py` cuts the storms, engines, crashes, glass, creaking metal, the ship's horn, doors, bells, fire, wolves, clocks and other everyday things from real recordings, all CC0. `recordings/list.json` names them and `recordings/fetch.ps1` downloads them (about 70 MB, not in the repository). They must be 32 kHz mono wav: `ffmpeg -i x.wav -ac 1 -ar 32000 out/x.wav`.
- `sleeper.py` makes the Sleeper's call out of real cows and lions, and the humming out of real people humming (needs scipy and ffmpeg; the CC0 recordings are in the project files, `sound/recordings/cc0-3` to `cc0-5`).
- `music.py` plays the music with sampled instruments (needs `mido`, `fluidsynth` and `fluid-soundfont-gm`; on Ubuntu both come from apt).
- `places.py` makes the sounds of the new stops and events.
- `make_sounds.py` makes everything else, for now, out of noise and sines.

It needs Python with numpy and scipy (`pip install numpy scipy`); the game itself does not, because the files are in the repository.

    python tools/sound/make_sounds.py                 all of them, about a minute
    python tools/sound/make_sounds.py belt cup    only these

Out come `WhiteoutRoad/Content/Audio/Sfx/<name>.wav` (mono IMA ADPCM, about 9 MB together) and `index.json`, which says how loud (`gain`) and how wide each one is played.
The same script always makes the same sounds.

`di_laugh` is made by neither script. It is acted laughter from the voice tool, put together by `mix_laugh.py`. `make_sounds.py` leaves alone what it does not make.

`synth.py` holds the building blocks. Loops are built on a circle, so they close without a seam.

| Kind | `level` in `@sound(name, level, wide, loop)` |
| --- | --- |
| Loop | how loud it is on average, in dBFS. Speech is about -17 |
| Single sound | its loudest moment, 0 to 1 |

Where each sound is heard is `data/sound.json`; the rules are in `docs/sound.md`.
A real recording can replace any of them: put a mono WAV (16-bit PCM or IMA ADPCM) of the same name in `Sfx` and set its `gain` in `index.json`. Note where it came from in `THIRD_PARTY.md`, and leave its name out when running the script.
