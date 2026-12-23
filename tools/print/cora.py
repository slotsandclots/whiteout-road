"""Cora Dahl's eight pages. The words belong to the thread "Build unlocks and the 1911 secret": they are read from cora.json."""
import json, os, re
from notes import ruled, hw
from papers import sheet
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cora.json'), encoding='utf-8'))
curl = lambda t: re.sub(r'"([^"]*)"', '“\\1”', t).replace("'", '’')
HOW = {   # what the place did to the page
    'school': dict(folds=[('h', .5, 1), ('v', .5, .9)], age=.55), 'mill': dict(folds=[], age=.5, crumple=.12, dirt=.45, wet=.1), 'chapel': dict(folds=[('v', .5, .5)], age=.6, gone=[1]), 'boat': dict(folds=[], age=.6, lay='roll', dirt=.4), 'icehouse': dict(folds=[('h', .5, .5)], age=.4, wet=.45, crumple=.35),
    'station': dict(folds=[('h', .333, 1), ('h', .667, -.9)], age=.5), 'farm': dict(folds=[('v', .2, .9), ('v', .4, -.9), ('v', .6, .9), ('v', .8, -.9)], age=.7, crumple=.3, torn=.4), 'last': dict(folds=[], age=.25, stock='cheap')}
def page(p):
    late = p['id'] == 'last'; W, H = 165, 245; z, gap = (6.4, 8.8) if not late else (6.9, 9.2); body = ''.join('<div style="margin-bottom:%gmm">%s</div>' % (gap if i < len(p['text']) - 1 else 0, curl(t)) for i, t in enumerate(p['text'])); names = '<div style="margin-top:%gmm;padding-left:8mm">%s</div>' % (gap, '<br>'.join(p['names']))
    k = dict(stock='old', crumple=.18, torn=.28, px=1536, press=.32, rub=.25, fade=.04, lay='flat', dirt=.3); how = dict(HOW[p['id']]); run = how.pop('wet', 0); k.update(how); k['damp'] = run      # damp marks the paper, but pencil does not run
    top = 20; return sheet('cora_' + p['id'], W, H, ruled(W, H, gap, top, '#6d7fa04a') + (hw('March 1911', 118, 4.7, 40, z, gap, 'cedar', '#2b292e') if p['id'] == 'school' else '') + hw(body + names, 13, top - gap * .86 + 1.5, W - 22, z, gap, 'cedar' , '#2b292e', -.25 if late else 0), '', **k)
def railroad(id, crossed):
    """The page in your hand at the names ending: the railroad man's own words, then with your line through them."""
    W, H = 200, 260; ink = '#2a2433'; q = '<div class="abs c" style="left:0;right:0;top:14mm;font:400 8.4mm/1 fellb;letter-spacing:.6mm">COAST LINE RAILROAD</div><div class="abs c" style="left:0;right:0;top:26mm;font:400 5mm/1 felli">Survey of houses along the line</div><div class=abs style="left:14mm;right:14mm;top:36mm;border-top:.5mm solid;border-bottom:.2mm solid;height:1.2mm"></div>'
    q += ruled(W, H, 13, 62, '#5a5f7055') + hw('Ansel, 1911.', 24, 64, 160, 17, 24, 'belle', ink, -1) + hw('Residents moved away.', 24, 103, 170, 14.5, 20, 'belle', ink, -1)
    if crossed: q += '<svg class=fill style="width:100%%;height:100%%" viewBox="0 0 %d %d" fill="none" stroke="#1d3f8a" stroke-linecap="round"><path d="M20 116Q70 109 108 113T176 109" stroke-width=".9"/><path d="M174 112Q120 118 78 114T24 120" stroke-width=".8"/></svg>' % (W, H)
    return sheet(id, W, H, q, '', stock='old', age=.55, crumple=.2, torn=.22, px=1536, press=.2, rub=.3, fade=.04, folds=[('h', .5, .9), ('v', .5, .7)], lay='flat', dirt=.3)
CORA = [page(p) for p in P] + [railroad('railroad_page', False), railroad('railroad_page_crossed', True)]
