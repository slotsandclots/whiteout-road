# Work in progress (branch `wip/cinematic`)

Saved in a hurry because the PC was being switched off. `main` is the last state that builds and passes Check.bat
(commit 5795689, hands-on scavenging). **This branch does not compile yet.**

## Milestone 3: cinematic pass, sound, voice-ready

### Written, never compiled
- `WRLines.h/.cpp`: cuts paragraphs into subtitle lines, works out the speaker, makes the stable voice id
  (FNV-1a hash of `D|` or `N|` + the line as written in the data, before tokens are filled in; lines with tokens
  also get a variant hash of the final words). Voice files: `WhiteoutRoad/Content/Audio/VO/<speaker>/<id>[_variant].wav`.
- `WRAudio.h/.cpp`: all effects and music synthesised in memory at startup (wind x3, idle, drive, bus, fire, steps,
  door, crash, shot, tick, click, hover, engines, wolves, ring, heart, five music beds), seven channels, four volume
  buses saved to GameUserSettings, ducking under voice, WAV voice playback.
- `WRGame`: `FindTemplate()` remembers which data line a shown paragraph came from. Rules untouched.
- `WhiteoutRoad.Build.cs`: added `CinematicCamera` and `ApplicationCore`.

### Half done: will not compile
- `WRDirector.h` declares the whole cinematic layer and `WRDirector.cpp` is patched to call it (film camera, look,
  fourth shot per stage, new driving shots, wipers, figures with hair/scarf/arms, dead figures left lying, title
  cards, mirror last look, town lighting, `-WRAutoEvent=` `-WRAutoChoice=` `-WRNoIntro` flags).
  **`WRCine.cpp` does not exist yet.** It has to define: `AfterInput`, `ShowCard`, `GetCardAlpha`, `TickCine`,
  `TickFigures`, `UpdateAudio`, `GetFocusView`, `StartLine`, `EndLines`, `GetSpeakerLabel`, `GetSpeakerColor`,
  `GetSeqSubtitle`, `OnEndingReveal`, `SkipSequence`, `PlaySequence`, `FinishSequence`, `ClearSeqProps`,
  `TickSequence`, `BuildCrashSequence`, `BuildEventIntro`, `BuildEventOutcome`, `AddVehicle`.
- `SWRHud` is untouched so far.

### Next steps, in order
1. Write `WRCine.cpp` (list above). Sequences use world-space camera cuts, component moves, cues, subtitles, fades.
   Priority: bus crash (uses the four `opening_wreck.json` cinematic paragraphs as subtitles), raid `n_headlights`
   intro plus outcome beats (slip, pay, shoot, fight), car trouble (`r_whiteout` push, `r_ice` cross,
   `r_checkpoint` ram), figures on foot (`r_flare`, `n_strangers`, `n_wolves`).
2. `SWRHud`: one subtitle line at a time with typewriter, click or Space to advance, right-click to skip, choices
   fade in after the text, Log button, settings panel (four volumes, subtitle size, subtitles on/off), title card
   text, 2.39:1 letterbox, mirror frame, sequence subtitle and "right-click to skip", ledger on black
   (call `Director->OnEndingReveal`). Director must poll Space / click / right-click and call the HUD.
3. `WRVoice` commandlet: export `data/voice_lines.csv` (id, speaker, context, text, tokens) and counts.
4. Build, run Check.bat (must still say MATCH), launch, screenshots, README, commit to main, push, clean up.
5. Art slots: `data/art.json`, fallbacks, `FindArt` commandlet + bat, `ART.md`, .gitignore for imported art.
6. Voices: nothing downloaded. The text-to-speech tool needs Noble's explicit yes to the download
   (file, source, size) before anything is fetched.

## Milestone 4: real art through Unreal's own MCP server
Not started. Nothing downloaded, editor never opened.
