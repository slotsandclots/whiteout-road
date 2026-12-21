# Where the work stands

## Milestone 3: cinematic pass, sound, voice-ready, art slots: done
Built, checked against the reference (MATCH) and merged to `main`. See README ("Cinematics", "Voices") and ART.md.

Left for later inside this milestone's scope:
- Openings other than the Wreck (avalanche, checkpoint, hospital, ice road, funeral): not built, by design.
- The harbour arrival as an acted sequence; the mirror last look is a framed shot, not an acted sequence.
- Art slots `snowbank`, `cabin_wall`, `cabin_kit` are listed but not placed by the game yet.
- Ending text (ledger, epilogues) is shown, not cut into voice lines.
- Breath fog, volumetric shafts beyond the fog that was already there.

## Voices: waiting for the owner's yes to the download
Nothing downloaded. Planned: sherpa-onnx v2.0.4 `win-x64-shared-MD-MinSizeRel` (23.8 MB) and
`kokoro-int8-en-v0_19` (98.5 MB) into `tools/tts` (git-ignored). Then THIRD_PARTY.md, tools/README.md,
GenerateVoices.bat, data/voices.json (casting), WAVs into `WhiteoutRoad/Content/Audio/VO/<speaker>/`.
Input for generation: `data/voice_lines.csv` (lines without names) and `data/voice_variants.csv` (each wording).

## Milestone 4: real art through Unreal's own MCP server: not started
Nothing downloaded, editor never opened. Then `FindArt.bat write`, verify in a `-game` launch.
