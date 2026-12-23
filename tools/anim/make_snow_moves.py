#!/usr/bin/env python3
"""Writes data/moves_avalanche.json and data/moves_iceroad.json: the movements of those two intros.

Usage: python3 make_snow_moves.py ; then check_game_moves.py on both files. Units and signs: see make_intro_moves.py.
"""
import json, os
from make_intro_moves import MOVES as SHARED, fill

HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data')
AVA, ICE = {}, {}

def still(length, **tracks):
    """A pose that is held: every value given once, and breathing where a list of keys is given."""
    return {k: (v if isinstance(v[0], list) else [[0] + v, [length] + v]) for k, v in tracks.items()}

KNEEL = dict(footL=[14, -44, 9], footR=[-14, -40, 9], kneeL=[14, -1, 7], kneeR=[-14, 3, 7], legL=[1], legR=[1], soleL=[160], soleR=[160])

# Seated people of the last shot. One movement each for the whole shot, because a loop would be at some other point when the knocking
# starts: at 1.0 s the knocks, at 4.6 s the horn from the slope.
SEAT = dict(footL=[14, 38, 9], footR=[-12, 42, 9], kneeL=[16, 56, 80], kneeR=[-16, 56, 80])
JARS = dict(hips=[0, 0, 47], lean=[[0, 16], [2.6, 18], [5.2, 16]], bend=[[0, 24], [2.6, 27], [5.2, 24]], elbowL=[38, 4, 66], elbowR=[-38, 4, 66], **SEAT)

# Sitting on a step, sorting jars by feel: picks one up on her right, turns it over, sets it down on her left. A loop.
AVA['sort_jars'] = dict(length=5.2, loop=True, tracks=still(5.2, **JARS,
    twist=[[0, 8], [1.6, 0], [3.2, -8], [5.2, 8]], head=[[0, 22, 14], [1.6, 30, 0], [3.2, 24, -16], [5.2, 22, 14]],
    handR=[[0, -26, 30, 56], [1.3, -8, 34, 78], [2.4, -7, 34, 79], [3.6, -14, 32, 70], [5.2, -26, 30, 56]],
    handL=[[0, 12, 32, 72], [1.3, 7, 35, 77], [2.4, 8, 35, 78], [3.3, 28, 30, 56], [4.2, 22, 31, 62], [5.2, 12, 32, 72]]))
AVA['sort_hear'] = dict(length=9.6, tracks=still(9.6, **{**JARS, 'lean': [[0, 16], [1.7, 18], [2.6, 22], [4.3, 22], [5.1, 10], [5.9, 10], [6.3, 4], [9.6, 3]], 'bend': [[0, 24], [2.6, 28], [4.3, 28], [5.1, 14], [5.9, 14], [6.4, 18], [9.6, 19]]},
    twist=[[0, 0], [1.7, -4], [9.6, -4]], head=[[0, 30, 0], [1.2, 28, -4], [1.9, 18, 6], [2.7, 50, 10], [4.3, 50, 10], [5.0, 4, -26], [5.75, 3, -28], [6.2, 48, 4], [7.7, 50, 2], [8.5, -14, -10], [9.6, -18, -12]],
    handR=[[0, -8, 34, 78], [1.2, -7, 34, 79], [5.8, -7, 34, 79], [6.4, -7, 22, 84], [9.6, -7, 21, 85]], handL=[[0, 7, 35, 77], [0.7, 8, 34, 79], [1.3, 7, 35, 77], [5.8, 7, 35, 77], [6.4, 7, 23, 83], [9.6, 7, 22, 84]]))

# Very straight in an armchair, both arms round the case on her lap. A loop, and the same with the knocks and the horn.
CASE = dict(hips=[0, 0, 50], lean=[2], bend=[4], handL=[-9, 38, 76], handR=[10, 40, 82], elbowL=[34, 16, 78], elbowR=[-34, 16, 80], **SEAT)
AVA['hold_case'] = dict(length=6.4, loop=True, tracks=still(6.4, **CASE, twist=[0], head=[[0, 2, 0], [1.8, 3, 24], [3.0, 3, 26], [4.6, 4, -12], [6.4, 2, 0]]))
AVA['case_hear'] = dict(length=9.6, tracks=still(9.6, **{**CASE, 'lean': [[0, 2], [2.0, 2], [2.9, 9], [4.4, 9], [5.3, 1], [9.6, 0]]},
    twist=[[0, 0], [4.4, 0], [5.4, -18], [6.0, -18], [6.7, 0], [9.6, 0]], head=[[0, 2, 0], [1.3, 2, 0], [2.6, 36, -8], [4.4, 36, -8], [5.3, 2, -70], [5.9, 2, -72], [6.6, 38, -4], [8.2, 38, -4], [9.0, -16, 6], [9.6, -18, 6]]))

# Pushes a snow probe down, draws it up, pushes again, and stops at the knocks. The pole is a prop of its own that moves with the
# hands: 20 cm down at 0.8, up at 1.7. Then the floor, then the slope on her right. Hold the last frame.
AVA['probe_hear'] = dict(length=9.6, tracks=dict(
    hips=[[0, 0, 0, 95], [0.8, 0, -5, 89], [1.7, 0, -1, 94], [9.6, 0, -1, 94]], lean=[[0, 5], [0.8, 20], [1.7, 8], [4.2, 8], [5.0, 4], [9.6, 4]], bend=[[0, 8], [0.8, 17], [1.7, 9], [4.2, 9], [5.1, 5], [5.8, 5], [6.3, 10], [7.4, 9], [9.6, 5]],
    twist=[[0, 0], [4.2, 0], [5.0, 14], [5.8, 14], [6.4, 2], [7.3, 2], [8.2, 24], [9.6, 25]], head=[[0, 26, 0], [0.8, 38, 0], [1.7, 26, 0], [2.4, 38, -6], [4.1, 40, -6], [4.9, 2, 50], [5.7, 1, 52], [6.3, 42, -4], [7.2, 42, -4], [8.2, 2, 76], [9.6, 1, 78]],
    handL=[[0, 0, 33, 122], [0.8, 0, 33, 102], [1.7, 0, 33, 122], [9.6, 0, 33, 122]], handR=[[0, 0, 33, 104], [0.8, 0, 33, 84], [1.7, 0, 33, 104], [9.6, 0, 33, 104]],
    elbowL=[[0, 44, 2, 108], [9.6, 44, 2, 108]], elbowR=[[0, -44, 0, 96], [9.6, -44, 0, 96]],
    kneeL=[[0, 18, 50, 50], [9.6, 18, 50, 50]], kneeR=[[0, -18, 50, 50], [9.6, -18, 50, 50]]))

# Head and chest round to the right and up, the feet stay. Hold the last frame.
AVA['look_side'] = dict(length=2.6, tracks=dict(
    hips=[[0, 0, 0, 95], [1.4, 2, 0, 95], [2.6, 2, 0, 95]], twist=[[0, 0], [0.4, 1], [1.7, 20], [2.6, 21]], head=[[0, 3, 0], [1.2, 0, 50], [2.6, -5, 56]]))

# The knocking has stopped. The head goes down to the floor, slowly, and stays there. Hold the last frame.
AVA['look_down'] = dict(length=2.4, tracks=dict(
    hips=[[0, 0, 0, 95], [1.4, 1, -2, 94.4], [2.4, 1, -2, 94.4]],
    lean=[[0, 2], [1.5, 6], [2.4, 6]], bend=[[0, 3], [1.5, 13], [2.4, 14]],
    head=[[0, 3, 0], [0.3, 2, 6], [1.3, 40, 4], [2.4, 44, 2]]))

# From looking at the floor to the white slope on the left: the horn. Hold the last frame. Starts where look_down ends.
AVA['hear_horn'] = dict(length=5.0, tracks=dict(
    hips=[[0, 1, -2, 94.4], [1.0, 2, 0, 95], [5.0, 2, 0, 95]],
    lean=[[0, 6], [0.8, 2], [5.0, 2]], bend=[[0, 14], [0.8, 3], [1.4, 3], [2.1, 12], [3.2, 12], [4.0, 3], [5.0, 3]],
    twist=[[0, 0], [0.2, 0], [1.2, -26], [1.4, -26], [2.1, -4], [3.2, -4], [4.1, -26], [5.0, -27]],
    head=[[0, 44, 2], [0.45, 14, -30], [1.1, 2, -74], [1.4, 2, -75], [2.1, 40, 0], [3.2, 42, 0], [4.1, -4, -74], [5.0, -6, -76]]))

# Somebody who will not let it go: both hands out, a jab to the side, arms dropped, again. A loop.
AVA['argue'] = dict(length=5.2, loop=True, tracks=dict(
    hips=[[0, 0, 0, 95], [1.3, 2, 1, 94.6], [2.7, -2, 0, 95], [4.0, 1, 1, 94.7], [5.2, 0, 0, 95]],
    lean=[[0, 3], [1.0, 9], [2.4, 4], [3.6, 8], [5.2, 3]], twist=[[0, 0], [1.2, 6], [2.6, -14], [3.7, -8], [5.2, 0]],
    head=[[0, 2, 0], [1.0, 8, 4], [2.2, 4, -30], [3.0, 2, -26], [3.7, 6, 0], [4.6, -4, 6], [5.2, 2, 0]],
    handL=[[0, 24, 6, 90], [0.8, 27, 32, 116], [1.2, 30, 34, 108], [1.6, 28, 32, 116], [2.4, 26, 14, 96], [3.4, 28, 30, 114], [4.2, 25, 10, 92], [5.2, 24, 6, 90]],
    handR=[[0, -24, 6, 90], [0.8, -27, 32, 116], [1.2, -30, 34, 108], [1.7, -34, 30, 112], [2.3, -60, 22, 124], [2.9, -60, 22, 120], [3.6, -28, 30, 114], [4.4, -25, 9, 92], [5.2, -24, 6, 90]],
    elbowL=[[0, 40, -36, 106], [5.2, 40, -36, 106]], elbowR=[[0, -40, -36, 106], [5.2, -40, -36, 106]]))

# Bends to a beam, tears it up and throws it to his right. A loop. The feet stay where they are.
AVA['heave'] = dict(length=4.4, loop=True, tracks=dict(
    hips=[[0, 0, 0, 94], [0.45, 0, -12, 82], [0.9, 0, -18, 66], [1.4, 0, -18, 65], [2.1, -2, -3, 92], [2.6, -5, 0, 94], [3.4, -1, 0, 94], [4.4, 0, 0, 94]],
    lean=[[0, 6], [0.45, 34], [0.9, 60], [1.4, 62], [2.1, 12], [2.7, 4], [3.5, 8], [4.4, 6]], bend=[[0, 8], [0.9, 24], [1.4, 24], [2.1, 6], [4.4, 8]],
    twist=[[0, 0], [1.4, -4], [2.1, 10], [2.6, 34], [3.4, 6], [4.4, 0]],
    head=[[0, 14, 0], [0.9, 52, 0], [1.4, 50, 0], [2.1, 14, 14], [2.6, 8, 38], [3.4, 18, 6], [4.4, 14, 0]],
    handL=[[0, 24, 14, 88], [0.45, 20, 30, 70], [0.9, 16, 38, 38], [1.4, 16, 38, 36], [2.1, 14, 38, 104], [2.55, -20, 40, 118], [3.2, 16, 26, 94], [4.4, 24, 14, 88]],
    handR=[[0, -24, 14, 88], [0.45, -21, 30, 70], [0.9, -18, 38, 38], [1.4, -18, 38, 36], [2.1, -24, 38, 104], [2.55, -56, 22, 118], [3.2, -34, 18, 94], [4.4, -24, 14, 88]],
    elbowL=[[0, 42, -30, 104], [1.2, 40, 6, 50], [2.2, 40, -4, 90], [3.4, 42, -30, 104], [4.4, 42, -30, 104]],
    elbowR=[[0, -42, -30, 104], [1.2, -40, 6, 50], [2.2, -54, -14, 90], [3.4, -42, -30, 104], [4.4, -42, -30, 104]],
    footL=[[0, 17, 4, 9], [4.4, 17, 4, 9]], footR=[[0, -17, -5, 9], [4.4, -17, -5, 9]],
    kneeL=[[0, 22, 60, 50], [4.4, 22, 60, 50]], kneeR=[[0, -22, 60, 50], [4.4, -22, 60, 50]]))

# The wall of snow is coming: a step's worth of recoil, arms up in front of the face. Hold the last frame.
AVA['recoil'] = dict(length=1.6, tracks=dict(
    hips=[[0, 0, 0, 95], [0.35, 0, -3, 92], [0.8, 2, -12, 86], [1.6, 2, -13, 84]],
    lean=[[0, 2], [0.35, -6], [0.8, 4], [1.6, 12]], bend=[[0, 3], [0.8, 16], [1.6, 22]],
    turn=[[0, 0], [0.8, 16], [1.6, 22]], twist=[[0, 0], [0.8, 12], [1.6, 16]],
    head=[[0, 0, 0], [0.3, -8, 0], [0.9, 24, 34], [1.6, 32, 40]],
    handL=[[0, 24, 3, 89], [0.7, 6, 20, 146], [1.6, 4, 16, 144]], handR=[[0, -24, 3, 89], [0.75, -22, 16, 142], [1.6, -22, 12, 138]],
    elbowL=[[0, 40, -40, 108], [0.7, 40, 14, 112], [1.6, 40, 14, 108]], elbowR=[[0, -40, -40, 108], [0.7, -46, 4, 110], [1.6, -46, 4, 106]]))

# On the front under a table, snow to the ribs: this is the player, and the lens is where the eyes are. The right arm lies ahead and digs. A loop.
AVA['dig_prone'] = dict(length=6.0, loop=True, tracks=still(6.0,
    hips=[0, -58, 15], lean=[86], bend=[-14], twist=[0], head=[-6, 0],
    handL=[26, 34, 9], handR=[[0, -12, 43, 26], [1.6, -11, 44, 31], [2.4, -11, 43, 25], [3.6, -14, 36, 24], [4.6, -15, 38, 30], [6, -12, 43, 26]], palmL=[1], palmR=[1], elbowL=[46, 8, 9], elbowR=[-40, 22, 12],
    footL=[20, -138, 12], footR=[-18, -140, 12], kneeL=[24, -100, 9], kneeR=[-22, -100, 9], legL=[1], legR=[1], soleL=[160], soleR=[160]))

def back(tracks, y):
    """The same movement, begun `y` further forward (minus: further back). Only what is measured from the ground moves."""
    return {k: [[r[0], r[1], r[2] + y, r[3]] for r in v] if k in ('hips', 'handL', 'handR', 'elbowL', 'elbowR', 'footL', 'footR', 'kneeL', 'kneeR') else v for k, v in tracks.items()}

# At the window: one long step back from the glass, right foot first, eyes on the slope. Hold the last frame; recoil_back goes on from there.
AVA['step_back'] = dict(length=2.2, tracks=dict(
    hips=[[0, 0, 0, 95], [0.35, 3, -3, 94], [0.8, 1, -18, 92.5], [1.3, -3, -28, 93.5], [2.2, 0, -30, 95]], lean=[[0, 2], [0.4, -3], [1.2, -5], [2.2, -1]], bend=[[0, 3], [2.2, 3]],
    head=[[0, 0, 0], [0.4, -8, 0], [1.4, -5, 4], [2.2, -5, 2]],
    footR=[[0, -13, -3, 9], [0.3, -13, -3, 9], [0.36, -13, -4, 14], [0.55, -13, -18, 19], [0.76, -13, -33, 14], [0.86, -13, -33, 9], [2.2, -13, -33, 9]], footL=[[0, 12, 2, 9], [0.95, 12, 2, 9], [1.01, 12, 1, 14], [1.2, 12, -13, 18], [1.39, 12, -27, 14], [1.45, 12, -28, 9], [2.2, 12, -28, 9]],
    kneeL=[[0, 14, 40, 50], [2.2, 14, 10, 50]], kneeR=[[0, -14, 40, 50], [2.2, -14, 10, 50]],
    handL=[[0, 24, 3, 89], [0.6, 30, 8, 96], [1.5, 28, -22, 94], [2.2, 25, -26, 90]], handR=[[0, -24, 3, 89], [0.6, -30, 6, 97], [1.5, -29, -22, 95], [2.2, -25, -27, 90]],
    elbowL=[[0, 40, -40, 108], [2.2, 40, -70, 108]], elbowR=[[0, -40, -40, 108], [2.2, -40, -70, 108]]))
def later(move, to, at=0):
    """The same movement with its times moved: `to` is a list of [old, new], in the shot's time; the movement starts at `at` in both."""
    def new(t):
        for (a, b), (c, d) in zip(to, to[1:]):
            if t + at <= c + 1e-6: return b + (t + at - a) * (d - b) / (c - a)
    start = new(0)
    return dict(move, length=round(new(move['length']) - start, 3), tracks={k: [[round(new(r[0]) - start, 3)] + r[1:] for r in v] for k, v in move['tracks'].items()})

# What they hear in the last shot was first timed without words. Now they speak between the sounds: knocks 0.9, horn 5.3, knocks again 10.0.
SPOKEN = [[0, 0], [2.6, 2.6], [4.0, 5.3], [5.6, 6.9], [5.7, 10.0], [7.2, 11.5], [9.6, 13.9]]
for name, at in (('sort_hear', 0), ('case_hear', 0), ('probe_hear', 0), ('hear_horn', 4.4)): AVA[name] = later(AVA[name], SPOKEN, at)

# Down on her heels in front of the table to see who is under it: a look, a nod, and up again. The feet stay.
AVA['crouch_look'] = dict(length=5.7, tracks=dict(
    hips=[[0, 0, 0, 95], [0.5, 0, -12, 74], [1.0, 0, -22, 42], [4.4, 0, -22, 42], [5, 0, -10, 76], [5.7, 0, 0, 95]],
    lean=[[0, 2], [0.5, 24], [1.0, 46], [4.4, 46], [5, 26], [5.7, 2]], bend=[[0, 3], [1.0, 18], [4.4, 18], [5.7, 3]], tilt=[[0, 0], [1.1, 8], [4.3, 8], [5.5, 0], [5.7, 0]],
    head=[[0, 10, 0], [1.0, 10, 0], [2.0, 10, 0], [2.25, 24, 0], [2.5, 10, 0], [3.3, 8, 6], [4.4, 12, 0], [5.7, 3, 0]],
    footL=[[0, 14, 6, 9], [5.7, 14, 6, 9]], footR=[[0, -14, -6, 9], [5.7, -14, -6, 9]], kneeL=[[0, 22, 60, 50], [5.7, 22, 60, 50]], kneeR=[[0, -22, 60, 50], [5.7, -22, 60, 50]],
    handL=[[0, 24, 3, 89], [1.0, 20, 26, 50], [4.4, 20, 26, 50], [5.7, 24, 3, 89]], handR=[[0, -24, 3, 89], [1.0, -20, 30, 42], [4.4, -20, 30, 42], [5.7, -24, 3, 89]],
    elbowL=[[0, 40, -40, 108], [1.0, 42, 0, 62], [4.4, 42, 0, 62], [5.7, 40, -40, 108]], elbowR=[[0, -40, -40, 108], [1.0, -42, 0, 58], [4.4, -42, 0, 58], [5.7, -40, -40, 108]]))

AVA['hug_cold'] = SHARED['hug_cold']
STAND_AT = dict(footL=[[0, 12, 2, 9], [1.6, 12, 2, 9]], footR=[[0, -13, -3, 9], [1.6, -13, -3, 9]], kneeL=[[0, 14, 40, 50], [1.6, 14, 40, 50]], kneeR=[[0, -14, 40, 50], [1.6, -14, 40, 50]])
AVA['recoil_back'] = dict(length=1.6, tracks=back({**AVA['recoil']['tracks'], **STAND_AT}, -30))

# A hand comes up to the mouth and stays; a look to the side, at the one who has stepped back, and to the slope again. Hold the last frame.
AVA['hand_mouth'] = dict(length=4.6, tracks=dict(
    hips=[[0, 0, 0, 95], [1.0, -1, -2, 94.6], [4.6, -1, -2, 94.6]], lean=[[0, 2], [1.0, 0], [4.6, 0]], bend=[[0, 3], [1.0, 8], [4.6, 9]],
    head=[[0, 0, 0], [0.9, -4, 0], [1.9, -4, 0], [2.5, 0, -52], [3.2, 0, -54], [3.8, -7, 0], [4.6, -7, 0]], twist=[[0, 0], [1.9, 0], [2.6, -10], [3.2, -10], [3.9, 0], [4.6, 0]],
    handR=[[0, -24, 3, 89], [0.8, -6, 22, 146], [1.9, -5, 20, 147], [2.6, -8, 21, 146], [4.6, -5, 20, 147]], elbowR=[[0, -40, -40, 108], [0.8, -34, 14, 108], [4.6, -34, 14, 108]],
    handL=[[0, 24, 3, 89], [1.1, 4, 22, 108], [4.6, 4, 22, 108]], elbowL=[[0, 40, -40, 108], [1.1, 40, -6, 104], [4.6, 40, -6, 104]]))

# Outside the window, facing in: three blows with the flat of both hands at 0.60, 1.00 and 1.40, shouting, then an arm flung to the side: away from the glass.
AVA['glass_shout'] = dict(length=2.6, tracks=dict(
    hips=[[0, 0, 0, 95], [0.6, 0, 3, 94], [1.4, 0, 3, 94], [2.0, 2, 0, 95], [2.6, 0, 0, 95]], lean=[[0, 2], [0.6, 10], [0.8, 6], [1.0, 11], [1.2, 6], [1.4, 11], [2.0, 4], [2.6, 3]], twist=[[0, 0], [1.5, 0], [2.0, 22], [2.6, 10]],
    head=[[0, 0, 0], [0.6, -8, 0], [0.8, 2, 0], [1.0, -9, 0], [1.2, 2, 0], [1.4, -9, 0], [2.0, -4, -20], [2.6, 0, 20]],
    handL=[[0, 24, 3, 89], [0.35, 24, 34, 126], [0.6, 25, 52, 130], [0.8, 25, 40, 130], [1.0, 25, 52, 132], [1.2, 25, 40, 130], [1.4, 25, 52, 130], [2.0, 20, 32, 130], [2.6, 24, 8, 96]],
    handR=[[0, -24, 3, 89], [0.35, -24, 34, 126], [0.6, -25, 52, 130], [0.8, -25, 40, 130], [1.0, -25, 52, 132], [1.2, -25, 40, 130], [1.4, -25, 52, 130], [1.9, -62, 20, 142], [2.2, -64, 16, 140], [2.6, -30, 6, 96]],
    elbowL=[[0, 40, -40, 108], [0.5, 44, 4, 116], [1.6, 44, 4, 116], [2.6, 40, -40, 108]], elbowR=[[0, -40, -40, 108], [0.5, -44, 4, 116], [1.6, -44, 4, 116], [2.6, -40, -40, 108]]))

# Hurt: the right hand presses the left side, the weight on one leg. A loop.
AVA['arm_held'] = dict(length=4.8, loop=True, tracks=dict(
    hips=[[0, -4, 0, 93.5], [2.4, -4, -1, 93], [4.8, -4, 0, 93.5]], lean=[[0, 8], [2.4, 11], [4.8, 8]], bend=[[0, 7], [2.4, 9], [4.8, 7]], tilt=[[0, 5], [4.8, 5]], head=[[0, 16, 0], [1.4, 12, 18], [2.6, 14, 20], [3.6, 24, -4], [4.8, 16, 0]],
    handL=[[0, 6, 22, 104], [2.4, 6, 23, 103], [4.8, 6, 22, 104]], elbowL=[[0, 36, 2, 98], [4.8, 36, 2, 98]], handR=[[0, 17, 25, 110], [2.4, 17, 26, 109], [4.8, 17, 25, 110]], elbowR=[[0, -34, 14, 104], [4.8, -34, 14, 104]]))

# The three on the first play screen. Probing, but looking up, at whoever has just called.
AVA['probe_up'] = dict(length=4.0, loop=True, tracks=dict(
    hips=[[0, 0, 0, 94.5], [2, 0, -1, 94], [4, 0, 0, 94.5]], lean=[[0, 5], [4, 5]], bend=[[0, 7], [2, 9], [4, 7]], twist=[[0, -6], [4, -6]], head=[[0, 3, -24], [2, 5, -22], [4, 3, -24]],
    handL=[[0, 0, 33, 122], [4, 0, 33, 122]], handR=[[0, 0, 33, 104], [4, 0, 33, 104]], elbowL=[[0, 44, 2, 108], [4, 44, 2, 108]], elbowR=[[0, -44, 0, 96], [4, -44, 0, 96]]))
# On her step with a jar in her lap, straight, her face free. A loop.
AVA['sit_jar'] = dict(length=4.4, loop=True, tracks=still(4.4, hips=[0, 0, 47], lean=[[0, 7], [2.2, 8], [4.4, 7]], bend=[[0, 10], [2.2, 12], [4.4, 10]], head=[[0, 4, 0], [2.2, 6, -4], [4.4, 4, 0]],
    handL=[[0, 8, 34, 62], [4.4, 8, 34, 62]], handR=[[0, -8, 33, 63], [4.4, -8, 33, 63]], elbowL=[38, 2, 66], elbowR=[-38, 2, 66], **SEAT))
# On his knees, both hands in the snow, throwing it aside: the head stays where it is, so that he can be filmed. A loop.
AVA['dig_kneel'] = dict(length=2.6, loop=True, tracks=still(2.6, hips=[[0, 0, -4, 50], [1.3, 0, -6, 51], [2.6, 0, -4, 50]], lean=[[0, 36], [1.3, 33], [2.6, 36]], bend=[[0, 16], [1.3, 12], [2.6, 16]], head=[[0, 2, 0], [1.3, -2, -8], [2.6, 2, 0]],
    handL=[[0, 12, 42, 40], [0.6, 12, 34, 34], [1.2, 24, 26, 48], [1.9, 20, 38, 52], [2.6, 12, 42, 40]], handR=[[0, -10, 40, 42], [0.6, -12, 32, 34], [1.2, -14, 28, 40], [1.9, -14, 38, 48], [2.6, -10, 40, 42]],
    elbowL=[[0, 34, 18, 62], [2.6, 34, 18, 62]], elbowR=[[0, -34, 18, 62], [2.6, -34, 18, 62]], **KNEEL))

# The cut rope, brought up between her and Dale, shaken once, and held there. Hold the last frame.
AVA['rope_out'] = dict(length=3.0, tracks=dict(
    hips=[[0, 0, 0, 95], [0.5, 0, 3, 94.5], [3.0, 0, 3, 94.5]], lean=[[0, 2], [0.5, 8], [1.6, 6], [3.0, 5]], twist=[[0, 0], [0.5, 12], [1.2, 6], [3.0, 8]], head=[[0, 3, 0], [0.4, 14, -8], [1.0, -2, -4], [3.0, -4, -2]],
    handR=[[0, -24, 3, 89], [0.5, -14, 40, 122], [0.8, -12, 46, 114], [1.05, -14, 42, 124], [1.4, -15, 40, 119], [3.0, -16, 38, 114]], elbowR=[[0, -40, -40, 108], [0.5, -40, 6, 104], [3.0, -40, 6, 100]],
    handL=[[0, 24, 3, 89], [3.0, 25, 4, 88]], elbowL=[[0, 40, -40, 108], [3.0, 40, -40, 108]]))

# ------------------------------------------------------------------ the ice road

# Hitching: the right arm held out into the lights, tired, lifted again as the truck comes. A loop.
ICE['thumb_out'] = dict(length=6.0, loop=True, tracks=dict(
    hips=[[0, -2, 0, 94.6], [2.8, 2, 0, 95], [6, -2, 0, 94.6]], tilt=[[0, -2], [2.8, 1], [6, -2]], bend=[[0, 8], [3, 6], [6, 8]],
    twist=[[0, 5], [3, 8], [6, 5]], head=[[0, 6, -4], [1.8, 12, -8], [2.9, 0, 2], [4.6, 2, 0], [6, 6, -4]],
    handR=[[0, -54, 24, 132], [2.0, -53, 24, 126], [3.0, -55, 24, 142], [4.6, -55, 24, 138], [6, -54, 24, 132]], elbowR=[[0, -50, -10, 96], [6, -50, -10, 96]],
    handL=[[0, 12, 19, 104], [6, 12, 19, 104]], elbowL=[[0, 42, -6, 104], [6, 42, -6, 104]]))

SIT = dict(hips=[0, 0, 50], footL=[13, 46, 9], footR=[-13, 44, 9], kneeL=[15, 60, 90], kneeR=[-15, 60, 90])
def sit(length, **more): return still(length, **{**SIT, **more})

# In the passenger seat, both hands flat towards the heater. Fingers warm, a glance out of the side, back. A loop.
ICE['sit_heater'] = dict(length=8.0, loop=True, tracks=sit(8.0,
    lean=[[0, 9], [3, 11], [6, 8], [8, 9]], bend=[[0, 16], [3, 19], [6, 15], [8, 16]],
    head=[[0, 18, 0], [2.2, 22, 2], [3.4, 6, 40], [4.8, 5, 42], [5.8, 16, 2], [8, 18, 0]],
    handL=[[0, 9, 46, 84], [2.0, 9, 47, 86], [4.0, 10, 45, 83], [6, 8, 47, 85], [8, 9, 46, 84]], handR=[[0, -9, 46, 84], [2.0, -10, 45, 83], [4.0, -9, 47, 86], [6, -9, 46, 83], [8, -9, 46, 84]],
    elbowL=[34, 14, 66], elbowR=[-34, 14, 66]))

# The radio says it again, slower: the head comes up to it, then round to the driver. Hold. Starts as sit_heater does.
ICE['sit_radio'] = dict(length=6.0, tracks=sit(6.0,
    lean=[[0, 9], [2.6, 5], [6, 4]], bend=[[0, 16], [2.6, 10], [6, 9]], twist=[[0, 0], [2.4, 0], [4.0, -12], [6, -12]],
    head=[[0, 18, 0], [0.7, 14, -10], [1.6, 20, -26], [2.8, 18, -28], [4.0, 0, -68], [6, 0, -70]],
    handL=[[0, 9, 46, 84], [2.4, 9, 45, 84], [4.0, 12, 34, 64], [6, 12, 34, 64]], handR=[[0, -9, 46, 84], [2.4, -9, 45, 84], [4.0, -11, 34, 64], [6, -11, 34, 64]],
    elbowL=[34, 8, 66], elbowR=[-34, 8, 66]))

# Listening to the ice: out ahead, down at the floor, then to the driver with the question. Hold the last frame.
ICE['sit_ask'] = dict(length=6.0, tracks=sit(6.0,
    lean=[[0, 4], [2.6, 10], [4.2, 5], [6, 5]], bend=[[0, 9], [2.6, 15], [4.2, 9], [6, 9]], twist=[[0, 0], [2.6, 0], [4.2, -14], [6, -14]],
    head=[[0, 2, 0], [1.0, 2, 24], [1.9, 24, 14], [2.9, 34, 6], [4.2, 2, -66], [6, 1, -70]],
    handL=[[0, 12, 34, 64], [2.4, 20, 44, 78], [6, 20, 44, 78]], handR=[[0, -11, 34, 64], [6, -11, 34, 64]], elbowL=[36, 6, 66], elbowR=[-34, 8, 66]))

# The cab leans back and there is water on the floor: a look down at it, knees drawn up, then at the driver, one hand on the door handle. Hold.
ICE['sit_door'] = dict(length=4.4, tracks=sit(4.4,
    lean=[[0, 4], [1.0, 8], [1.8, -2], [4.4, -2]], bend=[[0, 8], [1.0, 14], [1.8, 5], [4.4, 5]], twist=[[0, 0], [1.0, 0], [1.9, -16], [4.4, -18]],
    head=[[0, 20, 8], [0.9, 34, 6], [1.7, 4, -60], [3.0, 2, -70], [4.4, 1, -70]],
    handL=[[0, 16, 34, 68], [1.4, 14, 24, 60], [4.4, 14, 24, 60]], handR=[[0, -36, 42, 80], [0.8, -45, 47, 86], [1.5, -45, 46, 84], [2.2, -45, 47, 87], [4.4, -45, 47, 87]],
    elbowL=[36, 0, 62], elbowR=[-48, 12, 76]))

# Beats the bottom of a pot held out in the left hand. The blows land at 0.40 and 1.10. A loop.
ICE['beat_pot'] = dict(length=1.4, loop=True, tracks=dict(
    lean=[[0, 4], [0.4, 6], [0.75, 4], [1.1, 6], [1.4, 4]], bend=[[0, 5], [1.4, 5]], twist=[[0, 6], [0.4, -4], [0.75, 6], [1.1, -4], [1.4, 6]],
    head=[[0, 0, 0], [0.7, -2, 3], [1.4, 0, 0]],
    handL=[[0, 16, 38, 122], [0.4, 17, 39, 120], [0.75, 16, 38, 122], [1.1, 17, 39, 120], [1.4, 16, 38, 122]], elbowL=[[0, 40, 6, 100], [1.4, 40, 6, 100]],
    handR=[[0, -30, 24, 138], [0.4, -10, 32, 122], [0.75, -30, 24, 138], [1.1, -10, 32, 122], [1.4, -30, 24, 138]], elbowR=[[0, -48, -10, 116], [1.4, -48, -10, 116]]))

# Pushing on a chest, on her knees, arms straight. Four pushes, 110 a minute. The man lies across her knees' line, 30 cm ahead. A loop.
def pushes(low, high, n=4, beat=60 / 110):
    out = []
    for i in range(n): out += [[round(i * beat, 3)] + high, [round((i + 0.45) * beat, 3)] + low]
    return out + [[round(n * beat, 3)] + high]
END = round(4 * 60 / 110, 3)
ICE['press_chest'] = dict(length=END, loop=True, tracks=still(END, **KNEEL,
    hips=pushes([0, 5, 47], [0, 3, 49]), lean=pushes([50], [45]), bend=pushes([26], [22]), head=pushes([58, 0], [54, 0]),
    handL=pushes([4, 40, 23], [4, 40, 28]), handR=pushes([-4, 42, 25], [-4, 42, 30]), palmL=[1], palmR=[1], elbowL=[30, 20, 60], elbowR=[-30, 20, 60]))

# On his back, not moving. Only his chest gives under the pushes, too little to see: he is simply still.
ICE['lie_still'] = dict(length=4.0, loop=True, tracks=still(4.0,
    hips=[0, 0, 13], lean=[-88], bend=[2], twist=[0], head=[-78, 16], tilt=[0],
    handL=[36, -40, 8], handR=[-46, -36, 8], elbowL=[40, -58, 9], elbowR=[-42, -60, 9],
    footL=[16, 80, 12], footR=[-20, 79, 12], kneeL=[18, 44, 30], kneeR=[-24, 44, 28], soleL=[-70], soleR=[-70]))

# Flat on the ice on his front, one arm out along a pole that lies in front of him, weight spread, edging it forward. The body stays put. A loop.
ICE['lie_reach'] = dict(length=5.0, loop=True, tracks=still(5.0,
    hips=[[0, 0, -40, 15], [2.4, 0, -40, 16], [5, 0, -40, 15]], lean=[[0, 88], [2.4, 85], [5, 88]], bend=[[0, -18], [2.4, -24], [5, -18]], twist=[[0, 5], [2.4, -5], [5, 5]],
    head=[[0, 6, 4], [2.0, -6, -4], [3.4, -8, 2], [5, 6, 4]],
    handL=[24, 32, 7], handR=[[0, -17, 44, 7], [2.2, -17, 54, 7], [3.2, -17, 54, 7], [5, -17, 44, 7]], palmL=[1], palmR=[1], elbowL=[46, 10, 8], elbowR=[-46, 20, 9],
    footL=[22, -122, 12], footR=[-18, -124, 12], kneeL=[[0, 32, -84, 10], [2.4, 34, -82, 10], [5, 32, -84, 10]], kneeR=[-20, -84, 9], legL=[1], legR=[1], soleL=[160], soleR=[160]))

# Standing with a coil of rope held ready, leaning towards the ice. A loop.
ICE['rope_ready'] = dict(length=3.2, loop=True, tracks=still(3.2, hips=[[0, 0, 2, 94], [1.6, 0, 4, 93], [3.2, 0, 2, 94]], lean=[[0, 8], [1.6, 12], [3.2, 8]], bend=[[0, 6], [1.6, 8], [3.2, 6]], head=[[0, -2, 0], [1.6, -4, 6], [3.2, -2, 0]],
    handL=[[0, 14, 28, 108], [1.6, 13, 30, 106], [3.2, 14, 28, 108]], handR=[[0, -16, 30, 104], [1.6, -14, 32, 102], [3.2, -16, 30, 104]], elbowL=[38, 0, 100], elbowR=[-38, 0, 98]))

ICE['hug_cold'] = SHARED['hug_cold']

def write(name, about, moves):
    rows = ['{', '"note": "Movements of the %s intro. Same format as moves.json. Written by tools/anim/make_snow_moves.py: change them there. loop: the last key equals the first and the movement repeats.",' % about]
    for n, m in moves.items():
        t = fill(m)
        rows += ['"%s": {' % n, '"length": %s,' % m['length']] + (['"loop": true,'] if m.get('loop') else []) + ['"tracks": {']
        rows += ['"%s": %s%s' % (k, json.dumps(v, separators=(',', ':')), ',' if i < len(t) - 1 else '') for i, (k, v) in enumerate(t.items())]
        rows += ['}', '}' + (',' if n != list(moves)[-1] else '')]
    path = os.path.join(HOME, 'moves_%s.json' % name)
    open(path, 'w', newline='\n').write('\n'.join(rows + ['}']) + '\n'); json.load(open(path)); print('wrote', os.path.normpath(path), list(moves))

if __name__ == '__main__':
    write('avalanche', 'Avalanche', AVA)
    write('iceroad', 'Ice Road', ICE)
