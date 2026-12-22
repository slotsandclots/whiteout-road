#!/usr/bin/env python3
"""Writes data/moves_checkpoint.json: the Checkpoint intro's movements, in the format the game plays (see data/moves.json).

Usage: python3 make_intro_moves.py            (no packages needed) ; then check_game_moves.py ../../data/moves_checkpoint.json

Only the tracks that differ from quiet standing are written below. Centimetres for a person whose hips are 95.9 high.
+y is the way they face, +x is their LEFT, z is up. Positive turn, twist and head turn go to their RIGHT (that is what
FWRMoveProxy does with them). Every movement starts and ends so that it can be blended with the pack's idle.
"""
import json, math, os

STAND = dict(hips=[0, 0, 95], lean=[2], turn=[0], tilt=[0], bend=[3], twist=[0], head=[3, 0],
             handL=[24, 3, 89], handR=[-24, 3, 89], elbowL=[40, -40, 108], elbowR=[-40, -40, 108], palmL=[0], palmR=[0], armL=[0], armR=[0], chestL=[0], chestR=[0],
             footL=[12, 2, 9], footR=[-13, -3, 9], kneeL=[14, 40, 50], kneeR=[-14, 40, 50], legL=[0], legR=[0], soleL=[0], soleR=[0])
MOVES = {}

# Sitting sideways on the sill of a car, feet already in the snow. Looks towards the noise, pulls up on the door frame,
# stands. The feet never move, so they cannot slide.
MOVES['car_getout'] = dict(length=5.6, tracks=dict(
    hips=[[0, 1, -37, 57], [0.9, 0, -37, 57], [1.5, -1, -33, 58], [2.0, -2, -24, 64], [2.6, -2, -9, 82], [3.1, 0, -1, 92], [3.6, 1, 1, 95], [4.4, -1, 0, 95], [5.6, 0, 0, 95]],
    lean=[[0, 6], [0.8, 8], [1.5, 34], [2.0, 44], [2.6, 32], [3.1, 14], [3.6, 5], [4.4, 2], [5.6, 2]],
    bend=[[0, 26], [0.8, 18], [1.5, 16], [2.2, 14], [3.1, 10], [3.8, 4], [5.6, 3]],
    tilt=[[0, 2], [1.5, -3], [2.4, -5], [3.2, 2], [4.0, 0], [5.6, 0]],
    twist=[[0, 0], [0.9, 10], [1.8, 6], [2.8, 4], [3.8, 14], [4.8, 12], [5.6, 2]],
    head=[[0, 34, 0], [0.35, 34, 0], [0.9, 6, 38], [1.4, 8, 40], [2.0, 22, 22], [2.8, 12, 26], [3.6, 0, 48], [4.8, -2, 46], [5.6, 2, 8]],
    handL=[[0, 15, 4, 58], [1.3, 15, 4, 58], [1.9, 16, 6, 60], [2.6, 20, 10, 74], [3.4, 26, 6, 88], [4.2, 24, 3, 89], [5.6, 24, 3, 89]],
    elbowL=[[0, 40, -30, 74], [2.0, 42, -20, 80], [3.4, 40, -40, 108], [5.6, 40, -40, 108]],
    handR=[[0, -14, 4, 58], [0.7, -14, 4, 58], [1.35, -40, -16, 104], [2.5, -40, -16, 104], [3.3, -32, 0, 96], [4.1, -24, 3, 89], [5.6, -24, 3, 89]],
    elbowR=[[0, -40, -30, 74], [1.3, -58, -40, 90], [2.5, -58, -34, 96], [3.6, -40, -40, 108], [5.6, -40, -40, 108]],
    kneeL=[[0, 20, 40, 60], [2.6, 18, 40, 56], [3.6, 14, 40, 50], [5.6, 14, 40, 50]],
    kneeR=[[0, -20, 40, 60], [2.6, -18, 40, 56], [3.6, -14, 40, 50], [5.6, -14, 40, 50]]))

# Raps twice on the roof of the car at the left hand, without looking at who is inside. Taps land at 0.95 and 1.30.
MOVES['roof_tap'] = dict(length=2.8, tracks=dict(
    handR=[[0, -24, 3, 89], [0.8, -23, 4, 92], [1.5, -23, 4, 92], [2.3, -24, 3, 89], [2.8, -24, 3, 89]],
    hips=[[0, 0, 0, 95], [0.8, 3, 0, 95], [1.5, 3, 0, 95], [2.3, 0, 0, 95], [2.8, 0, 0, 95]],
    tilt=[[0, 0], [0.8, 4], [1.5, 4], [2.2, 0], [2.8, 0]],
    twist=[[0, 0], [0.8, -7], [1.5, -7], [2.2, 0], [2.8, 0]],
    head=[[0, 6, 2], [0.8, 8, 6], [1.6, 8, 6], [2.8, 6, 2]],
    handL=[[0, 24, 3, 89], [0.35, 34, 14, 104], [0.78, 50, 14, 182], [0.95, 51, 15, 173], [1.12, 50, 14, 181], [1.30, 51, 15, 173], [1.45, 49, 15, 176], [1.95, 32, 12, 104], [2.4, 24, 3, 89], [2.8, 24, 3, 89]],
    elbowL=[[0, 40, -40, 108], [0.7, 62, -8, 136], [1.5, 62, -8, 136], [2.3, 40, -40, 108], [2.8, 40, -40, 108]]))

# Facing away; the head comes round over the right shoulder, then the chest, and stays. Hold the last frame.
MOVES['look_back'] = dict(length=3.4, tracks=dict(
    hips=[[0, 0, 0, 95], [1.4, -3, -1, 94.5], [2.4, -3, -1, 94.5], [3.4, -3, -1, 94.5]],
    turn=[[0, 0], [0.8, 0], [2.0, 14], [3.4, 14]],
    tilt=[[0, 0], [1.6, -2], [3.4, -2]],
    twist=[[0, 0], [0.5, 2], [1.9, 30], [3.4, 32]],
    head=[[0, 3, 0], [0.25, 6, -6], [1.3, 5, 78], [2.2, 2, 104], [3.4, 2, 106]],
    handL=[[0, 24, 3, 89], [0.9, 24, 3, 89], [2.2, 15, 21, 90], [3.4, 15, 21, 90]],
    handR=[[0, -24, 3, 89], [0.9, -24, 3, 89], [2.2, -20, -17, 90], [3.4, -20, -17, 90]],
    elbowL=[[0, 40, -40, 108], [2.2, 44, -20, 108], [3.4, 44, -20, 108]],
    elbowR=[[0, -40, -40, 108], [2.2, -30, -56, 108], [3.4, -30, -56, 108]]))

# Arms wrapped round the body against the cold, rocking a little. A loop.
MOVES['hug_cold'] = dict(length=6.0, loop=True, tracks=dict(
    hips=[[0, -2, 0, 94], [1.6, 1.5, 0.5, 94.4], [3.1, 2, 0, 94], [4.6, -1, -0.5, 94.4], [6, -2, 0, 94]],
    lean=[[0, 3], [2, 4], [4, 2], [6, 3]],
    tilt=[[0, 1.5], [1.6, -1], [3.1, -2], [4.6, 1], [6, 1.5]],
    bend=[[0, 11], [1.5, 14], [3, 10], [4.5, 13], [6, 11]],
    twist=[[0, -3], [3, 4], [6, -3]],
    head=[[0, 16, -8], [1.3, 18, -10], [2.2, 8, 20], [3.6, 9, 22], [4.6, 17, 2], [6, 16, -8]],
    handL=[[0, -11, 24, 113], [1.5, -12, 25, 112], [3, -10, 24, 114], [4.5, -12, 25, 112], [6, -11, 24, 113]],
    handR=[[0, 10, 29, 108], [1.5, 11, 30, 107], [3, 9, 29, 109], [4.5, 11, 30, 107], [6, 10, 29, 108]],
    elbowL=[[0, 38, 14, 108], [6, 38, 14, 108]], elbowR=[[0, -38, 14, 106], [6, -38, 14, 106]]))

# From behind a sheet of canvas at the left side: an arm comes out, holds the cloth away for a moment, goes back in.
MOVES['canvas_hand'] = dict(length=4.6, tracks=dict(
    handR=[[0, -24, 3, 89], [1.0, -22, 5, 92], [3.2, -22, 5, 92], [4.4, -24, 3, 89], [4.6, -24, 3, 89]],
    tilt=[[0, 0], [1.2, 6], [3.2, 6], [4.4, 0], [4.6, 0]],
    twist=[[0, 0], [1.2, -14], [3.2, -14], [4.4, 0], [4.6, 0]],
    head=[[0, 3, 0], [1.4, 4, -50], [3.2, 4, -54], [4.4, 3, 0], [4.6, 3, 0]],
    handL=[[0, 26, 12, 118], [0.4, 28, 12, 120], [1.3, 66, 10, 132], [2.0, 67, 12, 135], [2.9, 66, 11, 132], [3.7, 30, 12, 118], [4.6, 26, 12, 118]],
    elbowL=[[0, 40, -30, 100], [1.3, 46, -24, 108], [2.9, 46, -24, 108], [4.0, 40, -30, 100], [4.6, 40, -30, 100]]))

# Looking down at somebody on the ground. Lifts the head to whoever stands opposite, and later turns it to a third.
MOVES['look_up'] = dict(length=9.6, tracks=dict(
    head=[[0, 31, 22], [0.5, 32, 21], [1.2, 6, 4], [1.8, 2, 0], [4.9, 3, 1], [5.5, 2, -20], [6.1, 1, -30], [9.6, 2, -29]],
    twist=[[0, 7], [0.6, 7], [1.7, 1], [5.0, 0], [6.2, -9], [9.6, -9]],
    bend=[[0, 12], [0.6, 12], [1.7, 5], [9.6, 4]],
    hips=[[0, 0, 0, 94.6], [0.8, 1, 0, 94.6], [2.0, -1, 0, 95], [5.0, 0, 0, 95], [6.4, -2, 0, 94.8], [9.6, -1.5, 0, 95]]))

# Looks down to the right, stays with it, and is the one who lifts the head late, far round to the left.
MOVES['down_then_far'] = dict(length=9.6, tracks=dict(
    head=[[0, 4, 0], [0.7, 24, 44], [1.4, 28, 50], [4.6, 27, 49], [5.4, 8, 6], [6.2, 0, -52], [6.9, -1, -62], [9.6, 0, -61]],
    twist=[[0, 0], [0.3, 0], [1.4, 14], [4.7, 14], [6.3, -16], [7.2, -21], [9.6, -21]],
    bend=[[0, 3], [1.4, 10], [4.6, 10], [6.3, 3], [9.6, 3]],
    hips=[[0, 0, 0, 95], [1.6, -2, 0, 94.6], [4.6, -2, 0, 94.6], [6.6, 2, 0, 95], [9.6, 1.5, 0, 95]]))

# Down on the right knee beside somebody, hands on the other knee. Speaks to them, then hears something and turns the head.
MOVES['kneel_by'] = dict(length=12.0, tracks=dict(
    hips=[[0, 0, -4, 50], [2.6, 1, -3, 49.6], [5.4, -1, -4, 50], [8.6, 0, -4, 50.4], [12, 0, -4, 50]],
    lean=[[0, 16], [2.6, 20], [5.2, 17], [8.4, 14], [9.4, 6], [12, 6]],
    bend=[[0, 22], [2.6, 26], [5.2, 21], [8.4, 20], [9.6, 10], [12, 10]],
    twist=[[0, 2], [8.4, 2], [9.8, 12], [12, 12]],
    head=[[0, 34, 6], [1.6, 38, 8], [2.4, 30, 2], [4.4, 37, 8], [8.3, 33, 5], [9.1, 6, 34], [9.8, 2, 46], [12, 2, 45]],
    handL=[[0, 12, 34, 53], [12, 12, 34, 53]], handR=[[0, 2, 36, 55], [2.4, 0, 37, 56], [4.4, 2, 36, 55], [8.4, 2, 36, 55], [9.6, -8, 29, 58], [12, -8, 29, 58]],
    elbowL=[[0, 44, 4, 62], [12, 44, 4, 62]], elbowR=[[0, -40, 2, 62], [12, -40, 2, 62]],
    footL=[[0, 13, 26, 9], [12, 13, 26, 9]], kneeL=[[0, 15, 70, 56], [12, 15, 70, 56]],
    footR=[[0, -13, -42, 11], [12, -13, -42, 11]], kneeR=[[0, -14, 20, 0], [12, -14, 20, 0]], soleR=[[0, 95], [12, 95]]))

# On the back with the shins held down, up on the left elbow. Waves at something far away behind the feet, twice, the second
# time smaller; lets the arm fall; the head goes back; then it turns towards a noise.
MOVES['pinned_wave'] = dict(length=12.5, tracks=dict(
    hips=[[0, 0, 0, 13], [12.5, 0, 0, 13]], lean=[[0, -58], [4.6, -58], [6.2, -66], [12.5, -66]],
    bend=[[0, 24], [4.6, 22], [6.2, 12], [9.4, 14], [12.5, 14]], tilt=[[0, 0], [12.5, 0]], twist=[[0, 6], [4.6, 5], [6.2, 0], [12.5, 0]],
    head=[[0, -2, 4], [3.0, -4, 8], [4.8, -2, 4], [6.4, -48, 0], [8.8, -46, 2], [10.0, -34, 40], [12.5, -34, 42]],
    handR=[[0, -26, -6, 84], [0.7, -38, -8, 82], [1.4, -22, -6, 85], [2.1, -38, -8, 82], [2.9, -26, -6, 82], [3.6, -34, -8, 76], [4.4, -26, -4, 74], [5.8, -38, 0, 10], [12.5, -38, 0, 10]],
    elbowR=[[0, -50, -26, 56], [4.4, -50, -26, 52], [5.8, -56, -34, 14], [12.5, -56, -34, 14]],
    handL=[[0, 24, -14, 9], [12.5, 24, -14, 9]], elbowL=[[0, 40, -46, 8], [12.5, 40, -46, 8]],
    footL=[[0, 13, 82, 11], [12.5, 13, 82, 11]], footR=[[0, -11, 82, 11], [12.5, -11, 82, 11]],
    kneeL=[[0, 15, 42, 40], [12.5, 15, 42, 40]], kneeR=[[0, -14, 42, 36], [12.5, -14, 42, 36]], soleL=[[0, -70], [12.5, -70]], soleR=[[0, -70], [12.5, -70]]))

# At the wheel of a car that has not moved for nine hours. A look at the passenger ("four times"), then two raps on the roof:
# up at the man outside the window on the left. As he walks off they turn back to the front and shout it at the windscreen; a hand comes down on the wheel. Starts 4.6 s before the raps' cue.
SEAT = dict(hips=[[0, 0, 0, 50]], footL=[[0, 13, 46, 9]], footR=[[0, -13, 44, 9]], kneeL=[[0, 15, 60, 90]], kneeR=[[0, -15, 60, 90]])
MOVES['car_ask'] = dict(length=10.4, tracks=dict({k: [v[0], [10.4] + v[0][1:]] for k, v in SEAT.items()},
    lean=[[0, 2], [1.7, 2], [2.6, 5], [4.6, 3], [5.6, 4], [6.2, 8], [8.4, 9], [9.2, 12], [10.4, 6]],
    bend=[[0, 14], [1.7, 14], [2.6, 8], [5.5, 9], [6.2, 5], [8.4, 5], [9.4, 14], [10.4, 20]],
    twist=[[0, 0], [1.7, 0], [2.5, 14], [4.2, 13], [5.6, 2], [6.3, -14], [7.7, -15], [8.5, 6], [9.7, 8], [10.4, 2]],
    head=[[0, 14, -4], [1.6, 14, -2], [2.3, 4, 42], [3.0, 7, 40], [3.8, 2, 46], [4.6, 4, 30], [5.45, 12, 6], [5.65, 0, -20], [6.2, -14, -52], [7.6, -12, -56], [7.9, -9, -50], [8.5, -4, 16], [9.0, -7, 24], [9.7, -3, 20], [10.4, 22, 8]],
    handL=[[0, 13, 40, 77], [9.3, 13, 40, 77], [9.55, 13, 36, 90], [9.72, 13, 41, 78], [10.4, 13, 40, 77]],
    handR=[[0, -13, 40, 77], [1.9, -13, 40, 77], [2.6, -21, 34, 84], [3.4, -19, 36, 82], [4.6, -12, 33, 63], [10.4, -12, 33, 63]],
    elbowL=[[0, 34, 10, 66], [10.4, 34, 10, 66]], elbowR=[[0, -34, 10, 66], [10.4, -34, 8, 64]]))

# Standing at the open back of a truck, looking out over the tailboard. Takes hold of the curtain on the left and draws it
# across, not fast. The hand's path is the curtain's edge: see SM_Army_Flap in data/intro_checkpoint.json.
MOVES['curtain_shut'] = dict(length=5.0, tracks=dict(
    head=[[0, 10, -8], [1.2, 8, -4], [2.0, 9, 2], [5.0, 9, 0]],
    twist=[[0, 0], [0.5, 0], [1.3, -26], [1.9, -24], [3.3, 16], [5.0, 16]],
    lean=[[0, 3], [1.2, 6], [3.3, 7], [5.0, 6]], tilt=[[0, 0], [1.3, -3], [3.3, 3], [5.0, 3]],
    handR=[[0, -24, 3, 89], [0.5, -22, 14, 96], [1.3, 20, 41, 122], [1.7, 22, 42, 124], [2.1, 16, 42, 124], [2.5, 4, 42, 124], [2.9, -14, 43, 123], [3.3, -40, 42, 121], [3.6, -46, 40, 120], [5.0, -46, 40, 120]],
    handL=[[0, 24, 3, 89], [1.3, 26, -8, 92], [1.9, 26, -7, 92], [3.3, 22, 8, 90], [5.0, 22, 8, 90]],
    elbowR=[[0, -40, -40, 108], [1.3, -22, 4, 104], [1.9, -22, 4, 104], [3.4, -54, 2, 104], [5.0, -54, 2, 104]]))

# On both knees at a fallen mast, both hands under it: pulls, rests, pulls again, gives up and looks across at the one who lies there.
MOVES['kneel_lift'] = dict(length=9.0, tracks=dict(
    hips=[[0, 0, -8, 50], [1.0, 0, -8, 47], [1.8, 0, -11, 49], [2.9, 0, -11, 49], [3.5, 0, -8, 47], [4.2, 0, -8, 47], [5.0, 0, -11, 49.5], [6.2, 0, -11, 49.5], [6.9, 0, -8, 48], [9.0, 0, -8, 48]],
    lean=[[0, 48], [1.0, 54], [1.8, 50], [2.9, 49], [3.5, 54], [4.2, 54], [5.0, 50], [6.2, 49], [6.9, 50], [9.0, 50]],
    bend=[[0, 24], [1.0, 28], [1.8, 20], [2.9, 19], [3.5, 28], [4.2, 28], [5.0, 18], [6.2, 18], [6.9, 24], [9.0, 22]],
    tilt=[[0, 0], [1.8, 3], [2.9, 3], [3.5, 0], [5.0, -3], [6.2, -4], [6.9, 0], [9.0, 0]], twist=[[0, 0], [6.4, 0], [7.4, 10], [9.0, 10]],
    head=[[0, 22, 4], [1.0, 26, 0], [1.8, -6, -6], [2.9, -8, -4], [3.5, 24, 6], [4.2, 26, 2], [5.0, -8, 4], [6.2, -10, 6], [7.0, 14, 30], [9.0, 12, 34]],
    handL=[[0, 15, 36, 34], [1, 15, 36, 34], [1.8, 15, 36, 34.5], [2.9, 15, 36, 34.5], [3.5, 15, 36, 34], [5, 15, 36, 34.5], [6.2, 15, 36, 34.5], [6.9, 15, 36, 34], [9, 15, 36, 34]],
    handR=[[0, -15, 36, 34], [1, -15, 36, 34], [1.8, -15, 36, 34.5], [2.9, -15, 36, 34.5], [3.5, -15, 36, 34], [5, -15, 36, 34.5], [6.2, -15, 36, 34.5], [6.9, -15, 36, 34], [9, -15, 36, 34]],
    elbowL=[[0, 34, 20, 42], [9.0, 34, 20, 42]], elbowR=[[0, -34, 20, 42], [9.0, -34, 20, 42]],
    footL=[[0, 13, -42, 11], [9.0, 13, -42, 11]], kneeL=[[0, 15, 20, 0], [9.0, 15, 20, 0]], soleL=[[0, 95], [9.0, 95]],
    footR=[[0, -13, -42, 11], [9.0, -13, -42, 11]], kneeR=[[0, -14, 20, 0], [9.0, -14, 20, 0]], soleR=[[0, 95], [9.0, 95]]))

# On the back with the shins held down, propped on the left elbow: looks along the legs at where the trucks went, says something,
# lets the head go back, then turns it to the noise beside it.
MOVES['pinned_look'] = dict(length=11.0, tracks=dict(
    MOVES['pinned_wave']['tracks'], hips=[[0, 0, 0, 13], [11, 0, 0, 13]], lean=[[0, -56], [4.0, -57], [5.6, -64], [11, -65]], bend=[[0, 24], [4.0, 22], [5.6, 14], [11, 14]],
    twist=[[0, 5], [4.0, 5], [5.6, 0], [11, 0]], tilt=[[0, 0], [11, 0]],
    head=[[0, -2, 14], [1.4, -4, 20], [2.6, -2, 12], [3.8, -4, 16], [5.4, -40, 4], [6.3, -38, 4], [7.2, -30, 38], [11, -30, 41]],
    handR=[[0, -30, 6, 20], [1.0, -30, 7, 22], [4.2, -30, 6, 20], [5.6, -36, 2, 11], [11, -36, 2, 11]], elbowR=[[0, -52, -26, 30], [4.2, -52, -26, 30], [5.6, -56, -32, 16], [11, -56, -32, 16]],
    **{k: [v[0], [11.0] + v[0][1:]] for k, v in MOVES['pinned_wave']['tracks'].items() if k in ('handL', 'elbowL', 'footL', 'footR', 'kneeL', 'kneeR', 'soleL', 'soleR')}))

def step_round(deg, length=3.0):
    """Turns to the right the way people do: eyes, chest, then one foot and the other. Each foot is lifted, turned in the air and set down."""
    c = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
    def rot(p, a): co, si = c(a); return [round(p[0] * co - p[1] * si, 2), round(p[0] * si + p[1] * co, 2), p[2]]
    turn = [[0, 0], [0.5, 0], [1.1, deg * 0.42], [1.7, deg * 0.88], [2.2, deg], [length, deg]]
    def foot(home, t0, t1):
        a, b = home, rot(home, deg); m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 17]
        up = lambda p, z: [p[0], p[1], z]
        return [[0] + a, [t0] + a, [round(t0 + 0.09, 2)] + up(a, 13.5), [round((t0 + t1) / 2, 2)] + [round(v, 2) for v in m], [round(t1 - 0.09, 2)] + up(b, 13.5), [t1] + b, [length] + b]
    def lag(p, t0, t1): return [[0] + p, [t0] + p, [(t0 + t1) / 2] + rot(p, deg / 2), [t1] + rot(p, deg), [length] + rot(p, deg)]
    toe = lambda t0, t1: [[0, 0], [t0, 0], [t1, deg], [length, deg]]
    held = lambda p: [[t] + rot(p, a) for t, a in turn]
    return dict(length=length, tracks=dict(turn=turn,
        head=[[0, 6, 0], [0.45, 4, deg * 0.62], [1.2, 1, deg * 0.95], [1.9, 0, deg + 6], [length, 1, deg + 3]],
        twist=[[0, 0], [0.25, 0], [0.8, 16], [1.5, 9], [2.3, 0], [length, 0]],
        hips=[[0, 0, 0, 95], [0.55, 3.5, 0, 94.4], [1.15, -1, 1, 94.2], [1.75, -3, 1, 94.4], [2.3, 0, 0, 95], [length, 0, 0, 95]],
        footR=foot([-13, -3, 9], 0.62, 1.12), footL=foot([12, 2, 9], 1.2, 1.74), toeR=toe(0.62, 1.12), toeL=toe(1.2, 1.74),
        kneeR=lag([-14, 40, 50], 0.62, 1.12), kneeL=lag([14, 40, 50], 1.2, 1.74),
        handL=held([24, 3, 89]), handR=held([-24, 3, 89]), elbowL=held([40, -40, 108]), elbowR=held([-40, -40, 108])))
MOVES['step_round'] = step_round(68)

def fill(m):
    out = {}
    for k, still in STAND.items():
        out[k] = m['tracks'].get(k, [[0] + still, [m['length']] + still])
    for k in ('toeL', 'toeR'):  # optional: which way a foot points
        if k in m['tracks']: out[k] = m['tracks'][k]
    unknown = set(m['tracks']) - set(out)
    assert not unknown, unknown
    return out

if __name__ == '__main__':
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'moves_checkpoint.json')
    rows = ['{', '"note": "Movements of the Checkpoint intro. Same format as moves.json. Written by tools/anim/make_intro_moves.py: change them there. loop: the last key equals the first and the movement repeats.",']
    names = list(MOVES)
    for n in names:
        m = MOVES[n]; t = fill(m)
        rows.append('"%s": {' % n); rows.append('"length": %s,' % m['length'])
        if m.get('loop'): rows.append('"loop": true,')
        rows.append('"tracks": {')
        rows += ['"%s": %s%s' % (k, json.dumps(v, separators=(',', ':')), ',' if i < len(t) - 1 else '') for i, (k, v) in enumerate(t.items())]
        rows += ['}', '}' + (',' if n != names[-1] else '')]
    rows.append('}')
    open(path, 'w', newline='\n').write('\n'.join(rows) + '\n'); json.load(open(path)); print('wrote', os.path.normpath(path), names)
