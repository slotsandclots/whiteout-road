# Handover: storm, fog and weather

State: December 23 2026, 00:15 UTC. Everything is pushed and already merged into `wip/second-build`. Nothing is in `main`.

## In one minute

- The new storm has two versions. **Version 1 compiled and ran in Unreal** on Noble's PC (build 5690683). **Version 2, the fixes from the first review, has never been compiled.** It is what `wip/second-build` holds now.
- As far as this thread knows, Noble has seen neither version. Noble's request was: "We need better storm and fog effects" (December 22, 19:41 UTC). Everything beyond that sentence was our choice.
- Start by compiling, then look for `Storm: the shaders are good` in the log, then take the test pictures (`tools/storm/sheet.txt`).

| | Commits | Pull requests |
|---|---|---|
| Version 1: storm, fog, snow off roofs | a566a3a, 3cc646e, 5b0760a | 77, 79, merged |
| Version 2: review fixes | f118e51, 75092d7, **c35739e (last)** | 87, merged |

Branches `wip/storm`, `wip/storm-roofs` and `wip/storm-night` hold nothing that `wip/second-build` lacks.

## State of each part

"Seen" means seen by Claude in still pictures from Unreal, not in motion.

| Part | Implemented | Compiled and run (version 1) | Seen in Unreal (version 1) | Version 2 change, NOT compiled |
|---|---|---|---|---|
| Falling flakes at four depths | yes | yes | yes, streaks in the wind | More in gusts, in passing fronts; streak length follows the frame time |
| Fog banks and pale near air | yes | yes | yes, trees fade into the haze | About 0.29 times as bright |
| Loose snow over the ground | yes | yes | yes, still looks like long silky streaks | Grain, gaps, four sheets instead of six |
| Gusts | yes | yes | not judged | Stronger |
| Calm when something is wrong | yes | yes | not seen | Darker, fog closes in over about 3 s, follows the event's `depth` |
| Snow settling on people | yes | yes | not judged closely | People who appear later start at 70 %; nobody outdoors loses snow at a cut |
| Snow blowing off roofs | yes | yes | not seen | Hidden until the shaders are ready |
| Lamp beams slider | yes | yes | headlight beams show in the air | none |
| Old snow until shaders compile | version 2 only | no | no | New |
| No fog in rooms that are walked into | version 2 only | no | no | New |
| Snow building up on cars | **no** | | | |

- **Tested**: only static checks (`tools/check/names.py`, `reference/validate.js`), both clean on `wip/second-build` cda0dd5. No play test aimed at the storm. The test pictures in `tools/storm/sheet.txt` were never taken.
- **Independently reviewed**: draft 1 (cloud preview and code) got 5.5/10. The reviewing thread then looked at draft 2 and called it ready for real pictures; that was not a fresh reviewer. No independent review of real pictures.
- **Approved by Noble**: nothing.

## Pictures

- Real, version 1: branch `previews`, folders `in-game-4` (camp at night, drive) and `bridge-1` (last bridge). They were taken for other purposes. Six of them side by side: project files `storm/real-1/sheet.jpg`.
- Cloud preview, not Unreal: project files `storm/draft-1/` (version 1) and `storm/draft-2/` (version 2), each with `sheet.jpg` and `gust.mp4`.

## How it works

Everything is made in C++ at start-up. There are no assets, packs, downloads or licences. Longer description: `docs/storm.md`.

- `BuildStorm` builds four meshes of cards (220, 9,000, 36,000 and 30,000 flakes), the ground sheets and a box of volume fog, with materials made from HLSL text in Custom nodes. The graphics card moves the flakes.
- The materials are built with editor-only code (`WITH_EDITOR`). They work because the game runs as an editor build (`-game`). **A packaged game would have no new storm** and would show the old snow.
- `TickStorm` runs each frame from `UpdateSnow` in `WRDirector.cpp`. It sets wind, gust, calm, colours and the rooms the snow keeps out of. It returns false when the old snow has to be used.
- `TickSettled` and `LetSettle` put snow on clothes with an overlay material; the amount is custom primitive data 0. Faces are never covered.
- `AddRoofSnow` is called for gables and flat roofs in `WRBuildings.cpp`.
- `TickBeams` multiplies how much each lamp shows in the air.
- Wind sound follows `Gust`. The calm starts with the sound's quiet (`bHush`, `HushDepth` in `WRSound.cpp`).

## Files and tools

| What | Where |
|---|---|
| Storm code and shaders | `WhiteoutRoad/Source/WhiteoutRoad/WRStorm.cpp` |
| Fog, haze, call each frame | `WRDirector.cpp` (`UpdateSnow`), members in `WRDirector.h` |
| Hooks | `WRWalk.cpp` (`WalkHaze`, `WalkDry`), `WRWreck.cpp` (`LetSettle`), `WRBuildings.cpp`, `WRSound.cpp` |
| Sliders, F8 page Weather | `data/debug.json`, and the same file in `WhiteoutRoad/Content/Data/` |
| Test pictures in Unreal | `tools/storm/sheet.txt`, run with `-WRScript=` |
| Picture without Unreal | `NODE_PATH=$(npm root -g) node tools/storm/preview.js /tmp/out gust=1 calm=0 t=1,2,3` (needs Playwright) |

F8, Weather, "New storm: No" shows the old snow for comparison.

## Rules that are easy to break

- Wind blows towards (-0.88, 0.475, 0). Models with snow on their -X side stand at yaw 151 to agree with it.
- Every new room needs a `dry` box in `scenes.json`, or it snows and fogs inside.
- Shader text between `//<name>` marks is also read by the preview: write `1.0`, not `1`, and avoid GLSL reserved words.
- Within the 90 m of volumetric fog, Fog Inscattering Color does nothing. Near air gets its colour from `VolumetricFogEmissive`. Without that, thick air is only black. This was why the old nights looked clear.
- Volume material pins are per metre, and emissive is not multiplied by density.
- `look.storm` 1 is the thickness picked earlier from a test sheet (docs/pc-queue.md says not to retune it).

## Known problems and risks

1. **Version 2 may not compile.** Look first at `StNotReady` in `WRStorm.cpp`, which tries both known forms of `IsCompilingOrHadCompileError`, and at the module `RHI` that `WhiteoutRoad.Build.cs` now names.
2. **Version 2 may be too dark.** The haze was lowered from the cloud preview, whose lamps and moonlight are guesses. The real version 1 pictures were already darker than the preview. "How pale the air is" (`look.haze`) at 3.5 gives roughly the version 1 brightness. The reviewer's target was a median of 25 to 45 of 255.
3. Cost is unknown. At the last bridge, version 1 ran at 27 frames a second with a 30 limit; no milliseconds were measured for VolumetricFog or Translucency.
4. Low shadow quality may switch volumetric fog off. Not handled and not tested.
5. The road in the headlights is nearly white in the preview while driving.
6. Not judged yet: flicker of flakes in motion, faces at 5 to 8 m in a gust. The snow off roofs looks like a brush stroke in the preview.
7. The log can say the shaders are good before the last ones have finished, if Unreal compiles them on demand.
8. The calm comes with every tense choice, so it could become a warning sign. The event's `depth` softens that.

## Tried and dropped

- Colouring the fog with Fog Inscattering Color alone: no effect nearby.
- Haze 1.4 and flake glow 3.2 (version 1): too bright in the review. Now 0.4 and 3.6 times that lower haze.
- Six ground sheets: too smooth and more to draw. Now four.
- A fixed flake streak of 16 ms with a short cap: flakes flickered in the preview.
- Snow on people starting at zero at first sight, and dropping at cuts: visible jumps.

## What comes next

1. Compile, check the log line, take the pictures of `tools/storm/sheet.txt`, with frame rate and milliseconds.
2. Set brightness from those pictures, then have them reviewed, then show Noble.
3. Never started: snow curling behind tires, snow on cars, trees standing still in the calm (custom primitive data 0 = 1 on the new trees), a fallback for low shadow quality.
