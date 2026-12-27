# Acted moments during play

`WRMoments.cpp` stages the encounters: raid, checkpoint, flare, strangers, wolves, ditch, ice, the men round the car
(`n_window`) and the man in the long coat (`r_walker`). `BuildEventIntro` makes what plays when the event comes up,
`BuildEventOutcome` what plays after the choice. The rules have already decided; a moment only shows it, and has to match its text.

- **Players.** Everybody in a moment is an `FMoPlayer` with keys: `MoPlace`, `MoGo`, `MoFace`, `MoAct`, `MoStop`. Where somebody
  is at a time follows from the keys alone, so skipping is safe. A key counts from its time on: a `MoPlace` after a `MoGo` cancels the
  walk, so place first and go a moment later. Give an act `In = 0` when it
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

## One place, one opening shot, the choice, a short outcome for each option

The diner (`DinerIntro`, `DinerOutcome`) is the model for a new event. `r_kid`/`x_kid`, `r_voice`, `n_meeting` and `n_boxes` follow it:

- Each has its own pair of functions, called from `BuildEventIntro` and `BuildEventOutcome`. Add the event to `Known` there and, when it is
  frightening, to `IsTenseChoice` in `WRCine.cpp`.
- An outcome is one to three still shots at eye level. The last one is also the picture behind the text (`DiHold`), so it has to agree with it.
  An option with several outcomes is told apart by words of its `see` note, so changing that note can change the staging:
  search `Text.Contains` before you do.
- The camera never hints at who is one over.
- `r_voice` begins in the car on the scrolling road; `turn` and `feed` start a new moment on `roadside`.
- `church_hall` and `gas_stop` in `scenes.json` are plain boxes that stand in until they are modelled. The places of chairs, door and table are
  repeated in the code (`HaSeat`, `HaPlaces`, `HaCandle`, `KidMark`): keep them, or change both.
- `FMoPlayer::bOnCar`: `At`, `Z` and `Yaw` are measured from the party's car, for somebody who sits in it (the kid, the woman from the hall).
- An act that follows an act now goes over from that pose, not through standing.
- People with `"mood": "glad"` in `crew_people.json` smile, if one of the clips named in `AddRealPerson` is on the machine; otherwise the log says so.
- Somebody of the party who walks out of the picture goes on to a place out of sight. `Until` gives them back at once, and they may be in view.
- The empty place in the diner is always seat 1, across from the player (`DiExtra`); the party fills the others in the order of `DiSeatOf`.
- What an answer to an earlier choice adds (`answers` in `events.json`) has a `see` of its own. It is put after the `see` of the event, so staging can look for its words ("snowsuit hung over").
- `SetMood` changes a face: only on a cut or in the dark, because it does not blend. Held, the face stops moving. The clips that exist are Crowd_Happy, Crowd_Neutral, Crowd_Stare, Crowd_Concerned, Crowd_Angry and Crowd_Reaction_002.
- The church hall is kind first: a hand taken in both of hers, a chair patted, a smile held too long. Only then do all the heads turn. No lit shot looks back past x 480 there: the back rows are coats, and they are for the lamp to find.
- `coat_<id>` in `crew_people.json` is the woman who comes to the car in that person's coat. A new companion needs one, or she comes as the townswoman.
- Walking ends an act, so hands swing: put a walk with something in both hands (a coat, a box) behind a cut.
- The church hall says its own page during the opening (`S.Subs`, `bTextShown`): "All home" falls on the shot of whoever says it, and the lamps go on the clerk's line. If that text changes, look at the times in `HallIntro`.
- A fire lit for an event is `SeqNamed["fire"]`, so `DouseFire` puts it out as well.

## Words over the scene

What the page behind an acted scene says is spoken while the scene plays, and the page then goes straight to the choices. `SayDuring` in `WRTalk.cpp` does it for every opening and every outcome except the endings and the church hall's opening, which place their own lines. F8, Pace, "People talk while a scene plays" switches it off: then the scene plays first and the words come after it.

- **Without doing anything** the lines are spread evenly over the scene, at least 0.4 s apart, and end 0.8 s before it goes dark. More words than scene: the last picture stays until everything is said, people go on moving in it, a car that is driving away drives on.
- **`data/talk.json`, `scenes`**: a line that needs a picture waits for it: `[words of the line, which camera cut, seconds after it]`, cut 0 is the first. A fourth number is how long it is quiet after that line, or how long the last picture stays when it is the last one (1.5 after a shock); with cut -1 the line does not wait and only the quiet counts. Key: the event, or `event/choice`. All outcomes of a choice share one list. Name the lines in the order they are said; a line that is not on this page is skipped. Use it when somebody talks about what the picture has yet to show ("They've gone"), when they have to be in the picture, or after a jump in time.
- **`faces`**: strangers speak by a role (`coat`) and look like somebody of `crew_people.json` (`walker`). Without an entry their lips do not move.
- **`S.Listen`**: one more picture, the other side of the last one. Whoever answers from there is seen while they do (the road meetings: through the windshield). It comes with the line, not at a time. The last line always belongs to the last picture.
- Somebody who has to be there until the scene is over gets `Until = MoLast`, not `S.Length`: the words can make the scene longer.
- What was said on the way (the weather, dozing at the wheel, who fell asleep on watch: `LeadParas`) is said on the way: the car drives on, or the camp stays, and the scene starts after it.
- A voice is never cut off. A sound that hangs on a line (`sound.json`) is heard with that line, over the scene too.
- Somebody who skips the scene before everything is said gets the whole text to read.
- To see where the lines fall: `reference/talk.js` does the same sums as the C++. After changing the length or the cuts of a scene, change its entry in `tools/check/scene_lengths.json` (length, 1 if it says its own page, when it starts to go dark or null, the cuts). `validate.js` checks that the words and the cuts are there.

## Somebody on the road

The nine `g_<id>` meetings share one intro and one outcome (`GuestIntro`, `GuestOutcome` in `WRMoments.cpp`). The table `MoGuests` holds what differs: where they are, whether they sit, what they do before and after they see the car, and the picture of the choice. `GuestPlace` puts up what stands around them (parts that change have a name in `SeqNamed`), `GuestThings` what they carry.

- Opening, 10 s and then as long as they talk: them, with headlights a long way off; what the car sees, too small to be sure of; the picture of the choice.
- They ride: the car stops, they walk to their own door, two seconds of the place with nobody in it, and the last picture is them in the car, seen through the glass, with something of their own (Priya's pole, Emil's cake on somebody else's lap). It is their own body (`BorrowPlayer`), seated with a movement, so they can look back. `GuestThings` with `bSeated` is what they have in the car.
- Things on a figure that come later are hidden by scale, not by visibility: showing the figure shows all that is on it.
- `CarSeat(n)` is where somebody sits. One more than there are seats is squeezed in between the others; before, they vanished.
- Sam cannot walk: somebody gets out and bends down to them, and the rest is a door.
- `count`, `med` and `bag`: the player gets out, so it does not look like driving past.
- They stay: a word at the window, or the car goes by. The last picture is them, back at what they were doing.
- Own outcomes: `follow` and `round` (Priya), `pull` (Tove, the chain holds or parts).
- Sam is never seen before the van is opened, only the van and its light.

## The ten nights

`WRNights.inl`: the intros `n_who`, `n_tooth`, `n_trees`, `n_dog`, `n_midwife` (any of the four camps, round the fire), `n_above`, `n_chimney`, `n_chair` (the stage `back_room`, made by `tools/scenes/make_back_room.py`), `n_buried`, `n_keys` (the car at night), and one function for each event's outcomes.

- Round the fire, places are degrees from the side the camera is on and how far out (`At`), so they work in every camp. In the room they are the generator's numbers (`Ro`), in the car the car's own (`W`).
- People change places only on a cut. `Put` and `Crowd` give an act its own rate instead of a later start: an act that starts before its place is lost.
- What `bInside` people sit on is a height, `Z`, and that is set by a cue on the cut, like in a car on the road.
- In the room the doors, the chair, the line of light and the smoke are parts of the intro with names (`SeqNamed`), so the outcome moves the same ones.
- `Snowed`: snow against every window, and a white hill where the car was. The two are never seen in the same shot.
- What must stay unseen stays unseen: the tooth coming out, the birth, whoever is on the roof. The roof has footprints from nothing to nothing, and the picture ends there.
- Two outcomes of one answer are told apart by a few words of `see`. Change those words and the scene must change too.
- `WRNightsMore.inl` has seven more: `n_cell`, `n_ringing`, `n_ellen`, `n_awake`, `n_birthday`, `n_otherfire` round the fire, `n_exhaust` in the car.
- The other fire (`Ridge`) is a hill 23 m off with plain shapes on it, as many as you are, only ever seen from far away. For this night the camera goes round to the side where no trees are in between (`Base` 143.4).
- The husband (`n_ellen`) is never seen from the front, not even when he waves.
- Buried in the car (`Snowed`) is filmed from in there (`Inside`: down on the dashboard, the roof over them, white glass behind them). From outside there is only the pipe, and the arm that comes through.
- The wide picture from across the fire is for the opening. An outcome ends on what has changed: a face, the snow between their boots, the fire seen from the trees.
- At the cabin and in the town the far side of the fire (`Base`) is the way strangers come, not the house.
- `Leave` takes the car straight out along its own length, then in a wide curve into the camp's tree-free lane (`Lane`). A car that has to back out is seen reversing for a moment; after the cut it has turned round and drives off forwards, seen from behind. It never drives longer than the scene, or it vanishes in the picture. Nobody may stand on the lane: `Clear(true)` turns the night until the couple of `n_ellen` is clear of it.
- At `night_car` nobody can sit in front of a parked car, so there the whole night turns round it (`Clear`). A camera by the fire is moved out of the car and the plow's blade by itself (`Out`).
- Beside the snowplow, in `Lost`, "to the side" is along the truck. Places there go through `Spot`, which keeps people out of the blade and the cab.
- In the town more cars are parked: whoever walks off takes `Gone`, which goes away from them.
- An act that belongs to a `Place` starts at the SAME time as it, or the person stands up for one frame. `MoSettle` pulls an act within 0.03 s of its place onto it.
- The held picture is tipped to leave room for the text. `Keep` lifts it back (0.12), so it is the same as the last frame.
- The snowplow is taller and longer than the minivan (`bTall`): pictures in the car or on the bonnet have their own cameras for it. Check both.
- What `S.Tick` moves or lights also needs a cue at the very end, or a skipped scene stops halfway.
- Locals must not be called `C`, `Car`, `Seat` or another member of `FWRNight`: Unreal treats that as an error.
- Whoever drives off is taken from the fire first (`Board`), and footprints appear on the cut (`Prints`).

## The stops

`WRStops.inl` (and `WRStopsA.inl` to `E`): the stops of `events_more.json`, one opening shot, the choice, a short outcome for each answer. `FWRStop` is an `FWRNight` for the day: same cuts, held pictures, props.

- Everything is placed from `Site`, a spot past the parked car: `Here(Near, Right, High)` as somebody sees it who walks up to it. The parked car, up to the blade of a snowplow, takes Near 210 and more with Right between -375 and 5: no feet, no camera, no table there. A wide shot from the road side, `Here(560, -430, 145)`, is free with every car.
- `Onlookers()` places everybody who does nothing, each with a pose and a turn of their own. Give them places beside the line from the camera to what matters, never on it; five of them plus the player must fit.
- `Reach()` puts somebody so that the hand of a move lands on a thing: `Ahead` and `Right` are where that hand is, seen from their feet.
- What the text says happened must be seen: the hand on the thing, the shelf empty, the flag down. The second picture shows what it means, not the same again.
- Whoever drives off is given back first (`DriveOn()`), or they stand in the snow while the car leaves.
- `Small()` shows and hides by scale: what hangs on a person comes back with that person's visibility.

## The last bridge

`WRBridge.inl`: `x_narrows` and `x_narrows_hold` (`BridgeIntro`, `BridgeOutcome`). The place is made by `tools/scenes/make_bridge.py` and repeated in capitals at the top of both files. x runs along the road, the near edge is 0, the far one `Far`.

- **One clock.** `Drive` works out, step by step, where the car and the deck are, from when the handle is turned (`Begin` to `TurnEnd`), when it is let go (`Go`) and how fast the deck comes up (`Pull`, `Fastest`, `Stop`). Call it again after every change to these or to the speeds. It says when the front wheels touch (`Touch`), when the back ones are over (`Over`), and when a jump leaves and comes down (`Leaves`, `Down`). Cuts are measured from those, never from fixed seconds, so the van and the snowplow both work.
- One turn of the handle is 1.6 s: `TurnEnd - Begin` is a multiple of it.
- `Short`: the front wheels reach the other side and no more. `Leap`: a jump, with or without the rail at the end. `RunAndJump`: somebody on foot, on a deck that is rising.
- **Nobody changes place in view.** Whoever gets out sits in the car until then (`Rides`, `FMoPlayer::InCar`), and gets out on a cut. `Below` puts somebody under the ground who must not be seen; call it after `RunAndJump`, which sets the same height.
- Who it happens to is `Screen.Lead`, not the name in the text: the player is called You.
- `Stays`: whoever dies in the car stays in their seat, folded over below the window. Of a child there is only the empty place.
- **Blood** is only in `Caught`, once, about half a second of it, never a child. The smear on the handle in `force` is not shown either when the helper is a child.
- `Caught`: both kneel or lean at the road's edge (`lean_out`, `pulled_in`), one hand in the other's; `Strike` is when the edge is as high as the chest that hangs over it. Drops and the red on the deck are gone at the cut to the faces.
- `bClaws` (a slow car that jumps): the front lands, the tail slides off the rising edge, the back wheels hang against the road (`Drops`), and climb out (`Climbs`). `Roll` makes the gap wide enough for the tail; it is static, because the timeline asks for it long after the scene has been put together.
- `Slides`: the blow against the rail, seen from outside, before the car at rest (`Beside`).
- When each line is said: `data/talk.json`, `x_narrows/...`. After a change of cuts, update `tools/check/scene_lengths.json`. More words than scene: everything stands still at the last picture (`Finish`).
- The handle breaks loose in the same way for a friend, a stranger and one over: nothing in the picture tells them apart beforehand.
- Outcomes of one answer are told apart by words of `see`, as everywhere: change those words and the scene must change too.

## Endings

The seven endings that come from something the player did (`docs/choices.md`, "Endings you earn") have a cutscene each, in `WREndings.inl`. What the ending page says is spoken in the scene first; the page lists it again to read. The last picture stays behind the page.

| Ending | Where | Last picture |
|---|---|---|
| `save_a_seat` | the ramp, then the stern | your shoulder, and somebody small beside your car waving a glove |
| `arrived`, when a glove was forgotten | the same scene | they come up beside you with the glove |
| `everyone_but_you` | the car at the gate, then the pier | you from behind, the boat leaving, your footprints filling up |
| `all_home` | the car at the gate, then the church hall | the row of chairs from behind, no chair empty |
| `mr_pell` | an office over the harbor | you at the desk, headlights coming down the mountain behind you |
| `the_lamplight` | the diner | the lit window, your car under snow, another car stopping |
| `the_names` | the quay and the hill over the road | the hill, empty |
| `everybody_answers` | the gate, then the deck | everybody at the rail, and it has stopped snowing |

- The words of these endings meet the dawn (`docs/choices.md`, "The dawn"). `ThenDawn()` shows it after the scenes above, and `it_sleeps`, `by_name`, `the_ice` and the ferry endings are acted whole: `docs/big-scenes.md`, "The dawn".
- **To drop one**, take its line out of `Acted()` at the end of `FWREnding`. The ending still exists and is read like the others. To drop the ending itself, see `docs/choices.md`.
- `everybody_answers` has a limit: one picture each for the first five you helped, up to four more call from the group, the rest are only on the page. Your own answer two at a time. About 45 seconds as a rule, about 60 at the most.
- `all_home` and `the_names` show nobody dead and nothing done to anybody; the two bloody scenes of the game are elsewhere.
- The page's text covers the right half, so whoever the last picture is about stands in the left half. `Keep()` holds the picture still when the page comes up.
- Before the last page nothing in the pictures says who is one over.
- The boat is moved, not the harbor: `EndEnding()` puts it back.
- To see one: F8, "Go to", the ending. It needs the real sets; with basic shapes the ending is only read. `save_a_seat` needs somebody aboard, `everybody_answers` is best with helpers.
