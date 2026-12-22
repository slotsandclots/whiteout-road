# Radio chatter

`radio_fx.js` turns clean voice files into broken-up emergency radio. It needs only Node.js.
`data/radio_lines.json` holds the lines, when each one plays, and where the signal breaks. The voice never says what is happening; keep it that way.

## Making the files (Windows, from the project root)

Make the clean voices with the offline voice tool (see `tools\README.md`), then treat them:

    node tools\radio\radio_fx.js --say

Or treat voice files you already have, named `wreck_1.wav` to `wreck_5.wav` (mono, 16-bit PCM or IMA ADPCM):

    node tools\radio\radio_fx.js --in "tools\tts\radio_clean"

| Option | Meaning |
| --- | --- |
| `--in <folder>` | Clean voices. Default `tools\tts\radio_clean` (git-ignored). |
| `--out <folder>` | Default `WhiteoutRoad\Content\Audio\Radio`. |
| `--scene <name>` | A scene in `data/radio_lines.json`. Default `wreck`. |
| `--pcm` | Write 16-bit PCM instead of IMA ADPCM. |

Afterwards the clean voices can go: `rmdir /s /q tools\tts\radio_clean`

The script prints each line's real length and says when a line runs into the next one's pause; move `start` in
`data/radio_lines.json` if it does. The same input always gives the same output.

## What comes out

- One file per line. Line 2 ends in static. Line 5 is cut in the middle of its last word, then silence: stop the bed at the "dies at" time the script prints.
- The hiss between the lines and the short bursts are made by the game itself (`WRAudio.cpp`), not by this script.

Loudness of the loud half of a file: lines -25 dBFS, bursts -28, bed -42. Narration sits at about -17, so the radio is about 8 dB under it.

## Voice

`af_sky` at pace 1.06: nobody in `data/voices.json` uses it. If the radio is added to the cast:

    "radio": { "voice": "af_sky", "pace": 1.06, "about": "Emergency control: calm, official, reading from a sheet" }

A line can have its own `voice` and `pace`, and `"fx": "glass"` for somebody speaking outside a closed car window instead of on a radio, or `"fx": "hall"` for a voice at the far end of a stone hall. `"fx": "tannoy"` is a loudspeaker across an open road.
The Checkpoint's two lines: `node tools/radio/radio_fx.js --scene checkpoint --say`.

What the survivors say in the wreck is the scene `wreck_talk`: `"fx": "dry"` is a clean voice at the level of speech, `"fx": "ears"` the same voice through ringing ears. `when` says where a line belongs in the picture: `node tools/radio/radio_fx.js --scene wreck_talk --say`.
