# The debug menu

Press **F8** at any time, or click **Debug (F8)** in the corner or at the foot of the start screen. The menu opens at the side of the screen and the game goes on beside it. F8 closes it.

| Page | What it does |
|---|---|
| Go to | Any opening (locked ones too, with or without its cinematic), any part of a day, walk, event or ending. |
| This run | Food, water, gas, medicine and scrap, morale, weather, the car, the things you carry, who is awake at night. |
| People | Who is in the car, how much each of them trusts you, hunger, wounds and fever, known secrets, and who is not who they were. |
| This event | How likely each outcome of the event on screen is, and how often the event comes up. |
| Rules | Difficulty and odds of the whole game. |
| Picture | The new picture, off by default. See `docs/rendering.md`. |
| Light, Camera | The whole game, or only the place or the camera you are looking at. |
| Sound | Volumes, wind, music, and how loud each voice is. |
| Pace | Speed of the cinematics and the text, skipping the intros and the day cards. |

At the foot: **Freeze** stops the scene, so that light and camera can be set in peace; **Copy my changes** puts a list of them on the clipboard, to paste into the chat; **Undo all sliders** takes every one back (not what you did to the run). An amber label is a changed value, "undo" beside it takes back only that one.

## What is kept

- Sliders are kept in `Saved/SaveGames/WhiteoutRoadTuning.json`, one file of their own, and count again the next time the game starts. The data files are never written to. To make a value final, change it in `data/` and undo it in the menu.
- Jumping, changing the run itself, or changing a number of the rules or odds makes it a **test run**: it is not recorded, unlocks nothing and does not touch the save file. The next run from the start screen is a normal one, unless a rule or the odds of an event are still changed.
- Rules, "Unlocks and 1911": whether a new run has only what you have unlocked, and what the old road costs. This run, "Pages from 1911 you know": set it to 8 and go to the gate to get the choice to read the names. The events of the old road (`y_...`) are in the list with the others.
- With `-WRSave=<file>` the sliders are kept beside that file. `-WRTuning=<file>` uses another file, `-WRNoTuning` neither reads nor writes one. Runs that play themselves ignore the sliders unless `-WRTuning` is given.

## A run that visits scenes by itself

`-WRScript=<file>` plays a list of steps, for checking many scenes in one launch. One step a line, the second first: `6 go night`, `9 shot camp`, `10 event n_voice`, `40 state`, `42 quit`. The words are in `WRScript.cpp`: shot, go, event, opening, skip, choose, f8, tab, click, wheel, tune, undo, vigil (stands the night watch by itself), freeze, car, weather, leave, join, state, console (a word of the engine's own), audit (materials below the standard), quit. Always use it with `-WRSave=<file>`.

## Adding a control

One line in `data/debug.json`, in a group of any page (then copy `data/` to `WhiteoutRoad/Content/Data/`, as for every data file):

```json
{"label": "Food at the start", "path": "config/start/res/food", "min": 0, "max": 30, "step": 1}
```

- `path` with slashes is a number in `config`, `scavenge`, `map`, `parts`, `events`, `ending` or `opening_<id>`: file, then keys, ids or positions. It needs no code. A path that does not exist is reported in the log and shows nothing.
- `path` with a dot, such as `look.fog`, is a setting the code reads with `Tune(TEXT("look.fog"), 1.f)`. Such a line needs `"default"`.
- `"switch": true` makes it a Yes/No. `"hint"` is shown when the mouse rests on the label.
- New openings, events, endings, items, cars and companions appear by themselves.
- `"button": false` at the top of the file hides the button; F8 still works.

## Where it is

`SWRDebug.cpp` is the window, `WRDebug.cpp` what it does to light, camera, sound and jumps, `WRGameDebug.cpp` the changes to a run, `WRTuning.cpp` the kept values. None of it is part of the rules in `reference/engine.js`, and `WRCheck` never uses it.
