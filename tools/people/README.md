# People from recipes

Makes up people for the game: a role and a number in, the same person out, every time. The recipe is meant to become a real MetaHuman.

| | |
|---|---|
| Works, tested in the cloud | `generate.py` (recipes), `test_people.py`, `shape.py` (face numbers to head shape), `preview.py` (rough picture) |
| **Never run** | `heads_on_pc.py`, `build_in_editor.py`, `build_people.py`. They need Unreal on Noble's PC. Don't run them before Noble asks for it. |

MetaHuman only works inside the Unreal editor, so nobody in `recipes.json` exists as a MetaHuman yet, and nothing here is in the game.

## Use
    python generate.py --role trucker --seed 12              one person
    python generate.py --role anyone --seed 100 --count 20   twenty strangers
    python generate.py --all --out recipes.json              everybody in roles.json
    python generate.py --check recipes.json                  who looks too much like whom
    python test_people.py
    python preview.py recipes.json out.jpg 8                 needs Blender's Python and the exported heads (not in git)

To add somebody: a line in `roles.json` without a seed, `--choose` prints a seed that looks unlike everybody else, write it in, make the
recipes again. `look`, `hair`, `beard` and clothes may be one word or weights. `fix` sets any single value, such as `{"face.nose": 1.2}`.
Nobody under 18 comes out of this. The mother's two children are therefore not here. No recipe aims at a real person.

The preview is rough on purpose: hair is one mass, there are no clothes, and an average of the seven heads stands in for Epic's standard head.
It shows the face, age and colouring, not how good the MetaHuman will look.

## On the PC, when Noble asks
1. `heads_on_pc.py` (in Blender) puts the seven heads of the city pack in the order of the MetaHuman head.
2. `points.py recipes.json HEADS OUT` turns recipes into head points. They hold Epic's geometry: never into git.
3. `build_people.py recipes.json OUT` shows what it would do. `--go` makes each person up to skin and hair and stops, for a look and a blind guess
   of the age, because the rig freezes the face. `--go --build trucker` rigs and builds the ones that passed.

It refuses to start while an editor is open or memory is short, uses a fresh editor for each person, skips the steps a person already
has, and rigs nobody whose look was not made first. A changed recipe counts as somebody new.
`heads_on_pc.py` needs `../characters/metahuman/match_head.py`, which is on the branch of PR 98.

## Not proven until then
- Whether the scripts run at all: names of the settings come from Epic's 5.8 documentation and the Toby test (`../characters/metahuman`).
- Whether seven mixed heads still look like natural people as MetaHumans, and look their age. Only Toby's face went this way so far.
- Real names of haircuts, beards and body values. The report of the first person lists them; put them in `options.json`.
- Eye colour, freckles, ice in the beard and shoulders are in the recipe, but the build script does not set them yet.
- Clothes are only words. The two finished Blender strangers and Toby's jacket are the only clothes we have.
- Size: about 285 MB a person at high quality, plus 246 MB shared. All 38 would be about 11 GB, too much. Build those who are needed first, or
  lower the quality for people seen from afar. Mixing clothes, hair and colours on a few finished people during a run is untried.
