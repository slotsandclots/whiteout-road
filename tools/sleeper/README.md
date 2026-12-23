# The Sleeper

The thing under the sea that the endings meet at. An original design, made by script, with no bought or downloaded parts. State: Noble likes it (Dec 23 2026: "lovecraftian and creepy"); its detail was raised after "a bit low poly?". Seen in Blender only, never in Unreal.

- **Asleep** it is the mountain Toby sees from the bus: a snowy ridge at sea.
- **Awake** it stands about 900 m tall. It has slept behind its hands; the fingers part a little and there is one pale light behind them. No mouth, wings, tentacles or roar.
- **Its arm** lies across the ice and passes for a pressure ridge.
- **Its eye** opens under the harbor ice, about 80 m from corner to corner. It can also be seen from the water.

Keep part of it behind low cloud: nobody ever sees all of it.

## Making it again

Needs `pip install bpy scikit-image numba scipy pillow OpenEXR`. Work folder: `SLEEPER_WORK` (default `~/sleeper-work`).

1. `python3 sleeper.py` builds the shapes (about five minutes), `python3 sleeper.py Body Finger_3` only the named ones. The lines and radii in `side`, `HOOD`, `fingers` and `armlines` are what to change for another shape.
2. `python3 look.py ferry awake` takes a picture. Views: `ferry ice arm face turn clay storm` with `asleep`, `rising` or `awake`; `eye` and `under` with 0 to 1 for how far the eye is open. `--small` for a quick one, `--game` with the game files. The sea, the ice, the rail and the people are stand-ins.
3. `python3 pack.py light`, `python3 pack.py bake Body` (then `Hands`, `Arm`, `EyeBall`, `EyeSkin`; one to three minutes each, `light` takes five), `python3 pack.py export`.

`sleeper.py` is the shape, `skin.py` the surface, `field.py` the mathematics of limbs and the fine detail laid over them (`weather`: cracks, folds, barnacles, snow; `icicles`). `FINE` in `sleeper.py` says how coarse that detail is on each part.

## In the game

Copy `out/the_sleeper/` to `_blender/import/the_sleeper/` beside the Unreal project and run `import_sleeper.py` inside Unreal (Tools, Execute Python Script). It fills `/Game/Own/TheSleeper`. All of it uses Nanite, about 1.3 million triangles (`TRIS` in `pack.py`), three 4K texture sets, one 2K and one 1K, and one small picture of fine skin that repeats over the bare places (`repeat` in `sleeper.json`, mixed in by the red of `ORM`). Icicles are a second material slot on the same meshes.

`sleeper.json` has everything a scene needs, in Unreal's centimeters and axes:

- `meshes.<part>.at`: where a part sits on the root. The body faces +X, the sea is at 0 when it stands. Body and Head at the root itself, each finger at its own knuckle.
- `meshes.Finger_n.open`: how a finger is turned when the hands are open (a quaternion x, y, z, w). Go from no turn to this one.
- `poses`: `asleep`, `rising`, `awake`. `down` is the height of the root, `lean` its turn about its own origin (so well under the sea while it sleeps), `open` how far the hands are, `arm` the height of the arm on the ice: asleep it is sunk 45 m, so that it passes for a ridge, and it rises with the rest. Blend from one to the next over 20 to 40 seconds, slowly at both ends. When it goes back to sleep, close the hands first, then go down.
- `glow`: `SM_Sleeper_Glow` goes to `at` on the root and is what one sees; a point light without shadows goes to `lamp`, in this colour and with this reach, and lights the insides of the fingers. Both 0 while it sleeps (scalar `Glow`). Keep it faint.
- `Arm` is on its own origin: the wrist at 0, the fingers towards +X, the ice at 0. A slow turn of 1 to 2 degrees about Z is enough to show that it moves.
- `Eye`, `LidTop`, `LidLow` and `Socket`: the ice is at 0. The lids turn from none to `open`. Turning `Eye` about X makes it look towards somebody: a roll of 27 degrees looks at somebody 70 m away in +Y (check the direction by eye).

Not included, and needed around it: low cloud and height fog, and for the eye a patch of clear dark ice to see it through. Close shots of the arm: stay 150 m or more away, nearer the edges of its snow look smeared.

Distances that worked in the pictures: 2,250 m from the ferry, 1,900 m from the ice, the arm 400 to 1,150 m away, 1,500 m in the storm.
