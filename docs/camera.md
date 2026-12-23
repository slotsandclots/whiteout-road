# The camera

How scenes are filmed. The reasons and the films behind it are in `docs/camera-guide.md`. To see what every camera shows without Unreal: `tools/scenes/preview/`.

## Rules

1. Still is the default. A camera moves only when something has changed, and shakes only when somebody loses control.
2. Too much room in the picture. In a tense close-up the empty side is behind the head.
3. Wide shots are sharp from front to back. A threat is small and early, without a cut to it and without a sound hit.
4. Every choice has one held picture with everybody it concerns.
5. The camera never treats the one who is "one over" differently from the others.

## Behind the text

`GetShotView`, `UpdateCamera` and `GetFocusView`. `IsTenseChoice` (WRCine.cpp) lists the frightening events; add new ones there.

| | Calm | Frightening choice |
| --- | --- | --- |
| Camera | still for `cam.wait` seconds, then a slow push | still for `cam.wait` seconds, then the lens closes in to `cam.creep` |
| Where from | the stage's `shots` | the stage's `watched` shot in `scenes.json`, unless the moment holds a picture of its own |
| Close-up | long lens, soft background, room in front of the face | wider and sharper, room behind the head (`cam.empty`) |

The camera aims `cam.below` degrees under the head (twice that in a frightening choice): with more, the black bar at the top cuts the hair.
All of it can be changed in the debug menu (F8), on the camera page.

`PickFocus` chooses the side of a close-up when somebody starts to speak and keeps it until they stop. Whoever stands freely turns to
the camera; whoever holds a pose, sits, lies or acts does not, so the camera goes round to where the face looks: the body, plus the
head of the pose at `moveAt`, plus the glance they can manage. People, trunks, pieces of the set, vehicles and the walls of a room (its
`dry` boxes) count against a side, and so does crossing the line to whoever spoke last. Where it has to come nearer, the lens gets
wider. If only the back of the head is left, or something is in the way on every side, the wide picture stays.

A place can say what is filmed while somebody speaks who is not there to be seen (under the floor, under the snow, on the far shore):
`"voices": [{"who": "gus", "from": [x, y, z], "look": [x, y, z], "fov": 40}]` in `data/scenes.json`. It is used only as long as they
are out of sight; with `"always": true` it also replaces the close-up of somebody who can be seen.

A close-up brings a weak light of its own (`AimFaceKey`, `look.face`): from the far side of the face, on people only, without shadow.
It is there for faces with their back to the lamp and is not meant to be seen. A scene should still light its speakers itself.

## In acted moments (WRMoments.cpp)

`MoCut` returns the shot, so it can be wrapped:

- `MoStill(MoCut(...))`: stands still, everything sharp. Uses the first position and the first look point.
- `MoZoom(MoCut(...), Wait, FOV)`: stands still, and after `Wait` seconds the lens closes in to `FOV`.
- `MoCut(...).Focus1 = 900.f` with `.FocusAt = 2.f`: two seconds in, the focus goes to 9 metres. `.Stop` low (2) makes that visible.

## In intros (data/intro_*.json)

A camera also takes `wait` (seconds of standing still), `mmTo` (the lens at the end), `focusTo` and `focusAt` (focus pull), and `stop` (f-stop, 4 if left out). One position in `from` and `look` is a still shot.
