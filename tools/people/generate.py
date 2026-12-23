"""Makes up people: a number in, the same person out, every time. Writes recipes for real MetaHumans (to be built on the PC by build_people.py, which has never been run).

    python generate.py --seed 1204                      one person, anybody
    python generate.py --role trucker                   one of the people in roles.json
    python generate.py --role anyone --seed 7 --count 40 --out crowd.json
    python generate.py --all --out recipes.json         everybody in roles.json who has a seed
    python generate.py --check recipes.json             who looks too much like whom

A role narrows the choice (sex, age, build, clothes) or fixes a value; the seed decides the rest. Every value has a dice of its own, so a new
value added later does not change the people who are already there. Grown-ups only: nobody under 18 comes out of this. No recipe aims at a real person."""
import argparse, hashlib, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VERSION = 1
load = lambda n: json.load(open(os.path.join(HERE, n), encoding='utf-8'))
OPT = load('options.json'); ROLES = load('roles.json')

class Dice:
    """one independent throw per name"""
    def __init__(s, seed): s.seed = seed
    def r(s, name): return random.Random(int.from_bytes(hashlib.sha256(('%d/%s/%s' % (VERSION, s.seed, name)).encode()).digest()[:8], 'big')).random()
    def span(s, name, a, b): return a + (b - a) * s.r(name)
    def bell(s, name, mid, width): return mid + width * (s.r(name + '1') + s.r(name + '2') + s.r(name + '3') - 1.5) / 1.5          # never further than width from the middle
    def pick(s, name, items):
        """items: a list, or {thing: weight}"""
        d = dict.fromkeys(items, 1.) if isinstance(items, (list, tuple)) else items; x = s.r(name) * sum(d.values())
        for k, w in d.items():
            x -= w
            if x < 0: return k
        return k

clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def make(seed, role='anyone'):
    R = ROLES[role]; D = Dice(seed); fix = R.get('fix', {}); rnd = lambda x: round(x, 3)
    sex = R.get('sex') or D.pick('sex', ['man', 'woman']); man = sex == 'man'; a, b = R.get('age', [20, 75]); age = int(D.span('age', a, b + .999)); assert age >= 18, 'grown-ups only'
    old = clamp((age - 38) / 34); young = clamp((30 - age) / 10)
    # --- body
    heavy = clamp(D.bell('heavy', R.get('heavy', .35 + .15 * old), .35)); strong = clamp(D.bell('strong', R.get('strong', .5 if man else .35) - .2 * old, .3)); height = rnd(D.bell('height', (178 if man else 165) - 4 * old, 13))
    body = dict(height_cm=height, masculine=rnd(D.span('masculine', .80, 1.) if man else D.span('masculine', 0., .18)), fat=rnd(heavy), muscle=rnd(strong), shoulders=rnd(D.bell('shoulders', .55 if man else .42, .2)))
    # --- face: part of the way from the standard head to two of the pack's heads, sometimes away from a third
    own = OPT['heads']['man' if man else 'woman']; o = R.get('heads') or {h: (lambda q: q[1] + (q[0] - q[1]) * old)(OPT['head_age'].get(h, [1, 1])) for h in own}; h1 = D.pick('head1', o); h2 = D.pick('head2', [h for h in own if h != h1]); far = D.pick('head3', [h for h in own if h not in (h1, h2)]); s = D.span('share', .55, .85) + .2 * old; t = D.span('split', .45, .8) + .1 * old
    heads = {h1: rnd(s * t), h2: rnd(s * (1 - t)), far: rnd(-D.span('away', 0., .35))}
    other = D.pick('head4', OPT['heads']['woman' if man else 'man']); heads[other] = rnd(D.span('other', 0., .16))
    g = lambda n, mid, w: rnd(D.bell(n, mid, w))
    face = dict(width=g('width', .05 * (heavy - .4), .06), jaw=g('jaw', (.03 if man else -.05) + .10 * (heavy - .4), .06), length=g('length', .02 * old - .04 * young, .05), nose=g('nose', 1. + .08 * old - .05 * young - (0 if man else .05), .14), nose_width=g('nose_width', 1., .13), bridge=g('bridge', 0, .5), brow=g('brow', .3 if man else -.35, .45), chin=g('chin', .15 if man else -.15, .5), cheeks=g('cheeks', heavy - .35 - .4 * old, .45), lips=g('lips', -.35 * old + (0 if man else .2), .35), ears=g('ears', 1. + .06 * old, .07), neck=g('neck', .05 * (heavy - .4) + (.02 if man else -.05), .05), lines=rnd(old ** 1.2), heavy=rnd(clamp(heavy * 1.5 - .5)))
    # --- colouring: skin, eyes and hair belong together
    look = R.get('look') or list(OPT['looks']); look = look if isinstance(look, str) else D.pick('look', look); L = OPT['looks'][look]; tone = [rnd(clamp(D.bell('tone_u', L['tone'][0], L['spread']))), rnd(clamp(D.bell('tone_v', L['tone'][1], L['spread'])))]
    cold = D.span('cold', .45, .75); skin = dict(look=look, tone=tone, texture=D.pick('texture', OPT['face_textures']['old' if old > .5 else 'young'][sex]), roughness=rnd(D.span('rough', .95, 1.08)), cheeks=rnd(cold), nose=rnd(cold + .06), freckles=rnd(D.span('freckles', .2, .7) if L.get('freckles', 0) > D.r('has_freckles') else 0.))
    mel, red = L['hair']; grey = clamp((D.bell('grey', (age - 46) / 26., .35))) if age > 34 else 0.; hue = dict(melanin=rnd(clamp(D.bell('melanin', mel, .10)) * (1 - .92 * grey)), redness=rnd(clamp(D.bell('redness', red, .08)) * (1 - grey)), roughness=rnd(D.span('hair_rough', .55, .70)), white=rnd(grey))
    style = R.get('hair') or D.pick('hair', OPT['hair_age']['old' if old > .45 else 'any'][sex]); style = style if isinstance(style, str) else D.pick('hair', style); beard = R.get('beard') or (D.pick('beard', OPT['beard_chance']) if man else 'none'); beard = beard if isinstance(beard, str) else D.pick('beard', beard)
    P = dict(seed=seed, role=role, version=VERSION, name=R.get('name', role), speaker=R.get('speaker'), sex=sex, age=age, body=body, mix=dict(standard=rnd(1 - sum(heads.values())), heads=heads), face=face, skin=skin, eyes=D.pick('eyes', L['eyes']), hair=dict(style=style, **hue), brows=dict(style=D.pick('brows', OPT['brow_age'][sex]), melanin=rnd(clamp(hue['melanin'] + .12 * (1 - grey))), redness=hue['redness']), beard=dict(style=beard, melanin=rnd(hue['melanin'] * .95), redness=rnd(min(1, hue['redness'] + .05)), ice=bool(R.get('ice', False))))
    P['clothes'] = {slot: D.pick('wear_' + slot, c) if isinstance(c, (list, dict)) else c for slot, c in {**OPT['clothes'][sex], **R.get('clothes', {})}.items()}; P['colours'] = {slot: D.pick('colour_' + slot, OPT['colours'].get(slot, OPT['colours']['any'])) if slot not in R.get('colours', {}) else R['colours'][slot] for slot in P['clothes'] if P['clothes'][slot] != 'none'}
    if 'note' in R: P['note'] = R['note']
    for path, v in fix.items():
        d = P; *up, last = path.split('.')
        for k in up: d = d[k]
        assert last in d, ('no such value', path); d[last] = v
    assert P['age'] >= 18, 'grown-ups only'; return P
def ident(p):
    """role, seed and a fingerprint of the whole recipe, so that a changed recipe is somebody new"""
    return '%s_%s_%s' % (p['role'], p['seed'], hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()[:6])

def vector(p):
    """what makes a face different to look at, in numbers of similar size"""
    names = OPT['heads']['man'] + OPT['heads']['woman']; f = p['face']; return [p['mix']['heads'].get(h, 0) * 1.3 for h in names] + [f['width'] * 4, f['jaw'] * 3, f['length'] * 5, (f['nose'] - 1) * 2, (f['nose_width'] - 1) * 2, f['brow'] * .4, f['chin'] * .4, f['cheeks'] * .4, f['lines'] * .8, f['heavy'] * .7, p['skin']['tone'][1] * 1.2, p['hair']['melanin'] * .6, p['hair']['white'] * .6, .5 * (p['sex'] == 'man'), .35 * (p['beard']['style'] not in ('none', 'stubble'))]
def distance(p, q): return sum((a - b) ** 2 for a, b in zip(vector(p), vector(q))) ** .5
def check(people, near=.55):
    out = sorted((round(distance(p, q), 2), '%s %s' % (p['role'], p['seed']), '%s %s' % (q['role'], q['seed'])) for i, p in enumerate(people) for q in people[:i]); return [x for x in out if x[0] < near]
def choose(role, taken, start=1, tries=400):
    """the first seed that looks different enough from the people already chosen"""
    def far(seed): p = make(seed, role); return min([1.] + [distance(p, q) for q in taken]), -seed
    return max(range(start, start + tries), key=far)

if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('--seed', type=int); A.add_argument('--role', default='anyone'); A.add_argument('--count', type=int, default=1); A.add_argument('--all', action='store_true'); A.add_argument('--out'); A.add_argument('--check'); A.add_argument('--choose', action='store_true', help='find a seed for every role that has none and print them'); a = A.parse_args()
    if a.check: bad = check(json.load(open(a.check))); print('\n'.join('too alike: %s, %s and %s' % x for x in bad) or 'nobody looks too much like anybody else'); sys.exit(bool(bad))
    if a.choose:
        done = [make(r['seed'], k) for k, r in ROLES.items() if 'seed' in r]
        for k, r in ROLES.items():
            if 'seed' not in r and k != 'anyone': s = choose(k, done); done.append(make(s, k)); print(k, s)
        sys.exit()
    if a.all: P = [make(r['seed'], k) for k, r in ROLES.items() if 'seed' in r]
    else: s = a.seed if a.seed is not None else ROLES[a.role].get('seed', 1); P = [make(s + i, a.role) for i in range(a.count)]
    t = json.dumps(P, indent=1); open(a.out, 'w', newline='\n').write(t + '\n') if a.out else print(t)
