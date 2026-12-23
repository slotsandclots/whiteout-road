# tools

| File | What it is |
| --- | --- |
| `generate_voices.js` | Makes the voice files. Run it through `GenerateVoices.bat` in the project root. |
| `voice_lines.js` | Lists every line the game can say, and who says it. Run it through `VoiceLines.bat`. |
| `lexicon-extra.txt` | How to say the game's own words (Greywater, Pinegate, "Mara's"...). Add a line when the generator reports a word it cannot say. |
| `sound/` | Makes the storm, the engines, the crash and the music. See `sound/README.md`. |
| `tts/` | The offline voice tool and its model. **Not in the repository** (about 230 MB). See below to put it back. |

## Putting the voice tool back (only needed to make new voice files)

Everything goes inside `tools/tts/`. Details, versions and licences are in `THIRD_PARTY.md`.

1. Download `sherpa-onnx-v2.0.4-win-x64-shared-MD-MinSizeRel.tar.bz2` from
   https://github.com/k2-fsa/sherpa-onnx/releases/tag/v2.0.4 and unpack it so that
   `tools/tts/tool/bin/sherpa-onnx-offline-tts.exe` exists.
2. Download `kokoro-int8-en-v0_19.tar.bz2` and `lexicon-en-us.txt` from
   https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models and unpack the first so that
   `tools/tts/model/model.int8.onnx`, `voices.bin` and `tokens.txt` exist; put the lexicon next to them.
3. Delete the archives.

## Making voices

1. `VoiceLines.bat` rewrites `data/voice_lines.csv` and `data/voice_variants.csv` from the game's text. It needs Node.js only.
   `VoiceLines.bat check` plays the C++ game and makes sure that everything it says is in the list.
2. `GenerateVoices.bat` makes every file that is not there yet, into
   `WhiteoutRoad/Content/Audio/VO/<speaker>/<id>.wav` (or `<id>_<wording>.wav` for a line with names in it).
   It needs Node.js. It runs on the processor only, about one hour for each 75 MB. It can be stopped and started again; it goes on where it was.
3. Casting is `data/voices.json`. To recast someone, change their voice or pace there, delete their folder
   under `Content/Audio/VO`, and run `GenerateVoices.bat` again. People who can be in the same car must not share a voice; the generator says so if they do.
   Lines of strangers have no name in the text: give each new one a voice under `unknownSpeakers`. `sayAs` holds words that are said differently from how they are written.
4. `GenerateVoices.bat --list` shows the plan, its size, and anything that is wrong, and makes nothing. `--prune` deletes files of lines the game no longer has.

Voices of the model: `af`, `af_bella`, `af_nicole`, `af_sarah`, `af_sky` (American women), `am_adam`, `am_michael`
(American men), `bf_emma`, `bf_isabella` (British women), `bm_george`, `bm_lewis` (British men).

The files are mono, 24 kHz, IMA ADPCM WAV: a quarter of the size of plain 16-bit, and any player opens them.
The game also reads plain 16-bit WAV, so a recording by a real actor can simply replace a file.

A sentence that lists several people ("In the mirror: Dale, Toby and Irene...") has hundreds of wordings. It gets one recording that says
"the people you left" or "all of you" in place of the names; the subtitle still shows them. `maxWordings` is where that starts.
`GenerateVoices.bat --all-wordings` makes every wording instead (thousands of files).
