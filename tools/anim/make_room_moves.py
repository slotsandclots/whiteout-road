#!/usr/bin/env python3
"""Writes data/moves_hospital.json and data/moves_funeral.json: the movements of those two intros.

Usage: python3 make_room_moves.py            (no packages needed) ; then check_game_moves.py ../../data/moves_hospital.json
Same rules as make_intro_moves.py: +y is the way they face, +x their LEFT, z up, positive head turn and twist to their RIGHT,
and only the tracks that differ from quiet standing are written. The long ones last a whole shot, with the wait and the
reaction in one movement, so that nobody freezes and nobody reacts in step.
"""
import json, os
from make_intro_moves import STAND

def keep(v, end): return [[0] + v, [end] + v]
def chair(end, hip=57, foot=42):
    """Legs and arms of somebody on a chair or a pew, hands in the lap."""
    return dict(hips=keep([0, 0, hip], end), lean=[[0, 4], [end, 4]], bend=[[0, 20], [end, 20]],
                footL=keep([11, foot, 9], end), footR=keep([-12, foot - 4, 9], end), kneeL=keep([13, 70, 62], end), kneeR=keep([-14, 70, 62], end),
                handL=keep([6, 28, 68], end), handR=keep([-5, 30, 70], end), elbowL=keep([34, -6, 76], end), elbowR=keep([-34, -6, 76], end))

HOSPITAL, FUNERAL = {}, {}

# ---------- the hospital. The call bell is ringing, near us; one after another they look round at it.
# Sam, in the wheelchair: a cough that folds him, then the slow look round.
t = chair(10.1)
t.update(bend=[[0, 24], [1.2, 24], [1.55, 36], [1.8, 30], [2.1, 40], [2.5, 32], [3.4, 24], [4.2, 24], [5.3, 18], [10.1, 19]],
         twist=[[0, -3], [4.1, 2], [5.4, 14], [10.1, 14]],
         head=[[0, 18, -14], [1.1, 20, -8], [1.55, 44, -4], [1.8, 36, -4], [2.1, 48, -2], [2.6, 38, 0], [3.5, 14, -6], [4.1, 12, -6], [5.2, 2, 38], [10.1, 3, 41]],
         handR=[[0, -5, 30, 70], [1.0, -5, 30, 70], [1.5, -4, 30, 112], [2.7, -4, 30, 110], [3.7, -5, 30, 70], [10.1, -5, 30, 70]],
         elbowR=[[0, -60, -4, 76], [1.0, -60, -4, 76], [1.6, -80, 6, 80], [2.7, -80, 6, 80], [3.7, -60, -4, 76], [10.1, -60, -4, 76]])
HOSPITAL['sam_chair'] = dict(length=10.1, tracks=t)
# Toby hangs on to the drip stand with his right hand, the left one flat on the stitches he never got.
HOSPITAL['toby_stand'] = dict(length=10.2, tracks=dict(
    hips=[[0, -3, 0, 94], [2.2, -5, 1, 93.4], [4.4, -3, 0, 94], [5.6, -4, 0, 93.6], [7.6, -6, 1, 93], [10.2, -5, 0, 93.4]],
    tilt=[[0, -4], [2.2, -6], [4.4, -4], [7.6, -7], [10.2, -6]], bend=[[0, 13], [2.3, 16], [4.6, 12], [5.8, 10], [10.2, 13]], lean=[[0, 4], [10.2, 4]],
    twist=[[0, 0], [2.6, 0], [3.7, 5], [10.2, 4]],
    head=[[0, 24, -4], [1.2, 28, -8], [2.5, 22, -4], [3.4, 0, 14], [6.4, 2, 12], [7.3, 5, 6], [8.4, 2, 12], [10.2, 3, 13]],
    handR=[[0, -35, 24, 120], [10.2, -35, 24, 120]], elbowR=[[0, -50, -6, 104], [10.2, -50, -6, 104]], palmR=[[0, -0.9], [10.2, -0.9]],
    handL=[[0, -5, 17, 97], [2.2, -5, 18, 95], [4.6, -5, 17, 97], [10.2, -5, 18, 96]], elbowL=[[0, 42, 4, 102], [10.2, 42, 4, 102]]))
# Mara stands beside the door that rings: the splinted left arm held against her, the torch in her right hand. She looks at the door,
# round at whoever says that nobody should answer, and back at it.
HOSPITAL['mara_torch'] = dict(length=10.3, tracks=dict(
    hips=[[0, 2, 0, 95], [2.6, -1, 0, 95], [4.7, 2, 0, 95], [5.6, 0, -1, 95], [10.3, 1, -1, 95]], bend=[[0, 4], [3.0, 6], [4.7, 4], [5.3, 3], [10.3, 5]],
    twist=[[0, 4], [3.2, 4], [4.3, -12], [6.0, -12], [7.4, 6], [10.3, 6]],
    head=[[0, 4, 10], [1.4, -6, 14], [3.0, -4, 12], [4.1, 4, -48], [6.0, 5, -50], [7.3, -2, 14], [10.3, 0, 16]],
    handL=[[0, -4, 25, 112], [2.6, -5, 25, 111], [10.3, -4, 25, 112]], elbowL=[[0, 40, 6, 106], [10.3, 40, 6, 106]],
    handR=[[0, -20, 35, 111], [2.8, -21, 35, 109], [10.3, -20, 35, 111]], elbowR=[[0, -38, -14, 100], [10.3, -38, -14, 100]], palmR=[[0, -0.45], [10.3, -0.45]]))
# Mara under the red lamp: a look back at the door, then at us. She would like to be sure of it.
HOSPITAL['mara_empty'] = dict(length=6.0, tracks=dict(
    hips=[[0, 1, 0, 95], [2.4, -1, 0, 95], [6.0, 0, 0, 95]], bend=[[0, 3], [1.4, 5], [6.0, 5]], twist=[[0, 26], [0.5, 26], [1.5, 6], [3.2, 6], [4.4, 16], [6.0, 16]],
    head=[[0, -4, 62], [0.4, -4, 62], [1.2, 4, 4], [2.9, 5, 0], [3.8, 0, 40], [6.0, 0, 44]],
    handL=keep([-4, 25, 112], 6.0), elbowL=keep([40, 6, 106], 6.0)))
# Agnes writes in the pharmacy ledger; the pencil stops first, then she looks.
HOSPITAL['agnes_ledger'] = dict(length=10.4, tracks=dict(
    bend=[[0, 8], [2.0, 8], [3.2, 3], [10.4, 3]], hips=[[0, 1, 0, 95], [3.4, -1, 0, 95], [6.6, 1, 0, 95], [10.4, 0, 0, 95]],
    twist=[[0, 0], [2.1, 0], [3.3, 14], [10.4, 14]],
    head=[[0, 36, -2], [2.0, 35, -2], [3.0, 6, 46], [5.5, 5, 50], [6.1, 28, 8], [7.0, 26, 4], [7.8, 3, 42], [10.4, 3, 44]],
    handL=[[0, 5, 30, 104], [10.4, 5, 30, 104]], elbowL=[[0, 40, -6, 98], [10.4, 40, -6, 98]],     # the open book lies on this forearm
    handR=[[0, -9, 27, 120], [0.4, -5, 27, 120.5], [0.8, -8, 27, 119.6], [1.2, -4, 27, 120], [1.6, -7, 26, 119.6], [5.6, -7, 26, 120], [6.2, 10, 28, 121], [6.55, 9, 31, 131], [6.9, 0, 29, 124], [10.4, -1, 28, 122]],
    elbowR=[[0, -40, -6, 104], [10.4, -40, -6, 104]]))
# Irene stirs, and is the last to stop.
stir = [[0.45 * i, -8 + 4 * (1 if i % 4 == 0 else -1 if i % 4 == 2 else 0), 37 + 4 * (1 if i % 4 == 1 else -1 if i % 4 == 3 else 0), 112] for i in range(12)]
HOSPITAL['irene_pot'] = dict(length=10.5, tracks=dict(
    bend=[[0, 13], [3, 15], [5.0, 13], [6.2, 6], [10.5, 7]], lean=[[0, 5], [10.5, 5]], hips=[[0, 2, 0, 94.5], [3, 0, 0, 94.5], [6.6, 2, 0, 94.5], [10.5, 1, 0, 94.5]],
    twist=[[0, 0], [5.0, 0], [6.3, -12], [10.5, -12]],
    head=[[0, 34, 4], [2.4, 36, 0], [4.9, 32, 4], [6.0, 5, -26], [10.5, 5, -29]],
    handR=stir + [[5.4, -8, 36, 112], [10.5, -8, 36, 111]], elbowR=[[0, -42, -4, 104], [10.5, -42, -4, 104]],
    handL=[[0, 16, 33, 97], [10.5, 16, 33, 97]], elbowL=[[0, 40, -6, 100], [10.5, 40, -6, 100]]))

# ---------- the funeral
# In the pew: head bowed, then up and round to the windows on the right.
t = chair(6.0)
t.update(head=[[0, 26, -2], [0.5, 24, 0], [1.5, 2, 44], [3.0, -6, 50], [6.0, -6, 50]], twist=[[0, 0], [0.7, 0], [1.8, 14], [6.0, 14]], bend=[[0, 20], [0.6, 20], [1.8, 13], [6.0, 13]])
FUNERAL['pew_window'] = dict(length=6.0, tracks=t)
# In the dark: the head goes up to the roof, the arms come up after it.
t = chair(3.6)
t.update(head=[[0, 4, 20], [0.3, 4, 20], [1.1, -36, 6], [1.9, -40, 0], [2.3, 40, 0], [3.6, 46, 0]], bend=[[0, 14], [1.1, 4], [1.9, 3], [2.35, 44], [3.6, 46]], lean=[[0, 4], [1.9, 2], [2.4, 22], [3.6, 24]],
         handL=[[0, 6, 28, 68], [1.8, 7, 28, 70], [2.4, 9, 44, 118], [3.6, 9, 44, 116]], handR=[[0, -5, 30, 70], [1.8, -7, 30, 72], [2.4, -9, 45, 117], [3.6, -9, 45, 115]],
         elbowL=[[0, 34, -6, 76], [1.8, 36, 0, 80], [2.4, 40, 56, 96], [3.6, 40, 56, 94]], elbowR=[[0, -34, -6, 76], [1.8, -36, 0, 80], [2.4, -40, 56, 96], [3.6, -40, 56, 94]])
FUNERAL['pew_roof'] = dict(length=3.6, tracks=t)
# The priest reads from the book, looks up at the windows, reads on louder.
FUNERAL['priest_read'] = dict(length=26.0, tracks=dict(
    bend=[[0, 7], [9, 9], [18, 6], [26, 8]], hips=[[0, 1, 0, 95], [6, -1, 0, 95], [13, 1, 0, 95], [20, -1, 0, 95], [26, 1, 0, 95]],
    head=[[0, 30, 0], [4.0, 30, 3], [4.7, 8, 8], [6.0, 8, 10], [6.8, 30, 0], [11.4, 30, 2], [12.3, -2, -40], [13.8, -2, -44], [14.8, 28, 0], [20.0, 28, 2], [21.0, 0, -36], [22.4, 0, -36], [23.4, 28, 0], [26, 28, 0]],
    handL=[[0, 11, 31, 113], [13, 11, 31, 116], [26, 11, 31, 114]], handR=[[0, -11, 31, 113], [13, -11, 31, 116], [26, -11, 31, 114]],
    elbowL=[[0, 38, -4, 104], [26, 38, -4, 104]], elbowR=[[0, -38, -4, 104], [26, -38, -4, 104]]))
# Shouting for you through a cupped hand.
FUNERAL['call_out'] = dict(length=3.4, tracks=dict(
    lean=[[0, 4], [0.7, 12], [1.2, 6], [1.7, 14], [2.4, 6], [3.4, 6]], bend=[[0, 8], [0.7, 14], [1.2, 9], [1.7, 15], [2.4, 9], [3.4, 9]],
    head=[[0, 6, 0], [0.7, -4, 0], [1.2, 4, 0], [1.7, -6, 0], [2.4, 6, 14], [3.4, 6, 16]],
    handL=[[0, 24, 3, 89], [0.6, 15, 30, 146], [2.2, 15, 30, 146], [3.1, 22, 14, 100], [3.4, 22, 13, 98]], elbowL=[[0, 40, -40, 108], [0.6, 44, 8, 116], [2.2, 44, 8, 116], [3.4, 42, -24, 106]]))
# He has seen you. The hand comes down and he does not shout again.
FUNERAL['conrad_sees'] = dict(length=4.6, tracks=dict(
    lean=[[0, 6], [1.6, 3], [4.6, 5]], bend=[[0, 9], [0.8, 12], [2.0, 14], [4.6, 17]], hips=[[0, 0, 0, 95], [1.8, 1, 0, 94.5], [4.6, 0, 1, 94]],
    head=[[0, 6, 16], [0.6, 8, -14], [1.2, 20, -4], [2.4, 26, 0], [4.6, 27, 0]],
    handL=[[0, 22, 13, 98], [1.4, 24, 8, 90], [4.6, 23, 10, 91]], handR=[[0, -24, 3, 89], [1.6, -20, 22, 100], [4.6, -19, 25, 102]], elbowR=[[0, -40, -40, 108], [1.6, -44, -24, 100], [4.6, -44, -22, 100]]))
# June is on her feet and off to the side door before anybody else has understood.
t = chair(1.5)
t.update(hips=[[0, 0, 0, 57], [0.55, 0, 6, 57], [0.95, 0, 32, 78], [1.25, 0, 42, 93], [1.5, 0, 44, 94]], lean=[[0, 4], [0.55, 30], [0.95, 28], [1.25, 14], [1.5, 12]], bend=[[0, 14], [0.55, 22], [1.0, 16], [1.5, 10]],
         head=[[0, 4, 20], [0.2, -30, 14], [0.55, -34, 10], [0.95, -6, 40], [1.5, 0, 30]], kneeL=[[0, 13, 70, 62], [1.5, 13, 76, 60]], kneeR=[[0, -14, 70, 62], [1.5, -14, 76, 60]],
         handL=[[0, 6, 28, 68], [0.55, 20, 20, 62], [1.0, 24, 40, 84], [1.5, 24, 46, 92]], handR=[[0, -5, 30, 70], [0.55, -20, 20, 62], [1.0, -24, 40, 84], [1.5, -24, 46, 92]],
         elbowL=[[0, 34, -6, 76], [0.55, 44, -20, 80], [1.5, 42, 0, 108]], elbowR=[[0, -34, -6, 76], [0.55, -44, -20, 80], [1.5, -42, 0, 108]])
FUNERAL['june_up'] = dict(length=1.5, tracks=t)
# The group shot: the bell rings once, 4.6 seconds in, high up behind them.
# Conrad: the flat of his right hand on the lid.
FUNERAL['conrad_lid'] = dict(length=9.1, tracks=dict(
    lean=[[0, 9], [9.1, 9]], hips=[[0, 1, 0, 94], [3, -1, 0, 94], [6, 1, 0, 94], [9.1, 0, 0, 94]], bend=[[0, 15], [4.9, 16], [6.0, 8], [9.1, 9]],
    head=[[0, 34, 4], [2.2, 36, 0], [4.9, 34, 2], [5.9, -10, -34], [7.4, -12, -36], [8.4, 4, 46], [9.1, 4, 48]],
    handR=[[0, -10, 46, 99], [9.1, -10, 46, 99]], elbowR=[[0, -40, 6, 104], [9.1, -40, 6, 104]], palmR=[[0, 1], [9.1, 1]],
    handL=[[0, 23, 9, 90], [9.1, 23, 9, 90]]))
# Emil on his knees, pulling the knot tight in three goes.
FUNERAL['emil_tie'] = dict(length=9.2, tracks=dict(
    hips=[[0, 1, -38, 51], [1.0, 1, -40, 51], [2.4, 0, -37, 51], [3.4, 1, -40, 51], [6, 0, -39, 51], [9.2, 0, -39, 51]], lean=[[0, 34], [1.0, 26], [2.4, 34], [3.4, 26], [4.8, 30], [6.2, 16], [9.2, 17]],
    bend=[[0, 30], [1.0, 24], [2.4, 30], [3.4, 24], [4.9, 28], [6.2, 12], [9.2, 14]],
    head=[[0, 62, 0], [2.4, 64, 4], [4.0, 56, -18], [4.9, 58, -14], [6.1, -8, -10], [9.2, -8, -6]],
    footL=keep([14, -76, 9], 9.2), footR=keep([-14, -72, 9], 9.2), soleL=[[0, 160], [9.2, 160]], soleR=[[0, 160], [9.2, 160]], kneeL=keep([15, -33, 7], 9.2), kneeR=keep([-15, -29, 7], 9.2), legL=[[0, 1], [9.2, 1]], legR=[[0, 1], [9.2, 1]],
    handL=[[0, 7, 18, 38], [0.6, 7, 18, 38], [1.1, 19, 14, 48], [1.9, 18, 14, 47], [2.4, 7, 18, 38], [2.9, 7, 18, 38], [3.4, 20, 13, 50], [9.2, 19, 12, 48]],
    handR=[[0, -7, 18, 38], [0.6, -7, 18, 38], [1.1, -19, 14, 48], [1.9, -18, 14, 47], [2.4, -7, 18, 38], [2.9, -7, 18, 38], [3.4, -20, 13, 50], [9.2, -19, 12, 48]],
    elbowL=[[0, 46, -24, 56], [9.2, 46, -24, 60]], elbowR=[[0, -46, -24, 56], [9.2, -46, -24, 60]]))
# The stranger on the boards, on their back, one knee up. The head lifts when the knot is pulled.
# Agnes in the corridor: her eyes follow the tracks at her left, a slow way along them and back
arms = dict(handL=[[0, 5, 21, 98], [13, 5, 21, 98]], handR=[[0, -5, 23, 96], [13, -5, 23, 96]], elbowL=[[0, 32, -5, 108], [13, 32, -5, 108]], elbowR=[[0, -32, -5, 108], [13, -32, -5, 108]])
HOSPITAL['agnes_tracks'] = dict(length=13, tracks=dict(arms,
    hips=[[0, 2, 0, 95], [4, 1, 0, 95], [7, -1, 0, 94.6], [13, 1, 0, 95]], bend=[[0, 8], [3.5, 10], [13, 8]], twist=[[0, -4], [5, -9], [13, -5]],
    head=[[0, 32, -22], [2.4, 34, -26], [4.6, 26, -40], [6.4, 27, -42], [9, 33, -24], [13, 34, -22]]))
# ... and then she looks up at whoever asked
HOSPITAL['agnes_up'] = dict(length=5, tracks=dict({k: [[0] + v[0][1:], [5] + v[0][1:]] for k, v in arms.items()},
    hips=[[0, 0, 0, 95], [5, 1, 0, 95]], bend=[[0, 8], [1.2, 4], [5, 5]], twist=[[0, -5], [1.4, 0], [5, 0]],
    head=[[0, 33, -23], [.5, 30, -20], [1.3, 3, -2], [5, 5, 1]]))
FUNERAL['lie_hurt'] = dict(length=9.3, tracks=dict(
    hips=keep([0, 0, 14], 9.3), lean=[[0, -84], [9.3, -84]], bend=[[0, 4], [0.9, 4], [1.3, 14], [2.2, 6], [3.1, 6], [3.5, 16], [4.6, 6], [9.3, 5]],
    head=[[0, -74, 6], [0.9, -74, 6], [1.3, -44, 0], [2.2, -70, 8], [3.1, -70, 8], [3.5, -40, 0], [4.8, -76, 14], [9.3, -78, 18]],
    footL=keep([14, 80, 10], 9.3), footR=[[0, -15, 48, 9], [1.0, -15, 48, 9], [9.3, -15, 48, 9]], kneeL=keep([16, 40, 40], 9.3), kneeR=keep([-18, 30, 90], 9.3), soleL=[[0, -50], [9.3, -50]],
    handL=[[0, 40, -34, 8], [1.0, 40, -34, 8], [1.35, 42, -30, 16], [2.4, 40, -34, 8], [9.3, 40, -34, 8]], handR=[[0, -16, -14, 28], [9.3, -16, -14, 27]],
    elbowL=[[0, 40, -52, 8], [9.3, 40, -52, 8]], elbowR=[[0, -36, -40, 12], [9.3, -36, -40, 12]]))
# Vivian, both arms round the steel case.
FUNERAL['vivian_case'] = dict(length=9.4, tracks=dict(
    hips=[[0, 2, 0, 95], [2.8, -1, 0, 95], [5.6, 2, 0, 95], [9.4, 0, 0, 95]], bend=[[0, 6], [4.8, 7], [5.6, 2], [9.4, 3]], twist=[[0, 0], [5.0, 0], [6.0, 8], [9.4, 8]],
    head=[[0, 12, 4], [1.8, 10, 30], [3.0, 10, 32], [4.0, 12, 4], [4.8, 12, 4], [5.5, -16, 20], [7.2, -18, 22], [8.2, 4, 36], [9.4, 4, 38]],
    handL=keep([-9, 32, 108], 9.4), handR=keep([5, 31, 103], 9.4), elbowL=keep([40, 12, 104], 9.4), elbowR=keep([-40, 12, 102], 9.4)))
# June, both hands on the bar of the side door, not pushing it. She shakes. She looks back last.
sh = [[0.3 * i, (1 if i % 2 else -1) * (1.2 if i % 3 else 0.5), 0, 95] for i in range(31)]
FUNERAL['june_door'] = dict(length=9.5, tracks=dict(
    hips=sh + [[9.5, 0, 0, 95]], lean=[[0, 7], [9.5, 7]], bend=[[0, 12], [5.6, 12], [6.6, 6], [9.5, 6]], twist=[[0, 0], [5.8, 0], [7.0, -28], [9.5, -28]],
    head=[[0, 26, 0], [2.6, 28, 4], [5.7, 24, 0], [6.8, 0, -84], [9.5, 0, -88]],
    handL=keep([13, 40, 104], 9.5), handR=keep([-13, 40, 104], 9.5), elbowL=keep([38, 4, 100], 9.5), elbowR=keep([-38, 4, 100], 9.5)))
# Irene with the tray, putting sandwiches back on it that she has picked out of the snow. She never looks at the bell; she looks at Emil.
FUNERAL['irene_tray'] = dict(length=9.6, tracks=dict(
    bend=[[0, 10], [1.4, 15], [2.6, 10], [5.2, 11], [6.2, 5], [9.6, 6]], hips=[[0, 0, 0, 94.5], [1.4, 1, 0, 94.5], [4, -1, 0, 94.5], [9.6, 0, 0, 94.5]],
    head=[[0, 34, 0], [1.6, 40, 10], [2.8, 32, -4], [6.4, 32, 0], [7.5, 16, 38], [9.6, 16, 41]],
    handL=keep([17, 32, 103], 9.6), elbowL=keep([42, 0, 100], 9.6), elbowR=keep([-42, 0, 100], 9.6),
    handR=[[0, -6, 33, 109], [0.8, -6, 33, 108], [1.5, 2, 36, 108], [2.2, -8, 33, 109], [3.0, -8, 33, 108], [3.8, -1, 37, 108], [4.6, -7, 33, 109], [9.6, -7, 33, 108]]))

# In the front pew. June looks back at who has come, then at her father. He gets as far as a half-turn.
t = chair(11.0)
t.update(twist=[[0, 0], [0.3, 0], [1.1, -38], [2.5, -38], [3.4, -16], [9.6, -15], [10.7, 0], [11, 0]], bend=[[0, 20], [1.1, 9], [2.5, 9], [3.5, 14], [9.6, 15], [11, 20]],
         head=[[0, 26, -2], [0.2, 20, -6], [1.0, 0, -78], [2.5, 2, -80], [3.3, 4, -66], [6.6, 6, -68], [7.4, 16, -40], [8.2, 4, -66], [9.6, 6, -66], [10.7, 26, -4], [11, 26, -2]])
FUNERAL['june_glance'] = dict(length=11.0, tracks=t)
t = chair(4.6)
t.update(twist=[[0, 0], [0.2, 0], [1.1, 26], [2.4, 25], [3.6, 0], [4.6, 0]], bend=[[0, 20], [1.1, 12], [2.4, 13], [3.7, 24], [4.6, 20]], head=[[0, 26, -2], [0.2, 22, 2], [1.0, 12, 52], [2.3, 14, 50], [3.5, 38, 2], [4.6, 26, -2]])
FUNERAL['conrad_half'] = dict(length=4.6, tracks=t)
# Over the hospital bed, one on each side, looking down at whoever lies in it and across at each other.
def over(end, keys, head, twist):
    """keys: [time, how far in: 0 upright, 1 bent over the bed]."""
    return dict(hips=[[t, 0, -9 * k, 95 - 1.5 * k] for t, k in keys], lean=[[t, 2 + 14 * k] for t, k in keys], bend=[[t, 5 + 37 * k] for t, k in keys], head=head, twist=twist,
                handL=[[t, 23 - 3 * k, 3 + 27 * k, 89 - 11 * k] for t, k in keys], handR=[[t, -23 + 3 * k, 3 + 27 * k, 89 - 11 * k] for t, k in keys],
                elbowL=[[t, 40, -40 + 30 * k, 108] for t, k in keys], elbowR=[[t, -40, -40 + 30 * k, 108] for t, k in keys])
HOSPITAL['toby_bed'] = dict(length=18.0, tracks=over(18.0, [[0, 0.9], [2, 0.96], [4.4, 1], [5.2, 0.86], [7.6, 0.88], [8.6, 0.97], [11, 1], [12.2, 0.88], [18, 0.86]],
    [[0, 22, 36], [2, 26, 40], [4.2, 27, 38], [4.9, -10, 4], [7.3, -8, 2], [8.1, 26, 40], [10.6, 27, 38], [11.4, -12, 2], [13.2, -10, 2], [14.2, 24, 38], [18, 26, 38]], [[0, 4], [1.9, 6], [18, 6]]))
HOSPITAL['mara_bed'] = dict(length=9.0, tracks=over(9.0, [[0, 0.7], [1.6, 0.8], [4, 0.9], [9, 0.84]], [[0, 24, -36], [1.1, 24, -38], [1.9, -8, 0], [3.2, -6, 0], [4.0, 24, -30], [6.4, 26, -34], [7.3, -8, 0], [9, -6, 0]], [[0, -4], [9, -4]]))
HOSPITAL['mara_down'] = dict(length=6.0, tracks=over(6.0, [[0, 0.84], [1.0, 1], [3.2, 1], [4.6, 0.3], [6, 0.2]], [[0, -6, 0], [0.9, 24, -40], [3.2, 26, -41], [4.4, 14, -20], [6, 10, -10]], [[0, -4], [6, -2]]))
# The last picture may run on after a line: a few quiet seconds more, so that nobody freezes.
for name in ('conrad_lid', 'emil_tie', 'lie_hurt', 'vivian_case', 'june_door', 'irene_tray'):
    m = FUNERAL[name]; end = m['length']; m['length'] = round(end + 3.4, 1)
    small = dict(head=(3, -3), hips=(0.8, -0.4, -0.3), bend=(1.5,), twist=(-1.5,), lean=(0.6,))
    for k, v in m['tracks'].items():
        last = v[-1][1:]; d = small.get(k, (0,) * len(last)) if name != 'lie_hurt' or k == 'head' else (0,) * len(last)
        v += [[round(end + 1.8, 2)] + [round(a + b, 2) for a, b in zip(last, d)], [round(end + 3.4, 1)] + last]

def write(name, moves):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'moves_%s.json' % name)
    rows = ['{', '"note": "Movements of the %s intro. Same format as moves.json. Written by tools/anim/make_room_moves.py: change them there.",' % name.capitalize()]
    for n, (key, m) in enumerate(moves.items()):
        assert not set(m['tracks']) - set(STAND), key
        t = {k: m['tracks'].get(k, [[0] + still, [m['length']] + still]) for k, still in STAND.items()}
        rows += ['"%s": {' % key, '"length": %s,' % m['length'], '"tracks": {']
        rows += ['"%s": %s%s' % (k, json.dumps(v, separators=(',', ':')), ',' if i < len(t) - 1 else '') for i, (k, v) in enumerate(t.items())]
        rows += ['}', '}' + (',' if n < len(moves) - 1 else '')]
    rows.append('}')
    open(path, 'w', newline='\n').write('\n'.join(rows) + '\n'); json.load(open(path)); print('wrote', os.path.normpath(path), list(moves))

if __name__ == '__main__':
    write('hospital', HOSPITAL); write('funeral', FUNERAL)
