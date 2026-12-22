# People in the car

How people talk, listen and ride along while they sit in a car.

| Where | What |
|---|---|
| `data/cabin.json` | What each person is like: lively or slow, hands, fidgeting, window. |
| `WRCabin.h/.cpp` | The behaviour. No Unreal objects: who sits where and who speaks goes in, one `FWRSeatAct` a person comes out. |
| `WRCabinStage.cpp` | The director's part: who is in the car, the line being said, the car rocking on its springs. |
| `WRPoseAnim.cpp`, `PoseSeatAct` | Turns an `FWRSeatAct` into shoulders, head, arms and fingers over the sitting pose. |
| Debug menu, Pace, "People in the car" | How lively, looking, hands, small things, road, and close-ups from inside (off until each car has been seen from inside). |

Rules:

- **Nothing here may depend on who is one over.** Only on who somebody is and what they are like.
- When something is out there (`bTenseShot`, men at the car) nobody uses their hands, looks at their lap or fidgets. They look out and ahead.
- Eyes go first, then the head, then the shoulders. Listeners notice one after the other. The driver only steals glances.
- One hand a line, on a loud word, and back before the next line. The elbow stays below about 110 degrees, or the sleeves fold up; `broad` keeps the upper arm by the body.
- A line moves the lips of whoever says it, in ordinary dialogue too (`StartLine` calls `BeginTalk`). A line without a recording still moves the body.
- Somebody who is acting (`IsActing`) is left alone.
