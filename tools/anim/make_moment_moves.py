#!/usr/bin/env python3
"""Writes data/moves_moments.json: the movements of the raid, the men around the car, the man in the long coat and the
other acted moments of the road and the night, in the format of data/moves.json.

Usage: python3 make_moment_moves.py            (no packages needed) ; then check_game_moves.py ../../data/moves_moments.json

Same conventions as make_intro_moves.py: centimetres, +y is the way they face, +x is their LEFT, positive turn and head
turn go to their RIGHT. Only what differs from quiet standing is written. "loop": the movement repeats. "stride": it is
played by the distance covered, that many centimetres for each time round (so its feet move back under the body, and the
checker's "foot slides" does not apply).
"""
import json, math, os
from make_intro_moves import STAND, fill

M = {}
def key(*rows): return [list(r) for r in rows]
def still(length, *v): return [[0, *v], [length, *v]]

# ---------------------------------------------------------------- giving up, being hit

M['hands_up'] = dict(length=1.6, tracks=dict(
    hips=key((0, 0, 0, 95), (0.5, 0, -2, 94), (1.6, 0, -2, 94)),
    lean=key((0, 2), (0.6, -2), (1.6, -1)), head=key((0, 3, 0), (0.5, -2, 0), (1.6, 4, 0)),
    handL=key((0, 24, 3, 89), (0.45, 38, 22, 120), (1.1, 34, 14, 166), (1.6, 33, 13, 164)), elbowL=key((0, 40, -40, 108), (0.5, 52, -4, 108), (1.6, 52, 0, 122)),
    handR=key((0, -24, 3, 89), (0.55, -38, 22, 118), (1.25, -35, 13, 162), (1.6, -34, 13, 160)), elbowR=key((0, -40, -40, 108), (0.6, -52, -4, 108), (1.6, -52, 0, 120))))

# Hit in the chest: thrown back a little, the knees go, down on one hip, over onto the side. Hold the last frame.
M['fall'] = dict(length=2.3, tracks=dict(
    hips=key((0, 0, 0, 95), (0.16, 0, -9, 92), (0.5, -4, -14, 74), (0.85, -12, -16, 42), (1.15, -18, -14, 21), (1.6, -20, -12, 17), (2.3, -20, -12, 17)),
    lean=key((0, 2), (0.16, -10), (0.5, 8), (0.85, 12), (1.2, 12), (2.3, 12)),
    tilt=key((0, 0), (0.3, -4), (0.6, -16), (0.9, -40), (1.3, -73), (1.6, -78), (2.3, -78)),
    bend=key((0, 3), (0.16, 16), (0.6, 26), (1.2, 20), (2.3, 18)),
    twist=key((0, 0), (0.2, 10), (0.9, 4), (2.3, 4)),
    head=key((0, 3, 0), (0.16, 24, 8), (0.6, 30, 4), (2.3, 26, 4)),
    chestL=still(2.3, 1), chestR=still(2.3, 1),
    handL=key((0, 8, 6, -38), (0.2, -4, 22, -6), (0.9, 0, 22, -10), (1.6, 2, 32, -16), (2.3, 2, 32, -16)), elbowL=key((0, 40, -40, -20), (0.3, 46, 0, -34), (2.3, 40, 10, -34)),
    handR=key((0, -8, 6, -38), (0.3, -14, 18, -16), (0.7, -14, 26, -16), (1.2, -6, 38, -4), (2.3, -6, 38, -4)), elbowR=key((0, -40, -40, -20), (0.3, -46, 0, -34), (0.7, -34, 20, -34), (1.2, -6, 40, -36), (2.3, -6, 40, -36)),
    footL=key((0, 12, 2, 9), (0.75, 12, 2, 9), (1.3, 22, 14, 14), (1.7, 34, 22, 15), (2.3, 34, 22, 15)), footR=key((0, -13, -3, 9), (0.75, -13, -3, 9), (1.4, 20, -4, 9), (1.7, 30, -10, 9), (2.3, 30, -10, 9)),
    kneeL=key((0, 14, 40, 50), (0.6, 18, 60, 46), (1.2, 20, 60, 34), (2.3, 26, 60, 30)), kneeR=key((0, -14, 40, 50), (0.6, -14, 60, 46), (1.2, -2, 60, 20), (2.3, 6, 60, 16)),
    legL=still(2.3, 0), soleL=key((0, 0), (0.6, 0), (0.75, 4), (1.4, 70), (2.3, 70)), soleR=key((0, 0), (0.6, 0), (0.75, 4), (1.4, 60), (2.3, 60))))

# On one knee after the fight, a hand to the ribs; gets up slowly.
M['get_up'] = dict(length=6.0, tracks=dict(
    hips=key((0, 0, -10, 50), (1.6, 1, -10, 49), (2.6, 2, -2, 56), (3.6, 1, -2, 78), (4.6, 0, 0, 91), (5.4, 0, 0, 94), (6, 0, 0, 95)),
    lean=key((0, 18), (1.6, 24), (2.6, 34), (3.6, 26), (4.6, 12), (6, 4)), bend=key((0, 30), (1.6, 36), (3, 28), (4.6, 18), (6, 8)),
    head=key((0, 44, -4), (1.4, 50, 4), (2.6, 20, 8), (3.8, 28, 0), (5, 6, -14), (6, 4, 0)),
    handL=key((0, 6, 22, 82), (2.6, 6, 26, 88), (4.6, 4, 24, 110), (6, 8, 22, 108)), elbowL=key((0, 40, 0, 84), (6, 42, 0, 108)),
    handR=key((0, -14, 32, 50), (2.4, -14, 32, 52), (3.4, -16, 28, 62), (4.4, -26, 8, 88), (6, -24, 3, 89)), elbowR=key((0, -44, 0, 70), (3.4, -46, -6, 84), (6, -40, -40, 108)),
    footL=key((0, 14, -42, 16), (2.6, 14, -42, 16), (3.3, 13, -20, 20), (3.9, 12, 2, 9), (6, 12, 2, 9)), soleL=key((0, 78), (2.6, 78), (3.3, 40), (3.95, 2), (4.1, 0), (6, 0)),
    kneeL=key((0, 14, 40, 0), (2.6, 14, 40, 4), (3.6, 14, 40, 40), (6, 14, 40, 50)),
    footR=still(6, -13, 24, 9), kneeR=still(6, -16, 70, 56)))

# ---------------------------------------------------------------- the rifle. It lies in both hands: butt side in the right, barrel on the left

READY = dict(handR=(-14, 16, 98), elbowR=(-42, -8, 104), handL=(12, 34, 116), elbowL=(40, 10, 100))
AIM = dict(handR=(-11, 25, 140), elbowR=(-46, 14, 128), handL=(-3, 52, 143), elbowL=(16, 34, 104))
SKY = dict(handR=(-14, 20, 138), elbowR=(-46, 6, 126), handL=(0, 38, 168), elbowL=(22, 34, 132))
def hold(p, t): return {k: [t, *v] for k, v in p.items()}
def gun(*rows): return {k: [[t, *p[k]] for t, p in rows] for k in READY}
def moved(p, y, z): return {k: (v[0], v[1] + y, v[2] + z) for k, v in p.items()}

M['rifle_sky'] = dict(length=5.0, tracks=dict(gun((0, READY), (0.6, READY), (1.25, SKY), (1.5, SKY), (1.58, moved(SKY, -5, -4)), (1.95, SKY), (2.7, SKY), (3.5, AIM), (5, AIM)),
    hips=key((0, 0, 0, 94), (1.5, 0, 0, 94), (1.6, 0, -3, 93.5), (2.1, 0, 0, 94), (5, 0, -1, 93.5)),
    turn=key((0, 0), (5, 0)), twist=key((0, 6), (1.3, 14), (5, 16)), lean=key((0, 2), (1.4, -3), (1.6, -6), (2.2, -2), (3.5, 4), (5, 4)),
    head=key((0, 4, 0), (1.3, -6, 0), (1.6, -2, 0), (2.4, 0, 0), (3.5, 10, -2), (5, 10, -2)),
    footL=still(5, 13, 14, 9), footR=still(5, -14, -12, 9)))
# Pointing it, not steadily: he is nineteen. A loop.
M['rifle_aim'] = dict(length=4.0, loop=True, tracks=dict(gun((0, AIM), (0.7, moved(AIM, 1, -1.6)), (1.3, moved(AIM, 0, 1)), (2.1, moved(AIM, -1, -2.2)), (2.9, moved(AIM, 1, .6)), (4, AIM)),
    hips=key((0, 0, -1, 93.5), (2, 1.2, -1, 93.2), (4, 0, -1, 93.5)), twist=key((0, 16), (2, 14), (4, 16)), lean=key((0, 5), (2, 6), (4, 5)), head=key((0, 11, -2), (1.8, 9, -4), (4, 11, -2)),
    footL=still(4, 13, 14, 9), footR=still(4, -14, -12, 9)))
M['rifle_hang'] = dict(length=2.6, tracks=dict(gun((0, AIM), (0.6, AIM), (1.8, dict(handR=(-20, 10, 88), elbowR=(-42, -30, 104), handL=(2, 26, 84), elbowL=(38, 0, 96))), (2.6, dict(handR=(-20, 10, 87), elbowR=(-42, -30, 104), handL=(2, 26, 83), elbowL=(38, 0, 96)))),
    twist=key((0, 16), (1.8, 4), (2.6, 4)), head=key((0, 11, -2), (1.6, 8, 0), (2.6, 14, 0)), lean=key((0, 5), (1.8, 1), (2.6, 1)), footL=still(2.6, 13, 14, 9), footR=still(2.6, -14, -12, 9)))

# ---------------------------------------------------------------- a fight

M['swing'] = dict(length=1.7, tracks=dict(
    hips=key((0, 0, 0, 94), (0.45, 0, -7, 92), (0.8, 1, 10, 88), (1.1, 1, 11, 88), (1.7, 0, 2, 93)),
    twist=key((0, 0), (0.45, 34), (0.8, -30), (1.1, -34), (1.7, -4)), lean=key((0, 3), (0.45, -6), (0.82, 22), (1.1, 24), (1.7, 6)), bend=key((0, 5), (0.45, 0), (0.85, 22), (1.7, 8)),
    head=key((0, 3, 0), (0.45, 2, 4), (0.85, 20, 0), (1.7, 6, 0)),
    handR=key((0, -24, 14, 100), (0.42, -34, -8, 160), (0.68, -20, 32, 150), (0.95, 2, 46, 104), (1.15, 8, 42, 92), (1.7, -20, 16, 96)), elbowR=key((0, -52, 0, 106), (0.45, -60, 0, 146), (0.95, -70, 20, 120), (1.7, -56, 0, 106)),
    handL=key((0, 26, 14, 104), (0.45, 32, 34, 128), (0.85, 36, 4, 104), (1.7, 28, 14, 104)), elbowL=key((0, 44, -10, 106), (0.85, 50, -20, 112), (1.7, 44, -10, 106)),
    footL=still(1.7, 14, 22, 9), footR=still(1.7, -14, -16, 9)))
# Takes a blow: head and shoulders go, bent double, an arm over the head.
M['reel'] = dict(length=2.2, tracks=dict(
    hips=key((0, 0, 0, 94), (0.2, 4, -10, 90), (0.7, 4, -16, 84), (1.4, 2, -12, 86), (2.2, 0, -6, 90)),
    lean=key((0, 2), (0.2, 12), (0.7, 34), (1.4, 30), (2.2, 16)), bend=key((0, 4), (0.25, 24), (0.8, 40), (1.5, 36), (2.2, 20)), twist=key((0, 0), (0.2, -20), (0.9, -10), (2.2, 0)), tilt=key((0, 0), (0.25, 10), (2.2, 2)),
    head=key((0, 3, 0), (0.18, 10, -34), (0.7, 58, -14), (1.5, 52, -8), (2.2, 28, 0)),
    handL=key((0, 24, 3, 89), (0.35, 20, 34, 140), (0.8, 10, 38, 122), (1.5, 10, 38, 120), (2.2, 18, 26, 104)), elbowL=key((0, 46, -20, 108), (0.5, 54, 10, 112), (2.2, 48, 0, 104)),
    handR=key((0, -24, 3, 89), (0.35, -30, 28, 118), (0.9, -12, 38, 104), (2.2, -20, 20, 94)), elbowR=key((0, -40, -40, 108), (0.6, -50, 14, 106), (2.2, -44, -8, 104)),
    footL=still(2.2, 14, 6, 9), footR=still(2.2, -15, -20, 9), kneeR=still(2.2, -16, 30, 48)))
# A start: the shoulders jump, half a step back, one arm up.
M['flinch'] = dict(length=1.8, tracks=dict(
    hips=key((0, 0, 0, 95), (0.14, 0, -6, 88), (0.7, 0, -7, 89), (1.8, 0, -3, 93)), lean=key((0, 2), (0.14, 12), (0.8, 8), (1.8, 3)), bend=key((0, 3), (0.14, 20), (0.8, 14), (1.8, 5)),
    head=key((0, 3, 0), (0.14, 26, 12), (0.7, 4, 6), (1.8, 0, 0)),
    handL=key((0, 24, 3, 89), (0.24, 24, 30, 128), (0.9, 26, 26, 112), (1.8, 25, 8, 92)), elbowL=key((0, 40, -40, 108), (0.3, 50, 0, 108), (1.8, 42, -30, 108)),
    handR=key((0, -24, 3, 89), (0.24, -30, 16, 104), (1.8, -25, 6, 90)), elbowR=key((0, -40, -40, 108), (0.3, -50, -10, 108), (1.8, -40, -36, 108)),
    footL=still(1.8, 13, 4, 9), footR=still(1.8, -14, -10, 9)))
# An open hand on somebody's cheek, twice, without hurry. The other stands 58 cm in front.
M['pat_cheek'] = dict(length=3.2, tracks=dict(
    hips=key((0, 0, 0, 95), (0.8, 0, 5, 94.5), (2.2, 0, 5, 94.5), (3.2, 0, 0, 95)), lean=key((0, 2), (0.8, 6), (2.2, 6), (3.2, 2)), twist=key((0, 0), (0.8, -10), (2.2, -10), (3.2, 0)),
    head=key((0, 3, 0), (0.8, 2, 8), (2.2, 0, 10), (3.2, 3, 0)),
    handR=key((0, -24, 3, 89), (0.45, -26, 26, 120), (0.85, -14, 46, 148), (1.05, -9, 49, 150), (1.3, -16, 47, 148), (1.5, -9, 49, 150), (2.0, -10, 48, 149), (2.6, -26, 22, 108), (3.2, -24, 3, 89)),
    elbowR=key((0, -40, -40, 108), (0.6, -50, 6, 112), (0.95, -48, 20, 118), (2.0, -48, 20, 118), (3.2, -40, -40, 108))))
# Down to something on the ground in front, both hands on it, up with it. Backwards, it is putting something down.
M['pick_up'] = dict(length=2.8, tracks=dict(
    hips=key((0, 0, 0, 95), (0.5, 0, -6, 84), (1.1, 0, -16, 54), (1.6, 0, -16, 53), (2.2, 0, -8, 80), (2.8, 0, 0, 94)),
    lean=key((0, 3), (0.5, 18), (1.1, 36), (1.6, 36), (2.2, 20), (2.8, 3)), bend=key((0, 4), (0.6, 16), (1.1, 26), (1.6, 26), (2.8, 8)), head=key((0, 14, 0), (0.6, 36, 0), (1.5, 46, 0), (2.3, 22, 0), (2.8, 8, 0)),
    handR=key((0, -24, 3, 89), (0.5, -20, 22, 72), (1.1, -12, 40, 26), (1.6, -12, 40, 26), (2.2, -13, 32, 64), (2.8, -13, 28, 96)), elbowR=key((0, -40, -40, 108), (1.1, -44, 10, 54), (1.6, -44, 10, 54), (2.8, -44, -10, 100)),
    handL=key((0, 24, 3, 89), (0.5, 20, 22, 72), (1.1, 12, 40, 26), (1.6, 12, 40, 26), (2.2, 13, 32, 64), (2.8, 13, 28, 96)), elbowL=key((0, 40, -40, 108), (1.1, 44, 10, 54), (1.6, 44, 10, 54), (2.8, 44, -10, 100)),
    kneeL=still(2.8, 24, 60, 50), kneeR=still(2.8, -24, 60, 50), footL=still(2.8, 14, 4, 9), footR=still(2.8, -14, -6, 9)))

# ---------------------------------------------------------------- at a car window. The glass is 34 cm in front of the hips

LOW = dict(hips=(0, -18, 88), lean=(26,), bend=(20,))
# The man in the long coat: bends from the hips with his hands behind his back, looks along the seats, stays there.
M['look_in'] = dict(length=3.0, tracks=dict(
    hips=key((0, 0, 0, 95), (0.9, 0, -17, 90), (3, 0, -18, 89.5)), lean=key((0, 1), (0.9, 25), (3, 26)), bend=key((0, 1), (0.9, 17), (3, 18)),
    head=key((0, 2, 0), (0.9, 6, -14), (1.6, 5, -14), (2.4, 4, 16), (3, 4, 16)),
    handL=key((0, 10, -17, 94), (0.9, 8, -32, 98), (3, 8, -32, 98)), handR=key((0, -10, -17, 94), (0.9, -8, -32, 98), (3, -8, -32, 98)),
    elbowL=key((0, 46, -30, 112), (0.9, 46, -34, 116), (3, 46, -34, 116)), elbowR=key((0, -46, -30, 112), (0.9, -46, -34, 116), (3, -46, -34, 116))))
# Bent at the window: one bare hand comes round and is laid flat on the glass, stays, is taken away. Then he stands up.
M['palm_glass'] = dict(length=6.4, tracks=dict(
    hips=key((0, 0, -18, 89.5), (4.6, 0, -18, 89.5), (5.8, 0, 0, 95), (6.4, 0, 0, 95)), lean=key((0, 26), (4.6, 26), (5.8, 2), (6.4, 2)), bend=key((0, 18), (4.6, 18), (5.8, 3), (6.4, 3)),
    head=key((0, 4, 0), (1.2, 6, -4), (4.4, 2, 4), (5.8, 3, 0), (6.4, 3, 0)),
    handR=key((0, -8, -32, 98), (0.7, -36, 4, 114), (1.5, -23, 33, 142), (1.9, -23, 34.5, 143), (4.0, -23, 34.5, 143), (4.8, -30, 14, 114), (5.8, -24, 3, 89), (6.4, -24, 3, 89)),
    elbowR=key((0, -46, -34, 116), (0.8, -50, -20, 104), (1.6, -50, 4, 112), (4.0, -50, 4, 112), (5.8, -40, -40, 108), (6.4, -40, -40, 108)),
    handL=key((0, 8, -32, 98), (4.6, 8, -32, 98), (5.8, 24, 3, 89), (6.4, 24, 3, 89)), elbowL=key((0, 46, -34, 116), (4.6, 46, -34, 116), (5.8, 40, -40, 108), (6.4, 40, -40, 108))))
# The nearest of the men: the face almost on the glass, breathes on it, wipes it with a sleeve, breathes again. A loop.
M['breathe_wipe'] = dict(length=7.0, loop=True, tracks=dict(
    hips=key((0, 0, -10, 91), (1.4, 0, -8, 90.5), (2.4, 0, -11, 91), (5.2, 0, -8, 90.5), (7, 0, -10, 91)), lean=key((0, 17), (1.4, 21), (2.4, 16), (4, 16), (5.4, 21), (7, 17)), bend=key((0, 16), (1.4, 20), (2.4, 15), (5.4, 20), (7, 16)),
    head=key((0, 6, 2), (1.4, 2, 0), (2.4, 8, 6), (4, 8, -4), (5.4, 2, 0), (7, 6, 2)),
    handR=key((0, -24, 6, 84), (1.7, -24, 6, 84), (2.4, -20, 32, 128), (2.8, 4, 34, 133), (3.2, -20, 34, 126), (3.6, 2, 34, 130), (4.4, -24, 12, 92), (5.2, -24, 6, 84), (7, -24, 6, 84)),
    elbowR=key((0, -42, -30, 104), (1.7, -42, -30, 104), (2.5, -50, 14, 116), (3.6, -46, 14, 116), (4.6, -42, -30, 104), (7, -42, -30, 104)),
    handL=still(7, 25, 2, 87)))
# Puts his mouth to the gap at the top of the glass and looks past whoever sits there, at the back of the car.
M['whisper'] = dict(length=5.0, tracks=dict(
    hips=key((0, 0, -10, 91), (1.2, 2, -8, 90), (5, 2, -8, 90)), lean=key((0, 17), (1.2, 22), (5, 22)), bend=key((0, 16), (1.2, 18), (5, 18)), tilt=key((0, 0), (1.2, 7), (5, 7)),
    head=key((0, 6, 0), (1.0, 0, 4), (2.0, 0, 6), (2.8, 2, -36), (5, 2, -40)), handL=still(5, 25, 2, 87), handR=still(5, -24, 6, 84)))
# Quite still, arms hanging, the head a little down. Holds.
M['stand_dead'] = dict(length=2.0, tracks=dict(head=still(2, 13, 0), bend=still(2, 7), lean=still(2, 2), handL=still(2, 21, 3, 87), handR=still(2, -21, 3, 87)))
# Hands folded in front, head bowed, as for a hearse.
M['bow'] = dict(length=1.8, tracks=dict(head=key((0, 8, 0), (1.2, 30, 0), (1.8, 30, 0)), bend=key((0, 4), (1.2, 12), (1.8, 12)),
    handL=key((0, 24, 3, 89), (1.0, 3, 24, 88), (1.8, 3, 24, 88)), handR=key((0, -24, 3, 89), (1.0, -3, 26, 86), (1.8, -3, 26, 86)), elbowL=key((0, 40, -40, 108), (1.0, 42, -10, 104), (1.8, 42, -10, 104)), elbowR=key((0, -40, -40, 108), (1.0, -42, -10, 104), (1.8, -42, -10, 104))))

# ---------------------------------------------------------------- the man in the long coat: the can, the roof, the wave

# Goes down on his haunches with a can in the right hand, sets it beside him, lets go, stands. It is on the ground from 1.5 s on.
M['set_can'] = dict(length=3.8, tracks=dict(
    hips=key((0, 0, 0, 95), (0.6, -2, -8, 78), (1.3, -4, -16, 50), (1.9, -4, -16, 50), (2.9, 0, -4, 86), (3.8, 0, 0, 95)), lean=key((0, 2), (1.2, 26), (1.9, 26), (3, 8), (3.8, 2)), bend=key((0, 3), (1.2, 18), (1.9, 18), (3.8, 3)), tilt=key((0, -3), (1.3, -8), (1.9, -8), (2.8, 0), (3.8, 0)),
    head=key((0, 6, 0), (1.1, 34, 20), (1.8, 30, 20), (2.6, -4, 0), (3.8, 0, 0)),
    handR=key((0, -26, 4, 86), (0.6, -28, 14, 70), (1.4, -27, 26, 40), (1.7, -27, 26, 40), (2.4, -25, 14, 62), (3.2, -24, 3, 89), (3.8, -24, 3, 89)), elbowR=key((0, -40, -40, 108), (1.4, -48, -8, 60), (1.7, -48, -8, 60), (3.2, -40, -40, 108), (3.8, -40, -40, 108)),
    handL=key((0, 24, 3, 89), (1.3, 20, 24, 56), (1.9, 20, 24, 56), (3.1, 24, 3, 89), (3.8, 24, 3, 89)), elbowL=key((0, 40, -40, 108), (1.3, 46, 0, 76), (1.9, 46, 0, 76), (3.1, 40, -40, 108), (3.8, 40, -40, 108)),
    kneeL=still(3.8, 24, 60, 50), kneeR=still(3.8, -22, 60, 50), footL=still(3.8, 14, 4, 9), footR=still(3.8, -14, -6, 9)))
# A hand rests on the roof of a car in front, then pats it twice: at 4.0 and 4.45 s.
M['pat_roof'] = dict(length=6.0, tracks=dict(
    hips=still(6, 0, -2, 95), head=key((0, 8, 0), (2, 10, 12), (3.6, 10, 12), (6, 6, 0)), twist=key((0, -8), (5, -8), (6, 0)),
    handR=key((0, -18, 38, 160), (3.6, -18, 38, 160), (3.82, -18, 36, 170), (4.0, -18, 38, 160), (4.26, -18, 36, 169), (4.45, -18, 38, 160), (5.0, -20, 30, 150), (5.7, -24, 6, 92), (6, -24, 3, 89)),
    elbowR=key((0, -48, 10, 132), (4.6, -48, 10, 132), (5.7, -40, -40, 108), (6, -40, -40, 108))))
M['wave'] = dict(length=3.6, loop=True, tracks=dict(
    hips=still(3.6, 0, 0, 95), head=still(3.6, 0, 0),
    handR=key((0, -40, 14, 176), (0.9, -52, 12, 170), (1.8, -40, 14, 176), (2.7, -26, 16, 176), (3.6, -40, 14, 176)), elbowR=still(3.6, -56, 4, 132)))
M['flare_wave'] = dict(length=2.9, loop=True, tracks=dict(
    hips=key((0, 0, 0, 95), (0.7, 2, 0, 94.5), (1.45, 0, 0, 95), (2.2, -2, 0, 94.5), (2.9, 0, 0, 95)), tilt=key((0, 0), (0.7, -3), (1.45, 0), (2.2, 3), (2.9, 0)), head=still(2.9, 2, 0),
    handR=key((0, -26, 20, 190), (0.72, -58, 18, 172), (1.45, -26, 20, 190), (2.2, -2, 22, 186), (2.9, -26, 20, 190)), elbowR=key((0, -50, 8, 150), (0.72, -56, 6, 140), (1.45, -50, 8, 150), (2.2, -40, 14, 152), (2.9, -50, 8, 150))))
# Brushing the snow off a headlight, bent down to it. A loop.
M['scrape'] = dict(length=1.8, loop=True, tracks=dict(
    hips=key((0, 0, -16, 88), (0.9, -2, -16, 87.5), (1.8, 0, -16, 88)), lean=key((0, 34), (0.9, 35), (1.8, 34)), bend=key((0, 22), (0.9, 24), (1.8, 22)), head=still(1.8, 40, 0),
    handR=key((0, -20, 36, 84), (0.45, 0, 38, 90), (0.9, 10, 38, 82), (1.35, -6, 38, 76), (1.8, -20, 36, 84)), elbowR=still(1.8, -46, 10, 100), handL=still(1.8, 24, 28, 84), elbowL=still(1.8, 46, 0, 104)))
# Looks up from the work, and straightens.
M['look_up'] = dict(length=2.0, tracks=dict(
    hips=key((0, 0, -16, 88), (0.5, 0, -16, 88), (1.5, 0, -1, 95), (2, 0, 0, 95)), lean=key((0, 34), (0.5, 32), (1.5, 4), (2, 2)), bend=key((0, 22), (0.5, 18), (1.5, 4), (2, 3)), head=key((0, 40, 0), (0.45, 4, 0), (1.5, 0, 0), (2, 0, 0)),
    handR=key((0, -20, 36, 84), (0.5, -20, 34, 84), (1.5, -24, 6, 90), (2, -24, 3, 89)), elbowR=key((0, -46, 10, 100), (1.5, -40, -40, 108), (2, -40, -40, 108)), handL=key((0, 24, 28, 84), (1.5, 24, 6, 90), (2, 24, 3, 89)), elbowL=key((0, 46, 0, 104), (1.5, 40, -40, 108), (2, 40, -40, 108))))
# Arms full of wood, dropped on the fire from half bent.
M['feed_fire'] = dict(length=3.4, tracks=dict(
    hips=key((0, 0, 0, 94), (0.9, 0, -14, 82), (1.7, 0, -15, 80), (2.4, 0, -10, 88), (3.4, 0, -3, 94)), lean=key((0, 4), (0.9, 30), (1.7, 32), (2.4, 14), (3.4, 4)), bend=key((0, 6), (0.9, 20), (1.7, 22), (3.4, 5)), head=key((0, 16, 0), (0.9, 34, 0), (1.6, 34, 0), (2.4, 10, 0), (3.4, 4, 0)),
    handR=key((0, -14, 28, 104), (0.9, -14, 44, 62), (1.5, -14, 46, 56), (1.9, -30, 40, 74), (2.6, -32, 26, 104), (3.4, -26, 10, 92)), elbowR=key((0, -44, -6, 100), (1.5, -46, 10, 76), (3.4, -42, -30, 106)),
    handL=key((0, 14, 28, 104), (0.9, 14, 44, 62), (1.5, 14, 46, 56), (1.9, 30, 40, 74), (2.6, 32, 26, 104), (3.4, 26, 10, 92)), elbowL=key((0, 44, -6, 100), (1.5, 46, 10, 76), (3.4, 42, -30, 106)),
    kneeL=still(3.4, 22, 60, 50), kneeR=still(3.4, -22, 60, 50)))

def after(first, second, t):
    """second, begun from where first ended: the first keys of second come t seconds later."""
    a, b = fill(M[first]), fill(M[second]); end = {k: v[-1][1:] for k, v in a.items()}
    return dict(length=round(M[second]['length'] + t, 2), tracks={k: [[0, *end[k]]] + [[round(r[0] + t, 2), *r[1:]] for r in v] for k, v in b.items()})
# from the side onto the knee first
M['get_up'] = after('fall', 'get_up', 1.6)

# Forward onto the face, one arm under. Hold the last frame.
M['fall_face'] = dict(length=2.0, tracks=dict(
    hips=key((0, 0, 0, 95), (0.2, 0, 6, 90), (0.55, 0, 14, 64), (0.9, 1, 28, 34), (1.2, 2, 32, 17), (2, 2, 32, 15)),
    lean=key((0, 2), (0.2, 10), (0.55, 34), (0.9, 66), (1.2, 86), (2, 88)), bend=key((0, 3), (0.3, 20), (0.9, 8), (1.2, 0), (2, 0)),
    tilt=key((0, 0), (2, 0)), head=key((0, 3, 0), (0.2, 22, 6), (0.9, -10, 20), (1.2, -4, 48), (2, -2, 52)),
    handL=key((0, 24, 3, 89), (0.5, 24, 40, 56), (0.9, 28, 66, 16), (1.3, 32, 88, 7), (2, 32, 88, 6)), elbowL=key((0, 40, -40, 108), (0.6, 46, 10, 50), (1.2, 52, 60, 14), (2, 52, 60, 12)),
    handR=key((0, -24, 3, 89), (0.5, -26, 20, 50), (1.0, -36, 24, 16), (1.4, -40, 20, 8), (2, -40, 20, 7)), elbowR=key((0, -40, -40, 108), (0.6, -50, 0, 50), (1.2, -54, 40, 16), (2, -54, 40, 14)),
    footL=key((0, 13, 0, 9), (0.4, 13, -4, 9), (0.8, 14, -38, 13), (1.2, 16, -51, 13), (2, 17, -51, 13)), footR=key((0, -13, 0, 9), (0.4, -13, -8, 9), (0.8, -14, -42, 13), (1.2, -14, -52, 13), (2, -15, -52, 13)),
    soleL=key((0, 0), (0.4, 20), (0.9, 82), (2, 84)), soleR=key((0, 0), (0.4, 26), (0.9, 82), (2, 84)),
    kneeL=key((0, 14, 40, 50), (0.6, 14, 60, 40), (1.2, 30, 10, 12), (2, 30, 10, 12)), kneeR=key((0, -14, 40, 50), (0.6, -14, 60, 40), (1.2, -30, 10, 12), (2, -30, 10, 12))))

# Down on one knee beside somebody who does not move, a hand on them. Hold the last frame.
M['kneel_by'] = dict(length=3.4, tracks=dict(
    hips=key((0, 0, 0, 95), (0.7, 0, -6, 78), (1.4, 0, -8, 52), (3.4, 0, -8, 50)), lean=key((0, 3), (0.7, 14), (1.5, 24), (2.4, 30), (3.4, 30)), bend=key((0, 6), (1.5, 26), (2.4, 34), (3.4, 36)),
    head=key((0, 26, 0), (1.4, 40, 0), (2.6, 48, 0), (3.4, 52, 4)),
    footR=key((0, -13, 0, 9), (0.3, -13, 0, 9), (0.8, -13, -26, 16), (1.4, -13, -44, 16), (3.4, -13, -44, 16)), soleR=key((0, 0), (0.3, 0), (0.8, 40), (1.4, 76), (3.4, 76)), kneeR=key((0, -14, 40, 50), (1.4, -14, 40, 0), (3.4, -14, 40, 0)),
    footL=key((0, 13, 0, 9), (0.2, 13, 0, 9), (0.55, 14, 24, 14), (0.8, 14, 24, 9), (3.4, 14, 24, 9)), kneeL=still(3.4, 16, 70, 56),
    handL=key((0, 24, 3, 89), (1.0, 20, 24, 66), (2.0, 8, 46, 26), (3.4, 8, 46, 24)), elbowL=key((0, 40, -40, 108), (1.2, 46, 0, 76), (3.4, 42, 10, 54)),
    handR=key((0, -24, 3, 89), (1.2, -22, 16, 58), (2.0, -20, 24, 52), (3.4, -20, 24, 52)), elbowR=key((0, -40, -40, 108), (1.2, -46, -10, 74), (3.4, -46, -10, 72))))

# A boot, lifted over whoever lies there, and down.
M['stamp'] = dict(length=1.4, tracks=dict(
    hips=key((0, 0, 0, 95), (0.45, 5, -4, 94), (0.75, 5, 2, 93), (1.4, 5, 8, 86)), lean=key((0, 6), (0.45, -4), (0.75, 4), (1.4, 16)), bend=key((0, 14), (1.4, 22)), head=still(1.4, 34, 0),
    footL=still(1.4, 12, -4, 9), footR=key((0, -13, -4, 9), (0.4, -10, 30, 46), (0.7, -6, 48, 44), (0.95, -4, 56, 32), (1.4, -4, 57, 18)), soleR=key((0, 0), (0.4, -24), (0.7, -38), (0.95, -36), (1.4, -14)), kneeR=still(1.4, -16, 70, 70),
    handL=key((0, 24, 3, 89), (0.5, 34, 12, 104), (1.4, 32, 6, 100)), handR=key((0, -24, 3, 89), (0.5, -36, 6, 104), (1.4, -32, -6, 100))))

# One shot from the shoulder, and still pointing it.
M['rifle_kick'] = dict(length=1.6, tracks=dict(gun((0, AIM), (0.05, moved(AIM, -7, 4)), (0.3, moved(AIM, -2, 6)), (0.7, AIM), (1.6, AIM)),
    hips=key((0, 0, -1, 93.5), (0.07, 0, -6, 92.5), (0.6, 0, -3, 93), (1.6, 0, -1, 93.5)), twist=key((0, 16), (0.07, 22), (0.6, 16), (1.6, 16)), lean=key((0, 5), (0.08, -3), (0.7, 5), (1.6, 5)), head=key((0, 11, -2), (0.08, 2, -2), (0.6, 11, -2), (1.6, 6, 0)),
    footL=still(1.6, 13, 14, 9), footR=still(1.6, -14, -12, 9)))

# On her heels in front of a fire, hands out to it. A loop.
M['kneel_warm'] = dict(length=6.0, loop=True, tracks=dict(
    hips=key((0, 0, -10, 32), (3, 1, -10, 31.5), (6, 0, -10, 32)), lean=key((0, 12), (3, 14), (6, 12)), bend=key((0, 20), (3, 24), (6, 20)), head=key((0, 18, 0), (2, 16, -14), (4, 22, 4), (6, 18, 0)),
    handL=key((0, 11, 34, 62), (3, 9, 36, 60), (6, 11, 34, 62)), elbowL=still(6, 34, 6, 54), handR=key((0, -11, 34, 61), (3, -9, 36, 63), (6, -11, 34, 61)), elbowR=still(6, -34, 6, 54),
    footL=still(6, 12, -16, 13), footR=still(6, -12, -16, 13), soleL=still(6, 82), soleR=still(6, 82), kneeL=still(6, 18, 60, 22), kneeR=still(6, -18, 60, 22)))

# Both hands out from the body, open, where everybody can see them. Hold the last frame.
M['open_hands'] = dict(length=1.6, tracks=dict(head=key((0, 4, 0), (1.6, 2, 0)), bend=still(1.6, 10), lean=still(1.6, 6),
    handL=key((0, 24, 3, 89), (0.8, 40, 22, 104), (1.6, 40, 24, 108)), elbowL=key((0, 40, -40, 108), (1.6, 46, -20, 100)),
    handR=key((0, -24, 3, 89), (0.9, -40, 22, 102), (1.6, -40, 24, 106)), elbowR=key((0, -40, -40, 108), (1.6, -46, -20, 100))))

# A flare held low, away from the coat. Hold the last frame.
M['flare_low'] = dict(length=2.0, tracks=dict(head=still(2, 14, 0), bend=still(2, 9), lean=still(2, 2), handL=still(2, 21, 3, 87),
    handR=still(2, -56, 36, 98), elbowR=still(2, -48, 2, 108)))

# Two steps back from what is out there, eyes on it, an arm out to keep the others behind. Hold the last frame.
M['step_back'] = dict(length=2.4, tracks=dict(
    hips=key((0, 0, 0, 95), (0.35, 1, -8, 92), (0.9, -1, -24, 92), (1.5, 1, -40, 91), (2.4, 0, -44, 91)), lean=key((0, 2), (0.4, 8), (2.4, 10)), bend=key((0, 4), (0.5, 14), (2.4, 14)), head=key((0, 4, 0), (0.4, 0, -6), (1.4, 2, 10), (2.4, 0, 0)),
    footR=key((0, -13, 0, 9), (0.15, -13, 0, 9), (0.4, -14, -18, 16), (0.65, -14, -38, 9), (2.4, -14, -38, 9)), footL=key((0, 13, 0, 9), (0.8, 13, 0, 9), (1.1, 14, -24, 16), (1.4, 14, -48, 9), (2.4, 14, -48, 9)),
    handL=key((0, 24, 3, 89), (0.7, 48, -16, 104), (2.4, 50, -52, 104)), elbowL=key((0, 40, -40, 108), (0.7, 50, -30, 112), (2.4, 50, -60, 112)),
    handR=key((0, -24, 3, 89), (0.6, -28, 16, 104), (2.4, -28, -20, 106)), elbowR=key((0, -40, -40, 108), (0.6, -48, -20, 108), (2.4, -48, -54, 108))))

# Bent at the window, looking down at what points at him, as at a child's drawing, and up again. Hold the last frame.
M['look_down'] = dict(length=3.0, tracks=dict(
    hips=still(3, 0, -18, 89.5), lean=still(3, 26), bend=still(3, 18), head=key((0, 4, 16), (0.8, 24, 6), (2.0, 26, 4), (2.7, 4, 0), (3, 4, 0)),
    handL=still(3, 8, -32, 98), handR=still(3, -8, -32, 98), elbowL=still(3, 46, -34, 116), elbowR=still(3, -46, -34, 116)))
# Something catches the shoulder. It goes, and comes back. The face does not change.
M['shoulder_knock'] = dict(length=1.8, tracks=dict(twist=key((0, 0), (0.16, 26), (0.5, 22), (1.3, 2), (1.8, 0)), hips=key((0, 0, 0, 95), (0.16, 1, -3, 94.5), (1.2, 0, 0, 95), (1.8, 0, 0, 95)), head=key((0, 4, 0), (0.16, 4, -22), (0.6, 4, -18), (1.8, 4, 0))))

# ---------------------------------------------------------------- running. One time round is two steps, 230 cm

def run():
    n, foot, body = 12, [], []
    # the foot: on the ground under the body going back, up behind, through, down in front. y, z, sole
    path = [(0.00, 34, 10, 0), (0.12, 12, 9, 0), (0.24, -14, 11, 20), (0.36, -42, 20, 62), (0.50, -52, 44, 88), (0.64, -26, 50, 70), (0.76, 12, 38, 24), (0.88, 38, 22, -4), (1.00, 34, 10, 0)]
    L = 0.70
    def foot_at(shift, side):
        rows = []
        for i in range(17):
            u = i / 16; w = (u + shift) % 1.0
            for a, b in zip(path, path[1:]):
                if a[0] <= w <= b[0]:
                    k = (w - a[0]) / (b[0] - a[0]); rows.append((u * L, side * 8, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k)); break
        rows[-1] = (L,) + rows[0][1:]
        return [[round(v, 2) for v in r[:4]] for r in rows], [[round(r[0], 2), round(max(0, r[4]), 1)] for r in rows]
    fl, sl = foot_at(0, 1); fr, sr = foot_at(0.5, -1)
    q = L / 4
    return dict(length=L, loop=True, stride=230, tracks=dict(
        footL=fl, footR=fr, soleL=sl, soleR=sr, kneeL=still(L, 12, 70, 56), kneeR=still(L, -12, 70, 56),
        hips=key((0, 0, 0, 89), (q, 0, 0, 93), (2 * q, 0, 0, 89), (3 * q, 0, 0, 93), (L, 0, 0, 89)), lean=still(L, 14), bend=still(L, 12), twist=key((0, 12), (2 * q, -12), (L, 12)), head=still(L, 6, 0),
        handL=key((0, 22, -14, 104), (2 * q, 14, 30, 118), (L, 22, -14, 104)), elbowL=key((0, 40, -34, 116), (2 * q, 38, -10, 104), (L, 40, -34, 116)),
        handR=key((0, -14, 30, 118), (2 * q, -22, -14, 104), (L, -14, 30, 118)), elbowR=key((0, -38, -10, 104), (2 * q, -40, -34, 116), (L, -38, -10, 104))))
M['run'] = run()

# ---------------------------------------------------------------- the diner. A bench is 46 high (hips 56), a stool 76 (hips 86); the edge of the table is 27 in front of the hips, its top at 75

BENCH = dict(kneeL=(16, 60, 74), kneeR=(-16, 60, 74), footL=(13, 40, 9), footR=(-14, 34, 9))
STOOL = dict(kneeL=(18, 60, 92), kneeR=(-18, 60, 92), footL=(14, 30, 34), footR=(-14, 28, 34))
def seated(length, seat, high, **t):
    legs = {k: still(length, *v) for k, v in seat.items()}
    return dict(length=length, tracks=dict(legs, hips=t.pop('hips', still(length, 0, 0, high)), **t))
def cup(length, z, y=38): # both hands round it
    return dict(handL=still(length, 6, y, z), handR=still(length, -6, y - 1, z), elbowL=still(length, 32, 14, z - 6), elbowR=still(length, -32, 14, z - 6))

# ---------------------------------------------------------------- the church hall. On a chair, hands on the knees, quite at ease

KNEES = dict(handL=(15, 48, 82), elbowL=(33, 12, 88), handR=(-15, 48, 82), elbowR=(-33, 12, 88))
FOLDED = dict(handL=(2, 40, 81), elbowL=(32, 14, 80), handR=(-2, 38, 83), elbowR=(-32, 14, 80))
def held(length, p): return {k: still(length, *v) for k, v in p.items()}
M['hall_sit'] = seated(6.0, BENCH, 56, lean=still(6, -2), bend=key((0, 5), (3, 7), (6, 5)), head=still(6, 0, 0), **held(6, KNEES)); M['hall_sit']['loop'] = True
# Round to somebody at their side, and staying on them. Holds.
M['hall_turn'] = seated(2.4, BENCH, 56, lean=still(2.4, -2), bend=still(2.4, 5), twist=key((0, 0), (1.4, 22), (2.4, 22)), head=key((0, 0, 0), (1.3, 0, 52), (2.4, 0, 52)), **held(2.4, KNEES))
# Right round to the doors behind them. Holds.
M['hall_back'] = seated(3.4, BENCH, 56, lean=still(3.4, -2), bend=still(3.4, 4), twist=key((0, 0), (2.4, 44), (3.4, 44)), head=key((0, 0, 0), (2.3, 0, 118), (3.4, 0, 118)),
    handL=still(3.4, 6, 46, 84), elbowL=still(3.4, 30, 26, 88), handR=key((0, -15, 48, 82), (2.2, -30, 26, 78), (3.4, -30, 26, 78)), elbowR=key((0, -33, 12, 88), (2.2, -46, 0, 92), (3.4, -46, 0, 92)))
# Up from the chair, a hand on the knee. Holds.
M['hall_rise'] = dict(length=3.0, tracks=dict(
    hips=key((0, 0, 0, 56), (0.7, 0, 12, 60), (1.5, 0, 28, 82), (2.1, 0, 30, 94), (3, 0, 30, 94.5)), lean=key((0, -2), (0.7, 26), (1.5, 22), (2.2, 4), (3, 2)), bend=key((0, 6), (0.8, 18), (2.2, 6), (3, 5)), head=key((0, 0, 0), (0.8, 6, 0), (2.2, 0, 0), (3, 0, 0)),
    footL=still(3, 13, 40, 9), footR=still(3, -14, 34, 9), kneeL=still(3, 16, 90, 60), kneeR=still(3, -16, 90, 60),
    handL=key((0, 15, 48, 82), (0.9, 17, 50, 74), (2.0, 24, 36, 88), (3, 24, 34, 88)), elbowL=key((0, 33, 12, 88), (0.9, 38, 20, 92), (2.0, 42, -6, 108), (3, 42, -8, 108)),
    handR=key((0, -15, 48, 82), (0.9, -17, 50, 74), (2.0, -24, 36, 88), (3, -24, 34, 88)), elbowR=key((0, -33, 12, 88), (0.9, -38, 20, 92), (2.0, -42, -6, 108), (3, -42, -8, 108))))
# On their feet already, a light held up at arm's length. Holds.
M['hall_lamp'] = dict(length=2.6, tracks=dict(hips=still(2.6, 0, 30, 94.5), lean=still(2.6, 2), bend=still(2.6, 5), head=key((0, 26, -8), (0.8, 24, -8), (1.8, 0, -4), (2.6, 0, -4)),
    footL=still(2.6, 13, 40, 9), footR=still(2.6, -14, 34, 9), handL=still(2.6, 24, 34, 88), elbowL=still(2.6, 42, -8, 108),
    handR=key((0, -8, 60, 112), (0.8, -8, 60, 112), (1.8, -20, 66, 146), (2.6, -20, 66, 146)), elbowR=key((0, -36, 40, 104), (0.8, -36, 40, 104), (1.8, -40, 50, 118), (2.6, -40, 50, 118))))
# Both hands out for somebody's hand, and then round it, and not letting go. The head a little to one side. Holds.
M['hall_welcome'] = dict(length=3.0, tracks=dict(lean=key((0, 0), (1, 7), (3, 7)), bend=key((0, 2), (1, 7), (3, 7)), tilt=key((0, 0), (1.4, 4), (3, 4)), head=key((0, 0, 0), (1.2, 2, 5), (3, 2, 5)),
    handL=key((0, 9, 26, 104), (0.9, 8, 45, 105), (1.7, 4, 45, 104), (3, 4, 45, 104)), elbowL=key((0, 34, 4, 104), (0.9, 32, 14, 104), (3, 32, 14, 104)), handR=key((0, -9, 26, 104), (0.9, -10, 45, 102), (1.7, -5, 45, 101), (3, -5, 45, 101)), elbowR=key((0, -34, 4, 104), (0.9, -34, 14, 102), (3, -34, 14, 102))))
# One hand given. Holds.
M['hall_give'] = dict(length=1.6, tracks=dict(lean=key((0, 0), (0.9, 4), (1.6, 4)), head=key((0, 0, 0), (0.9, 6, 0), (1.6, 4, 0)), handR=key((0, -22, 8, 90), (0.9, -4, 42, 104), (1.6, -4, 42, 104)), elbowR=key((0, -36, -14, 108), (0.9, -36, 8, 104), (1.6, -36, 8, 104))))
# Hands folded, bending down to somebody in a chair, very slowly, as if they were a child. Holds.
M['hall_beam'] = dict(length=3.0, tracks=dict(lean=key((0, 2), (2.6, 10), (3, 10)), bend=key((0, 4), (2.6, 14), (3, 14)), tilt=key((0, 0), (2.4, 7), (3, 7)), head=key((0, 4, 0), (2.4, 10, 0), (3, 10, 0)),
    handL=key((0, 4, 26, 98), (2.6, 4, 28, 97), (3, 4, 28, 97)), elbowL=still(3, 34, 2, 102), handR=key((0, -4, 27, 101), (2.6, -4, 29, 100), (3, -4, 29, 100)), elbowR=still(3, -34, 2, 103)))
# Pats the back of a chair, twice, and looks up at whoever it is for. Holds.
M['hall_pat'] = dict(length=3.0, tracks=dict(lean=still(3, 9), bend=still(3, 16), head=key((0, 26, 0), (1.5, 26, 0), (2.2, -6, 16), (3, -6, 16)), handR=key((0, -6, 52, 90), (0.35, -6, 50, 98), (0.7, -6, 52, 90), (1.05, -6, 50, 98), (1.4, -6, 52, 90), (3, -6, 52, 90)), elbowR=still(3, -36, 20, 104),
    handL=still(3, 24, 14, 90), elbowL=still(3, 40, -14, 106)))
# From behind: a coat off somebody's shoulders, back and down. Holds it up.
M['coat_off'] = dict(length=3.6, tracks=dict(lean=key((0, 4), (1.4, 2), (3.6, 0)), bend=key((0, 6), (1.4, 4), (3.6, 4)), head=key((0, 8, 10), (2.0, 14, 0), (2.8, 0, 14), (3.6, 0, 14)), handL=key((0, 18, 34, 138), (0.8, 20, 32, 137), (2.0, 22, 25, 122), (3.6, 21, 26, 124)), elbowL=still(3.6, 42, 2, 118),
    handR=key((0, -18, 34, 138), (0.8, -20, 32, 137), (2.0, -22, 25, 122), (3.6, -21, 26, 124)), elbowR=still(3.6, -42, 2, 118)))
# A coat up on a peg; the hands stay on it a moment and smooth it. Holds.
M['coat_hang'] = dict(length=3.4, tracks=dict(lean=key((0, 0), (1.2, 5), (3.4, 3)), head=key((0, 0, 0), (1.2, -10, 0), (2.6, 6, 0), (3.4, 6, 0)), handL=key((0, 20, 28, 126), (1.3, 14, 41, 160), (1.8, 14, 41, 160), (3.0, 14, 40, 118), (3.4, 14, 40, 118)), elbowL=still(3.4, 40, 14, 124),
    handR=key((0, -20, 28, 126), (1.3, -14, 41, 160), (1.8, -14, 41, 160), (3.0, -14, 40, 118), (3.4, -14, 40, 118)), elbowR=still(3.4, -40, 14, 124)))
# A box in the left hand, a fork in the right: down to it, up to the mouth, and a while with nothing but chewing. A loop.
M['eat_box'] = dict(length=5.2, loop=True, tracks=dict(lean=still(5.2, 3), bend=key((0, 12), (1.2, 16), (2.2, 10), (5.2, 12)), head=key((0, 24, 0), (0.9, 26, 0), (1.7, 10, 0), (2.4, 8, 0), (3.4, 4, 14), (4.4, 6, 14), (5.2, 24, 0)), handL=still(5.2, 6, 30, 114), elbowL=still(5.2, 34, 4, 102),
    handR=key((0, -4, 32, 122), (0.8, -2, 33, 120), (1.7, -5, 23, 150), (2.2, -5, 24, 149), (3.2, -10, 32, 124), (5.2, -4, 32, 122)), elbowR=still(5.2, -38, 4, 116)))
# The face away from the light, all of a sudden. Holds.
M['hall_away'] = seated(1.2, BENCH, 56, lean=key((0, -2), (0.4, 4), (1.2, 4)), bend=key((0, 6), (0.45, 18), (1.2, 18)), twist=key((0, 0), (0.45, 26), (1.2, 26)), head=key((0, 0, 0), (0.4, 26, 74), (1.2, 26, 74)), **held(1.2, KNEES))
# Both hands over the ears, bent over their knees, the way they were taught to. Holds.
M['hall_ears'] = seated(2.0, BENCH, 56, lean=key((0, 2), (0.9, 12), (2, 14)), bend=key((0, 8), (0.9, 30), (2, 32)), head=key((0, 0, 0), (0.8, 40, 0), (2, 46, 0)),
    handL=key((0, 15, 48, 82), (0.9, 13, 48, 105), (2, 13, 50, 102)), elbowL=key((0, 33, 12, 88), (0.9, 40, 54, 88), (2, 40, 56, 84)), handR=key((0, -15, 48, 82), (0.9, -13, 48, 105), (2, -13, 50, 102)), elbowR=key((0, -33, 12, 88), (0.9, -40, 54, 88), (2, -40, 56, 84)))
# Held on the chair by both wrists, and pulling. A loop.
M['hall_held'] = seated(2.4, BENCH, 56, hips=key((0, 0, 2, 57), (0.6, 4, 6, 60), (1.2, 0, 2, 57), (1.8, -4, 6, 60), (2.4, 0, 2, 57)), lean=key((0, 4), (0.6, 14), (1.2, 4), (1.8, 14), (2.4, 4)), bend=still(2.4, 8), twist=key((0, 0), (0.6, 12), (1.2, 0), (1.8, -12), (2.4, 0)),
    head=key((0, 4, 0), (0.6, -6, 24), (1.2, 4, 0), (1.8, -6, -24), (2.4, 4, 0)), handL=still(2.4, 40, 22, 86), elbowL=still(2.4, 44, -10, 100), handR=still(2.4, -40, 22, 86), elbowR=still(2.4, -44, -10, 100)); M['hall_held']['loop'] = True
# On their feet, bent, both hands round somebody's wrist. Not in a hurry. A loop.
M['hall_grip'] = dict(length=4.0, loop=True, tracks=dict(lean=still(4, 14), bend=key((0, 22), (2, 24), (4, 22)), head=still(4, 22, 0), handL=still(4, 6, 44, 86), elbowL=still(4, 34, 14, 92), handR=still(4, -6, 42, 88), elbowR=still(4, -34, 14, 92)))
# Behind a chair, one hand on a shoulder, the other over somebody's hair, again and again. A loop.
M['hall_stroke'] = dict(length=3.6, loop=True, tracks=dict(lean=still(3.6, 6), bend=still(3.6, 12), tilt=still(3.6, 3), head=still(3.6, 22, 0), handL=still(3.6, 16, 46, 110), elbowL=still(3.6, 36, 18, 104),
    handR=key((0, -2, 50, 138), (1.6, -5, 38, 126), (2.2, -8, 38, 134), (2.9, -4, 48, 142), (3.6, -2, 50, 138)), elbowR=still(3.6, -36, 20, 116)))
# At the table: a small neat tick. A loop. And hands folded, looking at whoever it is, for as long as it takes.
M['hall_write'] = seated(3.0, BENCH, 56, lean=still(3, 6), bend=still(3, 20), head=key((0, 30, 4), (1.5, 32, 0), (3, 30, 4)), handL=still(3, 14, 38, 81), elbowL=still(3, 36, 12, 80), handR=key((0, -4, 40, 82), (0.8, -1, 42, 81.5), (1.4, -6, 39, 82), (2.2, -3, 40, 85), (3, -4, 40, 82)), elbowR=still(3, -34, 12, 80)); M['hall_write']['loop'] = True
M['hall_fold'] = seated(5.0, BENCH, 56, lean=still(5, 2), bend=key((0, 8), (2.5, 10), (5, 8)), tilt=still(5, 3), head=still(5, 0, 0), **held(5, FOLDED)); M['hall_fold']['loop'] = True
# Straightens, as if somebody had called their name. Holds.
M['hall_sit_up'] = seated(2.2, BENCH, 56, lean=key((0, 4), (1.6, -4), (2.2, -4)), bend=key((0, 20), (1.6, 2), (2.2, 2)), head=key((0, 26, 6), (0.5, 26, 6), (1.6, -3, 0), (2.2, -3, 0)), **held(2.2, KNEES))

# ---------------------------------------------------------------- the kid by the road. Written for a grown body; she is drawn at 0.72 of it

# Arms wrapped round herself, from one foot to the other. A loop.
M['kid_cold'] = dict(length=1.8, loop=True, tracks=dict(
    hips=key((0, 0, 0, 94), (0.45, -4, 0, 93), (0.9, 0, 0, 94), (1.35, 4, 0, 93), (1.8, 0, 0, 94)), tilt=key((0, 0), (0.45, 4), (0.9, 0), (1.35, -4), (1.8, 0)), lean=still(1.8, 4), bend=still(1.8, 14), head=still(1.8, 8, 0),
    footL=key((0, 11, 0, 9), (0.4, 11, 4, 24), (0.8, 11, 0, 9), (1.8, 11, 0, 9)), footR=key((0, -11, 0, 9), (0.9, -11, 0, 9), (1.3, -11, 4, 24), (1.7, -11, 0, 9), (1.8, -11, 0, 9)),
    handL=still(1.8, -16, 20, 116), elbowL=still(1.8, 26, 16, 108), handR=still(1.8, 16, 23, 110), elbowR=still(1.8, -26, 16, 104)))
# One hand on the marker post, which is on her left. Looks straight at whoever is there. Holds.
M['kid_post'] = dict(length=2.0, tracks=dict(hips=still(2, 2, 0, 94.5), tilt=still(2, 2), head=key((0, 4, 0), (0.8, -4, 0), (2, -4, 0)), bend=still(2, 5), handL=key((0, 24, 4, 92), (0.7, 34, 8, 112), (2, 34, 8, 112)), elbowL=key((0, 40, -30, 108), (0.7, 44, -14, 104), (2, 44, -14, 104)), handR=still(2, -22, 6, 88)))
# Pushing a long pole down into the snow in front, up again, half a step on. A loop.
M['probe'] = dict(length=2.6, loop=True, tracks=dict(hips=key((0, 0, 0, 95), (0.7, 0, 3, 91), (1.4, 0, 0, 95), (2.6, 0, 0, 95)), bend=key((0, 8), (0.7, 18), (1.4, 8), (2.6, 8)), head=key((0, 20, 0), (0.7, 30, 0), (1.6, 18, 6), (2.6, 20, 0)),
    handL=key((0, 5, 38, 134), (0.7, 5, 40, 108), (1.4, 5, 38, 134), (2.6, 5, 38, 134)), elbowL=key((0, 34, 14, 122), (0.7, 36, 12, 104), (1.4, 34, 14, 122), (2.6, 34, 14, 122)),
    handR=key((0, -5, 38, 112), (0.7, -5, 40, 86), (1.4, -5, 38, 112), (2.6, -5, 38, 112)), elbowR=key((0, -36, 8, 106), (0.7, -38, 4, 92), (1.4, -36, 8, 106), (2.6, -36, 8, 106))))
# An arm straight out to the side, for a ride, and hopping a little from foot to foot. A loop.
M['thumb'] = dict(length=2.0, loop=True, tracks=dict(hips=key((0, -2, 0, 95), (1, 2, 0, 94.5), (2, -2, 0, 95)), head=key((0, -2, -6), (1, -4, 4), (2, -2, -6)),
    handL=key((0, 62, 16, 128), (1, 64, 16, 132), (2, 62, 16, 128)), elbowL=still(2, 44, 6, 118)))
# One flat palm, straight out: stop there. Holds.
M['halt'] = dict(length=1.4, tracks=dict(head=key((0, 3, 0), (0.5, -2, 0), (1.4, 0, 0)), lean=key((0, 2), (0.6, 4), (1.4, 3)),
    handR=key((0, -24, 3, 89), (0.5, -26, 34, 118), (0.9, -14, 56, 142), (1.4, -14, 54, 140)), elbowR=key((0, -40, -40, 108), (0.6, -44, 2, 112), (1.4, -38, 24, 118))))
# Bent over an arm held tight against the body. A loop.
M['hold_arm'] = dict(length=3.0, loop=True, tracks=dict(hips=key((0, 0, -3, 92), (1.5, 1, -4, 91), (3, 0, -3, 92)), lean=still(3, 12), bend=key((0, 20), (1.5, 24), (3, 20)), head=key((0, 24, 4), (1.5, 28, -4), (3, 24, 4)),
    handR=still(3, 4, 26, 104), elbowR=still(3, -30, 14, 96), handL=still(3, -10, 28, 108), elbowL=still(3, 30, 12, 98)))
# Sitting in the snow against a marker post, knees drawn up, arms round them, the head down between. Holds.
SAT = dict(hips=(0, 0, 17), lean=(-4,), bend=(26,), footL=(10, 47, 9), footR=(-10, 45, 9), kneeL=(13, 44, 70), kneeR=(-13, 42, 70))
ROUND = dict(handL=(-3, 45, 38), elbowL=(33, 26, 38), handR=(4, 47, 34), elbowR=(-33, 26, 36))
M['sit_post'] = dict(length=2.0, tracks=dict({k: still(2, *v) for k, v in {**SAT, **ROUND}.items()}, head=still(2, 38, 4)))
# The same; then the face comes up, and one hand against the light. Holds.
M['sit_post_hand'] = dict(length=4.0, tracks=dict({k: still(4, *v) for k, v in {**SAT, 'handL': ROUND['handL'], 'elbowL': ROUND['elbowL']}.items()},
    head=key((0, 38, 4), (0.8, 36, 4), (2.0, 2, -4), (4, 0, -4)),
    handR=key((0, 4, 47, 34), (1.2, 0, 46, 42), (2.2, -16, 44, 74), (3.0, -18, 40, 94), (4, -18, 40, 95)), elbowR=key((0, -33, 26, 36), (1.2, -34, 26, 40), (3.0, -38, 22, 62), (4, -38, 22, 63))))
# Both hands at a post in front, tying something to it at the height of the ribs. A loop.
M['tie_bag'] = dict(length=2.4, loop=True, tracks=dict(bend=still(2.4, 16), lean=still(2.4, 5), head=key((0, 30, 0), (1.2, 32, 4), (2.4, 30, 0)),
    handL=key((0, 7, 38, 100), (0.6, 13, 34, 103), (1.2, 5, 40, 98), (1.8, 11, 36, 101), (2.4, 7, 38, 100)), elbowL=still(2.4, 38, 8, 94),
    handR=key((0, -7, 38, 99), (0.6, -4, 41, 97), (1.2, -13, 34, 103), (1.8, -6, 40, 98), (2.4, -7, 38, 99)), elbowR=still(2.4, -38, 8, 94)))
# On her toes at a car window, both mittens on the sill. Counts along the seats, wipes her breath off with a sleeve, counts again.
M['kid_count'] = dict(length=8.0, tracks=dict(
    hips=key((0, 0, -2, 94), (0.7, 0, -1, 104), (7.2, 0, -1, 104), (8, 0, -3, 95)), lean=still(8, 4), bend=still(8, 6), soleL=key((0, 0), (0.7, 34), (7.2, 34), (8, 0)), soleR=key((0, 0), (0.7, 34), (7.2, 34), (8, 0)),
    footL=key((0, 11, 0, 9), (0.7, 11, 2, 17), (7.2, 11, 2, 17), (8, 11, 0, 9)), footR=key((0, -11, 0, 9), (0.7, -11, 2, 17), (7.2, -11, 2, 17), (8, -11, 0, 9)),
    head=key((0, 4, 0), (0.8, -2, 22), (1.6, -2, 22), (1.9, -2, 8), (2.5, -2, 8), (2.8, -2, -6), (3.4, -2, -6), (3.7, -2, -20), (4.4, -2, -20), (5.0, 2, 0), (8, 4, 0)),
    handL=key((0, 24, 4, 92), (0.8, 16, 26, 144), (7.2, 16, 26, 144), (8, 22, 6, 92)), elbowL=key((0, 40, -30, 108), (0.8, 40, 2, 122), (7.2, 40, 2, 122), (8, 40, -30, 108)),
    handR=key((0, -24, 4, 92), (0.8, -16, 26, 144), (4.5, -16, 26, 144), (4.9, -14, 28, 164), (5.3, 6, 30, 168), (5.7, -14, 28, 162), (6.1, 4, 30, 166), (6.6, -16, 26, 144), (7.2, -16, 26, 144), (8, -22, 6, 92)), elbowR=key((0, -40, -30, 108), (0.8, -40, 2, 122), (4.9, -44, 6, 136), (6.1, -42, 6, 136), (6.6, -40, 2, 122), (8, -40, -30, 108))))
# Asleep in the back of a car, the head over on her left shoulder, the hands in the blanket. A loop.
M['kid_sleep'] = seated(4.0, BENCH, 56, lean=still(4, -6), bend=key((0, 10), (2, 12), (4, 10)), tilt=still(4, 6), head=key((0, 26, -10), (2, 28, -10), (4, 26, -10)), handL=still(4, 9, 26, 70), elbowL=still(4, 30, 4, 76), handR=still(4, -8, 27, 70), elbowR=still(4, -30, 4, 76))
M['kid_sleep']['loop'] = True
# Holding a can against her chest and pulling at the lid, with mittens on. A loop.
M['kid_can'] = dict(length=2.4, loop=True, tracks=dict(hips=still(2.4, 0, 0, 94), bend=key((0, 18), (1.2, 22), (2.4, 18)), lean=still(2.4, 5), head=still(2.4, 34, 0), handL=still(2.4, 6, 24, 112), elbowL=still(2.4, 34, 2, 104),
    handR=key((0, -3, 26, 120), (0.7, -12, 28, 126), (1.0, -3, 26, 119), (1.8, -12, 28, 125), (2.4, -3, 26, 120)), elbowR=still(2.4, -36, 6, 110)))
# Hands at the mouth, calling. Holds.
M['call_out'] = dict(length=2.4, tracks=dict(lean=key((0, 2), (0.6, -4), (1.1, 7), (2.4, 4)), head=key((0, 0, 0), (0.6, -8, 0), (1.2, -2, 0), (2.4, 0, 0)), handL=key((0, 24, 4, 90), (0.6, 9, 24, 158), (2.4, 9, 24, 158)), elbowL=key((0, 40, -30, 108), (0.6, 38, 14, 130), (2.4, 38, 14, 130)), handR=key((0, -24, 4, 90), (0.6, -9, 24, 158), (2.4, -9, 24, 158)), elbowR=key((0, -40, -30, 108), (0.6, -38, 14, 130), (2.4, -38, 14, 130))))

# Hands round a cup, looks at the others, into the cup, out of the window. A loop.
M['sit_cup'] = seated(13.0, BENCH, 56, lean=key((0, 5), (6, 8), (13, 5)), bend=key((0, 14), (6, 18), (13, 14)),
    head=key((0, 6, 0), (2.4, 6, 0), (3.2, 2, 26), (5.6, 2, 28), (6.6, 24, 4), (8.4, 24, 4), (9.6, 4, -24), (11.6, 4, -26), (13, 6, 0)), **cup(13, 84))
M['sit_cup']['loop'] = True
# The same, and then up at whoever has come to the end of the table (on their right). Holds.
M['sit_up_at'] = seated(2.4, BENCH, 56, lean=still(2.4, 4), bend=key((0, 14), (1, 8), (2.4, 8)), twist=key((0, 0), (1.1, 12), (2.4, 12)), head=key((0, 6, 0), (0.9, -8, 36), (2.4, -8, 38)), **cup(2.4, 84))
# Quite still, the eyes on the place across the table. Holds.
M['sit_stare'] = seated(2.0, BENCH, 56, lean=still(2, 3), bend=still(2, 10), head=key((0, 6, 0), (1.2, 10, 0), (2, 10, 0)), **cup(2, 84))
# Turned to somebody on their right, and staying on them. Holds.
# Down to the fork beside the plate, takes hold of it, and only then looks up at whoever sits across. Holds.
M['sit_fork'] = seated(4.0, BENCH, 56, lean=key((0, 5), (1.2, 9), (4, 8)), bend=key((0, 14), (1.2, 18), (2.6, 12), (4, 12)), head=key((0, 6, 0), (0.8, 30, -8), (2.0, 30, -8), (3.0, -2, 0), (4, -2, 0)),
    **dict(cup(4, 84), handR=key((0, -6, 37, 84), (1.2, -12, 40, 80), (4, -12, 40, 80))))
M['sit_look'] = seated(2.2, BENCH, 56, lean=still(2.2, 4), bend=key((0, 14), (1, 8), (2.2, 8)), twist=key((0, 0), (1.0, 18), (2.2, 18)), head=key((0, 6, 0), (0.8, 0, 44), (2.2, 0, 46)), **cup(2.2, 84))
# The bell, for somebody on a bench with their back to the door: round over the right shoulder, at the same moment as the ones on the stools. Holds.
M['sit_turn'] = seated(3.0, BENCH, 56, lean=still(3, 3), bend=key((0, 14), (0.8, 6), (3, 6)), twist=key((0, 0), (0.35, 0), (0.95, 34), (3, 34)), head=key((0, 26, 0), (0.3, 6, 0), (0.95, 0, 62), (3, 0, 62)), **cup(3, 84, 34))
# In from the end of the bench, which is on their left: a hand on the table, down, and along. "out" is the way back.
def slide(length, back):
    k = dict(hips=key((0, 58, 2, 95), (0.5, 50, -2, 88), (1.1, 38, -4, 58), (1.5, 26, 0, 60), (2.0, 8, 0, 56), (2.5, 0, 0, 56), (length, 0, 0, 56)),
        lean=key((0, 2), (0.6, 24), (1.2, 14), (2.5, 5), (length, 5)), bend=key((0, 3), (0.6, 16), (length, 14)), head=key((0, 6, 0), (0.8, 24, 0), (1.8, 14, 0), (length, 6, 0)),
        handL=key((0, 82, 5, 89), (0.6, 74, 24, 82), (1.3, 58, 32, 82), (2.2, 14, 36, 84), (length, 6, 38, 84)), elbowL=key((0, 98, -38, 108), (0.6, 98, 0, 92), (2.2, 40, 10, 78), (length, 32, 14, 78)),
        handR=key((0, 34, 5, 89), (0.6, 28, 26, 82), (1.3, 14, 34, 82), (2.2, -4, 36, 84), (length, -6, 37, 84)), elbowR=key((0, 18, -38, 108), (0.6, 8, 0, 92), (2.2, -28, 12, 78), (length, -32, 14, 78)),
        footL=key((0, 70, 4, 9), (0.8, 70, 6, 9), (1.3, 54, 26, 14), (1.8, 30, 38, 9), (length, 13, 40, 9)), footR=key((0, 45, 0, 9), (0.5, 45, 0, 9), (1.0, 26, 22, 14), (1.5, 2, 34, 9), (length, -14, 34, 9)),
        kneeL=key((0, 72, 44, 50), (1.2, 54, 60, 70), (length, 16, 60, 74)), kneeR=key((0, 44, 44, 50), (1.2, 20, 60, 70), (length, -16, 60, 74)))
    if back: k = {n: [[round(length - r[0], 2), *r[1:]] for r in reversed(v)] for n, v in k.items()}
    return dict(length=length, tracks=k)
M['bench_in'] = slide(3.0, False)
M['bench_out'] = slide(3.0, True)
# A nice laugh: the head goes back, the shoulders shake; at 4.6 it stops, all at once, and nothing moves any more. Holds.
def laugh(seat, high, z, y=38, turn=0):
    t = [0, 0.5] + [round(0.8 + 0.19 * i, 2) for i in range(20)] + [4.6, 4.72, 6.0]
    shake = lambda i: 0 if i in (0, len(t) - 1, len(t) - 2, len(t) - 3) else (2.2 if i % 2 else -1.2)
    rows = dict(lean=[[u, round(3 + shake(i) * 0.8, 1)] for i, u in enumerate(t)], bend=[[u, round(10 + shake(i) * 1.6, 1)] for i, u in enumerate(t)],
        head=key((0, 6, 0), (0.6, -16, turn * .6), (1.6, -20, turn), (2.6, -10, turn), (3.6, -18, turn), (4.6, -8, turn), (4.74, 3, 0), (6, 3, 0)))
    if seat: return seated(6.0, seat, high, **rows, **cup(6, z, y))
    return dict(length=6.0, tracks=dict(rows, handR=still(6, -20, 26, 106), elbowR=still(6, -44, -8, 104)))
M['sit_laugh'] = laugh(BENCH, 56, 84, turn=10)
M['stool_laugh'] = laugh(STOOL, 86, 101, 32, turn=-14)
M['stand_laugh'] = laugh(None, 95, 0, turn=12)
# On a stool at the counter: over the plate. A loop.
M['stool_eat'] = seated(9.0, STOOL, 86, lean=key((0, 9), (4, 11), (9, 9)), bend=key((0, 22), (4, 25), (9, 22)), head=key((0, 26, 0), (3, 30, 3), (6, 24, -3), (9, 26, 0)),
    handL=still(9, 14, 30, 101), elbowL=still(9, 38, 10, 97),
    handR=key((0, -12, 30, 101), (2, -12, 30, 101), (2.9, -4, 24, 126), (3.5, -4, 24, 126), (4.4, -12, 30, 101), (9, -12, 30, 101)), elbowR=key((0, -36, 8, 97), (2, -36, 8, 97), (3, -38, 14, 108), (4.4, -36, 8, 97), (9, -36, 8, 97)))
M['stool_eat']['loop'] = True
# The bell: up from the plate, and round to the door, which is behind their right shoulder. Everybody the same, at the same moment. Holds.
M['stool_turn'] = seated(3.0, STOOL, 86, lean=key((0, 9), (0.8, 3), (3, 3)), bend=key((0, 22), (0.8, 6), (3, 6)), twist=key((0, 0), (0.35, 0), (0.95, 34), (3, 34)), head=key((0, 26, 0), (0.3, 6, 0), (0.95, 0, 62), (3, 0, 62)),
    handL=still(3, 10, 30, 101), elbowL=still(3, 36, 10, 97), handR=still(3, -14, 28, 101), elbowR=still(3, -38, 4, 97))
# One nod towards the door, without turning round. Holds.
M['stool_nod'] = seated(2.6, STOOL, 86, lean=still(2.6, 8), bend=still(2.6, 18), twist=key((0, 0), (0.8, 8), (2.6, 4)), head=key((0, 14, 0), (0.6, -4, 30), (0.95, 14, 30), (1.4, -2, 28), (2.6, 16, 0)),
    handL=still(2.6, 10, 30, 101), elbowL=still(2.6, 36, 10, 97), handR=still(2.6, -14, 28, 101), elbowR=still(2.6, -38, 4, 97))
# The waitress, with the pot in her right hand: standing with it; pouring at the table; setting down one place after the other (a loop).
POT = dict(handR=(-24, 26, 106), elbowR=(-42, -8, 100), handL=(20, 14, 96), elbowL=(42, -20, 104))
def held(length, p): return {k: still(length, *v) for k, v in p.items()}
M['pot_stand'] = dict(length=4.0, loop=True, tracks=dict(held(4, POT), head=key((0, 8, 0), (2, 8, 6), (4, 8, 0)), tilt=key((0, 0), (2, 2), (4, 0))))
M['pot_pour'] = dict(length=4.4, tracks=dict(lean=key((0, 2), (1, 20), (3.2, 20), (4.4, 2)), bend=key((0, 3), (1, 14), (3.2, 14), (4.4, 3)), head=key((0, 8, 0), (1, 20, -6), (3.2, 20, -6), (4.4, 0, 0)),
    handR=key((0, -24, 26, 106), (1, -14, 54, 112), (3.1, -14, 54, 110), (4.4, -24, 26, 106)), elbowR=key((0, -42, -8, 100), (1, -44, 18, 108), (3.1, -44, 18, 108), (4.4, -42, -8, 100)),
    handL=still(4.4, 20, 14, 96), elbowL=still(4.4, 42, -20, 104)))
M['lay_place'] = dict(length=2.8, loop=True, tracks=dict(lean=key((0, 14), (0.9, 26), (1.4, 26), (2.8, 14)), bend=key((0, 10), (0.9, 18), (1.4, 18), (2.8, 10)), head=key((0, 22, 0), (0.9, 26, -4), (2.8, 22, 0)),
    handR=key((0, -20, 26, 98), (0.9, -12, 54, 86), (1.3, -12, 54, 84), (2.8, -20, 26, 98)), elbowR=key((0, -42, -6, 98), (0.9, -40, 20, 94), (1.3, -40, 20, 94), (2.8, -42, -6, 98)),
    handL=key((0, 14, 28, 100), (1.6, 14, 28, 100), (2.2, 8, 34, 98), (2.8, 14, 28, 100)), elbowL=still(2.8, 42, 0, 100)))
# Straightens up and looks out of the window, past whoever sits there. Holds.
M['look_past'] = dict(length=2.4, tracks=dict(held(2.4, POT), lean=still(2.4, 2), head=key((0, 14, 12), (0.5, 14, 12), (1.4, 2, 0), (2.4, 2, 0))))
# Everybody's coats over both arms. Holds.
M['coats'] = dict(length=2.0, tracks=dict(handL=still(2, 13, 34, 104), handR=still(2, -13, 34, 104), elbowL=still(2, 36, 0, 100), elbowR=still(2, -36, 0, 100), lean=still(2, -2), head=key((0, 10, 0), (1, 10, 4), (2, 10, 4))))

# ---------------------------------------------------------------- the nights: on the ground by the fire, in the room, in the car

# On their right side in a blanket, asleep. What they lie on is under the hip.
DOWN = {k: tuple(v[-1][1:]) for k, v in M['fall']['tracks'].items()}
M['lie'] = dict(length=5.0, loop=True, tracks=dict({k: still(5, *v) for k, v in DOWN.items() if k not in ('bend', 'head')},
    bend=key((0, 22), (2.5, 24.5), (5, 22)), head=still(5, 34, 2)))
# The same, awake: the head up from the arm and round to the others.
M['lie_wake'] = dict(length=3.0, tracks=dict({k: still(3, *v) for k, v in DOWN.items() if k not in ('bend', 'head', 'tilt')},
    tilt=key((0, -78), (1.2, -66), (3, -66)), bend=key((0, 22), (1.2, 12), (3, 12)), head=key((0, 34, 2), (1.0, 2, 8), (3, -4, 14))))
# On the ground, knees up, arms round them.
GROUND = {**SAT, 'handL': (2, 47, 42), 'elbowL': (34, 26, 40), 'handR': (-2, 48, 45), 'elbowR': (-34, 26, 40)}
def ground(length, **t):
    k = {n: still(length, *v) for n, v in GROUND.items()}; k.update(t); return dict(length=length, tracks=k)
M['ground_sit'] = ground(5.0, head=key((0, 14, 0), (2.5, 17, 3), (5, 14, 0)), bend=key((0, 26), (2.5, 28), (5, 26))); M['ground_sit']['loop'] = True
M['ground_turn'] = ground(2.6, head=key((0, 14, 0), (1.0, 2, 48), (2.6, 2, 48)), twist=key((0, 0), (1.1, 14), (2.6, 14)))
# The same, and a fist in the collar of whoever sits close by on the right. It does not let go. Holds.
M['sit_collar'] = ground(3.0, handR=still(3, -46, 12, 80), elbowR=still(3, -40, 2, 58), head=key((0, 10, 0), (1.2, 10, 0), (2.0, 2, 44), (3, 2, 44)), twist=still(3, 6))
# A long look, and then a nod.
M['ground_nod'] = ground(4.4, head=key((0, 2, 48), (2.0, 2, 48), (2.35, 14, 46), (2.7, 3, 48), (3.05, 11, 46), (3.5, 6, 40), (4.4, 6, 40)), twist=still(4.4, 14))
M['ground_away'] = ground(2.4, head=key((0, 2, 48), (0.3, 2, 48), (1.4, 26, -16), (2.4, 28, -16)), twist=key((0, 14), (0.3, 14), (1.4, -4), (2.4, -4)))
# A swollen jaw, held through a glove full of snow, and never still.
M['ground_jaw'] = ground(2.4, handL=key((0, 9, 18, 82), (1.2, 8, 17, 81), (2.4, 9, 18, 82)), elbowL=still(2.4, 26, 34, 58), bend=key((0, 26), (1.2, 32), (2.4, 26)), tilt=key((0, 6), (1.2, 9), (2.4, 6)), head=key((0, 16, -4), (1.2, 24, 2), (2.4, 16, -4))); M['ground_jaw']['loop'] = True
# Head back, mouth open, hands holding on to the knees; a jerk, and then slack.
M['ground_open'] = ground(5.0, lean=key((0, -8), (2.5, -8), (2.62, 4), (3.1, -6), (5, -2)), bend=key((0, 10), (2.5, 8), (2.62, 24), (3.1, 14), (5, 24)), head=key((0, -16, 0), (2.5, -18, 0), (2.62, 6, 10), (3.1, -4, 0), (4.0, 12, 0), (5, 14, 0)))

# The face goes up to something overhead, and follows it.
M['ground_up'] = ground(4.0, head=key((0, 14, 0), (0.7, -30, 0), (2.2, -34, 14), (4, -34, 14)), lean=key((0, -4), (0.8, -8), (4, -8)), bend=key((0, 26), (0.8, 14), (4, 14)))
# The same, standing.
M['stand_up_at'] = dict(length=3.0, tracks=dict(head=key((0, 4, 0), (0.6, -30, 0), (1.8, -33, 12), (3, -33, 12)), lean=key((0, 2), (0.7, -4), (3, -4)), bend=key((0, 3), (0.7, -3), (3, -3))))
# Flat in the snow, the face down behind an arm. Hold.
M['flat'] = dict(length=3.0, loop=True, tracks={k: still(3, *v[-1][1:]) for k, v in M['fall_face']['tracks'].items()})
# Down on one knee and up against something at arm's length in front, both hands working. A loop.
KNEEL = {k: still(1.6, *v[-1][1:]) for k, v in M['kneel_by']['tracks'].items()}
M['kneel_work'] = dict(length=1.6, loop=True, tracks={**KNEEL, 'lean': key((0, 14), (0.8, 18), (1.6, 14)), 'bend': still(1.6, 18), 'head': key((0, 22, 0), (0.8, 25, 3), (1.6, 22, 0)),
    'handR': key((0, -8, 40, 58), (0.4, -8, 46, 60), (0.8, -7, 38, 56), (1.2, -9, 46, 61), (1.6, -8, 40, 58)), 'elbowR': still(1.6, -38, 10, 62), 'handL': key((0, 8, 44, 54), (0.8, 8, 40, 56), (1.6, 8, 44, 54)), 'elbowL': still(1.6, 38, 10, 60)})
# Reaching up into something and pulling it down a bit at a time.
M['pull_down'] = dict(length=2.4, loop=True, tracks=dict(hips=key((0, 0, 0, 94), (0.6, 0, 0, 95), (1.4, 0, -4, 88), (2.4, 0, 0, 94)), lean=key((0, 2), (0.6, -2), (1.4, 8), (2.4, 2)), bend=key((0, 4), (0.6, 0), (1.4, 12), (2.4, 4)), head=key((0, -14, 0), (0.6, -20, 0), (1.4, -4, 0), (2.4, -14, 0)),
    handR=key((0, -8, 34, 150), (0.6, -8, 32, 166), (1.4, -8, 32, 118), (2.4, -8, 34, 150)), elbowR=key((0, -36, 14, 126), (0.6, -36, 14, 134), (1.4, -38, 6, 106), (2.4, -36, 14, 126)),
    handL=key((0, 8, 34, 140), (0.6, 8, 32, 156), (1.4, 8, 32, 108), (2.4, 8, 34, 140)), elbowL=key((0, 36, 14, 120), (0.6, 36, 14, 130), (1.4, 38, 6, 102), (2.4, 36, 14, 120))))
# ---------------------------------------------------------------- at the stops. The shovel lies in both hands: its grip in the right, the shaft on past the left

# Into the ground, prised loose, lifted, thrown out to the left. A loop.
M['dig'] = dict(length=3.4, loop=True, tracks=dict(
    hips=key((0, 0, 0, 93), (0.7, 0, 4, 88), (1.4, 0, -4, 85), (2.0, 0, -2, 91), (2.4, 3, 0, 94), (3.4, 0, 0, 93)), lean=key((0, 10), (0.7, 24), (1.4, 22), (2.0, 12), (2.4, 4), (3.4, 10)), bend=key((0, 10), (0.7, 18), (1.4, 22), (2.4, 6), (3.4, 10)),
    twist=key((0, 0), (1.4, 0), (2.0, -8), (2.4, -34), (2.7, -30), (3.4, 0)), head=key((0, 18, 0), (0.7, 22, 0), (1.6, 18, 0), (2.4, 6, -14), (3.4, 18, 0)),
    handR=key((0, -8, 26, 116), (0.7, -6, 36, 98), (1.4, -8, 22, 88), (2.0, -10, 20, 106), (2.4, 2, 28, 122), (2.7, 0, 28, 118), (3.4, -8, 26, 116)), elbowR=key((0, -42, -2, 118), (0.7, -44, 6, 108), (1.4, -44, -6, 100), (2.4, -36, 0, 122), (3.4, -42, -2, 118)),
    handL=key((0, 10, 46, 80), (0.7, 6, 52, 56), (1.4, 8, 50, 58), (2.0, 16, 48, 84), (2.4, 38, 42, 108), (2.7, 38, 40, 104), (3.4, 10, 46, 80)), elbowL=key((0, 38, 16, 88), (0.7, 36, 22, 74), (1.4, 38, 18, 74), (2.4, 52, 12, 104), (3.4, 38, 16, 88)),
    footL=still(3.4, 13, 14, 9), footR=still(3.4, -14, -12, 9)))
# Both hands on the end of the shovel, the weight on it, breathing. A loop.
M['lean_shovel'] = dict(length=4.4, loop=True, tracks=dict(hips=key((0, 3, 0, 93), (2.2, 3, 0, 92.4), (4.4, 3, 0, 93)), lean=key((0, 12), (2.2, 14), (4.4, 12)), bend=still(4.4, 12), head=key((0, 4, -10), (2.0, 8, -6), (4.4, 4, -10)),
    handR=still(4.4, -4, 32, 116), elbowR=still(4.4, -42, 4, 112), handL=still(4.4, 5, 33, 110), elbowL=still(4.4, 42, 6, 108), footL=still(4.4, 14, 6, 9), footR=still(4.4, -11, -8, 9)))
# One hand stays on it, the other arm goes straight out: that one. Holds.
M['point_out'] = dict(length=1.8, tracks=dict(hips=key((0, 3, 0, 93), (1.8, 2, 0, 94)), lean=key((0, 12), (0.8, 6), (1.8, 6)), bend=key((0, 12), (0.8, 6), (1.8, 6)), head=key((0, 4, 0), (0.7, 6, 4), (1.8, 6, 4)),
    handL=still(1.8, 6, 33, 111), elbowL=still(1.8, 42, 6, 108), handR=key((0, -4, 32, 116), (0.4, -22, 34, 122), (0.8, -20, 58, 134), (1.8, -20, 58, 132)), elbowR=key((0, -42, 4, 112), (0.5, -46, 10, 116), (0.8, -34, 32, 126), (1.8, -34, 32, 125)), footL=still(1.8, 14, 6, 9), footR=still(1.8, -11, -8, 9)))
# Waiting in the cold: hands deep in the pockets, the weight going from one foot to the other. A loop.
M['cold_feet'] = dict(length=3.2, loop=True, tracks=dict(hips=key((0, 4, 0, 93), (0.8, 5, 0, 94), (1.6, -4, 0, 93), (2.4, -5, 0, 94), (3.2, 4, 0, 93)), lean=still(3.2, 3), bend=still(3.2, 5), head=key((0, 7, -5), (1.0, 5, 4), (2.2, 9, 8), (3.2, 7, -5)),
    handR=still(3.2, -21, 13, 93), elbowR=still(3.2, -34, -12, 112), handL=still(3.2, 21, 13, 93), elbowL=still(3.2, 34, -12, 112), footL=key((0, 12, 3, 9), (1.4, 12, 3, 9), (1.9, 12, 5, 14), (2.4, 12, 3, 9), (3.2, 12, 3, 9)), footR=key((0, -12, -2, 9), (0.4, -12, 0, 14), (0.9, -12, -2, 9), (3.2, -12, -2, 9))))
# Breath into both hands, and rubbing them. A loop.
M['warm_hands'] = dict(length=4.6, loop=True, tracks=dict(hips=key((0, 0, 0, 94), (2.3, 2, 0, 93), (4.6, 0, 0, 94)), lean=still(4.6, 4), bend=key((0, 8), (1.6, 11), (4.6, 8)), head=key((0, 6, 0), (0.6, 18, 0), (1.9, 18, 0), (2.6, 6, 6), (4.6, 6, 0)),
    handR=key((0, -4, 27, 122), (0.6, -5, 23, 142), (1.9, -5, 23, 142), (2.5, -3, 28, 124), (2.9, -4, 32, 121), (3.3, -3, 26, 124), (3.7, -4, 32, 121), (4.1, -3, 26, 124), (4.6, -4, 27, 122)), elbowR=key((0, -36, 2, 112), (0.6, -30, 8, 118), (1.9, -30, 8, 118), (2.5, -36, 2, 112), (4.6, -36, 2, 112)),
    handL=key((0, 4, 29, 120), (0.6, 5, 23, 141), (1.9, 5, 23, 141), (2.5, 3, 28, 121), (2.9, 4, 25, 123), (3.3, 3, 32, 120), (3.7, 4, 25, 123), (4.1, 3, 32, 120), (4.6, 4, 29, 120)), elbowL=key((0, 36, 2, 110), (0.6, 30, 8, 116), (1.9, 30, 8, 116), (2.5, 36, 2, 110), (4.6, 36, 2, 110)), footL=still(4.6, 13, 4, 9), footR=still(4.6, -12, -3, 9)))
# On one knee, a hand rubbed clean in the snow, hard. A loop.
M['wipe_snow'] = dict(length=1.6, loop=True, tracks={**KNEEL, 'lean': key((0, 30), (0.8, 33), (1.6, 30)), 'bend': still(1.6, 30), 'head': key((0, 26, 0), (0.8, 28, -4), (1.6, 26, 0)),
    'handR': key((0, -22, 42, 8), (0.4, -8, 48, 7), (0.8, -20, 40, 8), (1.2, -6, 45, 7), (1.6, -22, 42, 8)), 'elbowR': still(1.6, -38, 14, 34), 'handL': still(1.6, 14, 26, 58), 'elbowL': still(1.6, 38, 4, 66)})
# Leaning on a ledge with one forearm and writing with the other hand. A loop.
M['write_on'] = dict(length=2.8, loop=True, tracks=dict(hips=still(2.8, 0, -8, 91), lean=still(2.8, 18), bend=still(2.8, 14), head=key((0, 26, 2), (1.4, 28, -4), (2.8, 26, 2)), handL=still(2.8, 14, 34, 110), elbowL=still(2.8, 38, 14, 112),
    handR=key((0, -14, 38, 111), (0.4, -10, 39, 112), (0.8, -7, 38, 111), (1.2, -3, 39, 112), (1.6, 0, 38, 111), (2.0, -14, 37, 113), (2.4, -10, 38, 111), (2.8, -14, 38, 111)), elbowR=still(2.8, -40, 12, 112)))
# A hand comes up and stays on something at the height of the chest: a door, a post, a lid. Holds.
M['hand_on'] = dict(length=1.6, tracks=dict(hips=key((0, 0, 0, 95), (1.6, 2, 2, 94)), lean=key((0, 2), (0.8, 7), (1.6, 7)), head=key((0, 4, 0), (0.8, 14, 0), (1.6, 14, -4)),
    handR=key((0, -24, 3, 89), (0.5, -26, 30, 112), (0.9, -14, 50, 124), (1.6, -14, 50, 124)), elbowR=key((0, -40, -40, 108), (0.6, -44, 0, 112), (0.9, -40, 22, 110), (1.6, -40, 22, 110))))
# The same against a window, higher up, the head close to it. Holds.
M['palm_high'] = dict(length=3.0, tracks=dict(hips=key((0, 0, 0, 95), (3.0, 2, 4, 94)), lean=key((0, 2), (1.6, 7), (3.0, 8)), head=key((0, 0, 0), (1.6, 4, -8), (3.0, 10, -8)),
    handR=key((0, -24, 3, 89), (0.8, -26, 26, 122), (1.5, -20, 40, 150), (1.8, -16, 46, 152), (3.0, -16, 46, 151)), elbowR=key((0, -40, -40, 108), (0.9, -44, -2, 114), (1.8, -38, 18, 122), (3.0, -38, 18, 121))))
# Taking things out of something at the height of the hips, one after the other, and handing them back past the side. A loop.
M['take_out'] = dict(length=2.2, loop=True, tracks=dict(hips=key((0, 0, 0, 93), (0.7, 0, 3, 90), (1.5, -3, 0, 93), (2.2, 0, 0, 93)), lean=key((0, 10), (0.7, 20), (1.5, 6), (2.2, 10)), bend=key((0, 8), (0.7, 14), (1.5, 6), (2.2, 8)), twist=key((0, 0), (0.7, 0), (1.5, 34), (2.2, 0)), head=key((0, 18, 0), (0.7, 22, 0), (1.5, 14, 20), (2.2, 18, 0)),
    handR=key((0, -12, 40, 96), (0.6, -8, 58, 92), (0.9, -8, 56, 94), (1.5, -44, 20, 100), (1.75, -44, 18, 98), (2.2, -12, 40, 96)), elbowR=key((0, -42, 6, 100), (0.7, -38, 26, 96), (1.5, -58, -4, 104), (2.2, -42, 6, 100)),
    handL=still(2.2, 20, 44, 104), elbowL=still(2.2, 42, 14, 104)))
# ---------------- moves of the stops in WRStopsA.inl
# Behind a counter: both hands flat on it, waiting. A loop.
M['cashier_stand'] = dict(length=4.0, loop=True, tracks=dict(hips=key((0, 0, 0, 94), (2, 1, 0, 93.6), (4, 0, 0, 94)), lean=still(4, 7), bend=still(4, 7), head=key((0, 4, -3), (2, 6, 3), (4, 4, -3)),
    handR=still(4, -21, 38, 88), elbowR=still(4, -39, 6, 104), handL=still(4, 21, 38, 88), elbowL=still(4, 39, 6, 104)))
# One thing after the other: taken from the pile in the middle, over to the bag at his right. The left hand is at the register. A loop.
M['cashier_ring'] = dict(length=2.4, loop=True, tracks=dict(lean=key((0, 9), (0.5, 15), (1.4, 14), (2.4, 9)), bend=key((0, 8), (0.5, 12), (1.4, 12), (2.4, 8)), twist=key((0, 0), (0.5, 0), (1.4, 10), (2.4, 0)), head=key((0, 14, 2), (0.5, 20, 0), (1.4, 20, 10), (2.0, 8, 0), (2.4, 14, 2)),
    handR=key((0, -14, 40, 98), (0.5, 2, 52, 92), (0.95, -14, 48, 108), (1.4, -32, 48, 104), (2.4, -14, 40, 98)), elbowR=key((0, -40, 10, 104), (0.5, -36, 20, 102), (1.4, -50, 16, 108), (2.4, -40, 10, 104)),
    handL=key((0, 26, 38, 92), (1.4, 26, 38, 92), (1.8, 27, 46, 100), (2.0, 27, 46, 96), (2.4, 26, 38, 92)), elbowL=still(2.4, 42, 6, 104)))
# The strings behind his back, the apron over his head, folded once, laid on the counter. Holds.
M['cashier_apron'] = dict(length=5.0, tracks=dict(lean=key((0, 4), (2.2, 2), (3.0, 4), (4.2, 18), (5, 18)), bend=key((0, 6), (2.2, 10), (3.0, 6), (4.2, 14), (5, 14)), head=key((0, 10, 0), (1.9, 12, 0), (2.3, 26, 0), (3.0, 20, 0), (5, 24, 0)),
    handR=key((0, -21, 38, 90), (0.7, -12, -16, 99), (1.4, -12, -16, 99), (1.9, -17, 20, 128), (2.4, -15, 14, 180), (3.0, -17, 36, 122), (3.5, -6, 36, 110), (4.2, -9, 50, 90), (5, -9, 50, 90)), elbowR=key((0, -39, 6, 104), (0.7, -40, -16, 112), (1.4, -40, -16, 112), (1.9, -42, 2, 122), (2.4, -36, 10, 154), (3.0, -40, 8, 114), (4.2, -38, 20, 104), (5, -38, 20, 104)),
    handL=key((0, 21, 38, 90), (0.7, 12, -16, 99), (1.4, 12, -16, 99), (1.9, 17, 20, 128), (2.4, 15, 14, 180), (3.0, 17, 36, 122), (3.5, 6, 36, 108), (4.2, 9, 50, 90), (5, 9, 50, 90)), elbowL=key((0, 39, 6, 104), (0.7, 40, -16, 112), (1.4, 40, -16, 112), (1.9, 42, 2, 122), (2.4, 36, 10, 154), (3.0, 40, 8, 114), (4.2, 38, 20, 104), (5, 38, 20, 104))))
# One hand leaves the counter and goes under it. The other stays where it was, and he does not look down. Holds.
M['cashier_under'] = dict(length=2.0, tracks=dict(hips=key((0, 0, 0, 94), (1.1, 0, -8, 76), (2, 0, -8, 76)), lean=key((0, 7), (1.1, 25), (2, 25)), bend=key((0, 7), (1.1, 22), (2, 22)), tilt=key((0, 0), (1.1, -14), (2, -14)), head=key((0, 4, 0), (0.6, -8, 0), (1.1, -30, 0), (2, -30, 0)),
    handR=key((0, -21, 38, 88), (0.45, -28, 20, 86), (0.8, -26, 30, 68), (1.1, -24, 49, 67), (2, -24, 49, 67)), elbowR=key((0, -39, 6, 104), (0.5, -44, -10, 104), (1.1, -38, 10, 66), (2, -38, 10, 66)), handL=key((0, 21, 38, 88), (0.5, 22, 50, 88), (2, 22, 50, 88)), elbowL=key((0, 39, 6, 104), (0.5, 42, 26, 104), (2, 42, 26, 104))))
# Bent over a seat in the bus, a palm flat on it. Holds.
M['buses_palm'] = dict(length=2.2, tracks=dict(hips=key((0, 0, 0, 94), (1.1, 0, -16, 84), (2.2, 0, -16, 84)), lean=key((0, 4), (1.1, 38), (2.2, 38)), bend=key((0, 4), (1.1, 20), (2.2, 20)), head=key((0, 14, 0), (1.1, 6, 0), (2.2, 6, 0)),
    handR=key((0, -24, 3, 89), (0.6, -20, 40, 76), (1.1, -10, 58, 54), (2.2, -10, 58, 54)), elbowR=key((0, -40, -40, 108), (0.6, -40, 14, 92), (1.1, -34, 34, 80), (2.2, -34, 34, 80)), handL=key((0, 24, 3, 89), (0.8, 26, 24, 90), (2.2, 26, 24, 90)), elbowL=key((0, 40, -40, 108), (0.8, 44, 0, 108), (2.2, 44, 0, 108))))
# A hand goes to the receiver, takes it off, and brings it to the ear. Ends in stand_phone.
M['phone_lift'] = dict(length=1.8, tracks=dict(head=key((0, 6, 0), (0.6, 12, 0), (1.8, 6, -6)), lean=key((0, 3), (0.6, 7), (1.8, 3)), bend=still(1.8, 5), handR=key((0, -26, 26, 108), (0.45, -14, 50, 124), (0.8, -14, 50, 125), (1.5, -13, 10, 160), (1.8, -13, 10, 160)), elbowR=key((0, -44, -4, 110), (0.45, -40, 22, 110), (0.8, -40, 22, 110), (1.5, -36, 12, 128), (1.8, -36, 12, 128)),
    handL=still(1.8, 10, 16, 112), elbowL=still(1.8, 34, -4, 108)))
# The other way: from the ear back on the hook, and the hand stays on it for a moment. Holds.
M['phone_hang'] = dict(length=4.2, tracks=dict(head=key((0, 6, -6), (1.0, 2, 2), (1.8, 14, 0), (4.2, 14, 0)), lean=key((0, 3), (1.8, 8), (4.2, 8)), bend=still(4.2, 5), handR=key((0, -13, 10, 160), (1.0, -13, 10, 160), (1.8, -14, 50, 125), (3.0, -14, 50, 124), (3.7, -24, 14, 92), (4.2, -24, 12, 91)), elbowR=key((0, -36, 12, 128), (1.0, -36, 12, 128), (1.8, -40, 22, 110), (3.0, -40, 22, 110), (3.7, -42, -14, 108), (4.2, -42, -14, 108)),
    handL=key((0, 10, 16, 112), (1.8, 10, 16, 112), (2.8, 22, 12, 92), (4.2, 22, 12, 92)), elbowL=key((0, 34, -4, 108), (1.8, 34, -4, 108), (2.8, 40, -14, 108), (4.2, 40, -14, 108))))
# A bar behind something on a wall: three pulls, and it comes. Holds.
M['phone_pry'] = dict(length=4.0, tracks=dict(hips=key((0, 0, 0, 92), (0.8, 0, 6, 88), (1.1, 0, -4, 88), (1.5, 0, 6, 88), (1.8, 0, -6, 87), (2.2, 0, 5, 87), (2.5, 0, -12, 86), (3.2, 0, -10, 91), (4, 0, -10, 92)), lean=key((0, 8), (0.8, 20), (1.1, 6), (1.5, 20), (1.8, 4), (2.2, 20), (2.5, -6), (3.2, 4), (4, 6)), bend=still(4, 8), head=still(4, 8, 0),
    handR=key((0, -14, 36, 122), (0.8, -12, 44, 126), (1.1, -16, 34, 118), (1.5, -12, 44, 126), (1.8, -16, 32, 117), (2.2, -12, 44, 126), (2.5, -20, 22, 106), (4, -20, 24, 100)), elbowR=key((0, -44, 6, 118), (0.8, -42, 16, 120), (1.8, -46, -2, 112), (2.2, -42, 16, 120), (2.5, -48, -10, 106), (4, -46, -8, 106)),
    handL=key((0, 0, 38, 112), (0.8, 0, 46, 116), (1.1, -4, 36, 108), (1.5, 0, 46, 116), (1.8, -4, 34, 107), (2.2, 0, 46, 116), (2.5, -4, 26, 98), (3.2, 24, 20, 96), (4, 24, 18, 94)), elbowL=key((0, 38, 10, 108), (2.2, 38, 16, 110), (2.5, 36, 0, 102), (4, 42, -8, 106)), footL=still(4, 14, 20, 9), footR=still(4, -14, -18, 9)))
# On one knee, a burned hand pushed into a heap of snow, the other one tight round its wrist. A loop.
M['dryers_snow'] = dict(length=1.6, loop=True, tracks={**KNEEL, 'lean': key((0, 20), (0.8, 23), (1.6, 20)), 'bend': key((0, 24), (0.8, 27), (1.6, 24)), 'head': key((0, 12, 6), (0.8, 16, 2), (1.6, 12, 6)),
    'handR': still(1.6, -5, 50, 39), 'elbowR': still(1.6, -34, 22, 62), 'handL': key((0, 0, 38, 54), (0.8, 0, 37, 55), (1.6, 0, 38, 54)), 'elbowL': still(1.6, 34, 14, 64)})

# ---------------- moves of the stops in WRStopsB.inl

# Both hands on the bars at the height of the chest, the forehead nearly on them. A loop.
M['cells_bars'] = dict(length=4.0, loop=True, tracks=dict(hips=key((0, 0, -2, 94), (2, 1.5, -2, 94), (4, 0, -2, 94)), lean=key((0, 5), (2, 7), (4, 5)), bend=still(4, 8), head=key((0, 0, 0), (1.6, 0, 4), (4, 0, 0)),
    handL=still(4, 16, 27, 134), elbowL=still(4, 34, 0, 112), handR=still(4, -14, 27, 128), elbowR=still(4, -34, 0, 108)))
# One arm through them as far as it goes, to the left, the shoulder against the iron; it gives up a little and tries again. A loop.
M['cells_reach'] = dict(length=2.8, loop=True, tracks=dict(hips=still(2.8, 0, 0, 94), lean=still(2.8, 4), twist=key((0, 16), (1.2, 22), (2.8, 16)), head=key((0, 0, -34), (1.2, -4, -38), (2.8, 0, -34)),
    handL=key((0, 34, 46, 146), (1.0, 38, 55, 149), (1.5, 39, 56, 149), (2.8, 34, 46, 146)), elbowL=still(2.8, 46, 24, 132), handR=still(2.8, -16, 24, 124), elbowR=still(2.8, -38, 0, 104)))
# Flat on the floor behind them, one arm out along the boards. A loop.
M['cells_floor'] = dict(length=2.6, loop=True, tracks={**{k: [[0, *v[0][1:]], [2.6, *v[0][1:]]] for k, v in M['flat']['tracks'].items()}, 'twist': still(2.6, -8), 'head': key((0, -14, 0), (1.2, -20, 0), (2.6, -14, 0)),
    'handR': key((0, -20, 118, 8), (1.0, -20, 127, 7), (1.5, -20, 128, 7), (2.6, -20, 118, 8)), 'elbowR': still(2.6, -40, 96, 12)})
# A hand down at the side, over a head that comes to the hip. A loop.
M['vet_pet'] = dict(length=3.0, loop=True, tracks=dict(hips=still(3, 2, -2, 92), lean=still(3, 9), bend=still(3, 14), tilt=still(3, 5), head=key((0, 26, 24), (1.5, 30, 26), (3, 26, 24)),
    handR=key((0, -34, 22, 74), (1.2, -33, 10, 77), (1.8, -33, 8, 80), (3, -34, 22, 74)), elbowR=still(3, -44, -14, 96)))
# Sewing: the left hand keeps it still, the right goes down and draws the thread up and out. A loop.
M['vet_stitch'] = dict(length=3.2, loop=True, tracks=dict(hips=still(3.2, 0, -4, 92), lean=still(3.2, 13), bend=still(3.2, 18), head=still(3.2, 26, 0), handL=still(3.2, 9, 42, 121), elbowL=still(3.2, 38, 12, 106),
    handR=key((0, -4, 42, 124), (0.5, -2, 44, 122), (1.7, -22, 32, 146), (2.1, -22, 32, 146), (3.2, -4, 42, 124)), elbowR=key((0, -40, 12, 108), (1.7, -48, 4, 122), (3.2, -40, 12, 108))))
# On the edge of something high, one forearm held out, the face turned away from it. A loop.
M['vet_sits'] = seated(3.0, BENCH, 56, lean=still(3, 2), bend=key((0, 12), (1.5, 15), (3, 12)), head=key((0, 8, 34), (1.6, 4, 38), (3, 8, 34)), handL=still(3, 12, 45, 82), elbowL=still(3, 28, 14, 78), handR=still(3, -18, 44, 84), elbowR=still(3, -36, 12, 82))
M['vet_sits']['loop'] = True
# A bar behind the hasp: both hands on it, leaning, a jerk, and it gives. Holds.
M['cellar_pry'] = dict(length=3.4, tracks=dict(hips=key((0, 0, -8, 86), (1.6, 0, -8, 86), (2.0, 0, -16, 80), (2.2, 0, -14, 82), (3.4, 0, -4, 92)), lean=key((0, 28), (1.7, 32), (2.0, 20), (3.4, 6)), bend=key((0, 18), (2.0, 14), (3.4, 6)), head=key((0, 14, 0), (2.0, 18, 0), (3.4, 26, 0)),
    handR=key((0, -8, 44, 76), (1.7, -8, 44, 74), (2.0, -10, 24, 82), (3.4, -20, 12, 88)), elbowR=key((0, -40, 12, 88), (2.0, -44, -12, 92), (3.4, -42, -20, 106)),
    handL=key((0, 6, 42, 86), (1.7, 6, 42, 84), (2.0, 2, 24, 92), (3.4, 22, 8, 90)), elbowL=key((0, 40, 12, 94), (2.0, 42, -10, 98), (3.4, 42, -30, 108))))
# At a table, gone in the middle of a line: the head on one arm, the other hand still where it wrote. Does not move.
M['cellar_list'] = seated(2.0, BENCH, 56, lean=still(2, 42), bend=still(2, 30), tilt=still(2, 6), head=still(2, 22, -40), handL=still(2, -4, 54, 80), elbowL=still(2, 36, 44, 80), handR=still(2, -24, 60, 80), elbowR=still(2, -42, 34, 80))
# Eating with a spoon, and nothing else. A loop.
M['table_eat'] = seated(4.4, BENCH, 56, lean=key((0, 9), (1.5, 11), (4.4, 9)), bend=key((0, 18), (1.5, 20), (4.4, 18)), head=key((0, 24, 0), (1.4, 12, 0), (2.0, 12, 0), (2.8, 26, 0), (4.4, 24, 0)),
    handL=still(4.4, 16, 38, 81), elbowL=still(4.4, 36, 14, 80), handR=key((0, -7, 40, 84), (0.5, -6, 41, 83), (1.4, -5, 34, 112), (1.9, -5, 33, 113), (2.8, -7, 40, 85), (4.4, -7, 40, 84)), elbowR=key((0, -36, 14, 82), (1.4, -40, 14, 94), (1.9, -40, 14, 94), (2.8, -36, 14, 82), (4.4, -36, 14, 82)))
M['table_eat']['loop'] = True
# The spoon goes down beside the plate. The hand stays on it, and the eyes on the plate. Holds.
M['table_stop'] = seated(3.4, BENCH, 56, lean=key((0, 10), (1.6, 4), (3.4, 2)), bend=key((0, 20), (1.8, 10), (3.4, 9)), head=key((0, 14, 0), (1.4, 26, 0), (2.4, 22, 0), (3.4, 10, 0)),
    handL=still(3.4, 16, 38, 81), elbowL=still(3.4, 36, 14, 80), handR=key((0, -6, 38, 96), (1.2, -14, 41, 80), (3.4, -14, 41, 80)), elbowR=still(3.4, -38, 14, 82))



# On one knee: both hands low behind something on the floor, and push it away as far as the arms go. Holds.
M['cells_push'] = dict(length=3.4, tracks={**{x: still(3.4, *v[-1][1:]) for x, v in M['kneel_by']['tracks'].items()}, 'lean': key((0, 30), (1.5, 30), (2.6, 50), (3.4, 34)), 'bend': key((0, 24), (1.5, 24), (2.6, 34), (3.4, 26)), 'head': key((0, 30, 0), (2.6, 12, 0), (3.4, 6, 0)),
    'handR': key((0, -13, 28, 12), (1.5, -13, 28, 11), (2.6, -13, 78, 11), (3.4, -14, 52, 22)), 'elbowR': still(3.4, -40, 20, 40), 'handL': key((0, 13, 28, 12), (1.5, 13, 28, 11), (2.6, 13, 78, 11), (3.4, 14, 52, 22)), 'elbowL': still(3.4, 40, 20, 40)})
# Turns the cover of a file over to the left, from 1.2 to 1.9 s, and leaves the hand on it. Holds.
M['cells_page'] = dict(length=2.8, tracks=dict(lean=key((0, 12), (1.0, 24), (2.8, 24)), bend=key((0, 10), (1.0, 18), (2.8, 18)), head=key((0, 24, 0), (1.2, 28, -6), (1.9, 28, 6), (2.8, 26, 0)),
    handR=key((0, -20, 28, 98), (0.9, -22, 50, 82), (1.2, -22, 50, 82), (1.55, 0, 50, 105), (1.9, 20, 50, 84), (2.8, 20, 50, 83)), elbowR=key((0, -42, -4, 98), (1.2, -42, 18, 96), (1.9, -32, 20, 102), (2.8, -32, 20, 102)),
    handL=still(2.8, 30, 36, 84), elbowL=still(2.8, 46, 4, 98)))
# In a car, something as big as a pot on the knees, both hands round it. A loop.
M['table_hold'] = seated(4.0, BENCH, 56, lean=still(4, 2), bend=key((0, 10), (2, 12), (4, 10)), head=key((0, 14, 0), (1.6, 16, 6), (4, 14, 0)), handL=still(4, 18, 35, 80), elbowL=still(4, 34, 10, 84), handR=still(4, -18, 35, 80), elbowR=still(4, -34, 10, 84))
M['table_hold']['loop'] = True
# ---------------- moves of the stops in WRStopsC.inl
# The hunter on his floor, leaning back on his right hand. The left knee is up; the right leg lies the way no leg lies. A loop.
def down(length, straight=False, **t):
    k = dict(hips=still(length, 0, -4, 17), lean=still(length, -20), bend=key((0, 22), (length / 2, 24), (length, 22)), head=key((0, 4, 0), (length / 2, 7, 3), (length, 4, 0)),
        footL=still(length, 13, 46, 9), kneeL=still(length, 16, 42, 70), footR=still(length, -14, 78, 10) if straight else still(length, -30, 64, 9), kneeR=still(length, -14, 40, 60) if straight else still(length, -74, 26, 4),
        handL=still(length, 14, 34, 50), elbowL=still(length, 40, 4, 40), handR=still(length, -34, -14, 8), elbowR=still(length, -48, -40, 34))
    k.update(t); return dict(length=length, tracks=k)
M['hunter_down'] = down(5.0); M['hunter_down']['loop'] = True
# The same with the leg set. A loop.
M['hunter_rest'] = down(5.0, True, handR=still(5, -10, 24, 46), elbowR=still(5, -42, 0, 38), head=key((0, -4, 0), (2.5, -7, 4), (5, -4, 0))); M['hunter_rest']['loop'] = True
# Over to the right for something on the floor, as far as he goes, and it is not far enough.
M['hunter_reach'] = down(4.2, lean=key((0, -20), (1.3, 2), (2.4, 4), (3.4, -18), (4.2, -20)), tilt=key((0, 0), (1.3, -26), (2.4, -31), (3.4, -4), (4.2, 0)), bend=key((0, 22), (1.3, 28), (3.4, 20), (4.2, 22)),
    head=key((0, 4, 0), (0.6, 10, 40), (2.5, 6, 46), (3.4, -10, 12), (4.2, 4, 0)), handR=key((0, -34, -14, 8), (0.6, -44, 14, 24), (1.4, -72, 30, 14), (1.9, -74, 31, 9), (2.4, -78, 32, 8), (3.0, -60, 18, 12), (3.6, -36, -8, 12), (4.2, -34, -14, 8)), elbowR=key((0, -48, -40, 34), (1.3, -60, 10, 44), (2.6, -60, 10, 44), (3.8, -48, -40, 34)))
# His leg is pulled straight at 2.0 s. The head goes back, everything holds on to the floor, and then it is over. Holds.
M['hunter_set'] = down(5.0, lean=key((0, -20), (1.9, -18), (2.12, -30), (2.7, -28), (3.6, -20), (5, -18)), bend=key((0, 22), (1.9, 20), (2.12, 2), (2.7, 4), (3.6, 20), (5, 24)), head=key((0, 0, 0), (1.9, 2, 0), (2.12, -34, 6), (2.7, -30, 4), (3.6, 6, 0), (5, 14, 0)),
    footR=key((0, -30, 64, 9), (1.9, -30, 64, 9), (1.96, -29, 65, 13), (2.2, -14, 78, 10), (5, -14, 78, 10)), kneeR=key((0, -74, 26, 4), (1.95, -74, 26, 4), (2.2, -14, 40, 60), (5, -14, 40, 60)),
    handL=key((0, 14, 34, 50), (1.9, 14, 34, 50), (2.12, 20, 24, 40), (2.7, 20, 24, 40), (3.6, 34, -10, 9), (5, 34, -10, 9)), elbowL=key((0, 40, 4, 40), (2.7, 44, 4, 40), (3.6, 48, -38, 34), (5, 48, -38, 34)))
# Whoever sets it: on one knee at his boot, both hands round it, and back with it at 2.0 s. Holds.
M['hunter_pull'] = dict(length=5.0, tracks={**{k: still(5, *v[-1][1:]) for k, v in M['kneel_by']['tracks'].items()}, 'hips': key((0, 0, -8, 50), (1.9, 0, -3, 50), (2.15, 0, -30, 40), (3.0, 0, -28, 41), (5, 0, -26, 41)), 'lean': key((0, 34), (1.9, 40), (2.15, 18), (3.2, 22), (5, 24)), 'bend': key((0, 28), (1.9, 30), (2.15, 20), (5, 24)),
    'head': key((0, 10, 0), (1.5, 14, 0), (2.15, 24, 0), (3.6, 4, 0), (5, 2, 0)), 'handL': key((0, 7, 44, 19), (1.9, 7, 45, 19), (2.15, 23, 31, 22), (5, 23, 31, 22)), 'elbowL': still(5, 40, 0, 44), 'handR': key((0, -7, 42, 21), (1.9, -7, 43, 21), (2.15, 9, 29, 24), (5, 9, 29, 24)), 'elbowR': still(5, -36, 0, 44)})
# The left hand out to the stove, the face too. A loop.
M['hunter_warm'] = down(5.0, handL=key((0, 44, 26, 52), (2.5, 46, 28, 55), (5, 44, 26, 52)), elbowL=still(5, 40, -6, 36), head=key((0, 4, -40), (2.5, 7, -44), (5, 4, -40)), twist=still(5, -12)); M['hunter_warm']['loop'] = True
# On one knee: a log from the heap at the left, round, and down in front. It lies there at 1.5 s. A loop.
M['hunter_stack'] = dict(length=2.6, loop=True, tracks={**{k: still(2.6, *v[-1][1:]) for k, v in M['kneel_by']['tracks'].items()}, 'lean': key((0, 22), (0.75, 12), (1.45, 32), (2.6, 22)), 'bend': key((0, 28), (0.75, 16), (1.45, 30), (2.6, 28)), 'twist': key((0, -30), (0.75, -8), (1.45, 4), (1.7, 4), (2.6, -30)), 'head': key((0, 34, -40), (0.8, 24, 0), (1.45, 40, 4), (2.6, 34, -40)),
    'handL': key((0, 46, 18, 24), (0.75, 20, 32, 58), (1.45, 14, 44, 24), (1.65, 16, 44, 28), (2.6, 46, 18, 24)), 'elbowL': still(2.6, 48, -4, 60), 'handR': key((0, 24, 34, 24), (0.75, -12, 34, 58), (1.45, -16, 42, 24), (1.65, -18, 42, 28), (2.6, 24, 34, 24)), 'elbowR': still(2.6, -40, 14, 60)})
# Down for something long on the floor with one hand, and up with it into both. Holds.
M['rifle_up'] = dict(length=2.6, tracks=dict(hips=key((0, 0, 0, 94), (0.9, 0, -12, 62), (1.2, 0, -12, 62), (2.2, 0, 0, 93), (2.6, 0, 0, 94)), lean=key((0, 4), (0.9, 40), (1.2, 40), (2.2, 6), (2.6, 2)), bend=key((0, 6), (0.9, 26), (1.2, 26), (2.2, 8), (2.6, 4)), head=key((0, 26, 0), (1, 36, 0), (2.2, 16, 0), (2.6, 12, 0)),
    handR=key((0, -22, 8, 88), (0.9, -12, 40, 12), (1.2, -12, 40, 12), (2.0, -19, 18, 84), (2.6, -18, 16, 86)), elbowR=key((0, -42, -20, 106), (0.9, -36, 20, 50), (1.2, -36, 20, 50), (2.2, -42, -26, 104), (2.6, -42, -28, 104)),
    handL=key((0, 22, 10, 86), (0.9, 18, 42, 13), (1.2, 18, 42, 13), (2.0, 14, 28, 90), (2.6, 16, 25, 93)), elbowL=key((0, 42, -10, 100), (0.9, 40, 22, 52), (1.2, 40, 22, 52), (2.2, 38, 2, 98), (2.6, 38, 0, 97)), kneeL=still(2.6, 20, 60, 50), kneeR=still(2.6, -20, 60, 50)))
# The woman at the radios. One hand on a dial, one on the cup at her ear. A loop.
M['ham_listen'] = seated(4.4, BENCH, 56, lean=still(4.4, 6), bend=key((0, 14), (2.2, 16), (4.4, 14)), head=key((0, 10, -6), (2.2, 14, -10), (4.4, 10, -6)), handL=key((0, 10, 48, 92), (1.4, 13, 48, 93), (2.8, 8, 48, 92), (4.4, 10, 48, 92)), elbowL=still(4.4, 38, 18, 84), handR=still(4.4, -11, 16, 124), elbowR=still(4.4, -36, 22, 100)); M['ham_listen']['loop'] = True
# Beside somebody on a second chair, the head over to the left until the two meet, both hands on the edge of the desk. A loop.
M['ham_share'] = seated(4.4, BENCH, 56, tilt=still(4.4, 13), lean=still(4.4, 8), bend=key((0, 14), (2.2, 15.5), (4.4, 14)), head=key((0, -6, -4), (2.2, -3, -4), (4.4, -6, -4)), handR=still(4.4, -15, 38, 82), elbowR=still(4.4, -37, 10, 84), handL=still(4.4, 9, 40, 82), elbowL=still(4.4, 34, 14, 84)); M['ham_share']['loop'] = True
# On her chair, something small held out in the right hand. Holds.
M['ham_give'] = seated(2.0, BENCH, 56, lean=key((0, 2), (0.9, 12), (2, 12)), bend=key((0, 10), (0.9, 12), (2, 12)), head=key((0, 10, 0), (0.9, -14, 0), (2, -14, 0)), handR=key((0, -8, 34, 84), (0.9, -4, 50, 102), (2, -4, 50, 102)), elbowR=key((0, -36, 8, 86), (0.9, -34, 16, 88), (2, -34, 16, 88)), handL=still(2, 13, 38, 78), elbowL=still(2, 34, 10, 84))
# Bolt upright, both hands flat on the desk, the way one listens to nothing. Holds.
M['ham_still'] = seated(2.4, BENCH, 56, lean=key((0, 6), (0.7, -2), (2.4, -2)), bend=key((0, 14), (0.7, 5), (2.4, 5)), head=key((0, 12, -6), (0.7, -2, 0), (2.4, -4, 0)), handL=still(2.4, 15, 42, 80), elbowL=still(2.4, 36, 12, 84), handR=still(2.4, -15, 42, 80), elbowR=still(2.4, -36, 12, 84))
# The rifle in both hands and its muzzle at the floor. A loop.
M['rifle_down'] = dict(length=4.0, loop=True, tracks=dict(gun((0, dict(handR=(-20, 8, 93), elbowR=(-42, -30, 106), handL=(-2, 27, 68), elbowL=(36, 2, 90))), (4, dict(handR=(-20, 8, 93), elbowR=(-42, -30, 106), handL=(-2, 27, 68), elbowL=(36, 2, 90)))),
    twist=still(4, 2), head=key((0, 14, 0), (2, 17, -3), (4, 14, 0)), lean=key((0, 2), (2, 3), (4, 2)), footL=still(4, 13, 14, 9), footR=still(4, -14, -12, 9)))
# At the key board: two fingers at the corner of a tag, over with it, read; then the next one beside it. The tags turn at 0.9 and 3.2. Holds.
M['keys_turn'] = dict(length=5.2, tracks=dict(hips=key((0, 0, 0, 94), (5.2, 0, 0, 94)), lean=still(5.2, 8), bend=still(5.2, 8), twist=key((0, 0), (2.4, 0), (3.1, -8), (5.2, -8)), head=key((0, 12, -6), (1.4, 18, -8), (2.4, 14, -6), (3.6, 18, -22), (5.2, 18, -22)),
    handR=key((0, -14, 30, 112), (0.7, -13.5, 38, 117), (0.9, -13.5, 38, 117), (1.12, -9, 33.5, 117), (1.35, -5, 37, 117), (2.0, -5, 37, 117), (2.5, -20, 29, 114), (3.0, -31.5, 38, 117), (3.2, -31.5, 38, 117), (3.42, -27, 33.5, 117), (3.65, -23, 37, 117), (3.9, -23, 37, 117), (4.5, -26, 20, 102), (5.2, -26, 20, 102)), elbowR=still(5.2, -40, 0, 92), handL=still(5.2, 25, 4, 86), elbowL=still(5.2, 42, -20, 108), footL=still(5.2, 13, 4, 9), footR=still(5.2, -13, -4, 9)))


# ---------------- moves of the stops in WRStopsD.inl
# A boot against something at the height of the hip. It lands at 0.95. Holds.
M['machines_kick'] = dict(length=1.9, tracks=dict(hips=key((0, 0, 0, 94), (0.6, 4, -6, 91), (0.95, 4, 4, 92), (1.4, 2, -2, 92), (1.9, 0, 0, 94)), lean=key((0, 4), (0.6, 8), (0.95, -14), (1.4, 0), (1.9, 6)), bend=key((0, 4), (0.6, 14), (0.95, 4), (1.9, 8)), head=key((0, 8, 0), (0.6, 14, 0), (0.95, 16, 0), (1.9, 16, 0)),
    footR=key((0, -12, -2, 9), (0.12, -12, -2, 14), (0.4, -12, -8, 26), (0.7, -11, 26, 62), (0.95, -10, 62, 74), (1.12, -10, 58, 72), (1.45, -13, 10, 30), (1.68, -14, -2, 15), (1.8, -14, -2, 9), (1.9, -14, -2, 9)), kneeR=key((0, -14, 40, 50), (0.7, -16, 60, 96), (0.95, -12, 60, 110), (1.5, -16, 60, 56), (1.9, -14, 40, 50)), footL=still(1.9, 12, 2, 9), soleR=key((0, 0), (0.7, 10), (0.95, -50), (1.5, 0), (1.9, 0)),
    handL=key((0, 26, 14, 104), (0.7, 38, 20, 112), (0.95, 44, 2, 118), (1.9, 28, 12, 100)), elbowL=still(1.9, 46, -20, 112), handR=key((0, -26, 14, 104), (0.95, -44, -8, 112), (1.9, -28, 12, 100)), elbowR=still(1.9, -48, -24, 112)))
# The right arm straight up and the other hand round it. A loop.
M['machines_aloft'] = dict(length=2.4, loop=True, tracks=dict(hips=still(2.4, 0, 0, 93), lean=still(2.4, -2), bend=key((0, 6), (1.2, 9), (2.4, 6)), tilt=key((0, -3), (1.2, -5), (2.4, -3)), head=key((0, 12, -14), (1.2, 18, -18), (2.4, 12, -14)),
    handR=still(2.4, -29, 13, 194), elbowR=still(2.4, -34, 10, 166), handL=still(2.4, -26, 20, 164), elbowL=still(2.4, 10, 32, 128)))
# Both hands under somebody's arm, high, holding it there. A loop.
M['machines_prop'] = dict(length=2.6, loop=True, tracks=dict(hips=still(2.6, 0, 0, 94), lean=still(2.6, 5), head=key((0, -12, 0), (1.3, -8, 3), (2.6, -12, 0)), handR=key((0, -5, 36, 162), (1.3, -5, 36, 164), (2.6, -5, 36, 162)), elbowR=still(2.6, -34, 20, 130), handL=key((0, 6, 37, 152), (1.3, 6, 37, 154), (2.6, 6, 37, 152)), elbowL=still(2.6, 34, 20, 124)))
# At the rope between one ring and the next: both hands stay on it. A loop.
ROPE = dict(handR=(-2, 29, 148), elbowR=(-32, 12, 122), handL=(2, 30, 136), elbowL=(33, 12, 112))
M['bell_wait'] = dict(length=3.6, loop=True, tracks=dict(held(3.6, ROPE), hips=still(3.6, 0, 0, 92), lean=key((0, 4), (1.8, 6), (3.6, 4)), bend=key((0, 10), (1.8, 15), (3.6, 10)), head=key((0, 16, 0), (1.8, 24, 4), (3.6, 16, 0))))
# Up the rope hand over hand, and down with everything he has. The rope pulls him up again. At the top from 0.7, at the bottom at 1.5, at the top again at 2.5. Holds.
M['bell_haul'] = dict(length=3.2, tracks=dict(hips=key((0, 0, 0, 92), (0.7, 0, 2, 95), (1.5, 0, -10, 72), (2.5, 0, 2, 95), (3.2, 0, 0, 92)), lean=key((0, 4), (0.7, -3), (1.5, 20), (2.5, -3), (3.2, 4)), bend=key((0, 10), (0.7, 0), (1.5, 24), (2.5, 0), (3.2, 10)), head=key((0, 16, 0), (0.7, -14, 0), (1.5, 26, 0), (2.5, -10, 0), (3.2, 16, 0)),
    handR=key((0, -2, 29, 148), (0.7, -2, 26, 188), (1.5, -2, 30, 84), (2.5, -2, 26, 188), (3.2, -2, 29, 148)), elbowR=key((0, -32, 12, 122), (0.7, -26, 14, 158), (1.5, -40, 4, 84), (2.5, -26, 14, 158), (3.2, -32, 12, 122)),
    handL=key((0, 2, 30, 136), (0.7, 2, 27, 176), (1.5, 2, 31, 72), (2.5, 2, 27, 176), (3.2, 2, 30, 136)), elbowL=key((0, 33, 12, 112), (0.7, 27, 14, 150), (1.5, 41, 4, 74), (2.5, 27, 14, 150), (3.2, 33, 12, 112))))
# One hand stays on the rope, the other is held out to somebody. A loop.
M['bell_give'] = dict(length=3.0, loop=True, tracks=dict(hips=still(3, 0, 0, 92), lean=still(3, 4), bend=key((0, 10), (1.5, 13), (3, 10)), head=key((0, 18, 10), (1.5, 22, 12), (3, 18, 10)), handL=still(3, 2, 30, 140), elbowL=still(3, 33, 12, 114), handR=key((0, -20, 42, 104), (1.5, -20, 42, 102), (3, -20, 42, 104)), elbowR=still(3, -38, 6, 104)))
# The hands are up where the rope was, open, and do not come down. A loop.
M['bell_let'] = dict(length=3.6, loop=True, tracks=dict(hips=still(3.6, 0, 0, 92), lean=key((0, 1), (1.8, 3), (3.6, 1)), bend=key((0, 6), (1.8, 9), (3.6, 6)), head=key((0, 6, 0), (1.8, 14, 8), (3.6, 6, 0)), handR=key((0, -25, 27, 142), (1.8, -23, 28, 139), (3.6, -25, 27, 142)), elbowR=still(3.6, -38, 8, 114), handL=key((0, 25, 28, 134), (1.8, 23, 29, 131), (3.6, 25, 28, 134)), elbowL=still(3.6, 38, 8, 110)))
# Something small held up to the light, close to the eyes. Holds.
M['pawn_look'] = dict(length=1.6, tracks=dict(hips=key((0, 0, 0, 94), (1.6, 0, 2, 94)), lean=key((0, 2), (0.8, 6), (1.6, 6)), head=key((0, 10, 0), (0.7, 4, 6), (1.6, 2, 8)), handR=key((0, -24, 3, 89), (0.3, -22, 26, 116), (0.7, -10, 38, 150), (1.6, -10, 38, 150)), elbowR=key((0, -40, -40, 108), (0.3, -42, 0, 108), (0.7, -34, 16, 124), (1.6, -34, 16, 124))))
# Both hands in a wire net, and back with it: at it from 0.8, pulled from 1.4 to 2.6. Holds.
M['pawn_bend'] = dict(length=3.0, tracks=dict(hips=key((0, 0, 0, 94), (0.8, 0, 6, 94), (1.4, 0, 6, 92), (2.6, 0, -14, 88), (3, 0, -14, 88)), lean=key((0, 4), (0.8, 10), (1.4, 8), (2.6, -6), (3, -6)), bend=key((0, 4), (0.8, 8), (3, 8)), head=still(3, 4, 0),
    handR=key((0, -20, 30, 120), (0.7, -14, 57, 163), (1.4, -14, 57, 163), (2.0, -14, 34, 159), (2.6, -14, 17, 148), (3, -14, 17, 148)), elbowR=key((0, -40, 6, 108), (0.8, -36, 30, 136), (1.4, -36, 30, 136), (2.6, -42, -8, 120), (3, -42, -8, 120)),
    handL=key((0, 20, 30, 120), (0.7, 14, 57, 157), (1.4, 14, 57, 157), (2.0, 14, 36, 153), (2.6, 14, 21, 143), (3, 14, 21, 143)), elbowL=key((0, 40, 6, 108), (0.8, 36, 30, 130), (1.4, 36, 30, 130), (2.6, 42, -8, 116), (3, 42, -8, 116))))
# The back against something heavy that wants to close, both feet braced. A loop.
M['vault_back'] = dict(length=2.0, loop=True, tracks=dict(hips=key((0, 0, -4, 76), (1.0, 0, -6, 74), (2, 0, -4, 76)), lean=key((0, -19), (1.0, -22), (2, -19)), bend=still(2, 4), head=key((0, 8, -8), (1.0, -4, 6), (2, 8, -8)), footL=still(2, 15, 54, 9), footR=still(2, -16, 36, 9), handL=still(2, 60, -33, 116), elbowL=still(2, 43, -22, 112), handR=still(2, -60, -33, 108), elbowR=still(2, -43, -22, 108)))
# Both hands and a shoulder against it, one leg far back. A loop.
M['vault_brace'] = dict(length=1.8, loop=True, tracks=dict(hips=key((0, 0, -10, 84), (0.9, 0, -6, 83), (1.8, 0, -10, 84)), lean=key((0, 26), (0.9, 30), (1.8, 26)), bend=still(1.8, 6), head=key((0, 2, 14), (0.9, 10, 10), (1.8, 2, 14)), footL=still(1.8, 12, 16, 9), footR=still(1.8, -13, -48, 12), soleR=still(1.8, 24), handL=still(1.8, 20, 52, 126), elbowL=still(1.8, 40, 30, 108), handR=still(1.8, -20, 52, 120), elbowR=still(1.8, -40, 30, 104)))



# ---------------- moves of the stops in WRStopsE.inl
# Up on the boards: down to a sack at the feet, up with it, out over the edge and let go. It leaves the ground at 0.9 s and the hands at 2.2 s. A loop.
M['loft_drop'] = dict(length=3.4, loop=True, tracks=dict(hips=key((0, 0, 0, 93), (0.8, 0, -14, 70), (1.0, 0, -14, 70), (1.7, 0, -4, 92), (2.2, 0, 2, 92), (3.4, 0, 0, 93)), lean=key((0, 6), (0.8, 34), (1.0, 34), (1.7, 2), (2.2, 14), (3.4, 6)), bend=key((0, 6), (0.8, 26), (1.0, 26), (1.7, 2), (2.2, 12), (3.4, 6)), head=key((0, 22, 0), (0.8, 24, 0), (1.7, 16, 0), (2.4, 34, 0), (3.4, 22, 0)),
    handL=key((0, 18, 26, 92), (0.8, 14, 40, 30), (1.0, 13, 40, 30), (1.7, 14, 32, 104), (2.2, 15, 54, 98), (2.5, 22, 48, 102), (3.4, 18, 26, 92)), elbowL=key((0, 40, 0, 104), (0.8, 40, 14, 56), (1.7, 40, 0, 106), (2.2, 40, 20, 104), (3.4, 40, 0, 104)),
    handR=key((0, -18, 26, 92), (0.8, -14, 40, 30), (1.0, -13, 40, 30), (1.7, -14, 32, 104), (2.2, -15, 54, 98), (2.5, -22, 48, 102), (3.4, -18, 26, 92)), elbowR=key((0, -40, 0, 104), (0.8, -40, 14, 56), (1.7, -40, 0, 106), (2.2, -40, 20, 104), (3.4, -40, 0, 104))))
# The floor goes: both arms fly up, the knees come up. Holds.
M['loft_fall'] = dict(length=0.6, tracks=dict(lean=key((0, 4), (0.3, -10), (0.6, -12)), head=key((0, 20, 0), (0.25, -6, 0), (0.6, -14, 0)), handL=key((0, 24, 10, 92), (0.3, 42, 16, 158), (0.6, 36, 12, 178)), elbowL=key((0, 42, -20, 108), (0.3, 54, 4, 130), (0.6, 50, 4, 150)), handR=key((0, -24, 10, 92), (0.25, -44, 18, 146), (0.6, -32, 20, 176)), elbowR=key((0, -42, -20, 108), (0.3, -54, 6, 122), (0.6, -50, 8, 148)),
    footL=key((0, 13, 4, 9), (0.08, 13, 4, 20), (0.4, 15, 20, 30), (0.6, 15, 22, 30)), footR=key((0, -13, -4, 9), (0.08, -13, -4, 20), (0.4, -15, -20, 26), (0.6, -15, -22, 18))))
# The head back, looking at what hangs up there. A loop.
M['loft_look'] = dict(length=4.4, loop=True, tracks=dict(lean=key((0, -3), (2.2, -4), (4.4, -3)), bend=still(4.4, 0), head=key((0, -30, -4), (1.6, -34, 8), (3.0, -32, 8), (4.4, -30, -4))))
# A pole in both hands, up into what hangs there, and again. A loop.
M['loft_pole'] = dict(length=1.7, loop=True, tracks=dict(hips=key((0, 0, 0, 92), (0.5, 0, 4, 95), (0.8, 0, 3, 94), (1.7, 0, 0, 92)), lean=still(1.7, -4), bend=still(1.7, -2), head=still(1.7, -30, 0),
    handR=key((0, -12, 18, 108), (0.5, -11, 24, 126), (0.8, -11, 23, 122), (1.7, -12, 18, 108)), elbowR=still(1.7, -42, -8, 104), handL=key((0, 4, 32, 142), (0.5, 4, 38, 160), (0.8, 4, 37, 156), (1.7, 4, 32, 142)), elbowL=still(1.7, 34, 14, 124)))
# On the seat of a tractor, both hands on the wheel, the eyes on the ground ahead of the blade. A loop.
WHEEL = dict(handL=(16, 42, 92), elbowL=(38, 12, 88), handR=(-16, 42, 92), elbowR=(-38, 12, 88))
M['ring_drive'] = seated(4.0, BENCH, 56, lean=still(4, 6), bend=key((0, 14), (2, 16), (4, 14)), head=key((0, 14, 6), (1.6, 16, 14), (4, 14, 6)), **held(4, WHEEL)); M['ring_drive']['loop'] = True
# The same, and right round over the right shoulder, at somebody she is leaving behind. Holds.
M['ring_back'] = seated(2.0, BENCH, 56, lean=still(2, 2), bend=still(2, 10), twist=key((0, 0), (1.2, 42), (2, 42)), head=key((0, 14, 6), (1.1, 0, 112), (2, 0, 112)), handL=still(2, 15, 42, 92), elbowL=still(2, 34, 16, 88), handR=key((0, -16, 42, 92), (1.0, -34, 2, 80), (2, -34, 2, 80)), elbowR=key((0, -38, 12, 88), (1.0, -50, -14, 96), (2, -50, -14, 96)))
# On the belly over the ice, a hand and the other knee at a time, the face up. A loop.
M['sled_crawl'] = dict(length=2.4, loop=True, tracks=dict({k: still(2.4, *v[-1][1:]) for k, v in M['fall_face']['tracks'].items()}, twist=key((0, -5), (1.2, 5), (2.4, -5)), head=still(2.4, -26, 0),
    handL=key((0, 26, 92, 6), (1.2, 26, 62, 6), (1.8, 28, 80, 13), (2.4, 26, 92, 6)), elbowL=key((0, 44, 62, 9), (1.2, 46, 40, 14), (2.4, 44, 62, 9)), handR=key((0, -26, 62, 6), (0.6, -28, 80, 13), (1.2, -26, 92, 6), (2.4, -26, 62, 6)), elbowR=key((0, -46, 40, 14), (1.2, -44, 62, 9), (2.4, -46, 40, 14)),
    footL=key((0, 18, -50, 13), (1.2, 22, -36, 13), (2.4, 18, -50, 13)), footR=key((0, -22, -36, 13), (1.2, -18, -50, 13), (2.4, -22, -36, 13))))
# Hauling on a line, hand over hand, the weight back. A loop.
M['sled_haul'] = dict(length=1.8, loop=True, tracks=dict(hips=key((0, 0, -8, 86), (0.9, 0, -13, 84), (1.8, 0, -8, 86)), lean=key((0, -4), (0.9, -12), (1.8, -4)), bend=still(1.8, 8), head=still(1.8, 6, 0), twist=key((0, -8), (0.9, 8), (1.8, -8)),
    handL=key((0, 6, 54, 104), (0.9, 6, 22, 98), (1.3, 10, 40, 112), (1.8, 6, 54, 104)), elbowL=key((0, 34, 24, 104), (0.9, 38, -6, 98), (1.8, 34, 24, 104)), handR=key((0, -6, 22, 98), (0.4, -10, 40, 112), (0.9, -6, 54, 104), (1.8, -6, 22, 98)), elbowR=key((0, -38, -6, 98), (0.9, -34, 24, 104), (1.8, -38, -6, 98)),
    footL=still(1.8, 14, 22, 9), footR=still(1.8, -14, -14, 9)))
# In the water to the chest: both arms out over the edge, pulling, slipping back. A loop. The ice is at 118.
M['sled_cling'] = dict(length=1.6, loop=True, tracks=dict(hips=key((0, 0, 0, 94), (0.6, 0, 3, 99), (1.6, 0, 0, 94)), lean=key((0, 14), (0.6, 20), (1.6, 14)), bend=still(1.6, 10), head=key((0, -16, -6), (0.8, -20, 8), (1.6, -16, -6)),
    handL=key((0, 22, 50, 122), (0.5, 24, 58, 122), (1.0, 22, 44, 121), (1.6, 22, 50, 122)), elbowL=still(1.6, 42, 24, 122), handR=key((0, -22, 48, 122), (0.4, -22, 40, 121), (1.1, -24, 58, 122), (1.6, -22, 48, 122)), elbowR=still(1.6, -42, 24, 122)))
# Half out of the water on the belly: the legs still hang in the hole, both arms straight out ahead to whoever pulls. A loop.
M['sled_out'] = dict(length=2.4, loop=True, tracks=dict({k: still(2.4, *v[-1][1:]) for k, v in M['fall_face']['tracks'].items()}, twist=key((0, -4), (1.2, 4), (2.4, -4)), head=key((0, -22, -6), (1.2, -28, 6), (2.4, -22, -6)),
    handL=still(2.4, 11, 120, 12), elbowL=still(2.4, 24, 98, 10), handR=still(2.4, -11, 120, 12), elbowR=still(2.4, -24, 98, 10),
    kneeL=still(2.4, 14, -8, -2), kneeR=still(2.4, -14, -8, -2), footL=key((0, 12, -16, -36), (1.2, 12, -8, -36), (2.4, 12, -16, -36)), footR=key((0, -12, -8, -36), (1.2, -12, -16, -36), (2.4, -12, -8, -36))))
# On the belly at the other end of it: both hands round their wrists, and pulling. A loop.
M['sled_grip'] = dict(length=2.4, loop=True, tracks=dict({k: still(2.4, *v[-1][1:]) for k, v in M['fall_face']['tracks'].items()}, twist=key((0, 4), (1.2, -4), (2.4, 4)), head=still(2.4, -26, 0),
    handL=still(2.4, 11, 122, 15), elbowL=still(2.4, 26, 98, 12), handR=still(2.4, -11, 122, 15), elbowR=still(2.4, -26, 98, 12)))
# A hook on a line, swung back past the side and thrown out over the ice. It leaves the hand at 1.3 s. Holds.
M['sled_throw'] = dict(length=2.4, tracks=dict(hips=key((0, 0, 0, 93), (0.8, -3, -10, 90), (1.3, 2, 8, 92), (2.4, 0, 6, 93)), lean=key((0, 4), (0.8, -8), (1.3, 14), (2.4, 8)), twist=key((0, 0), (0.8, 34), (1.3, -18), (2.4, -8)), head=key((0, 0, 0), (0.8, 0, -18), (1.3, 0, 8), (2.4, 2, 4)),
    handR=key((0, -26, 12, 92), (0.4, -30, -14, 88), (0.8, -36, -30, 120), (1.1, -28, 8, 172), (1.3, -18, 46, 160), (1.7, -8, 50, 112), (2.4, -10, 44, 104)), elbowR=key((0, -44, -12, 108), (0.7, -58, -18, 122), (1.3, -44, 16, 146), (2.4, -40, 16, 106)), handL=key((0, 18, 26, 96), (0.8, 30, 40, 120), (2.4, 10, 36, 100)), elbowL=still(2.4, 42, 6, 108),
    footL=still(2.4, 14, 22, 9), footR=still(2.4, -14, -16, 9)))
# Logs off a stack at the height of the chest with both hands, one after the other, round and down to the left. Off the stack at 0.9 s. A loop.
M['wood_take'] = dict(length=2.8, loop=True, tracks=dict(hips=key((0, 0, 0, 93), (0.8, 0, 3, 93), (1.8, 4, -2, 86), (2.8, 0, 0, 93)), lean=key((0, 6), (0.8, 10), (1.8, 22), (2.8, 6)), bend=key((0, 4), (1.8, 16), (2.8, 4)), twist=key((0, 0), (0.9, 0), (1.8, -46), (2.1, -46), (2.8, 0)), head=key((0, 4, 0), (0.9, 4, 0), (1.8, 26, -20), (2.8, 4, 0)),
    handL=key((0, 13, 34, 124), (0.7, 12, 52, 134), (0.95, 12, 48, 136), (1.8, 60, 22, 74), (2.1, 60, 22, 72), (2.8, 13, 34, 124)), elbowL=key((0, 40, 6, 112), (0.8, 38, 22, 118), (1.8, 58, -8, 92), (2.8, 40, 6, 112)), handR=key((0, -13, 34, 124), (0.7, -12, 52, 134), (0.95, -12, 48, 136), (1.8, 34, 40, 74), (2.1, 34, 40, 72), (2.8, -13, 34, 124)), elbowR=key((0, -40, 6, 112), (0.8, -38, 22, 118), (1.8, 4, 40, 92), (2.8, -40, 6, 112))))
# An axe worked out of a block, and up in front of the chest to be looked at. Free at 1.7 s. Holds.
M['wood_axe'] = dict(length=3.4, tracks=dict(hips=key((0, 0, -6, 84), (0.8, 0, -10, 82), (1.2, 0, -5, 83), (1.7, 0, -12, 88), (2.6, 0, 0, 94), (3.4, 0, 0, 94)), lean=key((0, 28), (0.8, 24), (1.2, 29), (1.7, 14), (2.6, 3), (3.4, 3)), bend=key((0, 20), (1.7, 12), (2.6, 8), (3.4, 8)), head=key((0, 20, 0), (1.7, 24, 0), (2.6, 22, -4), (3.4, 24, -4)),
    handR=key((0, -5, 50, 76), (0.8, -5, 47, 80), (1.2, -5, 50, 76), (1.7, -6, 40, 98), (2.6, -12, 34, 116), (3.4, -12, 34, 116)), elbowR=key((0, -36, 22, 84), (1.7, -40, 6, 100), (2.6, -40, 2, 106), (3.4, -40, 2, 106)), handL=key((0, 4, 56, 84), (0.8, 4, 53, 88), (1.2, 4, 56, 84), (1.7, 6, 48, 106), (2.6, 16, 40, 122), (3.4, 16, 40, 122)), elbowL=key((0, 36, 26, 88), (1.7, 40, 14, 104), (2.6, 42, 8, 108), (3.4, 42, 8, 108))))
# An ear against a wall on their right side, one hand flat on it, and not breathing. Holds.
M['wood_ear'] = dict(length=2.6, tracks=dict(hips=key((0, 0, 0, 94), (1.2, -4, 0, 92), (2.6, -4, 0, 92)), lean=still(2.6, 5), tilt=key((0, 0), (1.2, -19), (2.6, -19)), bend=still(2.6, 6), head=key((0, 2, 0), (1.0, 6, -8), (2.6, 8, -8)),
    handR=key((0, -24, 4, 90), (0.6, -34, 24, 122), (1.1, -40, 30, 136), (2.6, -40, 30, 136)), elbowR=key((0, -40, -30, 108), (1.1, -40, 4, 112), (2.6, -40, 4, 112)), handL=key((0, 24, 4, 90), (1.4, 14, 30, 118), (2.6, 14, 30, 118)), elbowL=key((0, 40, -30, 108), (1.4, 40, 0, 108), (2.6, 40, 0, 108))))

# Three knocks over the head with a fist, and listening.
M['knock_up'] = dict(length=4.0, tracks=dict(head=key((0, -10, 0), (0.7, -32, 0), (2.2, -32, 0), (2.9, -28, 12), (4, -28, 12)), lean=key((0, 2), (0.8, -3), (4, -3)),
    handR=key((0, -26, 6, 90), (0.5, -28, 26, 134), (0.95, -14, 18, 184), (1.1, -14, 18, 196), (1.26, -14, 18, 184), (1.42, -14, 18, 196), (1.58, -14, 18, 184), (1.74, -14, 18, 196), (2.0, -16, 18, 180), (3.0, -24, 20, 150), (4, -24, 20, 150)), elbowR=key((0, -40, -40, 108), (0.5, -48, -10, 128), (0.95, -44, 8, 158), (4, -46, 4, 132))))
# On the phone, standing: the receiver at the right ear, looking at the trees. Then it goes down.
M['stand_phone'] = dict(length=3.0, tracks=dict(head=key((0, 6, -6), (1.4, 2, 10), (3, 6, -6)), lean=still(3, 3), bend=still(3, 5), handR=still(3, -13, 10, 160), elbowR=still(3, -36, 12, 128), handL=still(3, 10, 16, 112), elbowL=still(3, 34, -4, 108))); M['stand_phone']['loop'] = True
M['phone_down'] = dict(length=2.4, tracks=dict(head=key((0, 6, 0), (0.8, 24, 0), (2.4, 24, 0)), lean=key((0, 3), (1.2, 18), (2.4, 18)), bend=key((0, 5), (1.2, 16), (2.4, 16)), handR=key((0, -13, 10, 160), (0.5, -18, 28, 134), (1.2, -10, 46, 84), (2.4, -10, 46, 84)), elbowR=key((0, -36, 12, 128), (0.5, -40, 10, 112), (1.2, -34, 16, 96), (2.4, -34, 16, 96))))
# Round the fire, a song that is too quiet. A loop.
M['ground_sing'] = ground(2.8, head=key((0, 6, -8), (0.7, 2, 0), (1.4, 6, 8), (2.1, 2, 0), (2.8, 6, -8)), tilt=key((0, -3), (1.4, 3), (2.8, -3)), bend=still(2.8, 20)); M['ground_sing']['loop'] = True
# In a seat, digging up through the snow over the window, hand over hand. A loop.
M['seat_dig'] = seated(1.6, BENCH, 56, lean=key((0, 4), (0.8, 8), (1.6, 4)), bend=still(1.6, 4), twist=key((0, -8), (0.8, 8), (1.6, -8)), head=still(1.6, -22, 0),
    handR=key((0, -12, 26, 142), (0.4, -14, 30, 124), (0.8, -14, 34, 108), (1.2, -13, 28, 128), (1.6, -12, 26, 142)), elbowR=still(1.6, -38, 14, 106), handL=key((0, 14, 34, 108), (0.4, 13, 28, 128), (0.8, 12, 26, 142), (1.2, 14, 30, 124), (1.6, 14, 34, 108)), elbowL=still(1.6, 38, 14, 106)); M['seat_dig']['loop'] = True
# In a seat, an ear to the end of a pole that comes down through the roof.
M['seat_breathe'] = seated(4.0, BENCH, 56, lean=still(4, 8), bend=key((0, 8), (2, 10), (4, 8)), tilt=still(4, 4), head=key((0, -8, 14), (2, -10, 14), (4, -8, 14)), handR=still(4, -6, 22, 122), elbowR=still(4, -36, 12, 98), handL=still(4, 15, 40, 80), elbowL=still(4, 33, 12, 88)); M['seat_breathe']['loop'] = True
# Something small and warm along both arms, held close, the head bent over it. Rocks a little. A loop.
M['cradle'] = dict(length=3.6, loop=True, tracks=dict(head=key((0, 30, 10), (1.8, 34, 6), (3.6, 30, 10)), lean=still(3.6, -3), bend=still(3.6, 8), tilt=key((0, -2), (1.8, 2), (3.6, -2)), handL=still(3.6, 13, 28, 112), handR=still(3.6, -13, 27, 109), elbowL=still(3.6, 30, 4, 104), elbowR=still(3.6, -30, 4, 102)))
# One hand on the other shoulder, where something hit it. A loop.
M['hold_shoulder'] = dict(length=2.4, loop=True, tracks=dict(head=key((0, 14, 24), (1.2, 18, 26), (2.4, 14, 24)), lean=still(2.4, 3), tilt=key((0, 5), (1.2, 7), (2.4, 5)), bend=still(2.4, 9), handR=still(2.4, 14, 17, 141), elbowR=still(2.4, -14, 30, 119), handL=still(2.4, 22, 12, 88), elbowL=still(2.4, 27, -6, 112)))
# In a seat, and not waking up: the head has gone over to the side, one hand lies open. Holds.
M['seat_gone'] = seated(2.0, BENCH, 56, lean=still(2, 2), bend=still(2, 24), tilt=still(2, 13), twist=still(2, 6), head=still(2, 46, 14), handR=still(2, -29, 12, 50), elbowR=still(2, -33, -8, 76), handL=still(2, 30, 16, 49), elbowL=still(2, 35, -4, 74))
# In a seat, both boots against the glass, twice.
M['seat_kick'] = seated(2.0, BENCH, 50, lean=still(2, -24), bend=still(2, 10), head=still(2, 14, 0), handL=still(2, 32, -8, 60), elbowL=still(2, 48, -26, 84), handR=still(2, -32, -8, 60), elbowR=still(2, -48, -26, 84))
M['seat_kick']['tracks'].update(footL=key((0, 11, 34, 76), (0.4, 11, 28, 88), (0.66, 11, 66, 97), (1.0, 11, 36, 86), (1.32, 11, 30, 88), (1.6, 11, 66, 98), (2, 11, 60, 93)), footR=key((0, -11, 34, 76), (0.4, -11, 28, 88), (0.66, -11, 66, 97), (1.0, -11, 36, 86), (1.32, -11, 30, 88), (1.6, -11, 66, 98), (2, -11, 60, 93)), kneeL=still(2, 16, 36, 132), kneeR=still(2, -16, 36, 132))
# In a seat, a hand feeling along the column for something that is not there. A loop.
M['seat_feel'] = seated(3.2, BENCH, 56, lean=key((0, 10), (1.6, 18), (3.2, 10)), bend=key((0, 14), (1.6, 22), (3.2, 14)), head=key((0, 24, 6), (1.6, 34, 10), (3.2, 24, 6)), handR=key((0, -8, 46, 84), (0.6, -14, 47, 82), (1.2, -10, 46, 76), (1.9, -16, 46, 66), (2.5, -8, 47, 72), (3.2, -8, 46, 84)), elbowR=still(3.2, -36, 14, 84), handL=still(3.2, 15, 46, 82), elbowL=still(3.2, 33, 12, 88)); M['seat_feel']['loop'] = True

# ---------------------------------------------------------------- the last bridge (WRBridge.inl). A bar between two crank arms, 48 in front, its axle 102 high, 21 from axle to bar

def crank(deg, side): a = math.radians(deg); return (side * 13, 47 + 21 * math.cos(a), 102 - 21 * math.sin(a))
CRANK0 = 40 # where the bar stands while somebody only holds it: in front and low, the weight over it
def turning(length):
    n = 8; t = [length * i / n for i in range(n + 1)]; a = [CRANK0 + 360 * i / n for i in range(n + 1)]; low = [0.5 + 0.5 * math.sin(math.radians(d)) for d in a]
    r = lambda v: round(v, 2)
    return dict(length=length, loop=True, tracks=dict(
        handL=[[r(x), *map(r, crank(d, 1))] for x, d in zip(t, a)], handR=[[r(x), *map(r, crank(d, -1))] for x, d in zip(t, a)], elbowL=still(length, 44, 4, 100), elbowR=still(length, -44, 4, 100),
        hips=[[r(x), 0, r(-9 + 3 * l), r(92 - 5 * l)] for x, l in zip(t, low)], lean=[[r(x), r(14 + 12 * l)] for x, l in zip(t, low)], bend=[[r(x), r(12 + 8 * l)] for x, l in zip(t, low)], head=still(length, 6, 0),
        footL=still(length, 15, 12, 9), footR=still(length, -15, -20, 9)))
M['winch_turn'] = turning(1.6)
HL, HR = crank(CRANK0, 1), crank(CRANK0, -1)
HOLDING = dict(elbowL=(38, 14, 104), elbowR=(-38, 14, 104), footL=(15, 14, 9), footR=(-15, -26, 9))
def holding(length, **t): return dict(length=length, tracks={**{k: still(length, *v) for k, v in HOLDING.items()}, 'handL': still(length, *HL), 'handR': still(length, *HR), **t})
# The weight on it. The arms shake a little; the head goes up to see how far they are. A loop.
M['winch_hold'] = holding(2.4, hips=key((0, 0, -8, 89), (0.6, 0.5, -8, 88.3), (1.2, 0, -7, 89), (1.8, -0.5, -8, 88.3), (2.4, 0, -8, 89)), lean=key((0, 24), (1.2, 26), (2.4, 24)), bend=still(2.4, 16), head=key((0, -8, 0), (1.2, -10, 0), (2.4, -8, 0))); M['winch_hold']['loop'] = True
# The same without any effort, upright, the face quite calm. Holds.
M['winch_calm'] = holding(2.0, hips=still(2, 0, 2, 92), lean=still(2, 12), bend=still(2, 6), head=still(2, -2, 0))
# Lets go: the hands open, come up off the bar, and down. A step back. Holds.
M['winch_let_go'] = dict(length=1.6, tracks=dict(hips=key((0, 0, 2, 92), (0.5, 0, -2, 94), (1.6, 0, -2, 94.5)), lean=key((0, 12), (0.6, 2), (1.6, 1)), bend=key((0, 6), (1.6, 3)), head=still(1.6, 0, 0),
    handL=key((0, *HL), (0.25, 20, 50, 104), (0.9, 25, 14, 92), (1.6, 23, 4, 89)), handR=key((0, *HR), (0.25, -20, 50, 104), (0.9, -25, 14, 92), (1.6, -23, 4, 89)), elbowL=key((0, 38, 14, 104), (0.9, 42, -26, 108), (1.6, 40, -40, 108)), elbowR=key((0, -38, 14, 104), (0.9, -42, -26, 108), (1.6, -40, -40, 108)),
    footL=still(1.6, 15, 14, 9), footR=still(1.6, -15, -12, 9)))
# The bar takes the arms with it: torn forward and up, thrown back off it. Holds.
M['winch_torn'] = dict(length=1.7, tracks=dict(hips=key((0, 0, -8, 89), (0.2, 0, 2, 94), (0.45, 0, -14, 90), (0.8, 0, -26, 84), (1.7, 0, -26, 85)), lean=key((0, 24), (0.2, 6), (0.45, -16), (0.9, 8), (1.7, 14)), bend=key((0, 16), (0.45, -4), (0.9, 22), (1.7, 24)), head=key((0, -8, 0), (0.4, -14, 0), (0.9, 20, 0), (1.7, 4, 0)),
    handL=key((0, *HL), (0.18, 14, 50, 126), (0.45, 22, 24, 148), (0.9, 6, 18, 112), (1.7, 5, 18, 110)), handR=key((0, *HR), (0.18, -14, 50, 126), (0.45, -26, 22, 146), (0.9, -5, 20, 110), (1.7, -4, 20, 108)), elbowL=key((0, 38, 14, 104), (0.45, 46, 6, 122), (1.7, 36, -10, 100)), elbowR=key((0, -38, 14, 104), (0.45, -46, 6, 122), (1.7, -36, -10, 100)),
    footL=key((0, 15, 14, 9), (0.4, 15, 14, 9), (0.7, 15, -6, 11), (1.7, 15, -8, 9)), footR=key((0, -15, -26, 9), (0.45, -15, -26, 9), (0.8, -16, -46, 9), (1.7, -16, -46, 9))))
# In the air, one leg ahead, the arms out for whatever there is. Holds.
M['leap'] = dict(length=0.9, tracks=dict(hips=key((0, 0, 0, 92), (0.3, 0, 4, 96), (0.9, 0, 2, 92)), lean=key((0, 14), (0.3, 20), (0.9, 6)), bend=still(0.9, 12), head=key((0, 4, 0), (0.9, 16, 0)),
    handL=key((0, 22, 6, 110), (0.3, 24, 42, 142), (0.9, 28, 44, 128)), handR=key((0, -22, 6, 110), (0.3, -24, 38, 146), (0.9, -28, 42, 132)), elbowL=still(0.9, 46, 14, 124), elbowR=still(0.9, -46, 14, 126),
    footL=key((0, 9, 20, 16), (0.35, 10, 44, 38), (0.9, 11, 34, 14)), footR=key((0, -9, -30, 24), (0.35, -10, -44, 46), (0.9, -11, 6, 22)), soleL=still(0.9, 0), soleR=key((0, 40), (0.35, 60), (0.9, 24)), kneeL=still(0.9, 12, 70, 70), kneeR=still(0.9, -12, 60, 40)))
# Comes down on both feet, the knees give way, forward onto one arm and the shoulder. Holds, on the side, the arm underneath.
M['land_arm'] = dict(length=1.6, tracks=dict(hips=key((0, 0, 2, 88), (0.14, 0, 6, 58), (0.4, -4, 24, 34), (0.75, -10, 34, 19), (1.6, -10, 34, 18)), lean=key((0, 10), (0.14, 34), (0.4, 62), (0.75, 74), (1.6, 72)), tilt=key((0, 0), (0.3, -14), (0.75, -44), (1.6, -46)), bend=key((0, 12), (0.4, 26), (1.6, 22)), head=key((0, 10, 0), (0.4, -6, 0), (1.6, 14, 8)),
    chestL=still(1.6, 0), handL=key((0, 28, 42, 110), (0.2, 24, 62, 50), (0.5, 22, 84, 10), (1.6, 18, 80, 9)), handR=key((0, -28, 42, 110), (0.2, -22, 66, 44), (0.42, -16, 86, 8), (0.8, -18, 78, 8), (1.6, -18, 76, 8)), elbowL=still(1.6, 46, 40, 40), elbowR=still(1.6, -44, 40, 34),
    footL=key((0, 12, 10, 9), (0.2, 12, 10, 9), (0.6, 12, -6, 12), (0.9, 14, -20, 14), (1.6, 14, -20, 14)), footR=key((0, -12, 0, 9), (0.25, -12, 0, 9), (0.6, -14, -18, 14), (0.9, -8, -34, 12), (1.6, -8, -34, 12)), soleL=key((0, 0), (0.3, 10), (0.8, 74), (1.6, 74)), soleR=key((0, 0), (0.3, 20), (0.8, 78), (1.6, 78)), kneeL=still(1.6, 18, 60, 20), kneeR=still(1.6, -14, 60, 14)))
# At the edge, one foot on it, bent far out over the water, both arms reaching down. Holds.
M['reach_out'] = dict(length=1.0, tracks=dict(hips=key((0, 0, -10, 90), (0.45, 0, -14, 80), (1, 0, -14, 79)), lean=key((0, 14), (0.45, 50), (1, 54)), bend=key((0, 8), (0.5, 18), (1, 18)), head=key((0, 0, 0), (0.5, -18, 0), (1, -20, 0)),
    handL=key((0, 22, 20, 100), (0.4, 14, 74, 84), (1, 11, 82, 74)), handR=key((0, -22, 20, 100), (0.4, -14, 76, 82), (1, -11, 84, 72)), elbowL=still(1, 34, 40, 84), elbowR=still(1, -34, 40, 84), footL=still(1, 14, 12, 9), footR=still(1, -15, -34, 9)))
# Bent far out over the edge, the chest past it, one arm still out there; the other hand has somebody who kneels 90 to the left. Holds.
LEAN_OUT = dict(hips=(0, 4, 84), lean=(70,), bend=(14,), head=(-24, 14), handL=(45, 12, 66), handR=(-14, 86, 84), elbowL=(40, 30, 84), elbowR=(-32, 62, 84), footL=(14, 2, 9), footR=(-15, -40, 9), soleR=(16,), kneeL=(16, 40, 50), kneeR=(-16, 30, 48))
M['lean_out'] = dict(length=1.0, tracks={k: still(1, *v) for k, v in LEAN_OUT.items()})
# What the edge does. One start, no fight: up under the chest, off the feet, and folded over it, the arms on the steel. Holds.
M['caught'] = dict(length=0.8, tracks=dict(hips=key((0, 0, 4, 84), (0.1, 0, -4, 92), (0.3, 0, -2, 98), (0.8, 0, 0, 98)), lean=key((0, 70), (0.1, 54), (0.3, 72), (0.8, 84)), bend=key((0, 14), (0.1, -4), (0.3, 14), (0.8, 24)), head=key((0, -24, 14), (0.09, -44, 6), (0.26, -10, 0), (0.45, 24, -10), (0.8, 30, -14)), tilt=key((0, 0), (0.3, 4), (0.8, 6)),
    handL=key((0, 45, 12, 66), (0.08, 45, 14, 72), (0.26, 40, 60, 112), (0.5, 30, 92, 98), (0.8, 30, 94, 96)), handR=key((0, -14, 86, 84), (0.1, -16, 84, 96), (0.3, -24, 92, 108), (0.8, -24, 96, 97)), elbowL=key((0, 40, 30, 84), (0.26, 48, 44, 110), (0.8, 46, 74, 104)), elbowR=key((0, -32, 62, 84), (0.2, -40, 66, 104), (0.8, -44, 74, 104)),
    footL=key((0, 14, 2, 9), (0.12, 14, -4, 14), (0.4, 12, -14, 26), (0.8, 12, -10, 22)), footR=key((0, -15, -40, 9), (0.14, -15, -38, 14), (0.4, -13, -32, 30), (0.8, -13, -28, 24)), soleL=key((0, 0), (0.4, 40), (0.8, 44)), soleR=key((0, 16), (0.4, 52), (0.8, 54)), kneeL=still(0.8, 16, 40, 50), kneeR=still(0.8, -16, 30, 48)))
# Pulled in: comes down on both knees, somebody's hand in both of theirs, in front and as high as the chest. Holds.
M['pulled_in'] = dict(length=1.4, tracks=dict(hips=key((0, 0, -4, 66), (0.3, 0, -8, 48), (1.4, 0, -12, 46)), lean=key((0, 24), (0.3, 30), (0.8, 16), (1.4, 14)), bend=key((0, 16), (1.4, 16)), head=key((0, -8, 0), (0.6, -14, 0), (1.4, -18, 0)), handR=still(1.4, -4, 47, 66), handL=key((0, 24, 34, 74), (0.35, 5, 45, 68), (1.4, 5, 45, 68)), elbowR=still(1.4, -36, 22, 62), elbowL=still(1.4, 36, 22, 62),
    footL=still(1.4, 14, -40, 13), footR=still(1.4, -14, -40, 13), soleL=still(1.4, 78), soleR=still(1.4, 78), kneeL=still(1.4, 15, 60, 10), kneeR=still(1.4, -15, 60, 10)))
# From pulled_in: the hand is torn out of theirs, and they go over sideways off their knees, one arm under them, the other still out. Holds.
M['torn_off'] = dict(length=0.9, tracks=dict(hips=key((0, 0, -12, 46), (0.2, -8, -18, 40), (0.45, -24, -22, 19), (0.9, -26, -22, 17)), lean=key((0, 14), (0.2, -8), (0.45, -16), (0.9, -8)), tilt=key((0, 0), (0.2, -10), (0.45, -34), (0.9, -30)), bend=key((0, 16), (0.45, 4), (0.9, 12)), head=key((0, -18, 0), (0.2, -26, 0), (0.6, -8, 6), (0.9, -14, 6)),
    handR=key((0, -4, 47, 66), (0.2, -44, 10, 50), (0.4, -66, -20, 9), (0.9, -66, -18, 9)), handL=key((0, 5, 45, 68), (0.16, 8, 50, 84), (0.5, 0, 42, 74), (0.9, -4, 36, 66)), elbowR=key((0, -36, 22, 62), (0.4, -62, -30, 34), (0.9, -62, -28, 34)), elbowL=still(0.9, 24, 14, 66),
    footL=still(0.9, 14, -40, 13), footR=still(0.9, -10, -44, 13), soleL=still(0.9, 78), soleR=still(0.9, 78), kneeL=still(0.9, 12, 40, 12), kneeR=still(0.9, -12, 46, 10)))
# Over the edge up to the arms, holding on. The feet have nothing. Stand this 100 below the road. Holds.
M['cling'] = dict(length=1.6, loop=True, tracks=dict(hips=key((0, 0, -6, 62), (0.8, 2, -8, 60), (1.6, 0, -6, 62)), lean=still(1.6, 10), bend=still(1.6, 8), head=still(1.6, -24, 0), handL=still(1.6, 16, 40, 108), handR=still(1.6, -12, 44, 110), elbowL=still(1.6, 36, 18, 100), elbowR=still(1.6, -36, 18, 100),
    footL=key((0, 10, -4, -14), (0.4, 12, 14, -8), (0.8, 10, -10, -16), (1.6, 10, -4, -14)), footR=key((0, -10, -8, -10), (0.5, -10, -16, -16), (1.1, -12, 12, -8), (1.6, -10, -8, -10)), soleL=still(1.6, 40), soleR=still(1.6, 40), kneeL=still(1.6, 14, 50, 26), kneeR=still(1.6, -14, 50, 26)))
# Flat on the road, face down, just come over the edge: up on the elbows once, and down. Holds.
M['pulled_up'] = dict(length=2.2, tracks=dict(hips=key((0, 0, -26, 24), (0.6, 0, -10, 18), (2.2, 0, -8, 17)), lean=key((0, 62), (0.6, 80), (2.2, 84)), bend=key((0, 8), (2.2, 4)), head=key((0, -20, 0), (1.2, -10, 10), (2.2, 6, 24)), handL=key((0, 18, 58, 18), (0.6, 24, 54, 9), (2.2, 24, 54, 9)), handR=key((0, -14, 60, 16), (0.6, -24, 58, 9), (2.2, -24, 58, 9)), elbowL=still(2.2, 48, 36, 12), elbowR=still(2.2, -48, 36, 12),
    footL=key((0, 12, -112, 14), (0.7, 12, -96, 13), (2.2, 12, -94, 13)), footR=key((0, -12, -106, 16), (0.7, -14, -92, 13), (2.2, -14, -90, 13)), soleL=still(2.2, 80), soleR=still(2.2, 80), kneeL=still(2.2, 14, -40, 0), kneeR=still(2.2, -14, -40, 0)))
# On both knees at the edge, somebody's sleeve in one hand, then their arm in both, and back with all the weight. Holds.
M['haul'] = dict(length=3.0, tracks=dict(hips=key((0, 0, -6, 48), (0.5, 0, 0, 48), (1.3, 0, -6, 47), (2.1, 0, -20, 40), (3, 0, -25, 36)), lean=key((0, 40), (0.5, 48), (1.2, 40), (2.0, -2), (3, -4)), bend=key((0, 20), (1.2, 20), (2.1, 6), (3, 14)), head=key((0, 0, 0), (1, -6, 0), (2.2, 10, 0), (3, 22, 0)),
    handR=key((0, -8, 52, 30), (0.3, -8, 60, 16), (1.3, -8, 56, 20), (2.0, -8, 34, 44), (3, -8, 28, 44)), handL=key((0, 26, 20, 50), (0.6, 24, 34, 40), (0.95, 9, 60, 16), (1.3, 9, 56, 20), (2.0, 9, 34, 42), (3, 9, 28, 42)), elbowR=still(3, -38, 22, 50), elbowL=still(3, 38, 22, 50),
    footL=still(3, 14, -37, 13), footR=still(3, -14, -37, 13), soleL=still(3, 78), soleR=still(3, 78), kneeL=still(3, 15, 60, 10), kneeR=still(3, -15, 60, 10)))
# On both knees, sitting back on the heels, something small in both hands, looking at it. Holds.
M['kneel_empty'] = dict(length=2.0, tracks=dict(hips=still(2, 0, -20, 34), lean=still(2, 6), bend=still(2, 24), head=key((0, 26, 0), (2, 34, 0)), handR=still(2, -5, 18, 50), handL=still(2, 6, 18, 48), elbowR=still(2, -38, -8, 52), elbowL=still(2, 38, -8, 52), footL=still(2, 14, -28, 13), footR=still(2, -14, -28, 13), soleL=still(2, 78), soleR=still(2, 78), kneeL=still(2, 15, 60, 14), kneeR=still(2, -15, 60, 14)))
# A fist in somebody's collar and a pull backwards. The other stands 45 in front, their back this way. Holds.
M['collar'] = dict(length=1.6, tracks=dict(hips=key((0, 0, 0, 94), (0.35, 0, 6, 91), (0.8, 0, -8, 88), (1.6, 0, -10, 89)), lean=key((0, 6), (0.35, 14), (0.8, -10), (1.6, -8)), bend=still(1.6, 8), twist=key((0, 0), (0.35, -14), (0.8, 12), (1.6, 10)), head=still(1.6, 2, 0),
    handR=key((0, -24, 10, 100), (0.3, -5, 44, 146), (0.42, -4, 44, 144), (0.85, -10, 28, 134), (1.6, -10, 28, 134)), elbowR=still(1.6, -44, 6, 124), handL=key((0, 24, 10, 100), (0.5, 22, 40, 118), (1.6, 24, 30, 116)), elbowL=still(1.6, 46, 6, 112), footL=still(1.6, 15, 18, 9), footR=still(1.6, -15, -16, 9)))
# One hand, once, held, and down. Holds.
M['one_hand'] = dict(length=4.0, tracks=dict(head=still(4, 2, 0), handR=key((0, -24, 3, 89), (0.8, -30, 26, 124), (1.5, -30, 16, 176), (3.0, -30, 16, 176), (4, -26, 8, 96)), elbowR=key((0, -40, -40, 108), (0.8, -48, 0, 114), (1.5, -46, 4, 142), (3.0, -46, 4, 142), (4, -42, -34, 108))))
# An open hand against the side window as it goes by. Holds, the arm still out.
M['slap_glass'] = dict(length=1.4, tracks=dict(hips=key((0, 0, 0, 94), (0.3, 0, 8, 91), (0.6, 0, 6, 91), (1.4, 0, 2, 93)), lean=key((0, 4), (0.3, 16), (1.4, 8)), twist=key((0, 10), (0.3, -20), (0.7, -34), (1.4, -14)), head=key((0, 2, 0), (0.4, 0, 0), (1.4, 0, 14)),
    handR=key((0, -30, 0, 130), (0.18, -26, 24, 150), (0.3, -12, 56, 144), (0.6, -26, 42, 138), (1.4, -28, 22, 112)), elbowR=key((0, -50, -14, 124), (0.3, -40, 28, 126), (1.4, -48, 0, 108)), handL=still(1.4, 28, 12, 100), elbowL=still(1.4, 46, -14, 108), footL=still(1.4, 15, 18, 9), footR=still(1.4, -15, -18, 9)))
# At the wheel of something standing still: both hands on it, staring ahead. Holds. And the same, thrown forward and back.
M['wheel'] = seated(3.0, BENCH, 56, lean=still(3, 3), bend=still(3, 10), head=still(3, 6, 0), handL=still(3, 15, 44, 92), handR=still(3, -15, 44, 92), elbowL=still(3, 38, 16, 78), elbowR=still(3, -38, 16, 78))
M['wheel_look'] = seated(3.4, BENCH, 56, lean=still(3.4, 6), bend=still(3.4, 20), head=key((0, 8, 0), (1.0, 30, 6), (2.2, 32, -8), (3.4, 32, -8)), handL=key((0, 15, 44, 92), (0.8, 13, 36, 94), (3.4, 13, 36, 94)), handR=key((0, -15, 44, 92), (0.8, -13, 36, 94), (3.4, -13, 36, 94)), elbowL=still(3.4, 38, 12, 78), elbowR=still(3.4, -38, 12, 78))
# A passenger, hands in the lap. And somebody who has been told to get out, and looks from one to the other to see whether anyone will say something.
M['ride'] = seated(4.0, BENCH, 56, lean=still(4, 0), bend=still(4, 9), head=key((0, 9, 0), (2, 11, 3), (4, 9, 0)), handL=still(4, 9, 31, 66), handR=still(4, -9, 31, 66), elbowL=still(4, 31, 8, 74), elbowR=still(4, -31, 8, 74)); M['ride']['loop'] = True
# Thrown forward and stays there: folded over, the head lower than the window.
M['ride_down'] = seated(1.0, BENCH, 56, lean=key((0, 0), (0.35, 26), (1, 24)), bend=key((0, 9), (0.35, 58), (1, 56)), twist=key((0, 0), (0.35, 16), (1, 15)), head=key((0, 9, 0), (0.35, 34, 20), (1, 38, 22)), handL=key((0, 9, 31, 66), (0.4, 16, 40, 34), (1, 16, 38, 32)), handR=key((0, -9, 31, 66), (0.4, -20, 36, 36), (1, -20, 34, 33)), elbowL=still(1, 31, 24, 60), elbowR=still(1, -33, 22, 60))
M['ride_ask'] = seated(3.6, BENCH, 56, lean=still(3.6, 2), bend=still(3.6, 9), twist=key((0, 0), (0.7, 14), (1.5, 14), (2.2, -12), (2.8, -12), (3.6, 0)), head=key((0, 6, 0), (0.7, 2, 44), (1.5, 2, 44), (2.2, 2, -40), (2.8, 3, -40), (3.6, 20, 0)), handL=still(3.6, 9, 31, 66), handR=still(3.6, -9, 31, 66), elbowL=still(3.6, 31, 8, 74), elbowR=still(3.6, -31, 8, 74))

def reach(m, tracks):
    """Where a hand is asked for further away than the arm is long, it goes as far as it gets: the key moves there, or a key is added."""
    from check_game_moves import pose, FPS
    for _ in range(40):
        worst, at, side, got = 1.5, 0, '', None
        for i in range(int(m['length'] * FPS) + 1):
            f = pose(tracks, i / FPS)
            for s in 'LR':
                if f['over']['hand' + s] > worst and not any(r[1] for r in tracks['chest' + s]): worst, at, side, got = f['over']['hand' + s], i / FPS, s, f['ha' + s]
        if not side: return
        rows = tracks['hand' + side]; new = [round(v, 1) for v in got]
        near = [r for r in rows if abs(r[0] - at) < 0.12]
        if near: near[0][1:] = new
        else: rows.append([round(at, 2), *new]); rows.sort()
        if m.get('loop') and near and near[0] in (rows[0], rows[-1]): rows[0][1:] = new; rows[-1][1:] = new

# ---------------------------------------------------------------- the endings at the harbor

PAGE = dict(handL=(11, 33, 112), elbowL=(36, 6, 106), handR=(-11, 33, 112), elbowR=(-36, 6, 106)) # both hands, a clipboard
# A glove in the right hand: up it comes, and they look at it. Holds.
M['glove_look'] = dict(length=2.2, tracks=dict(head=key((0, 3, 0), (0.7, 20, -6), (2.2, 24, -6)), bend=key((0, 4), (0.8, 10), (2.2, 10)),
    handR=key((0, -24, 3, 89), (0.8, -12, 32, 118), (2.2, -12, 32, 119)), elbowR=key((0, -40, -40, 108), (0.8, -36, 4, 106), (2.2, -36, 4, 106))))
# Waving with it, slowly, from the elbow, over the shoulder. A loop.
M['wave_glove'] = dict(length=3.4, loop=True, tracks=dict(head=still(3.4, -3, 0),
    handR=key((0, -36, 16, 172), (0.85, -52, 12, 168), (1.7, -36, 16, 172), (2.55, -52, 12, 168), (3.4, -36, 16, 172)), elbowR=still(3.4, -46, 6, 140)))
# Both hands on a rail in front of them, the weight on it a little, looking out. Holds.
M['rail'] = dict(length=3.0, tracks=dict(lean=key((0, 7), (1.5, 8), (3, 7)), bend=still(3, 8), head=still(3, 4, 0),
    handL=still(3, 24, 38, 107), elbowL=still(3, 38, 8, 112), handR=still(3, -24, 38, 107), elbowR=still(3, -38, 8, 112)))
# Bent to a car window, a hand on the roof, the face at the glass. Holds.
M['window_ask'] = dict(length=3.0, tracks=dict(hips=still(3, 0, -9, 91), lean=key((0, 24), (1.5, 26), (3, 24)), bend=still(3, 18), head=key((0, 4, -8), (1.0, 4, 10), (2.0, 4, -4), (3, 4, -8)),
    handL=still(3, 26, 40, 149), elbowL=still(3, 40, 14, 124), handR=still(3, -18, 38, 104), elbowR=still(3, -38, 10, 104)))
# A clipboard, and a tick on it. Holds, looking up at whoever it was.
M['page_tick'] = dict(length=3.0, tracks=dict(lean=still(3, 6), bend=still(3, 12), handL=still(3, *PAGE['handL']), elbowL=still(3, *PAGE['elbowL']), elbowR=still(3, *PAGE['elbowR']),
    head=key((0, 30, 0), (1.9, 30, 0), (2.5, 8, 0), (3, 8, 0)), handR=key((0, -11, 33, 112), (0.7, -3, 35, 118), (1.3, -3, 34, 116), (1.6, 0, 37, 119), (2.1, -11, 33, 112), (3, -11, 33, 112))))
# Counting them with a finger, a touch in the air for each: the back, the back, the seat in front. Then a look at the one behind the wheel, and the hand goes home. Holds.
M['page_count'] = dict(length=4.6, tracks=dict(handL=still(4.6, *PAGE['handL']), elbowL=still(4.6, *PAGE['elbowL']),
    head=key((0, 6, 28), (1.2, 6, 28), (1.5, 6, 14), (2.1, 6, 14), (2.4, 8, -4), (2.9, 8, -4), (3.1, 0, -6), (3.9, 0, -6), (4.3, 28, 0), (4.6, 28, 0)),
    handR=key((0, -26, 40, 134), (0.45, -30, 40, 134), (0.7, -31, 56, 131), (0.95, -30, 42, 135), (1.45, -18, 42, 135), (1.7, -18, 58, 131), (1.95, -17, 43, 135), (2.35, -4, 42, 134), (2.6, -4, 57, 129), (2.9, -5, 42, 133), (3.9, -9, 34, 118), (4.3, -11, 33, 112), (4.6, -11, 33, 112)),
    elbowR=key((0, -42, 18, 114), (1.5, -40, 20, 114), (2.4, -32, 24, 114), (3.9, -36, 8, 107), (4.6, -36, 6, 106))))
# The page goes under the arm: that is that. Holds, looking at nobody.
M['page_shut'] = dict(length=2.0, tracks=dict(handL=key((0, *PAGE['handL']), (0.9, 6, 24, 104), (2, 6, 24, 104)), elbowL=still(2, *PAGE['elbowL']), handR=key((0, *PAGE['handR']), (0.9, -14, 24, 104), (2, -14, 24, 104)), elbowR=still(2, *PAGE['elbowR']),
    head=key((0, 26, 0), (0.7, 8, 4), (1.4, 4, 34), (2, 4, 34))))
# Out of breath: hands on the knees, the back going up and down. A loop.
M['winded'] = dict(length=1.5, loop=True, tracks=dict(hips=still(1.5, 0, -13, 86), lean=key((0, 40), (0.7, 36), (1.5, 40)), bend=key((0, 24), (0.7, 18), (1.5, 24)), head=key((0, -22, 0), (0.7, -28, 0), (1.5, -22, 0)),
    handL=still(1.5, 17, 20, 60), handR=still(1.5, -17, 20, 60), elbowL=still(1.5, 34, 6, 84), elbowR=still(1.5, -34, 6, 84), kneeL=still(1.5, 18, 60, 50), kneeR=still(1.5, -18, 60, 50)))
# Both are done bent down to a car window, so the hands and the page come along.
for n in ('page_tick', 'page_count', 'page_shut'):
    s, tr = M[n]['length'], M[n]['tracks']
    for k in ('handL', 'elbowL', 'handR', 'elbowR'): tr[k] = [[a, x, y + 13, z - 13] for a, x, y, z in tr[k]]
    tr.update(hips=still(s, 0, -9, 91), lean=still(s, 24), bend=still(s, 20))
# Reading aloud from a page in both hands, a look up now and then. A loop.
M['page_read'] = dict(length=8.0, loop=True, tracks=dict(lean=still(8, 3), bend=still(8, 9), head=key((0, 26, 0), (2.6, 28, 3), (3.2, 2, 0), (4.4, 2, 0), (5.0, 26, -2), (8, 26, 0)),
    **{k: still(8, *v) for k, v in PAGE.items()}))
# Seated at a desk, both hands flat on it on either side of a page, reading into a microphone. A loop.
M['desk_read'] = seated(6.0, BENCH, 56, lean=still(6, 6), bend=key((0, 14), (3, 15), (6, 14)), head=key((0, 20, 0), (2.4, 22, 3), (4.2, 20, -3), (6, 20, 0)),
    handL=still(6, 20, 44, 78), elbowL=still(6, 38, 16, 82), handR=still(6, -20, 44, 78), elbowR=still(6, -38, 16, 82)); M['desk_read']['loop'] = True

# ---------------------------------------------------------------- the called: somebody the Sleeper has. Nothing in them minds the cold; nothing in them hurries

# How they walk. Even, slow, the arms hanging open and not swinging, the face up. Played by distance, so the bare feet stay where they are set down.
def called_walk(stride=88.0, length=1.42, stance=0.64):
    a = {k: [] for k in ('footL', 'footR', 'soleL', 'soleR', 'kneeL', 'kneeR', 'hips', 'tilt', 'twist', 'handL', 'handR')}
    reach_ = stride * stance; front = 26.0; n = 24
    def foot(u): # 0: set down in front. Flat until the body is well past it, then the heel comes up
        if u < stance:
            y = front - stride * u; k = max(0.0, (-12.0 - y) / (reach_ - front - 12.0)); return y, 9 + 9 * k ** 1.5, 34 * k ** 1.5
        w = (u - stance) / (1 - stance); e = w * w * (3 - 2 * w)
        return front - reach_ + reach_ * e, 9 + 9 * (1 - w) ** 1.5 + 11 * math.sin(math.pi * w), 34 * (1 - w) ** 1.5 - 9 * math.sin(math.pi * w) * w
    for i in range(n + 1):
        u = i / n; t = round(length * u, 4)
        for side, off, x in (('L', 0.0, 9.5), ('R', 0.5, -9.5)):
            y, z, s = foot((u + off) % 1.0); a['foot' + side].append([t, x, round(y, 2), round(z, 2)]); a['sole' + side].append([t, round(s, 2)])
            a['knee' + side].append([t, x * 1.15, round(y * 0.4 + 46, 2), 52])
        side = math.sin(2 * math.pi * (u - 0.07)); a['hips'].append([t, round(2.4 * side, 2), 0, round(90.4 + 1.1 * -math.cos(4 * math.pi * (u - 0.05)), 2)])
        a['tilt'].append([t, round(-1.4 * side, 2)]); a['twist'].append([t, round(1.6 * math.cos(2 * math.pi * u), 2)])
        a['handL'].append([t, 24, round(3 - 2.2 * math.cos(2 * math.pi * u), 2), 85]); a['handR'].append([t, -24, round(3 + 2.2 * math.cos(2 * math.pi * u), 2), 85])
    for k in a: a[k][-1] = [length] + a[k][0][1:] # closes exactly
    return dict(length=length, loop=True, stride=stride, tracks=dict(a, lean=still(length, 2), bend=still(length, -2), head=still(length, -6, 0)))
M['called_walk'] = called_walk()
OPEN = dict(handL=(23, 3, 86), handR=(-23, 3, 86), elbowL=(38, -34, 106), elbowR=(-38, -34, 106))
# Standing the same way: a slow sway, as if in water. A loop.
M['called_stand'] = dict(length=6.0, loop=True, tracks=dict({k: still(6, *v) for k, v in OPEN.items()}, hips=key((0, -1.6, 0, 93), (3, 1.6, 0.6, 93), (6, -1.6, 0, 93)), tilt=key((0, 1.2), (3, -1.2), (6, 1.2)),
    lean=still(6, 1), bend=still(6, -2), head=still(6, -7, 0)))
# Asked something: only the head comes round, part of the way, and goes back.
M['called_answer'] = dict(length=6.4, tracks=dict({k: still(6.4, *v) for k, v in OPEN.items()}, hips=key((0, -1.6, 0, 93), (3, 1, 0.4, 93), (6.4, -1.6, 0, 93)), lean=still(6.4, 1), bend=still(6.4, -2),
    twist=key((0, 0), (0.5, 0), (2.1, -13), (4.6, -13), (6.2, 0), (6.4, 0)), head=key((0, -7, 0), (0.4, -7, 0), (1.9, 1, -52), (4.4, 1, -54), (6.0, -7, 0), (6.4, -7, 0))))
# It lets go: the head drops, the breath comes in, the arms are hers again; she looks at her hands, and then the cold is there and the knees go.
M['called_wake'] = dict(length=6.6, tracks=dict(
    hips=key((0, -1, 0, 93), (0.5, 0, -2, 91), (0.8, 0, 2, 94), (2.4, 1, 0, 93), (3.6, 0, -2, 91), (4.3, 1, -4, 78), (5.0, 2, -8, 56), (5.4, 2, -8, 53), (6.6, 2, -8, 53)),
    lean=key((0, 1), (0.5, 8), (0.9, -5), (2.4, 4), (3.8, 14), (4.6, 24), (5.4, 18), (6.6, 20)), bend=key((0, -2), (0.45, 16), (0.9, -8), (2.4, 16), (3.8, 28), (5.2, 32), (6.6, 34)), twist=key((0, 0), (0.6, 4), (2.6, -3), (6.6, 0)),
    head=key((0, -7, 0), (0.45, 34, 6), (0.95, -14, 0), (1.7, -4, 24), (2.5, 34, 4), (3.6, 40, -4), (4.6, 34, 0), (6.6, 30, 0)),
    handL=key((0, 23, 3, 86), (0.6, 27, 8, 90), (1.6, 25, 14, 96), (2.5, 11, 32, 116), (3.5, 10, 32, 116), (4.6, 6, 24, 88), (5.4, -8, 20, 84), (6.6, -8, 20, 84)), elbowL=key((0, 38, -34, 106), (1.0, 44, -20, 106), (2.5, 38, 0, 98), (4.6, 36, 0, 84), (6.6, 32, 6, 74)),
    handR=key((0, -23, 3, 86), (0.6, -27, 8, 90), (1.6, -25, 14, 96), (2.6, -11, 31, 114), (3.5, -10, 32, 115), (4.6, -6, 24, 90), (5.4, 8, 22, 88), (6.6, 8, 22, 88)), elbowR=key((0, -38, -34, 106), (1.0, -44, -20, 106), (2.6, -38, 0, 98), (4.6, -36, 0, 84), (6.6, -32, 6, 76)),
    footL=still(6.6, 12, 2, 9), footR=key((0, -12, -3, 9), (3.9, -12, -3, 9), (4.8, -13, -30, 15), (6.6, -13, -34, 16)), soleR=key((0, 0), (3.7, 0), (3.9, 10), (4.8, 66), (6.6, 74)), kneeL=still(6.6, 16, 60, 54), kneeR=key((0, -14, 40, 50), (4.0, -14, 40, 50), (5.0, -15, 30, 8), (6.6, -15, 30, 6))))
# Asleep sitting up on watch, the chin on the knees; the head comes up, looks at the empty place, and then past the fire.
M['watch_doze'] = ground(5.0, head=key((0, 44, 4), (2.5, 48, 5), (5, 44, 4)), bend=key((0, 34), (2.5, 36), (5, 34))); M['watch_doze']['loop'] = True
M['watch_wake'] = ground(3.6, head=key((0, 44, 4), (0.7, 45, 4), (1.15, 4, 2), (1.9, 6, 30), (2.4, 6, 30), (3.0, -2, -8), (3.6, -2, -8)), bend=key((0, 34), (0.8, 33), (1.3, 14), (3.6, 10)), twist=key((0, 0), (1.2, 0), (1.9, 8), (2.4, 8), (3.0, -4), (3.6, -4)))
# Up off the ground in a hurry, one hand in the snow. The feet stay, the body comes over them: it ends 44 cm further on, so cut before they go anywhere.
M['watch_up'] = dict(length=2.0, tracks=dict(hips=key((0, 0, 0, 17), (0.4, 0, 12, 30), (0.85, 0, 32, 56), (1.3, 0, 42, 82), (2.0, 0, 44, 94)), lean=key((0, -4), (0.4, 30), (0.9, 42), (1.5, 14), (2.0, 5)), bend=key((0, 10), (0.6, 24), (2.0, 4)), head=key((0, -2, -8), (0.6, -14, 0), (2.0, 0, 0)),
    handL=key((0, 2, 47, 42), (0.4, 20, 60, 54), (1.0, 24, 66, 84), (2.0, 25, 60, 92)), elbowL=key((0, 34, 26, 40), (1.0, 44, 40, 80), (2.0, 41, 20, 108)), handR=key((0, -2, 48, 45), (0.35, -30, 8, 12), (0.75, -30, 8, 12), (1.3, -28, 46, 76), (2.0, -25, 58, 90)), elbowR=key((0, -34, 26, 40), (0.4, -46, -8, 34), (1.3, -44, 14, 90), (2.0, -41, 16, 108)),
    footL=still(2.0, 10, 47, 9), footR=still(2.0, -10, 45, 9), kneeL=still(2.0, 14, 90, 60), kneeR=still(2.0, -14, 90, 60)))
# Calls after somebody who does not turn round: a step into it, one arm out. Holds.
M['call_her'] = dict(length=2.2, tracks=dict(hips=key((0, 0, 0, 95), (0.7, 0, 8, 93), (2.2, 0, 9, 92.5)), lean=key((0, 2), (0.7, 9), (2.2, 8)), bend=key((0, 3), (2.2, 5)), twist=key((0, 0), (0.7, 12), (2.2, 10)), head=key((0, 3, 0), (0.7, -4, 0), (2.2, -2, 0)),
    handL=key((0, 24, 3, 89), (0.4, 28, 26, 108), (0.95, 20, 56, 128), (2.2, 19, 55, 126)), elbowL=key((0, 40, -40, 108), (0.6, 46, 6, 108), (2.2, 42, 20, 104)), handR=key((0, -24, 3, 89), (0.7, -27, 4, 92), (2.2, -26, 3, 91)),
    footL=still(2.2, 13, 24, 9), footR=still(2.2, -14, -14, 9), soleR=still(2.2, 6)))
# Both arms round somebody who stands just in front with their back turned, and pulled at. Holds.
M['hold_from_behind'] = dict(length=3.0, tracks=dict(hips=key((0, 0, 0, 94), (0.5, 0, 4, 90), (1.3, 3, 6, 88), (2.1, -3, 6, 88), (3.0, 0, 4, 89)), lean=key((0, 4), (0.5, 12), (1.3, 8), (2.1, 14), (3.0, 10)), bend=still(3.0, 10), tilt=key((0, 0), (1.3, 5), (2.1, -5), (3.0, 0)), head=key((0, 0, 0), (0.6, 8, 30), (3.0, 10, 34)),
    handL=key((0, 24, 20, 110), (0.45, -6, 40, 118), (3.0, -6, 40, 118)), handR=key((0, -24, 20, 110), (0.45, 6, 40, 110), (3.0, 6, 40, 110)), elbowL=still(3.0, 44, 24, 108), elbowR=still(3.0, -44, 24, 104), footL=still(3.0, 15, 12, 9), footR=still(3.0, -15, -20, 9)))

if __name__ == '__main__':
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'moves_moments.json')
    rows = ['{', '"note": "Movements of the acted moments (WRMoments.cpp). Same format as moves.json. Written by tools/anim/make_moment_moves.py: change them there.",']
    names = list(M)
    for n in names:
        m = M[n]; t = fill(m)
        if not m.get('stride'): reach(m, t)
        rows += ['"%s": {' % n, '"length": %s,' % m['length']]
        if m.get('loop'): rows.append('"loop": true,')
        if m.get('stride'): rows.append('"stride": %s,' % m['stride'])
        rows.append('"tracks": {')
        rows += ['"%s": %s%s' % (k, json.dumps(v, separators=(',', ':')), ',' if i < len(t) - 1 else '') for i, (k, v) in enumerate(t.items())]
        rows += ['}', '}' + (',' if n != names[-1] else '')]
    rows.append('}')
    open(path, 'w', newline='\n').write('\n'.join(rows) + '\n'); json.load(open(path)); print('wrote', os.path.normpath(path), names)
