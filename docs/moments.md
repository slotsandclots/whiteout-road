# Acted moments during play

`WRMoments.cpp` stages the encounters: raid, checkpoint, flare, strangers, wolves, ditch, ice, the men round the car
(`n_window`) and the man in the long coat (`r_walker`). `BuildEventIntro` makes what plays when the event comes up,
`BuildEventOutcome` what plays after the choice. The rules have already decided; a moment only shows it, and has to match its text.

- **Players.** Everybody in a moment is an `FMoPlayer` with keys: `MoPlace`, `MoGo`, `MoFace`, `MoAct`, `MoStop`. Where somebody
  is at a time follows from the keys alone, so skipping is safe. A key counts from its time on: a `MoPlace` after a `MoGo` cancels the
  walk, so place first and go a moment later. An act that follows another act starts from standing; give it `In = 0` when it
  begins in the pose the last one held.
- **People you travel with** are borrowed (`BorrowPlayer`, `NextTo`) and given back where the next screen has them.
  Nobody may appear or vanish in view: put people in place on a cut, in the pose the cut shows.
- **The picture behind the text** is an `FWRHold` (`During` for the choice, `After` for the result): the stage, the camera, where the car is,
  whether the party has got out (`bOut`, `Spots`). `Quiet()` is a result without a sequence, only a picture.
- **Night.** `StageFor` puts night events where the party sleeps: camp fire, car, cabin or town. A moment has to work at all
  four. `PickView` takes the first of several cameras that the car and the party do not stand in front of; `MoWayIn` says from which side
  strangers come. Where there is no camp fire, strangers and wolves bring a small one.
- **Movements** are written in `tools/anim/make_moment_moves.py`, which writes `data/moves_moments.json`; copy it with `CopyData.bat`.
  Check with `python tools/anim/check_game_moves.py data/moves_moments.json`.
