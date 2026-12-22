#!/usr/bin/env python3
"""Writes data/moves_scenes.json: how people hold themselves on the playable stages (sitting at the fire, lying dead).

Usage: python3 make_scene_moves.py, then python3 check_game_moves.py ../../data/moves_scenes.json --draw out.png
Same format as data/moves.json; a movement here is one that a spot in data/scenes.json can ask for ("move").
"""
import json, os
from make_intro_moves import STAND

MOVES = {}

# On a stone 42 high (the hips 52), leaning to the fire: hands out to it, rubbed, down on the knees, out again. A loop.
MOVES['sit_fire'] = dict(length=14.0, loop=True, tracks=dict(
    hips=[[0, 0, 0, 52], [14, 0, 0, 52]],
    lean=[[0, 4], [5, 2], [9, 6], [14, 4]],
    tilt=[[0, 1], [6, -2], [14, 1]],
    bend=[[0, 24], [3, 27], [6.5, 18], [10, 29], [14, 24]],
    twist=[[0, -4], [6.5, 6], [14, -4]],
    head=[[0, 12, -4], [2.6, 16, -2], [4.2, 2, 26], [6.2, 3, 28], [7.4, 20, 4], [10.5, 26, 0], [12, 6, -20], [14, 12, -4]],
    handL=[[0, 9, 47, 82], [2.8, 10, 49, 84], [4.4, 17, 33, 66], [7.6, 17, 33, 66], [9, 4, 40, 74], [9.6, 4, 43, 76], [10.2, 4, 40, 74], [10.8, 4, 43, 76], [11.6, 4, 40, 74], [14, 9, 47, 82]],
    handR=[[0, -10, 45, 80], [2.8, -11, 47, 82], [4.4, -18, 31, 66], [7.6, -18, 31, 66], [9, -4, 43, 74], [9.6, -4, 40, 76], [10.2, -4, 43, 74], [10.8, -4, 40, 76], [11.6, -4, 43, 74], [14, -10, 45, 80]],
    elbowL=[[0, 34, 22, 66], [14, 34, 22, 66]], elbowR=[[0, -34, 20, 66], [14, -34, 20, 66]],
    footL=[[0, 14, 46, 9], [14, 14, 46, 9]], footR=[[0, -16, 38, 9], [14, -16, 38, 9]],
    kneeL=[[0, 17, 60, 80], [14, 17, 60, 80]], kneeR=[[0, -20, 60, 80], [14, -20, 60, 80]]))

# On the back, one arm flung out, one on the belly, the face turned aside. Held still.
MOVES['lie_dead'] = dict(length=1.0, tracks=dict(
    hips=[[0, 0, 0, 12], [1, 0, 0, 12]], lean=[[0, -89], [1, -89]], tilt=[[0, 4], [1, 4]], bend=[[0, 2], [1, 2]], twist=[[0, 6], [1, 6]],
    head=[[0, -86, 38], [1, -86, 38]],
    handL=[[0, 58, -26, 7], [1, 58, -26, 7]], elbowL=[[0, 44, -52, 8], [1, 44, -52, 8]],
    handR=[[0, -6, -14, 26], [1, -6, -14, 26]], elbowR=[[0, -36, -30, 10], [1, -36, -30, 10]],
    footL=[[0, 17, 82, 10], [1, 17, 82, 10]], footR=[[0, -20, 70, 10], [1, -20, 70, 10]],
    kneeL=[[0, 20, 42, 24], [1, 20, 42, 24]], kneeR=[[0, -40, 38, 34], [1, -40, 38, 34]],
    soleL=[[0, -62], [1, -62]], soleR=[[0, -56], [1, -56]]))

if __name__ == '__main__':
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'moves_scenes.json')
    out = {'note': 'How people hold themselves on the playable stages. Same format as moves.json. Written by tools/anim/make_scene_moves.py: change them there.'}
    for n, m in MOVES.items():
        t = {k: m['tracks'].get(k, [[0] + still, [m['length']] + still]) for k, still in STAND.items()}
        assert not set(m['tracks']) - set(t), n
        out[n] = {'length': m['length'], **({'loop': True} if m.get('loop') else {}), 'tracks': t}
    text = json.dumps(out, separators=(',', ':')).replace(',"tracks":{', ',\n"tracks":{\n').replace(']],"', ']],\n"').replace('}},"', '}},\n"')
    open(path, 'w', newline='\n').write(text + '\n'); json.load(open(path)); print('wrote', os.path.normpath(path), list(MOVES))
