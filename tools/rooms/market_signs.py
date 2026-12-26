"""Everything in the market that is printed, written or drawn: sale signs seen from behind, the father's cardboard sign and his list of what they owe, the children's drawings,
sacks, price cards. python market_signs.py <folder>"""
from pharmacy_signs import *
from PIL import ImageOps
RED, GREEN, CREAM, BLUE = (158, 34, 26), (30, 84, 56), (232, 220, 186), (36, 64, 122)
SIZES = {'sale0': (330, 440), 'sale1': (330, 440), 'sale2': (330, 440), 'sale3': (440, 250), 'cold': (470, 280), **{'draw%d' % i: (300, 224) for i in range(8)}, 'iou': (210, 330), 'flour': (270, 380), 'spud': (270, 380), 'butcher': (900, 100), 'cuts': (330, 260), 'aisle1': (330, 150), 'aisle2': (330, 150),
         'lane1': (110, 130), 'lane2': (110, 130), 'closed': (240, 90), 'book': (440, 270), 'cover': (220, 270), 'notices': (440, 300), 'clock': (230, 230), 'name': (640, 120), 'frozen': (280, 56), 'hours': (200, 260), **{'p%d' % i: (150, 100) for i in range(5)}, 'cabbage': (256, 256), 'stars': (256, 256), 'label': (200, 80), 'fire': (120, 150), 'tape': (60, 24)}
# what is taken from the picture of the gas shop, so that this room need not bring all of it: name -> size here
FROM_SHOP = {**{k: (234, 94) for k in ('t1', 't2', 't3', 't4', 't5', 't6', 'd5')}, **{k: (132, 188) for k in ('cereal', 'noodle', 'coffee', 'rice', 'cookie', 'oil', 'wash', 'match')}, **{k: (160, 48) for k in ('b1', 'b3', 'b5')}, 'gum': (120, 78), 'prices': (500, 44), 'till': (200, 116), 'steps': (130, 214), 'grime': (300, 300)}
SIZES.update({'shop_' + k: v for k, v in FROM_SHOP.items()})
BOX = rows(SIZES); SPOT = spots(BOX)

def child(p, k):
    """A drawing in wax crayon. Something is a little wrong in most of them."""
    r = random.Random(k); d = ImageDraw.Draw(p); w, h = p.size
    def line(P, c, t=9):
        for q in range(3):
            Q = [(x + r.uniform(-3, 3), y + r.uniform(-3, 3)) for x, y in P]; d.line(Q, tuple(min(255, max(0, v + r.randint(-14, 14))) for v in c), t - 2 * q, 'curve')
    def rub(x0, y0, x1, y1, c, n=20):       # filled in, to and fro
        P = [(x0 + (x1 - x0) * (i % 2) + r.uniform(-9, 9), y0 + (y1 - y0) * i / n + r.uniform(-4, 4)) for i in range(n + 1)]; line(P, c, 8)
    def ring(x, y, s, c, t=9): line([(x + s * math.cos(a) * r.uniform(.93, 1.07), y + s * math.sin(a) * r.uniform(.93, 1.07)) for a in np.linspace(0, 6.6, 18)], c, t)
    def man(x, y, s, c, face=True, back=False):
        ring(x, y, s * .26, c); line([(x, y + s * .26), (x, y + s * .8)], c); line([(x - s * .3, y + s * .45), (x + s * .3, y + s * .45)] if not back else [(x - s * .1, y + s * .75), (x, y + s * .36), (x + s * .1, y + s * .75)], c); line([(x - s * .2, y + s * 1.25), (x, y + s * .8), (x + s * .2, y + s * 1.25)], c)
        if back: rub(x - s * .2, y - s * .2, x + s * .2, y + s * .2, c, 9)
        elif face: [d.ellipse((x + e * s * .1 - 5, y - 10, x + e * s * .1 + 5, y), c) for e in (-1, 1)]; line([(x - s * .12, y + s * .08), (x, y + s * .14), (x + s * .12, y + s * .08)], c, 6)
    K, B, R_, G, Y, O = (40, 38, 44), (40, 80, 170), (190, 40, 34), (40, 130, 60), (232, 186, 40), (210, 110, 40)
    if k == 0:      # us and the car
        rub(20, h - 66, w - 20, h - 24, (170, 190, 214), 7); line([(60, 330), (60, 250), (140, 250), (190, 180), (330, 180), (370, 250), (430, 250), (430, 330), (60, 330)], R_, 11); ring(140, 334, 34, K); ring(350, 334, 34, K); [ring(x, 224, 16, K, 6) for x in (215, 255, 300)]; ring(520, 70, 40, Y); hand(p, 30, 20, 'our car', 58, B)
    elif k == 1:    # four of us, and one more
        for x, s, c in ((80, 130, B), (190, 118, R_), (290, 78, G), (370, 64, O)): man(x, 330 - s * 1.0, s, c)
        man(540, 214, 150, K, face=False); hand(p, 30, 20, 'mama papa Nico me', 50, R_)
    elif k == 2:    # everybody goes into the water
        rub(330, 240, w - 14, h - 14, B, 22); [man(40 + 66 * i, 210 + 14 * (i % 2), 74, K, back=True) for i in range(8)]; hand(p, 26, 20, 'they all went swimming', 52, B)
    elif k == 3:    # the shop
        line([(70, 380), (70, 150), (520, 150), (520, 380), (70, 380)], G, 11); line([(50, 150), (295, 40), (540, 150)], R_, 11); line([(250, 380), (250, 250), (340, 250), (340, 380)], O, 10); [line([(x, 200), (x + 90, 200), (x + 90, 280), (x, 280), (x, 200)], B, 8) for x in (110, 390)]; hand(p, 180, 158, 'MARKIT', 62, R_)
    elif k == 4:    # the moon lamp
        ring(300, 210, 130, Y, 12); rub(190, 120, 330, 300, Y, 22); [line([(x - 16, y), (x + 16, y)], Y, 7) or line([(x, y - 16), (x, y + 16)], Y, 7) for x, y in ((70, 80), (520, 110), (90, 340), (500, 330))]; hand(p, 330, 380, 'nite nite', 56, B)
    elif k == 5:    # a face at the window
        line([(130, 50), (470, 50), (470, 400), (130, 400), (130, 50)], O, 12); line([(300, 50), (300, 400)], O, 9); rub(144, 64, 290, 390, (60, 64, 90), 26); rub(312, 64, 460, 390, (60, 64, 90), 26); d.ellipse((330, 150, 440, 290), (226, 226, 220)); [d.ellipse((x, 196, x + 18, 216), K) for x in (354, 398)]
    elif k == 6:    # a cat
        ring(260, 250, 92, O, 12); ring(410, 190, 58, O, 12); line([(368, 146), (376, 92), (404, 134)], O); line([(420, 134), (450, 92), (456, 150)], O); line([(170, 270), (90, 200), (110, 120)], O, 12); [line([(x, 330), (x, 396)], O) for x in (200, 250, 300, 340)]; [d.ellipse((x, 176, x + 13, 192), K) for x in (390, 424)]; hand(p, 40, 20, 'BISCUIT  come home', 56, G)
    else:           # days
        [line([(70 + 62 * i, 120), (74 + 62 * i, 250)], R_, 10) for i in range(8) if i % 5 != 4]; line([(50, 240), (290, 130)], R_, 10); hand(p, 50, 290, 'days in the shop', 60, B); hand(p, 50, 26, 'by Ana and Nico', 44, G)

def paint(folder):
    A = Atlas(BOX, 91); r = random.Random(8); page, put = A.page, A.put; pen, mark = (26, 44, 130), (24, 22, 26)
    # the sale signs were painted on white paper for the street; from in here the colour only comes through, the wrong way round
    def through(k, lines, c, band):
        p, d, w, h = page(k, (206, 206, 196)); d.rectangle((0, 0, w, h * .13), band); y = h * .19
        for t, s, face, col in lines: f = fit(d, w * .86, t, face, s); mid(d, w, y, t, f, col); y += f.size * 1.12
        q = ImageOps.mirror(p.filter(ImageFilter.GaussianBlur(3))); g = Image.new('RGBA', q.size, (188, 190, 184, 255)); p = Image.blend(g, q, .62); d = ImageDraw.Draw(p); [d.line((x, 0, x + r.uniform(-20, 20), h), (178, 180, 174), 3) for x in (w * .34, w * .67)]; [d.rectangle((x - 60, y0, x + 60, y0 + 34), (176, 168, 128)) for x in (90, w - 90) for y0 in (4, h - 40)]; put(k, p, .16, .16)
    through('sale0', (('SOUP', 230, 'black', RED), ('4 / $5', 250, 'black', RED), ('while it lasts', 90, 'it', BLUE)), RED, RED); through('sale1', (('TURKEY', 200, 'black', GREEN), ('79¢', 330, 'black', RED), ('a pound', 90, 'it', GREEN)), GREEN, GREEN)
    through('sale2', (('BATTERIES', 200, 'black', RED), ('NONE', 250, 'black', RED), ('CANDLES', 170, 'black', RED), ('NONE', 250, 'black', RED)), RED, RED); through('sale3', (('OPEN TIL THE', 130, 'black', BLUE), ('PLOWS STOP', 150, 'black', RED), ('- Bev', 90, 'it', BLUE)), BLUE, BLUE)
    p, d, w, h = page('cold', (150, 112, 70)); [d.line((0, y, w, y + r.uniform(-4, 4)), (142, 104, 64), 2) for y in range(8, h, 13)]; d.line((w * .5, 0, w * .5 + 6, h), (122, 88, 54), 7)
    for t, y, s in (('IF YOU ARE COLD', 50, 118), ('SAY SO', 196, 190), ('and stay by the door', 420, 84)): hand(p, 60, y, t, s, mark, lean=2); hand(p, 63, y + 2, t, s, mark, lean=2)
    put('cold', p, .22, .2)
    for i in range(8): p, d, w, h = page('draw%d' % i, ((236, 234, 224), (238, 232, 208), (232, 234, 232), (236, 230, 214))[i % 4]); child(p, i); put('draw%d' % i, p, .08, .06)
    # what they have taken, with the prices, for the owner
    p, d, w, h = page('iou', (238, 236, 220)); [d.line((0, 96 + 44 * j, w, 96 + 44 * j), (176, 194, 214), 2) for j in range(13)]; hand(p, 30, 26, 'Bev - we owe you', 52, pen)
    for j, (a, b) in enumerate((('6 soup', '7.50'), ('2 bread', '5.98'), ('milk', '3.49'), ('cat food', '1.20'), ('candles', '0'), ('4 soup', '5.00'), ('crayons', '2.29'), ('batteries', '8.99'), ('sled', '19.99'))): hand(p, 30, 92 + 44 * j, a, 44, pen); hand(p, 280, 92 + 44 * j, b, 44, pen)
    hand(p, 30, 530, 'will pay in spring', 46, pen); hand(p, 60, 588, 'L. Ortega', 56, pen); put('iou', p, .12, .1)
    for k, a, b, c, m in (('flour', 'MILLRACE', 'ALL PURPOSE FLOUR', BLUE, 'wave'), ('spud', 'AROOSTOOK', 'POTATOES', RED, 'leaf')):
        p, d, w, h = page(k, (214, 204, 178)); d.rectangle((30, 40, w - 30, 54), c); mid(d, w, 84, a, fit(d, w - 80, a, 'serif', 110), c); motif(d, m, w / 2, h * .46, 120, c, (214, 204, 178)); mid(d, w, h * .66, b, fit(d, w - 80, b, 'black', 70), c); mid(d, w, h * .77, 'NET WT 50 LB', font('sans', 50), c); d.rectangle((30, h - 60, w - 30, h - 46), c); worn(p, r, 500, 7); q = Image.new('RGBA', p.size, (206, 196, 170, 255)); q.alpha_composite(p); put(k, q, .2, .2)
    p, d, w, h = page('butcher', (112, 26, 22)); t = 'T I B B E T   &   S O N S   ·   M E A T S'; mid(d, w, 46, t, fit(d, w - 120, t, 'serif', 120), CREAM); d.rectangle((14, 14, w - 14, h - 14), None, (196, 160, 84), 6); put('butcher', p, .25, .2)
    p, d, w, h = page('cuts', (226, 214, 180)); mid(d, w, 20, 'KNOW YOUR CUTS', font('serif', 60), (90, 30, 24)); P = [(80, 210), (130, 170), (230, 176), (420, 168), (520, 176), (566, 230), (560, 330), (540, 460), (506, 460), (496, 350), (330, 372), (220, 350), (206, 460), (170, 460), (164, 320), (110, 280), (66, 270)]; d.polygon(P, (196, 120, 96), (90, 30, 24)); [d.line((x, 172, x + 8, 366), (90, 30, 24), 4) for x in (190, 270, 350, 430, 500)]; d.line((190, 270, 500, 270), (90, 30, 24), 4)
    [d.text((x, y), t, (90, 30, 24), font('sans', 22)) for x, y, t in ((200, 210, 'CHUCK'), (292, 210, 'RIB'), (366, 210, 'LOIN'), (438, 210, 'RUMP'), (204, 300, 'SHANK'), (290, 300, 'PLATE'), (366, 300, 'FLANK'))]; put('cuts', p, .25, .25)
    for k, n, T in (('aisle1', '1', ('Soup & beans', 'Flour  Sugar', 'Coffee  Tea')), ('aisle2', '2', ('Bread  Cereal', 'Soap  Paper', 'Pet food'))): p, d, w, h = page(k, (222, 208, 170)); d.rectangle((0, 0, 170, h), (112, 26, 22)); mid(d, 170, 40, n, font('serif', 200), CREAM); [d.text((200, 24 + 86 * j), t, (60, 24, 20), font('serif', 66)) for j, t in enumerate(T)]; put(k, p, .22, .2)
    for i in (1, 2): p, d, w, h = page('lane%d' % i, (222, 208, 170)); mid(d, w, 10, str(i), font('serif', 220), (112, 26, 22)); put('lane%d' % i, p, .2, .2)
    p, d, w, h = page('closed', (112, 26, 22)); mid(d, w, 20, 'NEXT LANE', fit(d, w - 60, 'NEXT LANE', 'black', 84), CREAM); mid(d, w, 112, 'PLEASE', font('light', 46), CREAM); put('closed', p, .2)
    # the picture book: a boat, a bear, and a page of text
    p, d, w, h = page('book', (238, 230, 206)); d.rectangle((0, 0, w / 2, h), (36, 58, 104)); motif(d, 'moon', w * .14, h * .24, 56, (240, 214, 120), (36, 58, 104)); [d.ellipse((x, y, x + 7, y + 7), (230, 226, 200)) for x, y in ((250, 70), (330, 130), (60, 200), (380, 60), (200, 160))]; d.polygon([(0, h * .72), (w / 2, h * .66), (w / 2, h), (0, h)], (20, 36, 70)); d.polygon([(150, h * .66), (330, h * .66), (300, h * .77), (180, h * .77)], (170, 60, 40)); motif(d, 'bear', 240, h * .56, 44, (150, 100, 60), (220, 190, 150)); d.line((w / 2, 0, w / 2, h), (150, 140, 120), 10)
    for j, t in enumerate(('"Are we there yet?"', 'said the little bear.', 'And the moon said,', '"Hush. Stay in', 'the boat."')): d.text((w * .54, 90 + 74 * j), t, (50, 44, 50), font('script', 46))
    put('book', p, .1, .08)
    p, d, w, h = page('cover', (36, 58, 104)); motif(d, 'moon', w / 2, h * .42, 110, (240, 214, 120), (36, 58, 104)); mid(d, w, 34, 'THE BEAR', font('serif', 72), CREAM); mid(d, w, h - 120, 'IN THE BOAT', fit(d, w - 40, 'IN THE BOAT', 'serif', 66), CREAM); put('cover', p, .16, .16)
    p, d, w, h = page('notices', (150, 112, 74)); [d.ellipse((x, y, x + 5, y + 5), (124, 90, 58)) for x, y in ((r.uniform(0, w), r.uniform(0, h)) for _ in range(900))]
    for x, y, a, b, c, T, ang in ((30, 30, 230, 250, (238, 236, 226), ('LOST CAT', 'orange', 'BISCUIT', 'call Ana'), 3), (300, 24, 260, 180, (240, 224, 140), ('SNOW TIRES', '4 for 100', 'ask Hal'), -4), (600, 40, 240, 280, (200, 222, 236), ('CHURCH SUPPER', 'Sat 5:30', 'canceled'), 2), (60, 320, 280, 220, (236, 200, 196), ('GUITAR', 'LESSONS', 'any age'), -2), (390, 260, 190, 280, (238, 236, 226), ('HAVE YOU', 'SEEN HER', '', 'Main St.'), 5), (620, 360, 220, 190, (214, 234, 200), ('Firewood', '$80 a load'), -5)):
        q = Image.new('RGBA', (a, b), (*c, 255)); e = ImageDraw.Draw(q); [mid(e, a, 14 + 54 * j, t, fit(e, a - 24, t, 'black' if j == 0 else 'light', 46), INK) for j, t in enumerate(T)]; p.alpha_composite(q.rotate(ang, 3, True), (x, y)); d.ellipse((x + a / 2, y + 6, x + a / 2 + 20, y + 26), (180, 40, 36))
    put('notices', p, .14, .2)
    p, d, w, h = page('clock', (30, 30, 30)); d.ellipse((8, 8, w - 8, h - 8), (228, 222, 200)); [mid(d, w, 0, '', font('sans', 10), INK)]
    for i in range(1, 13): a = i * math.pi / 6; f = font('serif', 52); d.text((w / 2 + 168 * math.sin(a) - d.textlength(str(i), f) / 2, h / 2 - 168 * math.cos(a) - 30), str(i), INK, f)
    mid(d, w, 290, "Tibbet's", font('it', 34), (112, 26, 22)); put('clock', p, .12, 0)
    p, d, w, h = page('name', (0, 0, 0, 0)); t = "TIBBET'S MARKET"; f = fit(d, w - 40, t, 'serif', 170); mid(d, w, 20, t, f, (196, 160, 84, 255)); a, b, e, g = BOX['name']; q = ImageOps.mirror(p.resize((e - a, g - b), 1)); A.im.paste(q, (a, b))
    p, d, w, h = page('frozen', (40, 76, 120)); mid(d, w, 16, 'F R O Z E N', fit(d, w - 60, 'F R O Z E N', 'black', 84), (226, 232, 236)); put('frozen', p, .2, .2)
    p, d, w, h = page('hours', (238, 234, 214)); d.rectangle((12, 12, w - 12, h - 12), None, RED, 8); mid(d, w, 34, 'HOURS', font('serif', 80), RED); [mid(d, w, 146 + 66 * j, t, fit(d, w - 60, t, 'light', 48), INK) for j, t in enumerate(('Mon to Sat  7 - 8', 'Sunday  8 - 1', 'Since 1938', 'no credit', 'no dogs'))]; put('hours', p, .2, .2)
    for i, (a, b) in enumerate((('CABBAGE', '49¢ lb'), ('POTATOES', '3.99'), ('ONIONS', '89¢ lb'), ('SQUASH', '99¢ lb'), ('APPLES', '1.29 lb'))): p, d, w, h = page('p%d' % i, (236, 226, 190)); hand(p, 20, 14, a, 66 if len(a) < 8 else 58, (30, 84, 50)); hand(p, 36, 92, b, 82, RED); put('p%d' % i, p, .15, .15)
    # a leaf of cabbage: pale veins; and the cloth of the small sleeping bag
    p, d, w, h = page('cabbage', (128, 156, 112)); [d.line([(w / 2, h), (w / 2 + (i - 4) * 60, h * .45), (w / 2 + (i - 4) * 100, 0)], (186, 200, 168), 12 - abs(i - 4) * 2) for i in range(9)]; [d.line([(w / 2 + (i - 4) * 60, h * .45), (w / 2 + (i - 4) * 60 + e * 50, h * .25)], (172, 190, 154), 4) for i in range(9) for e in (-1, 1)]; put('cabbage', p, .3, 0, 1)
    p, d, w, h = page('stars', (34, 44, 86))
    for i in range(26): x, y, s = r.uniform(20, w - 20), r.uniform(20, h - 20), r.uniform(9, 24); d.polygon([(x + s * (1 if j % 2 == 0 else .42) * math.sin(j * math.pi / 5), y - s * (1 if j % 2 == 0 else .42) * math.cos(j * math.pi / 5)) for j in range(10)], (206, 180, 96))
    put('stars', p, .15, 0)
    p, d, w, h = page('label', (40, 90, 60)); mid(d, w, 20, 'HOLLOW BROOK', fit(d, w - 30, 'HOLLOW BROOK', 'serif', 60), CREAM); mid(d, w, 96, 'APPLES', font('black', 46), (230, 190, 70)); put('label', p, .2, .2)
    p, d, w, h = page('fire', (170, 30, 24)); mid(d, w, 26, 'FIRE', font('black', 92), WHITE); motif(d, 'drop', w / 2, 200, 66, WHITE, (170, 30, 24)); put('fire', p, .2)
    p, d, w, h = page('tape', (196, 186, 140)); put('tape', p, .1, .1)
    import gas_shop_signs, os; q = os.path.join(folder, 'T_Shop_D.png'); q = Image.open(q).convert('RGBA') if os.path.exists(q) else gas_shop_signs.paint(folder)
    for k in FROM_SHOP: a, b, c, d = BOX['shop_' + k]; A.im.paste(q.crop(gas_shop_signs.BOX[k]).resize((c - a, d - b), 1), (a, b))
    A.im.save(folder + '/T_Market_D.png'); return A.im
if __name__ == '__main__': paint(sys.argv[1])
