# Rendering: state and plan (handover)

Written Dec 23 2026, 00:15 UTC, against `wip/second-build` at cda0dd5. **The upgrade described here was not built.** Work stopped after the research and the sky pictures, when Noble handed all visual work to Codex.

## What Noble asked for

Dec 22 2026, 20:09 UTC, word for word:

> Upgrade the entire rendering pipeline to AAA standards. Implement HDRI-based image lighting, physically based materials with normal and roughness maps, realistic contact shadows, atmospheric depth, physically accurate reflections, cinematic tone mapping, subtle bloom, temporal anti-aliasing, velocity-based motion blur, and any other relevant post processing techniques. Apply these consistently across every object in the game moving forward. Preserve gameplay and optimise for real-time performance.

It is a standing rule: every new model or scene must meet it. "Dark and tense, readable faces, an old/new switch and sliders in the F8 menu" is how Claude read it together with Noble's other instructions; Noble has not commented on that.

## Status

| | |
|---|---|
| Implemented | `tools/render/make_sky.py` and three sky pictures in `data/sky/` (storm_night, overcast_day, dawn). Nothing in the game reads them. This document. |
| Compiled | Nothing. No C++, shader, ini or menu change was made. |
| Tested | The script runs and writes the three files. A second reader could decode them; Unreal has not opened them. |
| Visually reviewed | The sky pictures by Claude only, as flat previews. No independent review, no picture from the game. |
| Approved by Noble | Nothing. |

So the renderer of the game is exactly what it was before the request. Everything under "Plan" is a proposal, and its numbers are starting guesses.

## What the rendering does today

`S` is `WhiteoutRoad/Source/WhiteoutRoad`. This is from reading code and ini, and from a few pictures of the PC runs.

**Settings**, `WhiteoutRoad/Config/DefaultEngine.ini`: DX12, shader model 6, virtual shadow maps, Nanite, volumetric fog. No global illumination (`r.DynamicGlobalIlluminationMethod=0`), screen space reflections (`r.ReflectionMethod=2`). No mesh distance fields, so Lumen cannot trace in software. The antialiasing method is not set in the project, so it is the engine's default (temporal super resolution in UE 5; not checked in the running game).

**Light**
- There is no sky light and no bounced light. Whatever no lamp reaches is black.
- `BuildWorld` (WRDirector.cpp) makes the moon and a weak fill without shadow (0.09). In realistic scenes the moon is about 0.13, set by `UseLook` (WRWreck.cpp) from `moon` in `data/scenes.json`.
- `SceneFill` (WRScenes.cpp), `RealFill` and `RealRim` (WRWreck.cpp) are directional lights of 1.5 to 2, without shadows, on lighting channel 1: people and vehicles only. That is over ten times the moonlight on the snow, and the likely reason why people look cut out and pasted on. They exist because faces were unreadable without them.
- `AimFaceKey` (WRCine.cpp) is a weak light on whoever speaks in a close-up.
- Lamps come from `AddPointLight` and `AddSpotLight` (WRDirector.cpp). Unless a scene sets a source radius they are points: razor-sharp shadows. No light has contact shadows.
- `TuneLight` (WRDebug.cpp) applies the sliders of the F8 menu on top of what a scene has set.

**Materials**
- `AddShape` and `GetMid` (WRDirector.cpp) use the engine's BasicShapeMaterial: one flat colour, no normal or roughness detail. Every box, cylinder and sphere has it, and the acted intros are mostly made of them.
- House walls (WRBuildings.cpp, `MakeWalls`) have a normal, but one roughness (0.86), window glass included.
- Imported rooms and vehicle paint have colour, normal and packed maps. The simple vehicle materials (`plain()` in `tools/vehicles/import_vehicle.py`: glass, lens, snow, ice) have one roughness and no normal. `M_Ice` has roughness noise only.
- In vehicle paint the red channel of the packed map is the paint mask, not occlusion. On people it is always 1.

**Post effects**: set on the camera in `BeginPlay` (WRDirector.cpp), and again by `ApplyTuning` (WRDebug.cpp), so change both. Manual exposure, bloom 1.5 (strong: lamps wash out in the Checkpoint pictures), vignette 0.6, grain 0.28, slightly drained cold colours, film toe 0.6. Motion blur is 0.4 in films and off everywhere else.

**Camera cuts**: the engine is told about cuts inside films only (`SetGameCameraCutThisFrame` in WRCine.cpp), not about cuts between play screens and close-ups. Anything that remembers earlier frames (antialiasing, Lumen, motion blur) can smear there for a moment.

**Air**: belongs to the storm, see `docs/storm.md`. Fog colour has no effect within the first 90 m; there the air shines by `VolumetricFogEmissive`.

## Plan, in the order Codex could take it

1. **Small and safe.** Bloom about 0.35. Contact shadows (about 14 cm for lamps, 20 cm for the moon) and a source radius of about 3 cm where a scene has set none, in the two lamp factories. Report cuts outside films to the engine; do this before motion blur outside films or Lumen. Motion blur about 0.25 to 0.35 everywhere.
2. **Sky light from the pictures.** Load a `.hdr` into a cube texture, one movable `USkyLightComponent`, coloured each frame like the outside air so that snow, sky and fog agree. Start near half the brightness of the air, no volumetric scattering (the fog already shines), much less in rooms. Turn the picture to the moon. Then lower the flat fills (start at 0.6 times) and the moon (0.65 times) while watching faces.
3. **Lumen**, software tracing: `r.DynamicGlobalIlluminationMethod=1`, `r.ReflectionMethod=1`, `r.GenerateMeshDistanceFields=True`. Can be switched per camera in the post process settings.
4. **One surface material for all plain shapes** with procedural normal and roughness (wood, metal, snow, plaster, cloth, rubber) in object space. WRStorm.cpp (`FStGraph`) shows how materials are built at run time here; they need the editor (`WITH_EDITOR`), which is how the game runs. Do not name a parameter "Power": `DouseLamps` in WRMoments.cpp sets that on every mesh. Custom primitive data 0 is used by snow on clothes.
5. **Glass, ice and snow** of houses and vehicles: smooth glass, rough frost, normals.
6. **Tone curve and local exposure**, so that fires and lamps keep their colour.
7. **F8 page**: old/new switch, sliders, four quality levels (1 without Lumen, 2 Lumen at medium, 3 high, 4 epic).
8. A test sheet with old and new side by side: camp, drive, hospital, checkpoint, coast, a walk, ice; also the first frame after a cut.

## Traps to know

- The fills on channel 1 and the face light should be kept out of Lumen (`bAffectGlobalIllumination` off, indirect intensity 0). Otherwise they may light the whole set through the bounce. Not tested.
- Glowing shapes usually stand beside a real lamp. With Lumen both would light the room; exclude the shapes.
- Lumen sees static meshes only. People are seen on screen only. Walls thinner than 10 cm leak light.
- The first start with distance fields builds them for every mesh: long processor load and disk use on Noble's PC. Plan it as a heavy job of its own.
- Values saved by the F8 menu (`WhiteoutRoadTuning.json`, never delete it) override a new default for bloom.
- Files in `data/` must be identical to `WhiteoutRoad/Content/Data`. `CopyData.bat` copies only `*.json`; `.hdr` files need a line of their own.
- Epic has deprecated screen space global illumination, and MegaLights needs hardware ray tracing: neither was planned.

## Performance

- No frame time of the renderer was measured for this work. The script word `state` (`WRScript.cpp`) logs frames per second and the slowest frame.
- Published figures, not ours: Lumen high is meant for 60 frames a second and epic for 30 on consoles; medium costs about half of high.
- Tests on the PC run at a 30 frame cap, so a frame rate cannot show a cost: use GPU times (`stat gpu` or the CSV profiler).
- Since the blue screen of Dec 22: one heavy job at a time on the PC, builds on half the processor. Driver, Windows and graphics card settings are Noble's. The card is undervolted and power limited.

## The sky pictures

`python3 tools/render/make_sky.py` (needs numpy; `--look DIR` also writes previews and needs Pillow). 256 x 128, about 130 KB each, made from noise, no outside source or licence. The average brightness is 1, the brightest cloud is at azimuth 0. Below the horizon there is snow.

## Where it is

Branch `wip/rendering`, commit ac05c10, on top of `wip/second-build` cda0dd5. It only adds five files (`docs/rendering.md`, `tools/render/make_sky.py`, three in `data/sky/`), so it is safe to merge into `wip/second-build`. No pull request is open. Begin with step 1 of the plan.
