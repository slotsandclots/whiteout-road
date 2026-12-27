# Rendering

Code: `WRRender.cpp`. Everything belongs to the **new picture**, one switch on the page Picture of the debug menu (F8). **It is off**, because no part of it has been in Unreal yet. While it is off, nothing is loaded, made or changed. The limit of frames a second is not part of it: that belongs to the graphics settings of the game.

## What Noble asked for

Dec 22 2026, 20:09 UTC, word for word:

> Upgrade the entire rendering pipeline to AAA standards. Implement HDRI-based image lighting, physically based materials with normal and roughness maps, realistic contact shadows, atmospheric depth, physically accurate reflections, cinematic tone mapping, subtle bloom, temporal anti-aliasing, velocity-based motion blur, and any other relevant post processing techniques. Apply these consistently across every object in the game moving forward. Preserve gameplay and optimise for real-time performance.

It is a standing rule: every new model or scene must meet it. "Dark and tense, readable faces, an old/new switch and sliders in the F8 menu" is how Claude read it together with Noble's other instructions; Noble has not commented on that.

It is a standing rule: every new model or scene must meet it.

## Status, Dec 23 2026

| | |
|---|---|
| Implemented | Everything under "What the new picture does". |
| Compiled | No. The code passes a stand-in compiler check in the cloud, which does not know Unreal's real headers. |
| Independently reviewed | The code, once, on Dec 23; its points are fixed. No picture. |
| Tested | The surface shader draws in `tools/render/preview.js`. Nothing in Unreal. |
| Seen in the game, reviewed, approved by Noble | No. |

All numbers are starting guesses.

## What the new picture does

| Part | Slider | How |
|---|---|---|
| Light from the sky | `pic.sky` | One sky light with a picture of a whole sky (`data/sky/*.hdr`): storm at night, overcast day on walks, dawn at the coast. It gets the colour of the outside air each frame, so that snow, sky and fog agree, and the pale part of the clouds is turned to the moon in steps of 15 degrees when the picture is loaded. Indoors it is mostly taken away. |
| Less flat light | `pic.flat`, `pic.moon` | The even light on people (`SceneFill`, `RealFill`) and the moon are turned down as far as the sky light has come: fully outside, hardly in a room. The rim, key and face lights stay. |
| Bounced light, reflections | `pic.bounce` | Lumen. Needs a start with distance fields, see below. Without it: reflections of what is on screen, no bounce. |
| Contact shadows | `pic.contact` | 14 cm for lamps, 20 cm for the moon, on every light that throws shadows. |
| Soft shadow edges | `pic.soft` | A lamp whose scene gave it no size is 3 cm wide; the moon is 4 degrees wide. |
| Surfaces | `pic.surface` | One material for all plain shapes, with grain, dents and uneven roughness made in the shader. Fades out before it gets finer than the picture. |
| Tone | `pic.tone` | A softer shoulder, and the brightest spots taken down locally, so that a fire keeps its colour. |
| Glow | `pic.glow` | 0.4, the old picture has 1.5. Its own slider: values saved for the old one do not count. |
| Motion blur | `pic.blur` | 0.3 everywhere, a little less on foot. |
| Cuts | none | Every jump of the view outside films is reported to the engine (`NoteCut`), or the last shot shines through. |
| Quality | `pic.quality` | 1: no Lumen, 75 % resolution. 2: Lumen at medium, 85 %. 3: high. 4: epic. 3 and 4 leave the resolution as it was. |
| Antialiasing | none | The engine's own temporal super resolution, already on. |

Air and fog stay with the storm (`docs/storm.md`).

## Starting it with bounced light

Lumen needs a distance field of every model. Making them loads the processor for a long time the first time and takes disk space, so it is not in the project settings. Start the game once by hand with

`-ini:Engine:[/Script/Engine.RendererSettings]:r.GenerateMeshDistanceFields=True`

The log says "no bounced light" if it is missing. If the test is good, the line goes into `DefaultEngine.ini`. On Noble's PC this start is a heavy job of its own.

## First test on the PC

1. Build. Then `tools/render/sheet.txt` once as normal, once with the line above. The game writes `Picture: the shader for surfaces is good.` when that is so.
2. Look first at: is the old picture unchanged (01a, 07a)? Are faces still readable in 01b? Is 12 the same as two seconds later? Is any room lit through its walls?
3. Speed: compare the GPU milliseconds in the 13 pictures, not frames per second; the game is capped.
4. `audit` in a script lists every material in use without a normal or without roughness.

## Day and night

Until Dec 26 every place had one light, that of the night, so mornings and drives in the realistic look were as dark as a camp. Now `DayWanted` (WRRender.cpp) says how much daylight there is. It works with the old picture and the new one.

| When | Daylight |
| --- | --- |
| Opening, night, last leg, everything at the goal, endings, dawn | 0, the picture as it was |
| Morning | 0.55 |
| Road | 1 |
| Stop | 0.7; after a search on foot no lighter than the light left at its end, for the rest of that day |

It is times `day` of the place in `scenes.json` (0.6 where there are rooms). A search on foot has its own daylight (`SetDaylight`). Daylight is added to the light of the night: the moon becomes the bright side of the clouds, the air turns grey, and the sky lights the shadows (`overcast_day.hdr`). Lamps and exposure stay; the light that is only on people drops to 40 %. The night has air of 0.02 and a moon of 0.13; the day has 0.2 and about 0.8. Under cloud the sky is about as bright as the snow.

The sky file must be in `Content/Data/sky` (`CopyData.bat`, also run by `Build.bat`), or the log warns and shadows are black by day.

Knobs on the page Light: `look.day` (0 is night all the time) and `look.daysky`. Pictures of old and new: `tools/render/day.txt`. **Not seen in Unreal yet**: the numbers come from the measured colours of night pictures.

## The standard for new models

- Colour, normal and roughness for every surface. A constant roughness is allowed on nothing larger than a hand.
- No light or shadow painted into the colour. Snow is no brighter than 0.85, nothing but tar and rubber darker than 0.02.
- Metallic is 0 or 1. Painted or rusty metal is 0.
- Glass is smooth (roughness about 0.05 to 0.1), the frost on it rough.
- Walls are at least 10 cm thick, or light leaks through them. Rooms are closed.
- Real size: roughness and grain are made for centimetres.
- A shape that glows gets a real lamp beside it; the shape itself lights nothing.
- Lamps go through `AddPointLight` and `AddSpotLight`. Give a lamp its real size with `SetSourceRadius`.
- Plain shapes in `intro_*.json` and `scenes.json` can say what they are made of: `"finish": "paint"`, `metal`, `wood`, `snow`, `plaster`, `cloth`, `rubber`, `skin`, `tile` or `card`. Without it the game guesses from colour and size.

## Not done

- Window glass of the houses (`MakeWalls`, WRBuildings.cpp) still has one roughness for everything.
- The simple vehicle materials: `plain()` in `tools/vehicles/import_vehicle.py` (glass, lens, snow, ice).
- Reflections on glass and ice that are see-through (`LumenFrontLayerTranslucencyReflections`): first see what Lumen costs.
- `.hdr` pictures and surfaces are made with editor-only code, like the storm. It works because the game runs as an editor build; a packaged game would keep the old picture.

## The old picture, and why it looks as it does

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

## Traps to know

- Lights that shine on people only are kept out of the bounce (`SoftenLight`), or they might light the whole set. Not tested.
- Glowing shapes usually stand beside a real lamp. With Lumen both would light the room, so `AddShape` excludes the shapes.
- Lumen sees static meshes only. People are seen on screen only. Walls thinner than 10 cm leak light.
- The first start with distance fields builds them for every mesh: long processor load and disk use on Noble's PC. Plan it as a heavy job of its own.
- Epic has deprecated screen space global illumination, and MegaLights needs hardware ray tracing: neither was planned.

## Performance

- No frame time of the renderer was measured for this work. The script word `state` (`WRScript.cpp`) logs frames per second and the slowest frame.
- Published figures, not ours: Lumen high is meant for 60 frames a second and epic for 30 on consoles. Medium is meant for weaker machines.
- Tests on the PC run at a 30 frame cap, so a frame rate cannot show a cost: use GPU times (`stat gpu` or the CSV profiler). A card with little to do also runs slower, so compare its clock too.
- Since the blue screen of Dec 22: one heavy job at a time on the PC, builds on half the processor. Driver, Windows and graphics card settings are Noble's. The card is undervolted and power limited.

## The sky pictures

`python3 tools/render/make_sky.py` (needs numpy; `--look DIR` also writes previews and needs Pillow). 256 x 128, about 130 KB each, made from noise, no outside source or licence. The average brightness is 1, the brightest cloud is at azimuth 0. Below the horizon there is snow.
