# The Sleeper

The thing under the sea that the endings meet at. An original design, made by script, with no bought or downloaded parts. State: seen in Blender only, never in Unreal, and not approved by Noble.

- **Asleep** it is the mountain Toby sees from the bus: a snowy ridge at sea.
- **Awake** it stands about 900 m tall. It has slept behind its hands; the fingers part a little and there is one pale light behind them. No mouth, wings, tentacles or roar.
- **Its arm** lies across the ice and passes for a pressure ridge.
- **Its eye** opens under the harbor ice, about 80 m from corner to corner. It can also be seen from the water.

Keep part of it behind low cloud: nobody ever sees all of it.

## Making it again

Needs `pip install bpy scikit-image numba scipy pillow OpenEXR`. Work folder: `SLEEPER_WORK` (default `~/sleeper-work`).

1. `python3 sleeper.py` builds the shapes (two to three minutes), `python3 sleeper.py Body Finger_3` only the named ones. The lines and radii in `side`, `HOOD`, `fingers` and `armlines` are what to change for another shape.
2. `python3 look.py ferry awake` takes a picture. Views: `ferry ice arm face turn clay storm` with `asleep`, `rising` or `awake`; `eye` and `under` with 0 to 1 for how far the eye is open. `--small` for a quick one, `--game` with the game files. The sea, the ice, the rail and the people are stand-ins.
3. `python3 pack.py light`, `python3 pack.py bake Body` (then `Hands`, `Arm`, `EyeBall`, `EyeSkin`; about a minute each), `python3 pack.py export`.

`sleeper.py` is the shape, `skin.py` the surface, `field.py` the mathematics of limbs.

## In the game

`import_sleeper.py` brings `out/the_sleeper/` into `/Game/Own/TheSleeper`. All of it uses Nanite, about 335,000 triangles, three 4K texture sets, one 2K and one 1K.

`sleeper.json` has everything a scene needs, in Unreal's centimeters and axes:

- `meshes.<part>.at`: where a part sits on the root. The body faces +X, the sea is at 0 when it stands. Body and Head at the root itself, each finger at its own knuckle.
- `meshes.Finger_n.open`: how a finger is turned when the hands are open (a quaternion x, y, z, w). Go from no turn to this one.
- `poses`: `asleep`, `rising`, `awake`. `down` is the height of the root, `lean` its turn (forward, about the sea line), `open` how far the hands are. Blend from one to the next over 20 to 40 seconds, slowly at both ends. When it goes back to sleep, close the hands first, then go down.
- `light`: where the pale light stands, on the root. Off while it sleeps.
- `Arm` is on its own origin: the wrist at 0, the fingers towards +X, the ice at 0. A slow turn of 1 to 2 degrees about Z is enough to show that it moves.
- `Eye`, `LidTop`, `LidLow` and `Socket`: the ice is at 0. The lids turn from none to `open`. Turning `Eye` about X makes it look towards somebody; 27 degrees looks at a camera 70 m away.

Distances that worked in the pictures: 2,250 m from the ferry, 1,900 m from the ice, the arm 400 to 1,150 m away, 1,500 m in the storm.
