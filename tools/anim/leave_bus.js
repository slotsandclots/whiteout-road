// Builds the five ways out of the wrecked bus into data/moves.json: rest in the dark, get to the hole where the
// windscreen was, and out, as one unbroken movement each. The way out itself is crawl_out, stoop_out or knees_out.
// Run: node tools/anim/leave_bus.js
// Local space as in moves.json; the movement ends at 0,0, which is END cm in front of the bus's nose and SIDE cm to its right.
// The hole is at y = -70 - END; its frame is at x -46 (the window post) and x +56 (the dashboard).
const fs = require('fs'), path = require('path');
const FILE = path.join(__dirname, '..', '..', 'data', 'moves.json');
const END = 104, HOLE = -70 - END;
const all = JSON.parse(fs.readFileSync(FILE, 'utf8'));
const TR = Object.keys(all.crawl_out.tracks);

function ev(tr, t) {
  const n = tr.length; if (t <= tr[0][0]) return tr[0].slice(1); if (t >= tr[n - 1][0]) return tr[n - 1].slice(1);
  let i = 0; while (tr[i + 1][0] < t) i++; const h = tr[i + 1][0] - tr[i][0], u = (t - tr[i][0]) / h, u2 = u * u, u3 = u2 * u;
  const sl = (k, c) => (tr[k + 1][c] - tr[k][c]) / (tr[k + 1][0] - tr[k][0]);
  const tan = (k, c) => { if (k <= 0 || k >= n - 1 || tr[k][0] - tr[k - 1][0] < 1e-4 || tr[k + 1][0] - tr[k][0] < 1e-4) return 0; const a = sl(k - 1, c), b = sl(k, c); if (a * b <= 0) return 0; const h0 = tr[k][0] - tr[k - 1][0], h1 = tr[k + 1][0] - tr[k][0], w1 = 2 * h1 + h0, w2 = h1 + 2 * h0; return (w1 + w2) / (w1 / a + w2 / b); };
  return tr[i].slice(1).map((_, q) => { const c = q + 1; return (2 * u3 - 3 * u2 + 1) * tr[i][c] + (u3 - 2 * u2 + u) * tan(i, c) * h + (-2 * u3 + 3 * u2) * tr[i + 1][c] + (u3 - u2) * tan(i + 1, c) * h; });
}
// the top of the chest in a pose, as the game works it out: where it is, and how it turns a vector
const rot = (ax, d) => { const c = Math.cos(d * Math.PI / 180), n = Math.sin(d * Math.PI / 180); return ax === 0 ? v => [v[0], v[1] * c - v[2] * n, v[1] * n + v[2] * c] : ax === 1 ? v => [v[0] * c + v[2] * n, v[1], -v[0] * n + v[2] * c] : v => [v[0] * c - v[1] * n, v[0] * n + v[1] * c, v[2]]; };
function chest(g) {
  const pr = v => rot(2, g('turn')[0])(rot(0, -g('lean')[0])(rot(1, g('tilt')[0])(v))); let p = g('hips'), turn;
  [[0, -.3, 3.7], [0, 1.3, 6.6], [0, 1, 7.2], [0, -.6, 8.5], [0, -3.2, 19.2], [0, -2.1, 11.7]].forEach((o, i) => { turn = v => pr(rot(0, -g('bend')[0] * i / 5)(rot(2, g('twist')[0] * i / 5)(v))); p = turn(o).map((x, k) => x + p[k]); });
  const ax = [turn([1, 0, 0]), turn([0, 1, 0]), turn([0, 0, 1])];
  return { out: v => turn(v).map((x, k) => x + p[k]), into: v => ax.map(a => a.reduce((n, x, k) => n + x * (v[k] - p[k]), 0)) };
}
class Line {
  constructor(pose) { this.t = {}; for (const k of TR) this.t[k] = [[0, ...[].concat(pose[k] ?? 0)]]; }
  k(t, p) { for (const n in p) { const tr = this.t[n]; if (!tr) throw new Error(n); if (t <= tr[tr.length - 1][0]) throw new Error(`${n}: ${t} after ${tr[tr.length - 1][0]}`); tr.push([t, ...[].concat(p[n])]); } return this; }
  hold(t, only) { for (const n of only || TR) { const l = this.t[n][this.t[n].length - 1]; if (t > l[0] + 1e-6) this.t[n].push([t, ...l.slice(1)]); } return this; }
  last(n) { return this.t[n][this.t[n].length - 1].slice(1); }
  // the hand stays where it is, but from now on goes with the chest (or no longer does): two keys at one time, so no frame falls in between. Call it once the body has its keys around t
  swap(t, side, held) { const c = chest(n => ev(this.t[n], t)); for (const n of ['hand' + side, 'elbow' + side]) { const v = this.last(n), w = held ? c.into(v) : c.out(v); this.hold(t, [n]); this.t[n].push([t, ...w]); } this.hold(t, ['chest' + side]); this.t['chest' + side].push([t, held ? 1 : 0]); return this; }
  // a hand, foot or knee lifted from where it is and put down somewhere else
  step(t0, t1, n, to, up) { const a = this.last(n); this.hold(t0, [n]); this.k((t0 + t1) / 2, { [n]: [(a[0] + to[0]) / 2, (a[1] + to[1]) / 2, Math.max(a[2], to[2]) + up] }); this.k(t1, { [n]: to }); return this; }
  tail(t, name, cut) { const src = all[name], p = {}; for (const n of TR) p[n] = ev(src.tracks[n], cut); this.k(t, p); for (const n of TR) for (const key of src.tracks[n]) if (key[0] > cut + 0.05) this.t[n].push([t + key[0] - cut, ...key.slice(1)]); this.length = t + src.length - cut; return this; }
  // ends the movement earlier
  trim(len) { for (const n of TR) { const v = ev(this.t[n], len); this.t[n] = this.t[n].filter(a => a[0] < len - 0.01); this.t[n].push([len, ...v]); } this.length = len; return this; }
  out() { const r = {}; for (const n of TR) r[n] = this.t[n].map(a => a.map(x => +x.toFixed(2))); return { length: +this.length.toFixed(2), tracks: r }; }
}
const PRONE = y => ({ hips: [0, y, 22], lean: 88, bend: -4, head: [66, 24], handL: [27, y + 76, 7], handR: [-31, y + 50, 7], elbowL: [44, y + 40, 8], elbowR: [-46, y + 20, 8], palmL: 1, palmR: 1, footL: [15, y - 83, 14], footR: [-16, y - 82, 14], kneeL: [17, y - 42, 13], kneeR: [-20, y - 41, 13], legL: 1, legR: 1, soleL: 165, soleR: 165 });
const KNEEL = (x, y) => ({ hips: [x, y - 6, 28], lean: 10, bend: 34, head: [58, 6], handL: [-12, 17, -10], handR: [13, 21, -15], elbowL: [34, 20, -24], elbowR: [-34, 20, -28], chestL: 1, chestR: 1, footL: [x + 12, y - 9, 9], footR: [x - 12, y - 9, 9], kneeL: [x + 15, y + 32, 7], kneeR: [x - 15, y + 32, 7], legL: 1, legR: 1, soleL: 160, soleR: 160 });
const FOURS = (x, y) => ({ hips: [x, y, 46], lean: 84, turn: 0, tilt: 0, bend: 8, twist: 0, head: [34, 0], handL: [x + 16, y + 45, 7], handR: [x - 16, y + 45, 7], elbowL: [x + 34, y + 12, 26], elbowR: [x - 34, y + 12, 24], palmL: 1, palmR: 1, chestL: 0, chestR: 0, footL: [x + 13, y - 46, 8], footR: [x - 13, y - 46, 8], kneeL: [x + 13, y - 4, 7], kneeR: [x - 13, y - 4, 7], legL: 1, legR: 1, soleL: 155, soleR: 155 });
const isArm = n => /^(hand|elbow|chest)/.test(n), pick = f => p => Object.fromEntries(Object.entries(p).filter(([n]) => f(n))), arms = pick(isArm), body = pick(n => !isArm(n));
// on hands and knees from where the line is to x1,y1; one hand and the other knee at a time
function crawl(L, t, x1, y1, beat, look) {
  let [x, y] = L.last('hips'); const n = Math.max(2, Math.round(Math.abs(y1 - y) / 17)), dy = (y1 - y) / n, dx = (x1 - x) / n;
  for (let i = 0; i < n; i++) {
    const a = t + 0.06, b = t + beat, left = i % 2 === 0, H = left ? 'L' : 'R', K = left ? 'R' : 'L', h = left ? 1 : -1; x += dx; y += dy;
    const ahead = i === n - 1 ? 0 : 0.5 * dy;
    L.step(a, b - 0.04, 'hand' + H, [x + 16 * h, y + 45 + ahead, 7], 7).step(a, b - 0.04, 'knee' + K, [x - 13 * h, y - 4 + ahead, 7], 2).step(a, b - 0.04, 'foot' + K, [x - 13 * h, y - 46 + ahead, 8], 2);
    L.k(b, { hips: [x + 3 * h, y, 46], ['elbow' + H]: [x + 34 * h, y + 12, 25], tilt: 5 * h, turn: -5 * h, twist: 7 * h, head: look(i, n) }); t = b;
  }
  // the hand and knee that are half a step behind come level
  const s = n % 2 === 0; L.step(t, t + beat * 0.8, s ? 'handL' : 'handR', [x + (s ? 16 : -16), y + 45, 7], 5); return t + beat * 0.8;
}
// from hands and knees near the hole up to the bent-over start of stoop_out and knees_out; hands: what the right one does
function rise(L, t, grip) { // with grip, the left hand has the case
  L.hold(t).step(t, t + 0.7, 'footR', [-14, -206, 9], 5).k(t + 0.35, { kneeR: [-15, -228, 34], legR: 0.4, soleR: 60 }).k(t + 0.7, { kneeR: [-18, -172, 58], legR: 0, soleR: 0 });
  L.k(t + 0.7, { hips: [0, -248, 53], lean: 62, bend: 14, tilt: -4, turn: 4, head: [22, -10] });
  L.k(t + 1.0, { palmR: grip ? -0.9 : -0.3, ...(grip ? { handR: [-46, -170, 88], elbowR: [-60, -205, 60] } : { handR: [-20, -190, 44], elbowR: [-44, -230, 50] }) });
  L.hold(t + 1.0, ['handL', 'palmL', 'footL', 'kneeL', 'legL', 'soleL']).k(t + 1.35, { hips: [2, -232, 66], lean: 66, head: [18, 8] });
  L.k(t + 1.4, { palmL: grip ? -1 : -0.3, handL: [20, -196, 26], legL: 0.3, soleL: 50, kneeL: [15, -222, 34], footL: [12, -262, 16] });
  L.k(t + 1.7, { hips: [-1, -226, 72], lean: 62, bend: 16 });
  if (!grip) L.swap(t + 1.42, 'L', true).swap(t + 1.42, 'R', true);
  return t + 2.2; // the exit movement starts here
}
const M = {};
{ // the big man: face down just inside. Drags himself on his elbows, a hand comes out and takes hold of the frame
  const y = -330, L = new Line(PRONE(y));
  L.k(1.4, { head: [58, 20] }).k(2.1, { head: [22, -8], bend: -16 }).k(2.9, { head: [16, 14], bend: -20 }).k(3.3, { head: [40, 4], bend: -14 });
  L.hold(2.6, ['hips', 'handR', 'handL', 'elbowL', 'elbowR', 'footL', 'footR', 'kneeL', 'kneeR', 'twist', 'tilt']).step(2.6, 3.2, 'handR', [-20, -240, 7], 8).k(3.2, { elbowR: [-42, -268, 9] });
  L.hold(3.2, ['hips']).k(4.0, { hips: [3, -298, 25], twist: -10, tilt: 5 }).step(3.2, 4.0, 'kneeR', [-34, -324, 11], 1).step(3.2, 4.0, 'footR', [-20, -362, 11], 1);
  L.step(3.7, 4.3, 'handL', [17, -204, 7], 8).k(4.3, { elbowL: [40, -236, 9], head: [30, -6] });
  L.k(5.0, { hips: [-3, -262, 27], twist: 9, tilt: -5, bend: -20 }).step(4.3, 5.0, 'kneeL', [34, -296, 11], 1).step(4.3, 5.0, 'footL', [20, -334, 11], 1);
  // the hand comes down on the sill, flat, with his weight on it, and a rest there
  L.hold(4.9, ['handR', 'elbowR', 'palmR']).k(5.35, { handR: [-34, -196, 30], palmR: 0, elbowR: [-46, -238, 18] }).k(5.75, { handR: [-36, HOLE - 12, 8], palmR: 1, elbowR: [-50, -216, 16], head: [12, 8] });
  L.hold(6.7, ['handR', 'handL', 'hips', 'elbowR', 'elbowL', 'palmR', 'kneeL', 'kneeR', 'footL', 'footR', 'twist', 'tilt']).k(6.5, { head: [34, 2] });
  L.k(7.6, { hips: [2, -240, 30], bend: -24, twist: -6, tilt: 4, head: [10, -12] }).step(6.7, 7.6, 'kneeR', [-24, -272, 12], 1).step(6.7, 7.6, 'footR', [-17, -312, 14], 1);
  L.step(7.5, 8.4, 'handL', [17, -140, 7], 12).k(8.4, { elbowL: [38, -176, 10] }).hold(8.0, ['handR', 'elbowR', 'palmR']).k(8.4, { handR: [-24, -174, 26], palmR: 0 });
  L.tail(8.9, 'crawl_out', 0).trim(20.6); M.dale_out = L.out();
}
{ // the boy: sat in the dark corner by the driver's door with his knees up; gets up, turns, one hand on the post, steps out
  const L = new Line({ hips: [100, -254, 16], lean: -6, turn: 90, bend: 34, head: [56, 84], handL: [-6, 30, -16], handR: [6, 32, -20], elbowL: [30, 20, -26], elbowR: [-30, 20, -28], chestL: 1, chestR: 1, footL: [44, -243, 9], footR: [44, -265, 9], kneeL: [64, -243, 44], kneeR: [64, -265, 44] });
  L.k(2.2, { head: [50, 92] }).k(3.2, { head: [14, 50] }).k(5.8, { head: [10, 36] }).k(7.2, { head: [44, 80] }).k(10, { head: [50, 88] }).k(11.2, { head: [12, 40], bend: 30 }).k(13.6, { head: [10, 30] });
  const t = 14.4; L.hold(t);
  L.k(t + 0.7, { lean: 34, hips: [88, -254, 26], bend: 30, head: [30, 60], handL: [16, 34, -30], handR: [-16, 34, -30], kneeL: [40, -243, 50], kneeR: [40, -265, 50] });
  L.k(t + 1.3, { lean: 58, hips: [62, -252, 54], bend: 22, turn: 80, head: [36, 50], kneeL: [6, -238, 50], kneeR: [2, -256, 50] });
  L.step(t + 1.2, t + 1.8, 'footL', [26, -236, 9], 8).k(t + 1.8, { hips: [40, -246, 72], turn: 56, lean: 52, kneeL: [2, -190, 60], tilt: -4, head: [24, 20] });
  L.step(t + 1.9, t + 2.6, 'footR', [-14, -206, 9], 9).k(t + 2.6, { hips: [8, -230, 77], turn: 16, kneeR: [-24, -140, 60], tilt: 5, head: [28, 0], handR: [-20, 34, -4] });
  L.step(t + 2.7, t + 3.15, 'footL', [12, -238, 9], 3);
  L.k(t + 3.3, { hips: [-5, -218, 80], turn: -4, lean: 56, bend: 19, twist: 5 }).swap(t + 2.65, 'R', false).k(t + 3.3, { handR: [-46, -172, 118], elbowR: [-60, -190, 80], palmR: -0.9 });
  L.tail(t + 3.6, 'stoop_out', 0).trim(25.9); M.toby_out = L.out();
}
const LOOK = (i, n) => [i % 3 === 1 ? 46 : 26, i % 4 < 2 ? 8 : -8];
{ // the woman with the case (mirrored in the game: the case is in her right hand): on her knees further in; crawls, gets up by the dashboard
  const x = -22, y = -452, L = new Line(KNEEL(x, y)); L.k(3, { head: [50, 10], bend: 30 }).k(4.4, { head: [8, 20], bend: 22 }).k(7, { head: [10, -14] }).k(8.4, { head: [40, 0], bend: 32 }).k(12, { head: [52, 4] }).k(13.6, { head: [6, -8], bend: 18 });
  const t = 16.6; L.hold(t); const F = FOURS(x, y + 36); L.k(t + 1.2, body(F)).swap(t + 0.1, 'L', false).swap(t + 0.1, 'R', false).k(t + 1.2, arms(F));
  let e = crawl(L, t + 1.25, 0, -262, 0.5, LOOK); e = rise(L, e, true); L.tail(e, 'stoop_out', 0);
  // the hand with the case stays down at her side the whole way out
  for (const n of ['handL', 'elbowL', 'chestL', 'palmL']) L.t[n] = L.t[n].filter(a => a[0] < e - 0.01);
  for (const [a, hx, hy, hz] of L.t.hips.filter(a => a[0] >= e - 0.01)) { const up = Math.max(0, Math.min(1, (hz - 78) / 16)); L.k(a, { handL: [hx + 31, hy + 24 - 22 * up, hz - 4], elbowL: [hx + 38, hy - 10 - 16 * up, hz + 22], chestL: 0, palmL: -1 }); }
  L.trim(32.9); M.vivian_out = L.out(); console.log('vivian at the hole', e.toFixed(1));
}
{ // the nurse with the hurt arm: behind the case; crawls, stands without a hand to spare, and falls on her knees outside
  const x = 18, y = -528, L = new Line(KNEEL(x, y)); L.k(4, { head: [66, -6], bend: 38 }).k(6, { head: [20, -16], bend: 26 }).k(9, { head: [16, 12] }).k(11, { head: [60, 4], bend: 36 }).k(17, { head: [56, -6] }).k(18.6, { head: [8, 6], bend: 20 });
  const t = 21.2; L.hold(t); const F = FOURS(x, y + 36); L.k(t + 1.35, body(F)).swap(t + 0.1, 'L', false).swap(t + 0.1, 'R', false).k(t + 1.35, arms(F));
  let e = crawl(L, t + 1.4, 0, -262, 0.47, LOOK); e = rise(L, e, false); L.tail(e, 'knees_out', 0); M.mara_out = L.out(); console.log('mara at the hole', e.toFixed(1));
}
{ // the oldest: face down at the back. Pushes herself up and crawls the whole way
  const y = -650, L = new Line(PRONE(y)); L.k(5, { head: [60, 16] }).k(6.4, { head: [30, -6], bend: -12 }).k(9, { head: [34, 8] }).k(11, { head: [66, 20], bend: -4 }).k(20, { head: [62, 22] }).k(21.6, { head: [20, -4], bend: -14 });
  const t = 26.4; L.hold(t); L.k(t + 0.8, { handL: [18, y + 66, 7], handR: [-18, y + 62, 7], elbowL: [36, y + 36, 18], elbowR: [-36, y + 34, 18] }).k(t + 2.2, FOURS(0, y + 18));
  const e = crawl(L, t + 2.3, 0, -127, 0.46, LOOK); L.tail(e + 0.5, 'crawl_out', 4.6); M.irene_out = L.out(); console.log('irene outside', e.toFixed(1));
}
{ // the nurse, kneeling in front of whoever still hangs in the belt: leans in from the side, looks up, speaks, holds out a hand. Not a way out; she is filmed facing the other way
  const L = new Line({ ...KNEEL(0, 0), hips: [-26, -8, 31], lean: 2, bend: 30, tilt: -16, twist: 14, head: [30, -30], handL: [-10, 18, -14], handR: [14, 24, -14] });
  L.k(1.0, { hips: [0, -4, 35], lean: 6, bend: 12, tilt: 3, twist: 0, head: [-26, 20] }).hold(1.2, ['head']);
  L.hold(1.2, ['handR', 'elbowR', 'palmR']).k(2.3, { handR: [12, 40, 6], elbowR: [-26, 26, -16], palmR: -0.15, head: [-31, 15], bend: 8 }).k(3.6, { head: [-27, 22], tilt: -2 }).k(4.7, { head: [-34, 17], bend: 5, hips: [1, 0, 37] });
  L.k(5.8, { handR: [16, 46, 12], head: [-29, 13], tilt: 2 }).k(7.4, { head: [-30, 19], bend: 8 }).k(8.6, { handR: [-2, 38, -4], head: [-6, 46], twist: 18, tilt: 6 }).k(11, { head: [0, 60], twist: 24 });
  L.length = 11; M.mara_talk = L.out();
}
{ const L = new Line({ ...PRONE(0), head: [84, 40], bend: 2, twist: 8, handR: [-34, 20, 7], elbowR: [-44, 4, 8] }); for (const n of TR) L.hold(2, [n]); L.length = 2; M.still_lie = L.out(); } // somebody who does not get up
let s = fs.readFileSync(FILE, 'utf8').replace(/\r\n/g, '\n');
for (const k in M) { const i = s.indexOf(`,\n"${k}": {`); if (i >= 0) { let j = s.indexOf('\n}\n}', i) + 4; s = s.slice(0, i) + s.slice(j); } }
s = s.trimEnd().replace(/\n\}$/, '');
for (const k in M) { const T = M[k].tracks; s += `,\n"${k}": {\n"length": ${M[k].length},\n"tracks": {\n` + Object.keys(T).map(n => `"${n}": ` + JSON.stringify(T[n])).join(',\n') + '\n}\n}'; console.log(k, M[k].length + ' s'); }
s += '\n}\n'; JSON.parse(s); fs.writeFileSync(FILE, s);
