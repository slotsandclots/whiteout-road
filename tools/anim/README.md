# tools/anim: the wreck survivors' movements

`moves.json` holds five clips as targets over time, for any humanoid skeleton. No pack content is in it.

| Clip | Seconds | What happens |
| --- | --- | --- |
| `crawl_out_getup` | 9.6 | Face down in a torn gap, drags out, all fours, head hangs, one foot under, stands with a stumble, looks round |
| `climb_out_hatch` | 6.6 | Hands on a waist-high edge, a leg over, astride, the other leg over, sits, slides off, two catching steps |
| `stagger_walk` | 2.4, loop | Four uneven steps; travels 0.90 body heights per loop (`loop_travel`) |
| `dazed_look` | 6.0, loop | Sways, looks left, hand to the head, looks right |
| `kneel_head_hold` | 5.0, loop | On both knees holding the head, rocking |

To change one: edit the tables in `poses.py`, run `python3 make_moves.py` (needs numpy), then `python3 check_moves.py`, which must say PASS.

## Format

30 frames a second. Lengths in body heights: multiply by the person's height in cm. X forward, Y right, Z up, as in Unreal; quaternions are `x y z w`
and go straight into `FQuat`. The origin is on the ground where the clip starts. `scene` says where the gap or edge must be. A loop does not repeat its first frame at the end.

`tracks`, one value per frame, all in clip space (not relative to a parent):

- `root`: the pelvis on the ground, smoothed. `pelvis`: midpoint of the two hip joints.
- `pelvis_rot`, `chest_rot`, `head_rot`: identity is upright and facing X.
- `hand_l/r`: the wrist. `hand_rot`: X to the fingertips, Z out of the back of the hand.
- `foot_l/r`: the ankle joint. `foot_rot`: X to the toes, Z up. Identity is a flat foot.
- `elbow_pole_l/r`, `knee_pole_l/r`: a point the joint aims at, for two-bone IK.

`contacts`: a string per hand, knee and foot, one character per frame, `1` while it is planted. For a foot, the ball is what stays still: the ankle may rise as the heel lifts.
`proportions`: the body the targets were made for.

## Driving a skeleton

1. In the reference pose, facing X, store for each driven bone `offset = inverse(clip axes) * bone rotation`. Then `bone rotation = track rotation * offset`. This removes the pack's own bone axes. Test one bone at a time.
2. Scale by height, but use the skeleton's own leg length for the pelvis height: `pelvis z * (own hip height / 0.53)`. If arms are a little shorter than in `proportions`, lower the chest instead of letting a planted hand slip.
3. Set the pelvis, spread `pelvis_rot` to `chest_rot` over the spine bones (for three: 25, 60, 100 percent), set the head and give the neck half.
4. Two-bone IK for arms and legs with the pole points, stretching off. Then set hand and foot rotation.
5. While a contact is `1`, keep the target where it was on the first of those frames. If a limb cannot reach, move the pelvis, not the hand or foot. For a planted knee, aim so the knee lands 0.035 above the ground.
6. Bake to an AnimSequence, 30 fps, with `root` as root motion or taken out and applied to the actor.

Fingers, face, clothing and snow are not in the data: curl the fingers slightly, and more when a hand presses on the ground.

## Blending

- The last 0.4 s of `crawl_out_getup` and `climb_out_hatch` is quiet standing. Blend into the pack's idle over 0.4 to 0.6 s with foot IK still on. Feet end about 0.17 apart.
- Enter `stagger_walk` from standing over 0.3 s; leave it on a frame where both feet are planted.
- Start people at different frames, play loops at 0.9 to 1.1 speed and mirror some (swap `l` and `r`, negate Y, and negate x and z of each quaternion).

## Movements in the game's own format

`make_intro_moves.py` writes `data/moves_checkpoint.json` (getting out of a car, tapping a roof, looking back, hugging against the cold, a hand out of a truck).
`make_room_moves.py` writes `data/moves_hospital.json` and `data/moves_funeral.json` (turning round in a doorway, sitting, kneeling, staggering up an aisle).
`check_game_moves.py <file> [--draw out.png]` checks any `data/moves*.json`.
`make_snow_moves.py` writes `data/moves_avalanche.json` and `data/moves_iceroad.json` the same way.
