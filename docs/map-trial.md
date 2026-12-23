# Trial: one real map, the camp fire

Plan only, nothing is built yet. Goal: open the night camp in the Unreal editor, move things, set the lights, press Play, and
get the same picture in the game. One place first; no other place is converted before Noble has seen this one.

## What goes where

| In the map and its Blueprints | Stays in C++ and `data/` |
| --- | --- |
| Trees, rocks, bags, road, car position | Rules, random runs, events, choices, saves |
| Fire, lamps and their colours and strength | Who is there and what they do |
| Where people stand and sit, camera positions | Snowfall, storm, moon, fog, trampled snow |
| Doors and props that move | Acted scenes |

- Map: `/Game/Maps/Camp`. It replaces the scene `campfire` in `data/scenes.json`, which stays as the fallback.
- Blueprints, kept simple: `BP_CampFire`, `BP_Lamp`, `BP_Door`, `BP_Prop`. Each has a small C++ parent class that does the
  work (`SetLit`, `SetOpen`), so the game never depends on logic that only exists in a Blueprint.
- Two marker classes, `AWRSpot` (a person's place, with its number, pose and direction) and `AWRCameraMark`.
- An editor-only actor, `AWRScenePreview`, shows the game's moon, fog, exposure and snow ground while the map is open alone.
  Without it the light would be set against the wrong night.

- A third marker, `WayOut`, at 249, 490: the lane from 112, -128 to 620, 1480 is the way out to the sea in the night scene
  where somebody gets up and walks off. Nothing may stand in it, and it stays flat for 25 m from the fire. (Today it is only
  cleared of trees for about 15 m; the map has to clear the rest.) That scene also needs the fire at 260, 20 and the seat stone at 350, 240.

## How the game loads it

1. `BuildRealScenes` looks for the map before it builds `campfire`. If it is there, it is loaded as a level instance
   (`ULevelStreamingDynamic::LoadLevelInstanceBySoftObjectPtr`) at the origin of that stage and finished before the first picture.
2. The markers fill the same fields the data fills today (`Spots`, shots, car, player), so staging, cameras and
   events need no change. `CampFire` points at the fire of the map, so `DouseFire` keeps working.
3. `ShowRealScene` shows or hides the level together with the other places.
4. The empty start map and the game mode stay as they are.
5. F8 gets a switch "Camp: map / data", to compare both without a restart.

`data/scenes.json` is also read by the preview tools outside Unreal. So a small export writes the markers of the map back into
it, and a check says when the two differ. Otherwise the films made in Blender would show an older camp than the game.

## When something is missing

| Missing | What happens |
| --- | --- |
| The map | The camp is built from `data/scenes.json`, as today |
| A model the map uses | One line in the log per model, and the whole camp falls back to the data, like the scenes do now |
| Epic's packs altogether | The low-poly camp, as today |
| A marker (a place for somebody, a camera) | That one comes from the data |

`Check.bat` never loads the map, so the rules check stays the same.

## Size

Guesses, to be measured in the trial: well under 1 MB for the map and under 100 KB for each Blueprint, because both store where a model is and
not the model. No baked light (all lights are movable) and no landscape, which are what makes maps big. Git keeps every
saved version of a binary file, so it is committed when a step is finished, not after every save.

## What may go into the public repository

- **Yes:** the map and our Blueprints, as long as they only point at Epic's models by path. A path is a name, not the content.
- **No:** Epic's models, textures and materials, copies or edited versions of them, and merged or baked meshes made from them.
- Before each commit: list everything the map and the Blueprints depend on, and make sure nothing from Epic is stored inside them.
  If that is not certain, the file stays on the PC and only the export in `data/scenes.json` is pushed.
- Two people cannot merge a map. One owner at a time; everybody else changes the data or asks.

## Order of work

1. C++: parent classes, markers, loading, fallback, the F8 switch. Build and `Check.bat`.
2. A script builds the first map from `data/scenes.json`, so it starts as today's camp and nothing is placed twice.
3. Same four camera positions, map and data side by side. They have to match before anything is improved.
4. Then light it by hand in the editor. This is the step the trial is for.
5. Show Noble both pictures and a short walk through editing it. Only then decide about other places.

The trial fails, and we say so, if the camp starts noticeably slower, if the picture cannot be matched, or if editing it by
hand is not clearly easier than changing the data.

It needs Noble's PC: one build, then the editor, one after the other and with nothing heavy beside it.
