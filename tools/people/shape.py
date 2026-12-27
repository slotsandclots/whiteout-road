"""Turns the numbers of a recipe into the shape of a head. Needs numpy only, so the preview in the cloud and the real run on the PC use the same code.
Points are in centimetres: x across, y forward, z up. `standard` is the head everybody starts from; `heads` are the pack's heads with their points in the same order."""
import numpy as np
sm = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))
def fit(A, B):
    """size and place that lay B over A"""
    a, b = A.mean(0), B.mean(0); s = ((A - a) * (B - b)).sum() / ((B - b) ** 2).sum(); return s * B + a - s * b
def shape(recipe, standard, heads, eyes, age=None):
    """eyes: the middle of the two eyeballs, which stay where they are"""
    St = np.asarray(standard, float); f = recipe['face']; top = St[:, 2].max(); up = St[:, 2] > top - 24; D = np.zeros_like(St)
    for k, w in recipe['mix']['heads'].items(): H = np.asarray(heads[k], float); a, b = St[up].mean(0), H[up].mean(0); s = ((St[up] - a) * (H[up] - b)).sum() / ((H[up] - b) ** 2).sum(); D += w * (s * H + a - s * b - St)
    eyes = np.asarray(eyes, float); g = [np.linalg.norm(St - e, axis=1) for e in eyes]
    for e, r in zip(eyes, g): D -= D[np.argsort(r)[:40]].mean(0) * np.exp(-(r / 3.) ** 4)[:, None]
    D *= (sm((St[:, 2] - (top - 33)) / 7.5) * (1 - .45 * np.exp(-(np.minimum(*g) / 1.65) ** 6)))[:, None]; P = St + D
    # --- the sliders, placed from the tip of the nose, the eyes and the chin of this head
    nose = P[(np.abs(P[:, 0]) < .6) & (P[:, 2] < eyes[0][2] - 1)]; nose = nose[nose[:, 1].argmax()]; N, Y = nose[2], nose[1]; E = eyes[:, 2].mean(); sg = np.where(P[:, 0] >= 0, 1., -1.); one = np.ones((len(P), 2)); M = np.zeros_like(P); X = np.abs(P[:, 0])
    mid = (X < .6) & (P[:, 2] < N - 3.5) & (P[:, 2] > N - 9); C = P[mid][P[mid][:, 1].argmax()][2] if mid.any() else N - 5.5
    w = lambda c, r: np.exp(-(np.linalg.norm((np.c_[X, P[:, 1:]] - c) / np.array(r), axis=1)) ** 2)
    def push(c, r, d): q = w(c, r); M[:, 0] += sg * q * d[0]; M[:, 1] += q * d[1]; M[:, 2] += q * d[2]
    def scale(c, r, s): q = np.c_[X, P[:, 1:]] - c; M[:] += w(c, r)[:, None] * q * (np.array(s) - 1) * np.c_[sg, one]
    def fold(a, b, deep, wide): a, b = np.array(a), np.array(b); q = np.c_[X, P[:, 1:]] - a; L = b - a; t = np.clip((q @ L) / (L @ L), 0, 1); v = q - t[:, None] * L; M[:, 1] -= deep * np.exp(-((v[:, 0] ** 2 + v[:, 2] ** 2) / wide ** 2) / 2 - (v[:, 1] / 1.2) ** 2) * np.sin(np.pi * np.clip(t * .84 + .08, 0, 1))
    z = P[:, 2] - N; front = sm((P[:, 1] + 1) / 6); face_ = sm((z + 13) / 5)
    M[:, 0] += P[:, 0] * (f['width'] * sm((z + 7) / 4) * (1 - sm((z - 6) / 9)) + f['jaw'] * sm(-z / 5) * face_)
    M[:, 2] -= f['length'] * np.clip(E - 1 - P[:, 2], 0, 11) * front * sm((z + 15) / 5)
    k = f['nose']; scale((0, Y - 1.3, N), (2.2, 2.7, 2.3), (1 + (k - 1) * .6, k, k)); scale((0, Y - 1.6, N - .3), (2.1, 1.8, 1.2), (f['nose_width'], 1, 1)); push((0, Y - 1.7, N + 2.6), (.9, 1.6, 1.7), (0, .22 * f['bridge'], 0))
    push((2.6, Y - 2.4, E + 2.0), (2.8, 2., 1.1), (0, .30 * f['brow'], -.14 * f['brow'])); push((0, Y - 2.2, E + 1.8), (1.4, 1.6, 1.2), (0, .18 * f['brow'], 0))
    push((0, Y - 2, C), (2.3, 2.2, 1.5), (0, .32 * f['chin'], -.18 * f['chin'])); push((3., Y - 4, C + .4), (2.2, 2.6, 1.7), (.18 * f['chin'], 0, 0))
    push((4.4, Y - 4.8, N - 1.2), (2.2, 2.8, 2.2), (.32 * f['cheeks'], .18 * f['cheeks'], 0)); scale((0, Y - 1.6, N - 2.6), (2.9, 1.6, 1.1), (1, 1, 1 + .22 * f['lips'])); push((0, Y - 1.6, N - 2.6), (2.0, 1.3, .8), (0, .12 * f['lips'], 0))
    ear = sm((X - 7.2) / .8) * sm((z + 4) / 2) * sm((6 - z) / 2) * (P[:, 1] < Y - 8); e0 = P[ear > .5].mean(0) if (ear > .5).any() else P[0]; M[:, 1:] += (ear * (f['ears'] - 1))[:, None] * (P - e0)[:, 1:] if (ear > .5).any() else 0
    h, o = f['heavy'], f['lines'] * 1.7; push((5.2, Y - 6.0, C + .3), (2.8, 3.6, 2.4), (.75 * h, .22 * h, -.30 * h)); push((0, Y - 6.8, C - 3.), (4.6, 4., 1.9), (0, .75 * h, -.65 * h)); push((4.9, Y - 5., N - 2.), (2.7, 3.2, 2.7), (.5 * h, .2 * h, 0))
    fold((1.9, Y - 2.3, N - .5), (3.9, Y - 3.9, N - 4.7), .20 * o + .06 * h, .26); push((5., Y - 6.2, C + .2), (2.4, 3.1, 1.8), (.3 * o, 0, -.5 * o)); fold((2., Y - 3.6, E - 1.6), (4.5, Y - 5.1, E - 1.9), .14 * o, .22); push((3.2, Y - 3.8, E - 1.25), (1.8, 1.7, .6), (0, .2 * o, -.05 * o)); fold((.4, Y - 1.9, E + 1.6), (.55, Y - 1.9, E + .2), .12 * o, .13); push((4.5, Y - 3.2, E + 1.4), (2.2, 2., .85), (0, .08 * o, -.18 * o)); push((3.4, Y - 5, N - 1.4), (1.5, 2.2, 1.6), (0, -.18 * o, 0))
    n = sm((C - 1.2 - P[:, 2]) / 2.6) * sm((z + 23) / 5); M[:, 0] += P[:, 0] * f['neck'] * n; M[:, 1] += (P[:, 1] - .5) * f['neck'] * n
    lids = np.minimum(*g) < 1.55; M[lids] *= .35; return P + M
