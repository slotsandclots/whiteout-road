"""python test_people.py: the promises of the generator, checked over 200 people of every role"""
import json, os, generate as G
H = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(os.path.join(H, 'recipes.json'))); assert P == [G.make(r['seed'], k) for k, r in G.ROLES.items() if 'seed' in r], 'recipes.json is old: python generate.py --all --out recipes.json'; assert not G.check(P)
assert G.make(7) == G.make(7) != G.make(8)
many = [G.make(s, role) for role in G.ROLES for s in range(200)]
for p in many:
    a = G.ROLES[p['role']]; lo, hi = a.get('age', (20, 75)); assert 18 <= lo <= p['age'] <= hi; assert abs(p['mix']['standard'] + sum(p['mix']['heads'].values()) - 1) < .01; assert all(0 <= p[k][v] <= 1 for k, v in (('hair', 'melanin'), ('hair', 'redness'), ('hair', 'white'), ('body', 'fat'), ('body', 'muscle'))); assert p['sex'] == 'man' or p['beard']['style'] == 'none'; assert p['hair']['style'] in G.OPT['hair_words'] and p['brows']['style'] in G.OPT['hair_words'] and (p['beard']['style'] == 'none' or p['beard']['style'] in G.OPT['hair_words'])
A = [G.make(s) for s in range(300)]; near = min(G.distance(p, q) for i, p in enumerate(A) for q in A[:i]); print('fine:', len(many), 'people; closest two of 300 strangers: %.2f' % near); assert near > .15
