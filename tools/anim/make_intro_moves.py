#!/usr/bin/env python3
"""Writes data/moves_checkpoint.json: the Checkpoint intro's movements, in the format the game plays (see data/moves.json).

Usage: python3 make_intro_moves.py            (no packages needed) ; then check_game_moves.py ../../data/moves_checkpoint.json

Only the tracks that differ from quiet standing are written below. Centimetres for a person whose hips are 95.9 high.
+y is the way they face, +x is their LEFT, z is up. Positive turn, twist and head turn go to their RIGHT (that is what
FWRMoveProxy does with them). Every movement starts and ends so that it can be blended with the pack's idle.
"""
import json, os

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
    handL=[[0, 24, 3, 89], [0.35, 34, 14, 104], [0.78, 52, 14, 156], [0.95, 53, 15, 146], [1.12, 52, 14, 155], [1.30, 53, 15, 146], [1.45, 50, 15, 152], [1.95, 32, 12, 104], [2.4, 24, 3, 89], [2.8, 24, 3, 89]],
    elbowL=[[0, 40, -40, 108], [0.7, 60, -14, 126], [1.5, 60, -14, 126], [2.3, 40, -40, 108], [2.8, 40, -40, 108]]))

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

def fill(m):
    out = {}
    for k, still in STAND.items():
        out[k] = m['tracks'].get(k, [[0] + still, [m['length']] + still])
    unknown = set(m['tracks']) - set(STAND)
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
