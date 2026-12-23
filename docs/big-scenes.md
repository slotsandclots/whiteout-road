# The big scenes of the Sleeper's story

Four scenes of the rules are acted out: `WRSleeper.inl`, a part of `WRMoments.cpp`. Everything about acted scenes in general is in [moments.md](moments.md), everything about framing in [camera-guide.md](camera-guide.md). They have been seen in the block preview and, the first one, in a Blender film. **None has been seen in Unreal yet.**

| Scene | Page | Measured from | What it shows |
|---|---|---|---|
| Somebody walks off | `Act` = `h_walk`, then `h_walk/<how>` | the fire: `Path(along, aside)` is the lane into the dark | the boots that stayed, their face, how far the dark goes, the others going the same way |
| Who gets a seat | `h_seat/<page>` | the car: `G(X, Y, Z)`, on the side the others are on | what the last answer led to, then the next one who asks |
| Somebody you left comes back | event `n_left` | the fire: `Edge()` is where they stop | one too many at your fire. Whoever the Sleeper has stands still and is not cold |
| You drive back for them | event `x_found` | the front of the car: `F(X, Y, Z)` | their tracks, their back, their face |

## Pages that are not events
The first two are written by the rules, not by an event file. The page says what it shows:
- `Act`: the scene and how it goes on, `ActWho`: who it happens to.
- `ActWas`: what the last answer led to, `in:toby` or `out:toby`. It is shown first.
- `ActParas`: how many paragraphs belong to that. The lines after them wait for the next face (`FWRSequence::LateFrom`, `LateAt`).

Nothing in the picture changes the rules. A page without `Act` is shown as before.

## Rules these scenes keep
- Whoever goes is gone at a cut, or walks until the picture is dark. Nobody disappears while you look.
- Whoever was told no goes back to the others and stays in the picture until the car has left.
- Sam cannot walk. They sit, and change places only at a cut.
- The others the Sleeper has (`Others`) are small, far off and never mentioned.
- When a scene has to wait for its lines, use `SayLength`, not a fixed time.

## Bare feet and boots
Our own models, made by `tools/film/feet.py` and `tools/film/boots.py`, brought into Unreal with `tools/film/import_feet.py`. Until that is done the walker keeps the boots on and the pair in the snow is made of simple shapes.

## Trying them
- In the game: F8, "Go to", "Somebody walks off". `n_left` and `x_found` are in the list of events.
- Without Unreal: [tools/moment-preview](../tools/moment-preview/README.md).
- As a film without Unreal: [tools/film](../tools/film/README.md).
