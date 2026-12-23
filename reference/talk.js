// When each line is spoken over an acted scene: the same sums as AWRDirector::SayDuring (WRTalk.cpp). See docs/moments.md, "Words over the scene".
'use strict';
const fs = require('fs'); const path = require('path');
const read = f => JSON.parse(fs.readFileSync(path.join(__dirname, '..', f), 'utf8'));
const MARKS = read('data/talk.json').scenes;
const last = p => p.startsWith('@') ? p.replace(/^@\S+ /, '').split(' ').length / 2.6 + 0.35 : 1.6 + p.replace(/^# /, '').length * 0.062;
/** key: "event" or "event/choice"; scene: { len, close, cuts }, where close is when it starts to go dark, or null. */
function place(key, scene, paras) {
  const lines = paras.flatMap(p => p.split('\n')).filter(p => p); if (!lines.length) return { lines: [], len: scene.len };
  const at = lines.map(() => -1); const quiet = lines.map(() => 0.4); let marked = false; let from = 0; const lost = [];
  for (const [words, cut, sec, rest] of MARKS[key] || []) {
    const i = scene.cuts.length > cut ? lines.findIndex((l, k) => k >= from && (l.includes(words) || (l.startsWith('@') && l.slice(1).split(' ')[0] === words))) : -1;
    if (i < 0) { lost.push(words); continue; }
    if (cut >= 0) { at[i] = scene.cuts[cut] + sec; marked = true; }
    if (rest !== undefined) quiet[i] = rest;
    from = i + 1;
  }
  const end = (scene.close === null || scene.close === undefined ? scene.len : scene.close) - (quiet[quiet.length - 1] > 0.4 ? quiet[quiet.length - 1] : 0.8);
  const out = []; let t = 0.9;
  for (let i = 0; i < lines.length;) {
    let to = i; let words = 0; do { words += last(lines[to]); to++; } while (to < lines.length && at[to] < 0);
    t = Math.max(t, at[i]); const more = to < lines.length;
    const gap = Math.min(marked ? 1.2 : 4, Math.max(0.4, ((more ? at[to] : end) - t - words) / Math.max(1, to - i - (more ? 0 : 1))));
    for (; i < to; i++) { out.push([t, t + last(lines[i]), lines[i]]); t = out[out.length - 1][1] + Math.max(gap, quiet[i]); }
  }
  return { lines: out, len: scene.len + Math.max(0, out[out.length - 1][1] - end), lost };
}
module.exports = { place, last };
