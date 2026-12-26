# Preview of acted scenes without Unreal

Runs the real `WRMoments.cpp`, `WREndings.inl`, `WRNights*.inl`, `WRBridge.inl` and `WRTalk.cpp` against small stand-in types and draws capsule people and boxes. It shows who stands where, camera, cuts and timing. It does not show faces, clothes, snow, real cars or real light, and a scene that looks right here has not been seen in the game. Linux, g++ (C++20), Python 3 with Pillow, Node.

    sh tools/moment-preview/setup.sh /tmp/mp      # copies and builds there; run again after a pull
    cd /tmp/mp
    python3 mo_shot.py n_headlights fight 0 4.0,4.5,5.0 o/x.png 640 3 real minivan

Event, choice (`-` is the beginning), number of the outcome, seconds (or `n4`: four for each shot), picture, width, columns. An ending: `end_<id>`, `-`, `0`. Label: second and camera; camera -1 is the still picture behind the choices. After changing C++: `sh mo_build.sh`.
Environment: `PARTY=walt,mara,dale`, `CAMP=back_room|night_car` (nights that need them), `SAY=<file with the page's lines>` prints when the C++ speaks each line, `LISTEN=1` shows the picture from inside the car at a road meeting.

Who gets a seat (`h_seat`) instead of a choice takes the page: `ask`, `full`, `leave`, `tell`, `told`, `gone`. `SEATS=walt QUEUE=mara,irene LEFT=dale ACTOR=mara WAS=in:walt PARAS=1 SAY=page.txt python3 mo_shot.py h_seat ask 0 n2 o/x.png 640 3 real minivan`; `CAMP` is the place of the opening (`cabin`, `town_street`, `roadside`; without it the wreck).

`WORN=mara:tired,walt:hurt` in front of any scene: how somebody is (`tired`, `hurt`, `critical`, `sick`; two of them with `+`), which shows in how they walk.

Somebody comes back (`n_left`, `x_found`): `MET=toby` is who, `ODD=1` that the Sleeper has them, `GONE=dale` who leaves the party by the choice.

The dawn (`end_the_ice` and the other endings): `ICE=mara,toby` who is on the ice, `RET=mara` who came back when called, `FLAG=<flag>` a flag of the run, `RISE=0|1` how it is told, and `FOG=260000`, or the Sleeper is lost in the preview's haze.

Calling them off the ice (`end_call`): `ACT=next|again|end`, `ACTOR=mara` who is called, `ICE=mara,toby` all of them in order, `WAS=open:` or `back:toby`, `bell:`, `wrong:`, `lost:`, `RET=toby` who has come back so far, `FRIEND=dale`, `SAY=page.txt` with the lines of the page and `--` where the last answer ends.

Lengths and lines (all in the work folder; do not run two at once, they share a file):
1. `python3 dump.py` measures all scenes. `node len.js` writes the result to `tools/check/scene_lengths.json` (changed length or cuts).
2. `node table.js` plays 4,000 runs and collects the words of every scene.
3. `node show2.js "^r_diner"` lists cuts, people in the picture and lines. `node chk.js` finds lines too close together and pictures held too long. `node cmp_say.js` compares C++ and `reference/talk.js`.

When a build fails after a merge, a type is usually missing in `Stub.h` or `inc/`.
