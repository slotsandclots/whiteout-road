# Handover: the acted intros of the Hospital and Funeral openings

State of Dec 23 2026, 00:30 UTC. Nothing here is under way. Everything up to PR 86 is in `wip/second-build` (checked at cda0dd5); the scripts, this page and one import fix are on `wip/hospital-funeral-handover`. Nothing is in `main`.

## Status, kept apart

"Blocky preview" is the game's own `WRIntro.cpp` compiled in the cloud against stand-in Unreal types, drawn with ball-and-stick people. It shows framing, timing and pop-ins. It says nothing reliable about light, faces, clothes or materials.

| Part | Implemented | Compiled in Unreal | Tested | Seen in Unreal | Independent review | Approved by Noble |
| --- | --- | --- | --- | --- | --- | --- |
| Hospital, up to PR 62 and 63 | yes | yes | played on the PC, 35 stills | yes, `intros/round-3/hospital_2` | 6.5/10, first play screen 7/10 (stills only) | no |
| Hospital round 3, PR 80: modelled snow, softer burner, flashlight and ledger in hands | yes | yes, in 5690683 | blocky preview | **no** | not separately | no |
| Hospital round 4, PR 86: all look at the ringing door, Mara under the lamp, new first play camera | yes | **no**: about 45 lines in `WRIntro.cpp`, `WRScenes.cpp`, `WRDirector.cpp/.h` | blocky preview, every frame at 24 fps, data checks | **no** | blocky stills only: "much better", its last two points are fixed | no |
| Snow models `intro_snow` | yes | n/a | the import stopped with `KeyError 'T_Plain_D'`; the missing files are now on `room-files` 7f11edf, **import not tried again** | **no** | no | no |
| Prop models `intro_props` | yes | n/a | imported on the PC | Hospital: blanket and drip bag, in the pictures above. Funeral: **no** | as part of the scene | no |
| Funeral, up to PR 47 and 51 | yes | yes | played on the PC, stills | yes, `intros/round-2/fun.jpg` | 6.5/10 (stills only) | no |
| Funeral fixes, PR 62 and 63: lit faces, wreckage as models, play camera | yes | yes, in 5690683 | blocky preview, every frame at 24 fps | **no** | no | no |

Noble has not commented on either intro. The compile results come from the build thread, not from my own run. Nobody has judged movement, timing by ear, or sound in Unreal; the reviews saw stills.

What Noble did say (Dec 21 and 22): the reference picture is "Just an example of the "vibe""; and "I think a narrator kinda ruins it. I'd rather just have pure dialogue between characters". The rest of the staging is Claude's.

## What happens

Times follow the voice files, so they move when voices change.

**Hospital**, about 80 s. `ceiling`: you lie in bed, Toby and Mara talk over you. `ward`: Sam, a message on the board, a tannoy, the dark doorway. `hall`: an empty corridor with a trail in the snow, wet prints of bare feet. `call`: the generator dips, Irene lights a burner, a call bell rings behind a door with light and feet under it; Mara: "Nobody. That room's empty." `ring`: five people in five doorways look at that door. Then the first play screen.

**Funeral**, about 85 s. `box`: the coffin and Father Emil. `windows`: the congregation, the windows whiten. `roof`: June shouts, the roof falls. `name`: dark, Conrad calls. `ring`: light on the survivors round a wounded stranger, June at the door by the bell rope. Then the first play screen.

## Files

| What | Where | Edit by hand? |
| --- | --- | --- |
| The intros | `data/intro_hospital.json`, `data/intro_funeral.json`; format in `docs/intro-format.md` | **No, generated** by `tools/intros/hospital.py` and `funeral.py` |
| Body movements | `data/moves_hospital.json`, `data/moves_funeral.json` | No, `tools/anim/make_room_moves.py` |
| Playable rooms of both | scenes `hospital` and `funeral` in `data/scenes.json` | No, `tools/scenes/make_rooms.py` takes room and people from the intro's last shot. The cameras and the player's place are in that script |
| Text and rules | `data/opening_hospital.json`, `data/opening_funeral.json` | Yes, except `"cinematic"`, which `tools/intros/opening_text.py` copies from the intro |
| Tannoy and priest lines | `data/radio_lines.json` | Yes |
| Models | `tools/rooms/intro_props.py`, `intro_snow.py`; ready FBX files on branch `room-files` (never merge it) | Python and `bpy` |
| Player | `WRIntro.cpp`; for play screens `WRScenes.cpp`, `WRDirector.cpp` | Yes |

Previews and review pictures, in the project's files and **not in git**: `room-intros/` (blocky sheets of every round and model pictures), `intros/round-1` to `round-3` (Unreal), `reviews/round-2/room-intros.md`, `reviews/round-4/intros-real-1.md` and `intros-real-2.md`. If Codex cannot open these, they have to be copied to it.

## Working on them

Run from the project root, on Linux (g++ with C++20, Python with Pillow; checked in the cloud only, not on Windows).

    python3 -B tools/anim/make_room_moves.py        movements, if they changed
    python3 -B tools/intros/hospital.py             or funeral.py: writes data/intro_*.json
    python3 -B tools/scenes/make_rooms.py           the playable rooms, if a last shot changed
    python3 -B tools/intros/opening_text.py         if a line changed
    then copy data/ to WhiteoutRoad/Content/Data (CopyData.bat); data alone needs no build

Preview and checks. The output lands in `tools/intros/preview/build`, which git ignores:

    sh tools/intros/preview/build.sh
    python3 -B tools/intros/check.py
    python3 -B tools/intros/preview/models_as_boxes.py hospital "python3 ../keys.py" "python3 ../check24.py hospital 79.5" "python3 ../shot.py hospital 24,57,65.5,75 h.png 900 2"
    node reference/validate.js ; python3 -B tools/check/names.py

`check24.py` lists everything that appears, vanishes or jumps inside a shot. `check.py` lists what is switched away from a cut; the eight lines it prints now are lamps and candles going on or out, and are meant. The Funeral shows one entry in `check24.py` at 39.42 s, two props switched off just before the roof falls: the same candle flames.

In Unreal: `Play.bat -WROpening=hospital -WRSeqFrom=36 -WRSave=<temp file>`. Import on the PC: copy the folder from `room-files` to `_blender\import\`, run `tools\rooms\import_room.py <folder>` in Unreal, the last line must read "0 faults". The stopped `intro_snow` import may have left the shared material `/Game/Own/Shared/M_Own_solid` empty in that editor session; a clean import writes it anew.

## Easy to get wrong

- Centimetres, x forward, y right, z up. In a movement +x is the person's **left** and a positive head turn is to their **right**.
- Things people hold go on the cast's `wears` with bone `hand_r`, plus a grip (`palmR` below 0) in the movement. As a separate prop they float.
- Unreal is much brighter than the preview. Keep candela low, most of all on faces and near the burner. All light values of PR 80 and 86 are estimates.
- The opening rooms use camera 0 of `shots` for the first play screen and camera 2 for the next one; the text takes the lower part of the picture.
- A key bound to a line (`call.tea.said+0.7`) moves with the voice. Moving a cut means moving lights, props and movements with it.
- Nobody and nothing may appear or vanish inside a shot. Cameras stay still unless there is a reason (`docs/camera.md`).
- In the Hospital the ringing door exists twice: in the corridor at y -2000 (x 1380) and in the last picture at y 2500 (x 140). Both must look the same: lit pane, light under it, lamp beside it.

## Known problems

1. PR 86 is not compiled. New in it: `flicker`, `phase`, `swing` and `stutter` also work in `data/scenes.json`, so lamps in Avalanche, Funeral and Ice Road rooms change too. If it fails, the C++ is in commits f877ea7 (`git show f877ea7 -- WhiteoutRoad/Source`).
2. Until `intro_snow` is imported the Hospital corridor has no snow and no footprints, and Toby's question about bare feet points at nothing.
3. Rooms are still plain boxes in both intros. Our own modelled corridor and church (PR 72, `wip/own-rooms-2`, not merged) are for the play screens only, so the look jumps between intro and play. PR 72 was also built before PR 86: its ringing door, lamp, ledger, drip stand and first camera are in the old places. Merging it needs `python3 -B tools/scenes/make_rooms.py` and a look at the `own` block.
4. Toby's face looks too pale and not yet like a boy of 15. That belongs to the characters.
5. Some mourners share a face; there are too few different people.
6. Old pictures of the Hospital went black in the middle of a shot. The cause was never found (`-WRSeqFrom` late in an intro is suspected).
7. The voices are the old tool's; Noble finds the newer ones still "somewhat 'AI' and not natural".

## Tried and dropped

- A narrator: Noble's wish, all lines are spoken by people, the tannoy or the priest.
- Drawing Mara's flashlight and Agnes's ledger as loose props: they floated.
- A long hold on the message board, a long push behind the heads in the church, and an empty corridor under Mara's line: nothing to look at. Faces instead.
- The wreckage of the roof from boxes, a ball as blanket, an egg as drip bag: read as toys, now models.
- Snow in the corridor as flat patches: looked cut out, now `intro_snow`.
- Lamp above the ringing door: outside the frame of the last picture, so it hangs beside the door.
- Linen on the floor: read as pebbles.

## What comes next

1. Compile, import `intro_snow` again, then look at both intros in Unreal, in motion. Hospital: 24, 38, 45, 57, 64, 65.5, 72, 76, 79 s and 30 s of the first play screen. Funeral: 36, 62, 72, 78, 83 s and the first play screen. What to look for is in `docs/pc-queue.md`.
2. Correct the light from those pictures.
3. Decide whether the intros move into the modelled rooms. They would also need the ward, a second corridor and a whole roof that falls.
4. Show Noble; nothing here has been approved.
