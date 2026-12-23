# Voices: handover

State on 23 December 2026, 00:20 UTC. Nothing is being recorded. No voice work is waiting to be merged.

Words used here: **merged** means it is in `wip/second-build`; **measured** means checked by a script (loudness, length, words, pitch); **heard** means Noble listened to it. The Claude thread that made the voices cannot hear. Unless this file says "heard", nobody has listened.

Noble gave voices to Codex on December 23, 01:51 UTC ("Yes Codex rakes over voicing too"). The dialogue is being rewritten for a new story, so ask Noble for the current text before recording more.

## Where things stand

| Item | State |
| --- | --- |
| Wreck opening: 27 files for the film (22 spoken, 5 radio) and 35 lines of play | Recorded with Qwen, merged (PRs 68, 75, 88), measured. These versions have not been approved, apart from the voices named below. |
| Toby's voice | **Approved** by Noble. His 4 film lines and 1 line of play are merged. |
| Walt's "Hold on! Everybody, hold on!" | Take 1 picked by Noble, "needs to be rougher". Merged as a stand-in. |
| The natural way of recording (one step) | Noble: "better". Only Walt's shout in the game was made this way. All other wreck lines still use the older two-step way. |
| The whole wreck scene in the natural way, with 30 rougher "Hold on" takes | **Prepared, not recorded.** The list is `scene.json`. It never reached the PC. |
| All other lines of the game | **No voice.** Of the 3,480 lines in `data/voice_lines.csv`, only 35 have a file, all in the wreck. The game shows the others as timed subtitles. |
| 16 lines of the other openings in `Audio/Radio` (avalanche, checkpoint, funeral, hospital, ice road) | Old placeholder voices (Kokoro), merged. |
| 831 other files in `Audio/VO` (769 of them the removed narrator, about 60 MB) | Belong to text the game no longer has. The game doesn't use them. Kept, because nothing was to be deleted. |
| Laughter in the diner | `di_laugh` in `Audio/Sfx` is mixed from Qwen takes L1a_2, L2a_2, L3b_1, L4b_3 and L5b_3. Keep these. |

The full recording is **on hold**: Noble was to hear the whole wreck scene first. The size of it: about 15,000 files and 600,000 characters, because the 17 companions, and for some lines the player too, each record every line they share. About 3,600 of the files belong to lines with few speakers. The earlier estimate was 22 hours with one try per line in two steps.

One new line is known to have no recording: Holt's "Who's alive" in the Checkpoint opening, changed in PR 85.

## What Noble said (22 December, times in UTC)

- 03:21: "Hire a sound artist and some voice actors. I mean, like generative voice actors."
- 03:28: "Download Qwen but let me point to where you install it". The folder is `F:\Whiteout Road\_voices`.
- 03:59, on the first try: "the voices still somewhat mechanical make it sound softer"
- 16:30, after hearing the softer try: "actually now that I hear it I think the first pass is better". Then: "no first qwen voices, can you make it give it more enthusiasm?"
- 16:50, on the livelier version: "good"
- 18:07, on the wreck film with the old voices: "Toby sounds like a grown man"
- 19:15, on the livelier voices in the sound samples: "Still sounds somewhat "AI" and not natural", and about which part: "Everything really" (voices and effects)
- 19:27, on Toby's second voice: "Toby sounds like a girl not a boy"
- 19:48, picking Toby's voice: "0:22". That is number 4 in `toby-new-voices.mp3`, called `toby_d2`: soft and shy.
- 20:07: "Crash is okay, the "hold on, everybody" voice sounds too mechanical and not panicky enough"
- 20:15, on old against new: "better"
- 20:19, on three panicked takes: "I like one, needs to be rougher."

Rules that follow from this: no narrator, only characters speak. Toby is 15 and must sound like a boy whose voice has just broken. American accents. Nothing in a voice or a direction may hint at who is "one over".

"More enthusiasm" was read as more energy and emotion, not more cheerfulness. "Better" was read as: record this way from now on, but it doesn't sound real yet. Both are Claude's readings.

## The voice maker

**Qwen3-TTS**, free, runs on Noble's PC only. It is in `F:\Whiteout Road\_voices` (15 to 16 GB, ignored by git): `env` (Python 3.12, PyTorch 2.8.0 for CUDA 12.6, qwen-tts 0.1.1) and `models` with two models:

- `Qwen3-TTS-12Hz-1.7B-VoiceDesign` acts a line from a written direction and a description of the voice. It invents a slightly different voice each time.
- `Qwen3-TTS-12Hz-1.7B-Base` copies a voice from a recording.

`install-qwen.ps1` installs it again. The download is about 12 GB, so ask Noble first.

`record.py` records a list of lines:

    cd "F:\Whiteout Road\_voices"
    env\Scripts\python.exe record.py --folder "F:\Whiteout Road\_voices" --lines scene.json --refs "F:\Whiteout Road\_voices\refs" --out "F:\Whiteout Road\_voices\scene" --takes 10 --all-takes

- **One step (`"direct": true` in a job):** VoiceDesign acts the line and that take is used. This is the way Noble called "better".
- **Two steps (without `direct`):** Base then speaks the acted line again in the person's fixed voice, `refs/<who>.wav`. The person stays steadier, but by measurement about a third of the breath sound is lost and the pauses get shorter.
- A job has `id`, `who`, `voice_text` (who they are), `direction` (what is happening), `text` and `dbfs` (loudness). Describe the moment, not an emotion, and write small stumbles into `text`. The stumbles are only in the recording; the subtitle keeps the clean line.
- It writes `acted`, `spoken`, `best`, `report.csv` and `vectors.npz` (the measured voice of each take, for picking takes that sound like the same person). Files that exist are kept, so a stopped run can be started again.
- Speed: about 2.6 seconds a clip on the RTX 4090.
- **After the blue screen: one heavy job at a time.** Never record while Unreal builds or the game runs.

The PC has an older `record.py` without `vectors.npz`, and no `scene.json`. Take both from branch `voice-tool` first.

### To carry on

1. Run the command above. It makes 250 short clips; expect roughly 10 to 15 minutes.
2. For each person, choose takes that sound alike, have the right words and fit the film. Toby must sound like `toby_d2`, Walt's shout rougher than take 1.
3. The lines not in `scene.json` (Mara's "Heads down!", "Come on, where's the road?", "Glass is out", Toby's "Hello?") already have one-step takes in `shout/acted`.
4. Put them in the game (below), then let Noble hear the whole scene before recording anything else.

## Where the files are

Branch **`voice-tool`** has everything in this list. It holds only voice files and shares no work with the game: **never merge it**. The same files, except where noted, are in Claude's project files under `voice-samples/`, which Codex may not be able to open.

| Folder or file | What it is |
| --- | --- |
| `refs/` | One fixed voice for each of 73 people, plus `toby_first.wav` (rejected) |
| `auditions.json`, `auditions/` | Voice, two lines and directions for 64 more people. Chosen by measurement, **never heard** |
| `first-more-energy.json`, `picks-energy/` | The livelier version: "good" at first, later "somewhat AI" |
| `picks/`, `first/`, `takes/` | The first try and its takes |
| `soft/`, `picks-soft/`, `acting-soft.json` | The softer try, rejected |
| `toby.json`, `toby/` | 14 voices tried for Toby. `toby_d2` is the approved one |
| `wreck-lines.json`, `wreck/` | The wreck lines in the two-step way, three takes each |
| `natural.json`, `natural/` | The one-step test, eight takes a line |
| `shout.json`, `shout/` | Panicked takes. The picked one is `shout/acted/hold_on__plain_crack_8.wav` |
| `scene.json` | The wreck scene in one step: ready to run, not recorded |
| `laugh.json`, `laugh/` | Laughter for the diner |
| `previews/` | The MP3s Noble heard, and older comparisons |
| `measure/` | The scripts used for measuring and trimming. Rough: they have fixed paths from the cloud machine |

Only on the PC: the installed tool and its models. The clips made there came back and were removed from the PC, except `picks` and `refs`.

## Casting

- **Qwen:** the description of each voice is in `auditions.json` (64 people), `first-more-energy.json` (player, Walt, Mara, Agnes, kid, waitress, townsman, Tove) and `toby.json` (`design`, `toby_d2`). Ignore the `toby` description in `first-more-energy.json`.
- **Kokoro:** `data/voices.json` is the casting of the old tool. Noble never approved it. `tools/generate_voices.js` still uses it, so running `GenerateVoices.bat` makes old, unacted voices.
- People who can sit in the same car should not sound alike; by measurement the chosen voices are apart.

## How a line gets into the game

1. The text is in `data/*.json`. After any change run `VoiceLines.bat`, which rewrites `data/voice_lines.csv` and `data/voice_variants.csv`. Never edit these by hand.
2. Each line has an id made from its words. The game looks for `WhiteoutRoad/Content/Audio/VO/<speaker>/<id>_<variant>.wav`, then `<id>.wav`. Changing the words changes the id, and the old file is no longer used. Details: README, "Voices".
3. Files are mono WAV, 24 kHz, IMA ADPCM or 16-bit. They are read straight from the folder; they are not imported as Unreal assets. A dropped-in file replaces a voice.
4. **Lines in films** have names instead: `data/radio_lines.json` lists them, `Content/Audio/Radio/<name>.wav` holds them, and the C++ plays them (`Say(...)` in `WRWreck.cpp` for the wreck). Put clean files for the whole scene in one folder and run

       node tools/radio/radio_fx.js --in <folder> --scene wreck_talk

   (`--scene wreck` for the radio voice). It stops and writes nothing if a file of the scene is missing. **Don't add `--say`**: that makes the old voices again.
5. `radio_fx.js` sets every spoken line of a scene to the same loudness, so Walt's scream is no louder than normal speech in the film. That should be changed to a loudness per line.
6. Limits in the wreck film: "Hold on" has about 2.5 s before Mara's "Heads down!" (the film was retimed; the present take is 2.6 s, so the two touch by about 0.05 s), "Here. Take my hand." within 3.4 s, "Do not stop for what?" within 1.9 s, "I have it. Nobody touches the case." within 2.6 s. Several other lines wait for the one before, so they can be longer.
7. Building the Qwen recorder into `tools/generate_voices.js` was planned and not started. The 35 files in `Audio/VO` were put there by a throwaway script (`measure/enc.js`).

## Lips

There is no lip-sync tool and no saved animation. `FWRSpeech::Load` in `WRPoseAnim.cpp` reads the voice file and the text when the line starts:

- The loudness of the voice opens the jaw.
- The letters of the text, spread over the length of the line by loudness, shape the lips: round for o and u, wide for e and i, shut for m, b and p, half shut for f and v.
- `AWRDirector::BeginTalk`, `TickTalk` and `EndTalk` in `WRWreck.cpp` send the shapes to the face of the speaker (`UWRFaceAnim`). `StartLine` in `WRCine.cpp` starts it for every spoken line with a file.

A new recording needs no extra work. Known limits: it goes by letters, not sounds, so silent letters move the lips. Stumbles that are not in the subtitle shift the letters slightly. Without a voice file the lips stay still, which is true for nearly all lines now.

## Sound round the voices

- Voice files are dry: no room, no radio, breaths and sobs left in. Normal speech is about -17 dBFS (louder half), whispers 6 dB quieter, shouts 4 dB louder. Leave about 0.15 s before and 0.3 s after.
- `PutInRoom` in `WRAudio.cpp` adds the car, bus, room, hall or open air and the distance from the camera. Other sound drops by about half while somebody speaks. Sliders: `sound.place` and `sound.duck` in the debug menu (F8). See `docs/sound.md`.

## Licences and costs

- **Qwen3-TTS:** the code and the model pages say Apache 2.0, which allows commercial use ([code](https://github.com/QwenLM/Qwen3-TTS), [a copy of the VoiceDesign model](https://huggingface.co/0x3/Qwen3-TTS-12Hz-1.7B-VoiceDesign), [Base model](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base/blob/main/README.md)). It is listed in `THIRD_PARTY.md` since Dec 23.
- **Kokoro and sherpa-onnx** (old tool): Apache 2.0, listed in `THIRD_PARTY.md`.
- Nothing was bought. No voice copies a real person; all were invented from descriptions.
- Checked but not chosen: ElevenLabs v4 ($0.08 per 1,000 characters, commercial use from the $6 a month plan) and Fish Audio Drama 3 ($50 per million characters, too big for the RTX 4090). Noble was told about both and has not asked for either. Ask before paying or downloading.

## Known problems

- The one-step way keeps more breath, but the person varies more from line to line. Several takes and a choice are needed.
- Very loud and whispered lines drift furthest from the person's own voice.
- The top end is dull: the tool makes 24 kHz files with little above 11 kHz.
- For the film, the ends of the wreck lines were cut close (about 0.04 s before and 0.09 s after), some pauses were shortened and a few lines sped up. That adds to the artificial sound. The uncut takes are in `wreck/`.
- The directions for the rest of the game are not written. Each line needs one.
- A sentence with two people's names needs over 100 recordings. Avoid it in new text.
- Speech recognition was used to check words. It is unreliable on acted and young voices.

## Dropped approaches

| Tried | Why it was dropped |
| --- | --- |
| Kokoro (old tool) | Doesn't act: calm, whispered and panicked lines came out at the same pitch |
| Softer directions | Noble preferred the first try |
| Second pass for a fixed voice | Takes out breaths and pauses; Noble heard "AI" |
| Toby described as a boy of 14 whose voice has not broken | Sounded like a girl |
| Toby's first voice | Sounded like a grown man |
| Naming the emotion in the direction | Describing the moment came with the version Noble called "better" |
