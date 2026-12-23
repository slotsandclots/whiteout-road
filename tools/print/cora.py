"""Cora Dahl's eight pages. The words belong to the thread "Build unlocks and the 1911 secret": they are read from cora.json."""
import json, os
from notes import ruled, hw
from papers import sheet
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cora.json'), encoding='utf-8'))
HOW = {   # what the place did to the page
    'school': dict(folds=[('h', .5, 1), ('v', .5, .9)], age=.55), 'mill': dict(folds=[], age=.5, crumple=.12, dirt=.45, wet=.1), 'chapel': dict(folds=[('v', .5, .5)], age=.6, gone=[1]), 'boat': dict(folds=[], age=.6, lay='roll', dirt=.4), 'icehouse': dict(folds=[('h', .5, .5)], age=.4, wet=.85, crumple=.35),
    'station': dict(folds=[('h', .333, 1), ('h', .667, -.9)], age=.5), 'farm': dict(folds=[('v', .2, .9), ('v', .4, -.9), ('v', .6, .9), ('v', .8, -.9)], age=.7, crumple=.3, torn=.4), 'last': dict(folds=[], age=.25, stock='cheap')}
def page(p):
    late = p['id'] == 'last'; W, H = 165, 245; z, gap = (6.4, 8.8) if not late else (6.9, 9.2); body = ''.join('<div style="margin-bottom:%gmm">%s</div>' % (gap if i < len(p['text']) - 1 else 0, t) for i, t in enumerate(p['text'])); names = '<div style="margin-top:%gmm;padding-left:8mm">%s</div>' % (gap, '<br>'.join(p['names']))
    k = dict(stock='old', crumple=.18, torn=.28, px=1536, press=.5, fade=.14, lay='flat', dirt=.3); how = dict(HOW[p['id']]); run = how.pop('wet', 0); k.update(how); k['damp'] = run      # damp marks the paper, but pencil does not run
    top = 20; return sheet('cora_' + p['id'], W, H, ruled(W, H, gap, top, '#6d7fa03a') + hw(body + names, 13, top - gap * .86 + .4, W - 22, z, gap, 'cedar' , '#3f3d42', -.25 if late else 0), '', **k)
CORA = [page(p) for p in P]
