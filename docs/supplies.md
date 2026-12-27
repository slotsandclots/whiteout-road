# Supplies you can see

The car carries what the HUD counts. One object stands for each unit, up to a cap of each kind:

| Kind | Looks like (until our own models are on the machine) | Where | Cap |
|---|---|---|---|
| fuel | red jerry cans | roof rack (load bed on a truck) | 8 |
| scrap | grey boxes of parts, two high | roof rack | 6 |
| water | pale blue bottles | boot | 12 |
| food | tins, two high | boot | 16 |
| med | small white boxes, two high | boot | 6 |

Above the cap the stack stays full; the HUD number stays exact. When a count drops, the top layer and the front of
that kind's block empty first, so the load visibly thins. A unit always has the same place, so nothing shuffles
between screens. The rules are not touched: `WRSupplies.cpp` only reads the stock when a new screen comes up.

Our own models (`models` in `data/supplies.json`, made by `tools/props`, see `docs/props.md`) take the place of the shapes as soon as they are imported:
tins with three labels, water bottles, jerry cans, first aid boxes and boxes of parts, each turned a little. The sizes in the file stay the ones of the layout.

## Tuning (no build: edit `data/supplies.json`, then `CopyData.bat`)

- `kinds`: for each resource its `area` (`rack` or `boot`), `shape` (`box` or `cylinder`), `size` in cm
  (`[length, width, height]`), `color`, `max` and `layers`.
- `order`: the order the kinds are laid out in, each in its own block from the back of its area forwards.
- `cars`: for each car, a `real` (realistic model) and a `low` (block car) layout. An area is `x` (back and front,
  cm from the car's middle, + is forwards), `y` (its width) and `z` (the height of the surface things stand on).
  `rails: true` draws two roof rails under it. `like` sends the openings' own cars to one of the four layouts.
- `own`: the same two areas for the vehicles we modelled ourselves. Their heights were measured on our models (snow
  included). They count only when that model is on this machine; otherwise the stand-in gets the layout under `cars`.

**It is off at first.** Switch it on with F8, Pace, "Supplies on the car"; it shows from the next page on.

`node tools/supplies/check.js` checks every car in each of its looks for counts from 0 to past each cap: everything stays
inside its area, nothing overlaps, and no unit moves when the counts change. `--svg <folder>` writes a top and side
view of each car.

## To check on the PC

**Never compiled in Unreal and never seen.** Without the imported models the objects are plain coloured boxes
and cylinders. The switch should stay off until the models are imported and Noble likes it.

The snowplow, ambulance, hearse and snowcat are measured. The heights of the minivan's, the pickup's and the cruiser's
roofs and boots are guesses (City Sample meshes are not in the repository).
On the first run, look at the car at the roadside, at camp and in the high shot behind it while driving:

- Do the cans sit on the roof, not in it or floating above it? Change that car's `real` `rack` `z`.
- The minivan's and the cruiser's boots are inside a closed body: the bottles and tins show only through the glass.
  If they cannot be seen, put those kinds on the rack too (`"area": "rack"`) or raise the boot's `z`.
- The pickup's load stands on its bed, the snowplow's on the salt behind the cab, the other three carry all of it on the roof.
