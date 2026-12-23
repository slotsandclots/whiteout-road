"""Things on walls: writing straight on the wall (decals, only the paint) and pictures in frames."""
from papers import sheet, img
from press import WORK
from photos_print import screen
def wall(id, w, h, html, **k):      # w and h in centimetres; the page is 400 mm at its longest side
    s = 400 / max(w, h); p = dict(id=id, size=(w * s, h * s), real=(w, h), px=1024, html=html, css='', stock='decal', kind='decal', age=.4); p.update(k); return p
def line(t, x, y, z, c, f, rot=0): return '<div class="abs hw" style="left:%gmm;top:%gmm;font:400 %gmm/1 %s;color:%s;white-space:nowrap;transform:rotate(%gdeg)">%s</div>' % (x, y, z, f, c, rot, t)
def rise(i, k): return ((i * 7919 + k * 104729) % 97) / 97 - .5
VERSE = ''.join(line('Don’t sing it back.', 14 + 20 * rise(i, 1) + (118 if i in (4, 9) else 0), 6 + 24.4 * i, 28 + 6 * rise(i, 2) - (4 if i > 8 else 0), '#1a1719', 'rock' if i > 8 else 'nothing', 3.4 * rise(i, 3)) for i in range(12)) + line('Don’t sing it back', 268, 44, 14, '#1a1719', 'nothing', -8) + line('Don’t sing', 300, 172, 21, '#1a1719', 'nothing', 5)
def tally(n, per=6):
    q = ''
    for i in range(n):
        g, k = divmod(i, 5); x, y = 16 + (g % per) * 62 + 3 * rise(g, 1), 14 + (g // per) * 52 + 4 * rise(g, 2)
        a, b = (x + k * 9 + 2 * rise(i, 3), y + 3 * rise(i, 4)), (x + k * 9 + 3 * rise(i, 5), y + 36 + 5 * rise(i, 6))
        if k == 4: a, b = (x - 6, y + 28 + 5 * rise(i, 3)), (x + 34, y + 7 + 5 * rise(i, 4))
        q += '<path d="M%.1f %.1fQ%.1f %.1f %.1f %.1f" stroke-width="%.2f"/>' % (*a, (a[0] + b[0]) / 2 + 2 * rise(i, 7), (a[1] + b[1]) / 2, *b, 1.5 + .7 * rise(i, 8))
    return '<svg class=fill style="width:100%%;height:100%%" viewBox="0 0 400 200" fill="none" stroke="#d9d3c4" stroke-linecap="round">%s</svg>' % q
def frame(id, w, h, html, **k): p = dict(stock='photo', age=.3, crumple=0, torn=0, press=.04, folds=[], gloss=True, dirt=.15, px=768, kind='frame', lay='stiff'); p.update(k); return sheet(id, w, h, html, **p)
def photo(name, look='sepia(.35) saturate(.8)', at='50% 40%'): return img(WORK + 'photo/%s.jpg' % name, 'position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover;object-position:%s;filter:%s' % (at, look))
GOLD = '#c2a25a'
WALLS = [
    # lettering of the train, on its paint
    wall('train_line', 520, 32, '<div class="abs c" style="left:0;right:0;top:3mm;color:%s"><span data-w=190 style="font:600 18mm/1 oswald;letter-spacing:6mm">COAST LINE</span></div>' % GOLD, px=1536, age=.5),
    *[wall('train_%s' % n, 60, 30, '<div class="abs c" style="left:0;right:0;top:14mm;color:%s"><span data-w=%d style="font:700 100mm/1 oswald">%s</span></div>' % (GOLD, 330 if n == 1126 else 280, n), px=512, age=.5) for n in (1126, 614, 617, 622)],
    wall('train_boxcar', 200, 110, '<div class=abs style="left:10mm;top:4mm;color:#cfc9b8;font:700 74mm/1 oswald;white-space:nowrap">C L</div><div class=abs style="left:10mm;top:84mm;color:#cfc9b8;font:700 58mm/1 oswald;white-space:nowrap">40318</div><div class=abs style="left:210mm;top:22mm;color:#cfc9b8;font:600 19mm/1.5 oswald;white-space:nowrap">CAPY 100000<br>LD LMT 121400<br>LT WT 47600<br>BLT 4-52</div>', age=.6),
    wall('stone_alder', 400, 44, '<div class="abs c" style="left:0;right:0;top:8.5mm;color:#2a2722"><span data-w=190 style="font:700 30mm/1 play">THE&nbsp; ALDER</span></div>', age=.45, px=1536),
    sheet('roof_sheet', 420, 240, line('WE ARE', 40, 22, 80, '#7c1c16', 'marker', -2) + line('ALIVE', 38, 116, 100, '#7c1c16', 'marker', 1), real=(420, 240), kind='cloth', stock='photo', age=.35, crumple=.55, folds=[('v', .5, .7), ('h', .5, -.6)], torn=.5, press=.35, dirt=.6, px=1536),
    wall('wall_verse', 240, 180, VERSE, px=1536), wall('wall_answer', 110, 40, line('I was here.', 12, 14, 48, '#26356e', 'nothing', -2) + line('I was cold.', 110, 78, 48, '#26356e', 'nothing', 1)),
    wall('wall_tally', 120, 60, tally(63, 6)), wall('wall_army', 100, 80, '<div class="abs c" style="left:0;right:0;top:8mm;font:400 190mm/1 stencil;color:#a5541c">17</div><div class="abs c" style="left:0;right:0;top:214mm;font:400 44mm/1 stencil;color:#a5541c;letter-spacing:3mm">CLEAR WED</div>', age=.55, over=2.2),
    wall('wall_cora_heights', 14, 30, ''.join('<div class=abs style="left:%dmm;top:%dmm;width:120mm;height:2.6mm;background:#37343a;transform:rotate(%gdeg)"></div>' % (30, y, r) + line(t, 34, y - 34, 27, '#37343a', 'cedar', r) for y, t, r in ((70, 'Cora, 1910', -2), (290, 'Cora, 1909', 1.5))), px=512, age=.3),
    frame('frame_sea_1', 300, 240, photo('sea_1', 'sepia(.15)')), frame('frame_sea_2', 240, 180, photo('sea_2', 'sepia(.35) saturate(.8)')), frame('frame_sea_3', 200, 250, photo('sea_3', 'grayscale(1) sepia(.25)', '50% 50%')),
]
