# tools

| File | What it is |
| --- | --- |
| `generate_voices.js` | Makes the voice files. Run it through `GenerateVoices.bat` in the project root. |
| `lexicon-extra.txt` | How to say the game's own words (Greywater, Pinegate, "Mara's"...). Add a line when the generator reports a word it cannot say. |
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

1. `VoiceLines.bat` rewrites `data/voice_lines.csv` and `data/voice_variants.csv` from the game's text.
2. `GenerateVoices.bat` makes every file that is not there yet, into
   `WhiteoutRoad/Content/Audio/VO/<speaker>/<id>.wav` (or `<id>_<wording>.wav` for a line with names in it).
   It needs Node.js. It runs on the processor only, about one hour for everything.
3. Casting is `data/voices.json`. To recast someone, change their voice or pace there, delete their folder
   under `Content/Audio/VO`, and run `GenerateVoices.bat` again.

Voices of the model: `af`, `af_bella`, `af_nicole`, `af_sarah`, `af_sky` (American women), `am_adam`, `am_michael`
(American men), `bf_emma`, `bf_isabella` (British women), `bm_george`, `bm_lewis` (British men).

The files are mono, 24 kHz, IMA ADPCM WAV: a quarter of the size of plain 16-bit, and any player opens them.
The game also reads plain 16-bit WAV, so a recording by a real actor can simply replace a file.

Lines with more than `maxWordings` (30) name combinations are left as text: the last look in the mirror and the
marshal's head count, where the sentence lists up to five names in any order. `GenerateVoices.bat --all-wordings`
makes those too (about 630 more files).
