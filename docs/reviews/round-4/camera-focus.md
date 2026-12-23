# PickFocus, wip/camera-guide c587ea9 (read and calculated with approximate sizes; not compiled or seen)
Must fix
1. WRCine.cpp:281-283: `Faces` is the body's yaw. The held pose turns the head as well, up to 88 degrees (WRPoseAnim.cpp, Look.Y in Around; checked in the code). June at the Funeral: body 90, head -88, face at 2 degrees; the camera goes to -178, the back of the head, while the code thinks 64 away. Irene (Avalanche) code 55, real 95; Priya 36/65; Mara (Hospital) 47/64. bBack never fires. Add the mirrored head yaw at MoveAt to Faces; June then has clear sides at 120 and 150.
2. WRCine.cpp:280: `!bLie` lets people who lean or are propped up count as visible from any side. Joss at the lake: 82 degrees away, -48 would give 8. Holt at the checkpoint: about 135 away, crown and back of the head. Exempt only the dead; for the rest fixed yaw plus head yaw, glance 0, all sides.
Should fix
3. The speaker aims 34 degrees beside the camera and TurnReal drops the glance past 100; the code tests the camera angle instead (:282, 315-316, 539).
4. A blocked side costs only 80 and can still win (:336). If the best is blocked, keep the wide shot.
5. Event vehicles, bystanders, pines and the wreck's set aren't counted as obstacles.
6. Sides are chosen per person: pairs that cross the line, Funeral 11 of 21, Hospital 9, Checkpoint 8, others 0-3. Small penalty for crossing the last speaker's line.
Holds: yaw signs; cabin, town, roadside, shore and church for people who can turn; car, pinned driver and low-poly unchanged; state resets; no leftover zoom or focus; nearest camera 170 cm; once per speaker, not per frame.
Picture only: Joss through the windscreen, Holt's low angle, faces at 170 cm, acting people (they probably ignore the head too).
