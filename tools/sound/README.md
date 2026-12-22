# Sound

`make_sounds.py` makes every storm, engine, step, crash and piece of music in the game out of noise and sines. No recordings, so no licences.
It needs Python with numpy and scipy (`pip install numpy scipy`); the game itself does not, because the files are in the repository.

    python tools/sound/make_sounds.py                 all of them, about a minute
    python tools/sound/make_sounds.py crash_bus wind3   only these

Out come `WhiteoutRoad/Content/Audio/Sfx/<name>.wav` (mono IMA ADPCM, about 9 MB together) and `index.json`, which says how loud (`gain`) and how wide each one is played.
The same script always makes the same sounds.

One sound is not made here: `di_laugh` is acted laughter from the voice tool, put together by `mix_laugh.py`. `make_sounds.py` leaves it alone.

`synth.py` holds the building blocks. Loops are built on a circle, so they close without a seam.

| Kind | `level` in `@sound(name, level, wide, loop)` |
| --- | --- |
| Loop | how loud it is on average, in dBFS. Speech is about -17 |
| Single sound | its loudest moment, 0 to 1 |

Where each sound is heard is `data/sound.json`; the rules are in `docs/sound.md`.
A real recording can replace any of them: put a mono WAV (16-bit PCM or IMA ADPCM) of the same name in `Sfx` and set its `gain` in `index.json`. Note where it came from in `THIRD_PARTY.md`, and leave its name out when running the script.
